#!/usr/bin/env python3
"""Build practice packs for Eduqas written papers from the official question papers and mark schemes.

python3 tools/boards/eduqas/bank.py SUBJECT_ID SLUG [--only PAPER_ID ...] [--questions Q:MARKS ...]

A level Music A660QS: --questions 12:15 13:15 14:15 (the set-work score and essay questions; the rest need the CD).

Reads data/papers/<SUBJECT_ID>.json (written by catalogue.py), downloads each question paper and
mark scheme into the PDF cache, and cuts one scored unit per printed tariff ("[4]"), labelled by
the printed question number ("1."), part ("(a)") and sub-part ("(i)"). Text printed under a
question number before its first part, or under a part before its first sub-part, becomes a
shared stem crop shown with every unit that follows it. Dotted answer lines, the examiner
column, headers and footers are left out. Each unit's scheme is the mark-scheme region headed by
its own label ("Question 2 (a)", "2. (a)", "2 (a)(i)"); where Eduqas prints one scheme for the whole
question, that region is shown with every part (scheme_scope "question").

A paper is published only when its units reconcile with the cover: the tariffs must add up to
the maximum mark where every question is compulsory, and to at least it where the cover offers a
choice; every unit must also have a scheme region. Other papers stay link-only and are listed by
--report. Crops are lossless WebP renders of the source pages, packaged as the lazy catalogue
data/<SLUG>-assets/<PAPER>.json. The subject's papers become pack-backed (question_ids [] and no
resources_only) and its packs are listed in data/packs/index.json.
"""
import argparse
import base64
import hashlib
import io
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium

sys.path.insert(0, str(Path(__file__).parent))
from booklets import link_booklet  # noqa: E402
from english_tasks import apply_english_tasks  # noqa: E402
from reviewed_parts import apply_reviewed_parts  # noqa: E402
from section_choices import apply_reviewed_sections, reviews as section_reviews  # noqa: E402
from boards_cache import fetch, path_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
ANSWER_SPACE_REVIEWS = Path(__file__).with_name("reviewed-answer-space.json")
INSTRUCTION_REVIEWS = Path(__file__).with_name("reviewed-instructions.json")
QNUM = re.compile(r"^(\d{1,2})\.\s*(.*)$|^0 ?([1-9])(?:\s+|$)(.*)$|^([1-9]) ?(\d)(?:\s+|$)(.*)$")   # "1." or boxed "0 3"


def qnum(m):
    if m.group(1):
        return m.group(1), m.group(2)
    if m.group(3):
        return m.group(3), m.group(4)
    return str(int(m.group(5) + m.group(6))), m.group(7)
PART = re.compile(r"^\(?([a-h])\)\s*(.*)$")
SUB = re.compile(r"^\(?((?:i|ii|iii|iv|v|vi|vii|viii))\)\s*(.*)$")
TARIFF = re.compile(r"\[(\d{1,2}(?:\s*\+\s*\d{1,2})*)(?:\s*QER)?\]\s*$")   # "[4]", split "[1 + 2]"


def tariff(t):
    return sum(int(n) for n in t.group(1).split("+"))
DOTS = re.compile(r"^[\s.…_·]*$|^[.…_]{8,}")
NOISE = re.compile(r"^(©\s*WJEC|Turn over|Examiner|only$|\(?[ABC]\d{3}[A-Z0-9]{2,4}-\d\)?|\d{1,2}$|[A-Z]{2}\*|PMT$)|"
                   r"^\d{2,}[A-Z0-9]*$|^[A-Z0-9]{8,}$", re.I)
STOP = re.compile(r"^(END OF (?:PAPER|EXAMINATION|QUESTION PAPER)|For continuation only|Additional page|"
                  r"Question number Additional|(?:COMPONENT \d )?ASSESSMENT OBJECTIVE (?:WEIGHTINGS|GRID))", re.I)
ROMAN = ("i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix")
ITEM_SKIP = re.compile(r"^(Compulsory question|Choose one|Option \d|Either|Or\b|Answer\b)", re.I)
BLANK = re.compile(r"^BLANK PAGE|^PLEASE DO NOT WRITE|^ON THIS PAGE", re.I)
SECTION = re.compile(r"^(SECTION [A-D]\b|Section [A-D]\b|Answer (?:all|one|either|two|three)\b)", re.I)
HEAD = re.compile(r"^(?:Question\s+)?(\d{1,2})\s*\.?\s*(?:\(([a-h])\))?\s*(?:\(((?:i|ii|iii|iv|v|vi|vii|viii))\))?(?=\s|$)")
LEFT, RIGHT, SCALE = 36, 548, 1.6


def lines(pdf, first, right=RIGHT):
    out = []
    for pi, page in enumerate(pdf.pages):
        if pi < first:
            continue
        for line in page.extract_text_lines():
            text = re.sub(r"\s+(?:Examiner\s+)?only$|\s+Examiner$", "", line["text"].strip())
            text = re.sub(r"^QUESTION ([1-9]\d?)$", r"\1.", text)   # History: "QUESTION 3" heads a question
            if line["top"] < (44 if re.match(r"^[1-9] [1-9] [A-Z(“]", text) else 50) or line["bottom"] > page.height - 42 or line["x0"] > right - 8 or NOISE.match(text):
                continue
            if STOP.match(text):
                return out
            if BLANK.match(text):
                continue
            out.append({"page": pi, "top": line["top"], "bottom": line["bottom"], "x0": LEFT if re.fullmatch(r"[1-9]\d?\.", text) and line["text"].startswith("QUESTION") else line["x0"], "text": text})
    return out


def digit_parts(stream):
    """Papers boxed "3 1", "3 2" (question, then part digit; "1 0" is a question with no parts, as in
    Eduqas A level Media from 2023): read as "3. (a)", "(b)". Detected by a boxed "n 0"."""
    boxed = [r for r in stream if r["x0"] < 80 and re.match(r"^\d ?\d(?=\s|$)", r["text"])]
    if not boxed or any(r["text"].startswith("0") for r in boxed) or \
            not any(re.match(r"^[1-9] 0(?=\s|$)", r["text"]) for r in boxed):   # "0 1".."1 0" is 1..10; "1 1" alone is 11
        return stream
    last = None
    for r in boxed:
        m = re.match(r"^([1-9]) (\d)(?=\s|$)\s*(.*)$", r["text"])
        if not m:
            continue
        q, p, rest = m.groups()
        letter = f"({'abcdefgh'[int(p) - 1]}) " if p != "0" else ""
        r["text"] = (f"{q}. {letter}" if q != last else letter) + rest
        last = q
    return stream


def graphics(page):
    return [(o["top"], o["bottom"]) for o in page.images + page.rects + page.curves + page.lines
            if o["bottom"] - o["top"] < 0.8 * page.height and o["x1"] - o["x0"] > 60]


def regions(rows, pdf, floors=None):
    """One band per page: full text width, from the first to the last row. A box or rule that a row
    sits in is kept whole; with floors ({page: y}), figures printed between the previous region on the
    page and this one's first row are kept too (a figure above a part's text). floors is updated."""
    by = {}
    for r in rows:
        box = by.setdefault(r["page"], [r["top"], r["bottom"]])
        box[0], box[1] = min(box[0], r["top"]), max(box[1], r["bottom"])
    out = []
    for pi in sorted(by):
        page = pdf.pages[pi]
        top, bottom = by[pi]
        objects = graphics(page)
        if floors is not None:
            floor = floors.get(pi, 60)
            for g_top, g_bottom in objects:
                if g_top >= floor - 1 and g_bottom <= top + 4 and g_bottom - g_top > 12:
                    top = min(top, g_top)
        changed = True
        while changed:   # boxes and rules that start inside the band, and a rule just under its last row
            changed = False
            for g_top, g_bottom in objects:
                if (top - 2 <= g_top <= bottom or bottom < g_top <= bottom + 24 and g_bottom - g_top < 3) and g_bottom > bottom:
                    bottom, changed = g_bottom, True
        if floors is not None:
            floors[pi] = bottom
        out.append({"page": pi + 1, "bbox": [round(LEFT / page.width, 6), round(max(40, top - 5) / page.height, 6),
                                             round(RIGHT / page.width, 6), round(min(page.height - 30, bottom + 5) / page.height, 6)]})
    return out


def label_of(q, part, sub):
    return q + (f"({part})" if part else "") + (f"({sub})" if sub else "")


def extract(path, keep=None):
    """Units in paper order: {label, q, part, sub, marks, rows, stem_rows}."""
    with pdfplumber.open(path) as pdf:
        cover = " ".join(re.sub(r"\s+", " ", pdf.pages[i].extract_text() or "") for i in range(min(2, len(pdf.pages))))
        stream = digit_parts(lines(pdf, 1))
        units, stems, buf, floors, lost = [], {}, [], {}, []
        q = part = sub = two = None
        if keep:   # only these questions: start numbering just before the first of them
            q = str(min(int(k) for k in keep) - 1)
        merged = False   # sub-parts sharing one tariff printed after the last of them
        groups = {}
        level = None   # the label that opened buf: "q", "part", "sub", or None for free text after a tariff
        for row in stream:
            text = row["text"]
            if DOTS.match(text):
                if buf and level is None and units:
                    # Advice printed under a tariff, before its answer lines, belongs to that part.
                    units[-1]["rows"] += buf
                    units[-1]["regions"] = units[-1].get("head", []) + regions(units[-1]["rows"], pdf)
                    buf = []
                continue
            if SECTION.match(text) and not TARIFF.search(text):
                continue
            new, prev_part, numbered = None, part, False
            m = QNUM.match(text) if row["x0"] < 80 else None
            if m and keep and (not m.group(1) or row["x0"] > 65):
                m = None   # only "12." at the margin numbers a question: boxed "1 2" are bar numbers, indented "12." lyric lines
            if m and two is None and q is None:   # boxed "1 1", "1 2", "2 1": two-digit question numbers (A-level Sociology)
                two = bool(m.group(5)) and qnum(m)[0] == "11"
            if m and two and m.group(5) and int(qnum(m)[0]) > int(q or 0):
                group = qnum(m)[0][0]
                if group != (q or "")[:1]:
                    item = [r for r in buf if not ITEM_SKIP.match(r["text"])]
                    if len(item) >= 3:   # "Read the item ..." printed before the first question of a section
                        groups[group] = ((qnum(m)[0], None), regions(item, pdf, floors))
                (q, text), part, sub, new, numbered = qnum(m), None, None, "q", True
            elif m and (q is None and int(qnum(m)[0]) == 1 or q is not None and int(qnum(m)[0]) == int(q) + 1):
                (q, text), part, sub, new, numbered = qnum(m), None, None, "q", True
            m = PART.match(text) if q and row["x0"] < 130 else None
            if m and not m.group(2).strip() and any(u["q"] == q and u["part"] == m.group(1) for u in units):
                continue   # "(a)" heading an answer space after both parts were printed
            if m:
                part, sub, text, new = m.group(1), None, m.group(2), "part"
            m = SUB.match(text) if q and row["x0"] < 160 else None
            if m:
                sub, text, new = m.group(1), m.group(2), "sub"
            if new and buf and level is None and units and not numbered and units[-1]["q"] == q \
                    and re.search(r"\b(?:below|following|complete)\b", " ".join(r["text"] for r in units[-1]["rows"]), re.I):
                units[-1]["rows"] += buf          # "Complete the circuit below. [1]" then the circuit: the figure is that part's
                units[-1]["regions"] = units[-1].get("head", []) + regions(units[-1]["rows"], pdf)
                buf = []
            if new:
                if numbered:
                    buf = []                        # advice printed after the previous question's last tariff
                elif buf and level == "q" and new in ("part", "sub"):
                    stems[(q, None)] = regions(buf, pdf, floors)   # text under a question number before its first part
                    buf = []
                elif buf and level == "part" and new == "sub":
                    stems[(q, prev_part)] = regions(buf, pdf, floors)   # text under a part before its first sub-part
                    buf = []
                elif buf and level == "sub" and new == "sub" and not (units and (units[-1]["q"], units[-1]["part"]) == (q, part)):
                    merged = True   # "a) Examine ... for: i) ... and ii) ... [20]": unscored items under one tariff
                elif buf and (level is not None or new == "q"):
                    head = units[-1] if units else None
                    if level == "sub" and head and (head["q"], head["part"], head["sub"]) == (q, prev_part, None):
                        head["rows"] += buf             # "(a) ... [3]" then unscored (i) (ii) (iii): all part of (a)
                        head["regions"] = head.get("head", []) + regions(head["rows"], pdf)
                    elif level in ("part", "sub"):
                        lost.append(label_of(q, prev_part, None))   # a labelled part with no tariff found
                    regions(buf, pdf, floors)       # keep its figures out of the next unit
                    buf = []                        # an unscored fragment, or advice printed after the last tariff: dropped
                if numbered:
                    stems.pop((q, None), None)
                if new != "sub":
                    merged = False
                level = new
            buf.append(row)
            t = TARIFF.search(row["text"])
            if t and q and units and units[-1]["q"] == q and re.search(r"spelling, punctuation|\bSPaG\b", " ".join(r["text"] for r in buf), re.I) \
                    and not re.search(r"\?", " ".join(r["text"] for r in buf)):
                units[-1]["marks"] += tariff(t)   # "Marks for spelling, punctuation ... [3]": SPaG on the essay above
                units[-1]["rows"] += buf
                units[-1]["regions"] = units[-1].get("head", []) + regions(units[-1]["rows"], pdf)
                buf, level = [], None
                continue
            if t and q:
                stem = (q, part) if sub and (q, part) in stems else (q, None) if (q, None) in stems else None
                if stem is None and two and q[0] in groups:
                    stem = groups[q[0]][0]
                if merged:   # the part's own text (held as a stem) and its list items form one unit
                    head = stems.pop((q, part), [])
                    stem = (q, None) if (q, None) in stems else None
                    units.append({"label": label_of(q, part, None), "q": q, "part": part, "sub": None,
                                  "marks": tariff(t), "rows": buf, "stem": stem, "head": head,
                                  "regions": head + regions(buf, pdf, floors)})
                    merged = False
                else:
                    units.append({"label": label_of(q, part, sub), "q": q, "part": part, "sub": sub,
                                  "marks": tariff(t), "rows": buf, "stem": stem, "regions": regions(buf, pdf, floors)})
                buf, level = [], None
        stem_regions = {**stems, **dict(groups.values())}
    if keep:
        lost = [label for label in lost if re.match(r"\d+", label).group() in keep]
    if lost:
        raise ValueError(f"no tariff found for {', '.join(lost)}")
    return units, stem_regions, cover


def schemes(path, units):
    """{label: (regions, scope)}; raises if a unit has no scheme region."""
    with pdfplumber.open(path) as pdf:
        stream = digit_parts(lines(pdf, 1, right=575))
        heads = []
        roman = r"(?:i{1,3}|iv|vi{0,3})"
        table = sum(r["text"].startswith("Question Marking details") for r in stream) >= 3
        for row in stream:   # table schemes print "1 a (i)", "b", "c i": read as "1 (a) (i)", "(b)", "(c) (i)"
            if table and row["x0"] < 165:
                t = re.sub(r"^(\d{1,2})\.?\s+([a-h])(?=\s|$)", r"\1 (\2)", row["text"]) if row["x0"] < 90 else row["text"]
                t = re.sub(r"^([a-h])(?=\s|$)", r"(\1)", t) if row["x0"] < 105 else t
                t = re.sub(rf"^((?:\d{{1,2}}\.?\s+)?(?:\([a-h]\)\s*)?)({roman})(?=\s|$)", r"\1(\2)", t)
                if t != row["text"] or re.match(rf"^\({roman}\)(?=\s|$)", t):
                    row["text"], row["x0"] = t, min(row["x0"], 115)
        two = any(u["q"] == "11" for u in units)   # two-digit question numbers: "1.1" or "1 1" heads 11
        for row in stream:   # boxed numbers "0 3 (a)" read as "3. (a)"
            if two:
                row["text"] = re.sub(r"^([1-9])\.([1-9])(?=\s|$)", r"\1\2.", row["text"])
                # English Language C700U20: "1 1 a) ...", then "b) ...", "2 1 + 2 2 ...", "Question 2.1 - ..."
                row["text"] = re.sub(r"^([1-9]) ([1-9]) ([a-h])\)\s*", r"\1\2. (\3) ", row["text"])
                row["text"] = re.sub(r"^([a-h])\)\s+", r"(\1) ", row["text"])
                row["text"] = re.sub(r"^Question ([1-9])[. ]([1-9])(?=\s|$)", r"Question \1\2", row["text"])
                row["text"] = re.sub(r"^([1-9]) ([1-9]) \+ ([1-9]) ([1-9])(?=\s|$)", r"\1\2. ", row["text"])
            row["text"] = re.sub(r"^Q ?(\d{1,2})(?=\s|$)", r"Question \1", row["text"])   # English Literature: "Q1 (i)", "Q6"
            row["text"] = re.sub(r"^0 ?([1-9])(?=\s|$)", r"\1.", re.sub(r"^([1-9]) (\d)(?=\s+\(|\s+[A-Z“‘\"']|$)", r"\1\2.", row["text"]))
        for i, row in enumerate(stream):
            # Older Geography grids use Q.1 (a) (i) instead of 1. (a) (i).
            row["text"] = re.sub(r"^Q\.\s*(\d{1,2})\s*(?=\([a-h]\))", r"Question \1 ", row["text"])
            # C680 component 2 has a tick-only assessment objective grid before the schemes.
            # Its "Question" labels must not displace the numbered answers below it.
            if re.fullmatch(r"Question\s+\d{1,2}(?:\s*✓)+", row["text"]):
                continue
            m = HEAD.match(row["text"]) if row["x0"] < 130 else None
            if m and (row["text"].startswith("Question") or m.group(2) or re.match(r"^\d{1,2}\.\s*$|^\d{1,2}\.\s", row["text"])
                      or row["x0"] < 90 and re.match(r"^\d{1,2}\s+(?:Indicative|[A-Z][a-z]+ content|Award|Any)", row["text"])):
                heads.append((i, m.group(1), m.group(2), m.group(3)))
                joined = re.match(r"^Question\s+\d{1,2}\s*((?:\([a-h]\)\s*(?:,|and|&|-|–|to)?\s*)+)$", row["text"])
                for letter in re.findall(r"\(([a-h])\)", joined.group(1))[1:] if joined else []:
                    heads.append((i, m.group(1), letter, None))   # "Question 2 (a) and (b)": one scheme for both parts
        styled = [h for h in heads if stream[h[0]]["text"].startswith("Question")]
        if len(styled) >= 3:   # schemes headed "Question 2 (a)": numbered lines in indicative content are not headings
            heads, starts = styled, {h[0]: h[1] for h in styled}
            q = None
            for i, row in enumerate(stream):   # "Q1 (i) ..." then a bare "(ii) ...": the next sub-part of that question
                q = starts.get(i, q)
                m = re.match(r"^\(((?:i|ii|iii|iv|v|vi))\)\s", row["text"])
                if q and m and i not in starts and row["x0"] < 130:
                    heads.append((i, q, None, m.group(1)))
            heads.sort()
        else:   # "0 1 (a) ..." then "(b) ..." with no number: a later part of the last numbered question
            numbered, q, part = {h[0]: h for h in heads}, None, None
            for i, row in enumerate(stream):
                if i in numbered:
                    q, part = numbered[i][1], numbered[i][2]
                    continue
                m = re.match(r"^\(([a-h])\)\s*(?:\(((?:i|ii|iii|iv|v|vi|vii|viii))\))?", row["text"])
                if q and m and row["x0"] < 150:
                    part = m.group(1)
                    heads.append((i, q, part, m.group(2)))
                    continue
                m = re.match(r"^\(((?:i|ii|iii|iv|v|vi|vii|viii))\)", row["text"])
                if q and m and row["x0"] < 150:   # "(ii)" alone: the next sub-part of the current part (or question)
                    heads.append((i, q, part, m.group(1)))
            heads.sort()
        if two:   # C700U20 Section B: both writing tasks share one scheme ("2 1 + 2 2", or no number at all)
            have = {h[1] for h in heads}
            missing = [u["q"] for u in units if re.fullmatch(r"2\d", u["q"]) and u["q"] not in have]
            if missing:
                anchor = next((h[0] for h in heads if re.fullmatch(r"2\d", h[1])), None)
                if anchor is None:
                    last = max((h[0] for h in heads), default=-1)
                    anchor = next((i for i, r in enumerate(stream) if i > last
                                   and re.match(r"^(SECTION B|Section B)\b", r["text"])), None)
                if anchor is not None:
                    if not HEAD.match(stream[anchor]["text"]):
                        stream[anchor]["text"] = f"{missing[0]}. " + stream[anchor]["text"]
                    heads = sorted(heads + [(anchor, q, None, None) for q in missing])
        found, at = {}, 0
        order = []
        seen, repeated = set(), set()
        for h in heads:   # C700U20 prints a question's parts, then their answers "(a) ... (b) ...": one scheme
            if h[2] and (h[1], h[2], h[3]) in seen:
                repeated.add(h[1])
            seen.add((h[1], h[2], h[3]))
        writing = [h[0] for h in heads if two and re.fullmatch(r"2\d", h[1])]
        for u in units:
            if u["q"] in repeated:
                order.append((u["label"], min(h[0] for h in heads if h[1] == u["q"]), "question", (u["q"], u["part"])))
                continue
            if writing and re.fullmatch(r"2\d", u["q"]):   # Section B writing: one band scheme plus task guidance
                order.append((u["label"], writing[0], "section", (u["q"], u["part"])))
                continue
            exact = next((h for h in heads if h[0] >= at and (h[1], h[2], h[3]) == (u["q"], u["part"], u["sub"])), None)
            if exact is None:   # a misprinted heading ("4 (b)" twice): the next unused heading of the same question
                used = {o[1] for o in order}
                exact = next((h for h in heads if h[0] > at and h[1] == u["q"] and h[2] and h[0] not in used), None)
            if exact is None and two and len(u["q"]) == 2 and not u["part"]:   # question 21 schemed as "2. (a)"
                n = int(u["q"][1]) - 1
                exact = next((h for h in heads if h[0] >= at and (h[1], h[2], h[3]) in
                              ((u["q"][0], "abcdefghi"[n], None), (u["q"][0], None, ROMAN[n]))), None)
            if exact is None and u["sub"]:
                exact = next((h for h in heads if h[0] >= at and (h[1], h[2], h[3]) == (u["q"], u["part"], None)), None)
            if exact is None and u["part"] and not u["sub"]:   # one tariff for (i)-(iii): the scheme of (i) onwards
                exact = next((h for h in heads if h[0] >= at and (h[1], h[2]) == (u["q"], u["part"])), None)
            whole = next((h for h in heads if (h[1], h[2], h[3]) == (u["q"], None, None)), None)
            if exact is None and whole is None and not u["part"] and not u["sub"]:   # "Q14" printed twice: the second is Q15
                used = {o[1] for o in order}
                exact = next((h for h in heads if h[0] > at and h[0] not in used and h[2] is None
                              and int(h[1]) == int(u["q"]) - 1), None)
            if exact:
                at = exact[0]
                order.append((u["label"], exact[0], "part", (u["q"], u["part"])))
            elif whole:
                order.append((u["label"], whole[0], "question", (u["q"], u["part"])))
            elif u["sub"] and order and order[-1][3] == (u["q"], u["part"]):
                # "(a) (i)" headed, (ii) printed unlabelled under it: shown with the region of the sub-part before it
                order.append((u["label"], order[-1][1], "parent_part", (u["q"], u["part"])))
            elif order and order[-1][3][0] == u["q"]:
                # an unlabelled last part ("Indicative content" with no number): shown with the region before it
                order.append((u["label"], order[-1][1], "question", (u["q"], u["part"])))
            else:
                raise ValueError(f"no scheme heading for {u['label']}")
        starts = sorted({h[0] for h in heads})
        for label, start, scope, (qn, _) in order:
            later = [s for s in starts if s > start]
            if scope == "section":
                later, scope = [], "question"
            elif scope == "question":   # the whole question: up to the next question's first heading
                later = [h[0] for h in heads if h[0] > start and h[1] != qn]
            end = min(later) if later else len(stream)
            found[label] = (regions(stream[start:end], pdf), scope)
    return found


class Renderer:
    def __init__(self, path):
        self.doc = pdfium.PdfDocument(str(path))
        self.cache = {}

    def crop(self, regions):
        from PIL import Image
        pieces = []
        for r in regions:
            if r["page"] not in self.cache:
                self.cache = {r["page"]: self.doc[r["page"] - 1].render(scale=SCALE).to_pil().convert("RGB")}
            im = self.cache[r["page"]]
            l, t, rr, b = r["bbox"]
            piece = im.crop((round(l * im.width), round(t * im.height), round(rr * im.width), round(b * im.height)))
            # A reviewed response label can keep its source alignment while the dotted row is omitted.
            pieces.append((piece, r.get("offset_x", 0)))
        out = Image.new("RGB", (max(piece.width + x for piece, x in pieces), sum(piece.height for piece, _ in pieces)), "white")
        y = 0
        for piece, x in pieces:
            out.paste(piece, (x, y))
            y += piece.height
        buf = io.BytesIO()
        out.save(buf, "WEBP", lossless=True, method=6)
        return buf.getvalue()


def compulsory(cover):
    return bool(re.search(r"Answer all (?:the )?questions", cover, re.I)) and not re.search(
        r"\b(?:either|one question from|Answer (?:one|two|three) questions|choose|chosen)\b", cover, re.I)


def apply_reviewed_official_links(paper, questions, selected_numbers=None):
    """Use publisher links where the legacy inline scheme omits part of the rubric."""
    pid = paper["paper_id"]
    review = json.loads(Path(__file__).with_name("reviewed-official-links.json").read_text()).get(pid)
    if not review or (selected_numbers and review["scheme_part"].split("(", 1)[0] not in selected_numbers):
        return
    qid = f"{pid}_{review['unit']}"
    question = next((q for q in questions if q["question_id"] == qid), None)
    if not question or (
        question["marks"], question["part_label"],
        question["provenance"]["scheme_source_sha256"],
    ) != (review["marks"], review["scheme_part"], review["scheme_sha256"]):
        raise ValueError(f"{qid}: reviewed scheme links no longer match the source part")

    pages = review["pages"]
    source = paper["full_mark_scheme_pdf_url"].split("#", 1)[0]
    question["scheme_scope"] = "part"
    question["scheme_question_number"] = review["scheme_part"]
    question["scheme_pdf_pages"] = pages
    question["provenance"]["scheme_source_url"] = f"{source}#page={pages['grid']}"
    question["provenance"].pop("scheme_regions", None)
    question["content"].pop("mark_scheme_image_url", None)
    question["context"]["official_scheme_required"] = True
    if resource := review.get("resource"):
        if not any(item.get("url") == resource["url"].split("#", 1)[0]
                   for item in paper.get("assessment_resources", [])):
            raise ValueError(f"{qid}: reviewed Resource Folder does not match the paper archive")
        question["context"].setdefault("official_resources", []).append(resource)
    if spag := review.get("spag_page"):
        question["context"]["mark_scheme_resources"] = [{
            "label": f"Open the official spelling, punctuation and grammar criteria (PDF page {spag})",
            "url": f"{source}#page={spag}",
        }]


def set_music_choices(paper, questions, document):
    """Check the score-based section separately from the recorded part of Appraising."""
    if paper["spec_code"] != "A660QS":
        return
    works = {"12": "Haydn · Symphony No. 104", "13": "Mendelssohn · Symphony No. 4", "14": "Symphony essay"}
    parts = {number: [q for q in questions if q["question_number"] == number] for number in works}
    pages = sorted({r["page"] for q in questions for key in ("source_regions", "context_regions")
                    for r in q["provenance"].get(key, [])})
    text = " ".join(" ".join(document[i].get_textpage().get_text_bounded().split())
                    for i in range(max(0, min(pages) - 2), max(pages)))
    if (paper["total_marks"] != 100 or {q["question_number"] for q in questions} != works.keys()
            or any(sum(q["marks"] for q in group) != 15 for group in parts.values())
            or not re.search(r"You now have 1 hour to answer either question 12 or question 13 and (?:then )?question 14", text, re.I)
            or not re.search(r"12\. You will need an unannotated score of Symphony No\. ?104 by Haydn", text)
            or not re.search(r"13\. You will need an unannotated score of Symphony No\. ?4 by Mendelssohn", text)):
        raise ValueError(f"{paper['paper_id']}: review the Appraising options, timing and marks")
    paper.update(
        choice_groups=[[[q["question_id"] for q in parts[number]] for number in ("12", "13")]],
        choice_choose=[1],
        choice_note="Choose Question 12 (Haydn) or Question 13 (Mendelssohn), then answer Question 14. Allow 1 hour for these 30 marks.",
        practice_coverage_note="The other 70 marks belong to the section with the recording. You need the exam audio to sit the full paper.",
    )
    for q in questions:
        q["estimated_minutes"] = 2 * q["marks"]
        q["practice_work"] = works[q["question_number"]]


def build_paper(paper, subject, slug, spec_point, questions=None):
    qp, ms = paper["full_paper_pdf_url"], paper.get("full_mark_scheme_pdf_url")
    if not ms or fetch(qp) is None or fetch(ms) is None:
        return None, "missing question paper or mark scheme"
    try:
        units, stems, cover = extract(path_for(qp), set(questions) if questions else None)
    except ValueError as error:
        return None, str(error)
    if questions:   # only these questions (Music: the ones answered without the CD), each reconciled to its cover mark
        units = [u for u in units if u["q"] in questions]
        for q in questions:   # "12. ... are on movement 2. [15]" then (a)-(d): the total printed on the question line
            head = [u for u in units if u["q"] == q and not u["part"]]
            parts = [u for u in units if u["q"] == q and u["part"]]
            if len(head) == 1 and parts:
                stems[(q, None)] = head[0]["regions"]
                units = [u for u in units if u is not head[0]]
                for u in parts:
                    u["stem"] = u["stem"] or (q, None)
        sums = {q: sum(u["marks"] for u in units if u["q"] == q) for q in questions}
        bad = {q: v for q, v in sums.items() if v != questions[q]}
        if bad:
            return None, "question tariffs " + ", ".join(f"{q}: {v} not {questions[q]}" for q, v in bad.items())
    total = sum(u["marks"] for u in units)
    if questions:
        pass
    elif not units or (total != paper["total_marks"] if compulsory(cover) else total < paper["total_marks"]):
        return None, f"tariffs add up to {total}, cover maximum {paper['total_marks']}"
    try:
        found = schemes(path_for(ms), units)
    except ValueError as error:
        return None, str(error)
    pid = paper["paper_id"]
    qr, mr = Renderer(path_for(qp)), Renderer(path_for(ms))
    selected_numbers = questions
    assets, questions = {}, []
    qsha = hashlib.sha256(path_for(qp).read_bytes()).hexdigest()
    msha = hashlib.sha256(path_for(ms).read_bytes()).hexdigest()
    prompt_reviews = json.loads(ANSWER_SPACE_REVIEWS.read_text()).get(pid, {})
    # Some tariffs precede compulsory prose, examples or a list of bullet points.
    # Retain only reviewed continuations. Free text can also introduce the *next* question.
    instructions = json.loads(INSTRUCTION_REVIEWS.read_text()).get(pid, {})
    if prompt_reviews.keys() & instructions.keys():
        raise ValueError(f"{pid}: conflicting prompt reviews")
    prompt_reviews.update(instructions)
    reviewed_units = set()

    def asset(name, data):
        assets[name] = {"sha256": hashlib.sha256(data).hexdigest(), "base64": base64.b64encode(data).decode()}
        return f"assets/{slug}/{pid}/{name}"

    booklet = paper.get("resource_booklet_pdf_url")   # e.g. English Language "Resource Material" insert
    resources = {"official_resources": [{"label": "Resource Material", "url": booklet}],
                 "full_question_pdf_url": qp} if booklet else {}   # the paper also prints an extract
    stem_urls = {k: asset(f"Q{int(k[0]):02d}{'_' + k[1].upper() if k[1] else ''}_stem.webp", qr.crop(v)) for k, v in stems.items()}
    replacements = section_reviews().get(pid, {}).get("parts", {})
    whole_scheme = {}
    per_minute = paper["duration_minutes"] / paper["total_marks"]
    for n, u in enumerate(units, start=1):
        base = f"Q{int(u['q']):02d}_P{n:02d}"
        regions_ms, scope = found[u["label"]]
        if {"scheme", "rubric"}.intersection(replacements.get(base, {})):
            # Some boxed numbers resolve to a whole section or more than
            # twenty pages. The edition-checked crop is rendered below.
            scheme_url = None
        elif scope == "question":
            key = u["q"]
            if key not in whole_scheme:
                whole_scheme[key] = asset(f"Q{int(u['q']):02d}_scheme.webp", mr.crop(regions_ms))
            scheme_url = whole_scheme[key]
        else:
            scheme_url = asset(f"{base}_scheme.webp", mr.crop(regions_ms))
        stem = stem_urls.get(u["stem"]) if u["stem"] else None
        text = " ".join(r["text"] for r in u["rows"])
        marks = u["marks"]
        prompt_regions = u["regions"]
        name = f"{base}.webp"
        if review := prompt_reviews.get(base):
            if (review["source_sha256"], review["marks"], review["original_regions"]) != (qsha, marks, prompt_regions):
                raise ValueError(f"{pid} {base}: prompt review no longer matches the source crop")
            if base in instructions:
                if u["label"] != review["label"]:
                    raise ValueError(f"{pid} {base}: reviewed prompt changed label")
                if review.get("context"):
                    # The earlier version still backs historical attempts.
                    name = f"{base}_instructions.webp"
            prompt_regions = review["regions"]
            reviewed_units.add(base)
        questions.append({
            "question_id": f"{pid}_{base}", "parent_question_id": f"{pid}_Q{int(u['q']):02d}",
            "source_type": "real_past_paper", "is_sample": False, "paper_id": pid, "subject_id": subject["subject_id"],
            "board": subject["board"], "level": subject["level"], "subject": subject["subject"], "spec_code": subject["spec_code"],
            "qualification_code": subject["spec_code"], "is_as": False, "is_official_sample": False,
            "subject_category": subject["subject_category"], "year": paper["year"], "series": paper["series"],
            "component": paper["paper_code"], "question_number": u["q"], "part_label": u["label"], "marks": marks,
            "estimated_minutes": max(1, round(marks * per_minute)),
            "difficulty": "easy" if marks <= 2 else "medium" if marks <= 9 else "hard",
            "primary_spec_points": [spec_point], "crossover_spec_points": [],
            "preview_text": instructions.get(base, {}).get("preview") or re.sub(r"\s*\[\d{1,2}\]\s*$", "", re.sub(r"^(?:\d{1,2}\.\s*|\([a-h]\)\s*|\((?:i|ii|iii|iv|v|vi|vii|viii)\)\s*)+", "", text))[:160],
            "include_in_custom_pool": True, "extended_response": marks >= 10,
            "content": {"question_html": "", "question_image_url": asset(name, qr.crop(prompt_regions)),
                        "mark_scheme_html": "", "mark_scheme_image_url": scheme_url},
            "scheme_scope": scope, "scheme_question_number": u["label"] if scope == "part" else u["q"],
            "context": {**({"stem_image_url": stem} if stem else {}), **resources},
            "provenance": {"review_status": "automated_reconciled", "reviewer_type": "script",
                           "question_source_sha256": qsha, "scheme_source_sha256": msha,
                           "source_regions": prompt_regions, "scheme_regions": regions_ms,
                           "difficulty_basis": f"{marks} mark{'s' if marks != 1 else ''}",
                           "extraction_version": "eduqas-bank-v1"},
        })
    if prompt_reviews.keys() != reviewed_units:
        raise ValueError(f"{pid}: prompt review covers an unknown unit")
    apply_english_tasks(paper, questions, qr, mr, asset, assets)
    pack_paper = {k: v for k, v in paper.items() if k not in ("resources_only", "catalogue_verified")}
    link_booklet(pack_paper, qsha)
    apply_reviewed_official_links(paper, questions, selected_numbers)
    apply_reviewed_parts(pack_paper, questions, qr, mr, asset, assets)
    apply_reviewed_sections(pack_paper, questions, qr, mr, asset, assets)
    set_music_choices(pack_paper, questions, qr.doc)
    if slug == "eqpe":
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from tools.boards.common import table_rows
        reviewed = {}
        table_rows.apply("c550qs", pid, questions, reviewed, path_for(qp), path_for(ms))
        for filename, data in reviewed.items():
            asset(filename, data)
    pack_paper["question_ids"] = [q["question_id"] for q in questions]
    pack = {"pack_id": pid.lower(), "papers": [pack_paper], "questions": questions,
            "build_signature": hashlib.sha256(json.dumps(pack_paper["question_ids"]).encode() + qsha.encode() + msha.encode()).hexdigest()}
    catalogue = {"format": "lossless-webp-catalogue-v1", "paper_id": pid, "assets": assets}
    return (pack, catalogue), f"{len(questions)} units, {total} marks"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("subject_id")
    ap.add_argument("slug")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--questions", nargs="*", help="Q:MARKS, e.g. 12:15 14:15: build only these questions, each "
                    "reconciled to its cover mark (for papers whose other questions need audio)")
    args = ap.parse_args()
    assert re.fullmatch(r"[a-z]+", args.slug)
    registry = json.loads((DATA / "subjects.json").read_text())
    subject = next(s for s in registry if s["subject_id"] == args.subject_id)
    papers_path = DATA / "papers" / f"{args.subject_id}.json"
    papers = json.loads(papers_path.read_text())
    built, report = [], {}
    for paper in papers:
        if args.only and paper["paper_id"] not in args.only:
            continue
        spec_point = f"{subject['id_stem']}_COMPONENT_{paper['paper_code']}"
        try:
            result, note = build_paper(paper, subject, args.slug, spec_point,
                                       {q: int(m) for q, m in (x.split(":") for x in args.questions)} if args.questions else None)
        except Exception as error:   # an unexpected layout keeps the paper link-only
            result, note = None, f"error: {error}"
        report[paper["paper_id"]] = note
        if result:
            pack, catalogue = result
            pid = paper["paper_id"]
            (DATA / "packs" / args.slug).mkdir(parents=True, exist_ok=True)
            (DATA / "packs" / args.slug / f"{pid}.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n")
            (DATA / f"{args.slug}-assets").mkdir(exist_ok=True)
            (DATA / f"{args.slug}-assets" / f"{pid}.json").write_text(json.dumps(catalogue, separators=(",", ":")) + "\n")
            paper.pop("resources_only", None)
            paper["question_ids"] = []
            built.append(pid)
        else:   # link-only: drop packs a previous run wrote for it
            (DATA / "packs" / args.slug / f"{paper['paper_id']}.json").unlink(missing_ok=True)
            (DATA / f"{args.slug}-assets" / f"{paper['paper_id']}.json").unlink(missing_ok=True)
            paper["resources_only"] = True
        print(paper["paper_id"], "OK" if result else "LINK ONLY", note)
    papers_path.write_text(json.dumps(papers, indent=2, ensure_ascii=False) + "\n")
    index_path = DATA / "packs" / "index.json"
    index = json.loads(index_path.read_text())
    files = {p.name for p in (DATA / "packs" / args.slug).glob("*.json")} if (DATA / "packs" / args.slug).exists() else set()
    index["packs"] = [e for e in index["packs"] if not e["file"].startswith(args.slug + "/")] + \
        [{"file": f"{args.slug}/{f}", "subject_id": args.subject_id} for f in sorted(files)]
    index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    if files:
        subject["practice_modes"] = ["individual", "timed_test"]
        (DATA / "subjects.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")
    audit = ROOT / "docs/audits/gcse-board-expansion/eduqas-banks.json"
    log = json.loads(audit.read_text()) if audit.exists() else {}
    log[args.subject_id] = report
    audit.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n")
    print(f"{args.subject_id}: {len(files)} packs")


if __name__ == "__main__":
    main()
