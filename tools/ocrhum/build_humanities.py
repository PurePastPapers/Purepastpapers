#!/usr/bin/env python3
"""Build OCR A-level humanities practice packs from the verified publisher PDFs.

python -m tools.ocrhum.build_humanities CACHE/sources --code H460 [--paper PAPER_ID]

Run python -m tools.ocrhum.humanities_config CACHE and python -m tools.ocrhum.sources CACHE --code CODE
first. Every printed [n] tariff becomes one scored unit. The rows from the previous tariff (or the
question number) to the tariff are cropped as the prompt; a question stem, a long preamble (passage,
source or extract) and any separate insert travel with the unit as context figures. Choices come from
printed EITHER/OR separators, then from an equal-mark choose-k search per section, and a paper is only
scored when the printed paper total is reproduced exactly. Mark-scheme crops start at the matching
printed label and run to the next located label; essay units also carry the scheme's generic level grids.
Papers that fail any check stay as link-only archive entries.
"""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from itertools import combinations, product
import re
from pathlib import Path

import fitz
import pypdfium2 as pdfium

from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.ocr.science import render
from tools.ocrhum.sources import CONFIG, compact, read_json, sha256
from tools.ocrhum import reviewed_material

QNUM = re.compile(r"^\*?(\d{1,2})[.*#]*$")
COMPACT = re.compile(r"^\*?(\d{1,2})\s*((?:\([a-z]{1,4}\))+)\*?[.:]?$")
PART = re.compile(r"^\*?\(([a-z]{1,4})\)\*?[.:]?$")
ROMAN = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"}
TARIFF = re.compile(r"\[\s*(\d{1,3})\s*(?:marks?)?\s*\]\s*$", re.I)
SECTION = re.compile(r"^(?:SECTION|Section)\s+([A-D1-4])\b")
OR_ROW = re.compile(r"^(?:OR|Or|EITHER|Either)\s*[.:]?$")
STOP = re.compile(r"^END OF (?:QUESTION PAPER|SECTION [A-D]\b.*PAPER)|^Copyright Information|^ADDITIONAL ANSWER SPACE"
                  r"|^Additional answer space|^EXTRA ANSWER SPACE", re.I)
FURNITURE = re.compile(
    r"^©|^Turn over|^BLANK PAGE|^(?:PLEASE )?DO NOT WRITE|^Do not write|^Question \d+ continue|"
    r"^\d+\s*(?:©|H\d+[/])|^H\d{3}/\w+\s*(?:Jun|Nov|Oct|Jan)?|^Version \d|^Your answer$|"
    r"^Write your answer|^PMT$", re.I)
GENERIC = re.compile(r"Subject[- ]specific marking instructions|Levels? of response|Band descriptors|"
                     r"marking grid|Level descriptors|Assessment Objectives?\b", re.I)
SCHEME_END = re.compile(r"Need to get in touch|Supporting you|Assessment Objectives? (?:grid|Weightings?)|"
                        r"^APPENDIX|Tell us what you think", re.I)


def rows(page):
    width, height = page.rect.width, page.rect.height
    words = [w for w in page.get_text("words") if 18 < w[0] < width - 18 and 38 < w[1] < height - 30 and not re.fullmatch(r"[._…]{3,}", w[4])]
    out = []
    for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
        if out and abs(out[-1][0][1] - w[1]) <= 3.5:
            out[-1].append(w)
        else:
            out.append([w])
    return [sorted(r, key=lambda w: w[0]) for r in out]


def region(page, top, bottom):
    w, h = page.rect.width, page.rect.height
    return {"page": page.number + 1, "bbox": [round(24 / w, 7), round(max(0, top) / h, 7),
                                              round((w - 24) / w, 7), round(min(h, bottom) / h, 7)]}


def regions_of(doc, lines):
    pages = defaultdict(list)
    for p, top, bottom, *_ in lines:
        pages[p].append((top, bottom))
    return [region(doc[p], min(a for a, _ in b) - 3, max(c for _, c in b) + 3) for p, b in sorted(pages.items())]


def label_of(q, parts):
    return str(q) + "".join(f"({p})" for p in parts)


def split_label(words, q, parts):
    """Read a question number and part markers from the left margin."""
    tokens = [w[4] for w in words[:4]]
    x = words[0][0]
    out_q, out_parts, used = None, None, 0
    first = tokens[0]
    if x < 64 and (m := COMPACT.fullmatch(first)):
        out_q, out_parts, used = int(m[1]), re.findall(r"\(([a-z]{1,4})\)", m[2]), 1
    elif x < 64 and (m := QNUM.fullmatch(first)) and (len(tokens) == 1 or not tokens[1][:1].isdigit()):
        out_q, out_parts, used = int(m[1]), [], 1
    if out_q is not None and out_q != q + 1 and not (
            out_q == q and (out_parts or (len(tokens) > used and PART.fullmatch(tokens[used])))):
        out_q, out_parts, used = None, None, 0
    base_parts = out_parts if out_q is not None else None
    for token in tokens[used:used + 2]:
        if not (m := PART.fullmatch(token)) or words[used][0] > 160:
            break
        base_parts = (base_parts if base_parts is not None else list(parts)) + [m[1]]
        used += 1
    if base_parts is None:
        return None
    # Normalise levels: letters are level 1, roman numerals level 2.
    level = []
    for p in base_parts:
        prev = level[-1] if level else None
        if p in ROMAN and (prev and prev not in ROMAN and not (p == "i" and prev == "h")):
            level = [level[0], p] if level else [p]
        elif p in ROMAN and prev in ROMAN:
            level = level[:-1] + [p]
        else:
            level = [p]
    if out_q is None:
        # A bare part marker continues the current question.
        if q == 0:
            return None
        return q, level
    return out_q, level


def trailing_belongs(current, rows_after):
    text = " ".join(r[3] for r in rows_after)
    prompt = " ".join(r[3] for r in current["rows"])
    return len(text) >= 220 and re.search(r"\b(?:passages?|interpretations?|sources?|extracts?|texts?|poems?)\b", prompt, re.I) and re.search(r"\b(?:passages?|interpretations?|sources?|extracts?|texts?|poems?)\b", text[:200], re.I)


def layout(path, source):
    """Return the ordered event list for a question paper."""
    docs = source["documents"]["question_paper"]
    cover, end = docs["cover_page"], docs.get("last_page", 10_000)
    events, q, parts, pending, section = [], 0, [], [], None
    trailing = {}
    current = None
    with fitz.open(path) as doc:
        for page in doc:
            n = page.number + 1
            if not cover < n <= end or page.rect.width > page.rect.height:
                continue
            for words in rows(page):
                text = compact(" ".join(w[4] for w in words))
                if STOP.match(text):
                    break
                if FURNITURE.match(text) or all(re.fullmatch(r"\.{2,}|…+", w[4]) or (w[4].isdigit() and w[0] > 90)
                                                for w in words):
                    continue
                line = (page.number, min(w[1] for w in words), max(w[3] for w in words), text, words)
                if (m := SECTION.match(text)) and words[0][0] < 300 and "next page" not in text:
                    section = m[1]
                    if current and current["since"] and trailing_belongs(current, current["since"]):
                        trailing[current["q"]] = current["since"]
                    if not any(e[0] == "unit" for e in events):
                        # Numbered lists before the first tariff (e.g. phonetic charts) are not questions.
                        events = [e for e in events if e[0] != "question"]
                        q, parts = 0, []
                    events.append(("section", section, line))
                    pending = [line]
                    current = None
                    continue
                if OR_ROW.match(text) and text.upper().startswith("OR") and (current is None or not current["since"]):
                    events.append(("or", text.upper().rstrip(".:"), line))
                    continue
                found = split_label(words, q, parts)
                # The enumerated rules in Source C are still part of Q1. Consuming
                # "2." here hid the genuine Q2 at the start of Section B.
                if source["paper_id"] in ("OCR_H505_2021_NOVEMBER_Y111", "OCR_H505_2021_NOVEMBER_Y112") \
                        and section == "A" and q == 1 and found == (2, []):
                    found = None
                if found:
                    new_q, new_parts = found
                    if new_q != q:
                        leftover = current["since"] if current else []
                        if leftover and trailing_belongs(current, leftover):
                            trailing[current["q"]] = leftover
                            leftover = []
                        events.append(("question", new_q, line, pending + leftover))
                        pending = []
                        current = {"q": new_q, "rows": [], "since": [], "stem": None, "tariffs": 0, "marked": -1}
                    if new_q == q and current is not None:
                        list_parent = current.get("list_parent")
                        if list_parent is not None and new_parts[:len(list_parent)] == list_parent \
                                and len(new_parts) > len(list_parent):
                            new_parts = list(parts)  # an enumerated option inside the prompt
                        elif (len(new_parts) == len(parts) and new_parts[:-1] == parts[:-1]
                              and new_parts != parts and current.get("marked") == current["tariffs"]):
                            # Siblings without a tariff between them are a printed list, not parts.
                            current["list_parent"] = parts[:-1]
                            new_parts = parts[:-1]
                    if new_parts != parts:
                        current["marked"] = current["tariffs"]
                    q, parts = new_q, new_parts
                    if new_parts and current["stem"] is None:
                        current["stem"] = list(current["rows"])
                if current is None:
                    pending.append(line)
                    continue
                current["rows"].append(line)
                current["since"].append(line)
                right = "".join(w[4] for w in words if w[0] > page.rect.width * .72)
                # Two specimens lack the complete printed [20] at the end of
                # the final alternative. Both schemes identify Q3* as 20 marks.
                if q == 3 and section == "B" and n == 6 and not current["tariffs"] and (
                        (source["paper_id"] == "OCR_H505_SAMPLE_Y108" and text == "you agree?")
                        or (source["paper_id"] == "OCR_H505_SAMPLE_Y109" and text == "[20")):
                    right = "[20]"
                if (m := TARIFF.search(right)) and "total" not in text.lower()[-20:]:
                    events.append(("unit", {"q": q, "label": label_of(q, parts), "marks": int(m[1]),
                                            "section": section, "rows": current["since"],
                                            "stem": current["stem"], "extended": "*" in text[:12]}, line))
                    current["since"] = []
                    current["tariffs"] += 1
                    current.pop("list_parent", None)
            else:
                continue
            break
        units = [e[1] for e in events if e[0] == "unit"]
        for unit in units:
            unit["regions"] = regions_of(doc, unit["rows"])
            unit["text"] = " ".join(r[3] for r in unit["rows"])
            stem = unit.pop("stem") or []
            stem_text = " ".join(r[3] for r in stem)
            unit["stem_regions"] = regions_of(doc, stem) if len(stem_text) > 30 else []
            unit["stem_text"] = stem_text
        rubrics = {}
        for e in events:
            if e[0] == "question":
                rubrics[e[1]] = " ".join(r[3] for r in e[3])
                pre = [r for r in e[3] if not SECTION.match(r[3])]
                text = " ".join(r[3] for r in pre)
                e[3][:] = [] if len(text) < 220 else pre
        contexts = {}
        for e in events:
            if e[0] == "question" and e[3]:
                contexts[e[1]] = {"regions": regions_of(doc, e[3]), "text": " ".join(r[3] for r in e[3])}
        for q, rows_after in trailing.items():
            # Passages printed after a question's tariff belong to that question.
            if q in contexts:
                continue
            contexts[q] = {"regions": regions_of(doc, rows_after), "text": " ".join(r[3] for r in rows_after),
                           "after": True}
    return events, units, contexts, rubrics


def structure(events, units):
    """Group units into blocks and alternatives from printed OR separators."""
    questions = defaultdict(list)
    order = []
    sections = {}
    for u in units:
        if u["q"] not in questions:
            order.append(u["q"])
        questions[u["q"]].append(u)
        sections.setdefault(u["q"], u["section"])
    # OR markers between units.
    q_alt, part_alt = [], []
    last_unit, pending_or = None, False
    for e in events:
        if e[0] == "or":
            pending_or = last_unit is not None
        elif e[0] == "unit":
            u = e[1]
            if pending_or and last_unit is not None:
                if u["q"] != last_unit["q"]:
                    q_alt.append((last_unit["q"], u["q"]))
                else:
                    part_alt.append((last_unit, u))
            pending_or = False
            last_unit = u
        elif e[0] == "section":
            pending_or = False
    return order, questions, sections, q_alt, part_alt


def diverge(a, b):
    pa, pb = re.findall(r"\(([a-z]+)\)", a["label"]), re.findall(r"\(([a-z]+)\)", b["label"])
    depth = 0
    while depth < min(len(pa), len(pb)) and pa[depth] == pb[depth]:
        depth += 1
    return depth, pa[:depth + 1], pb[:depth + 1]


def question_options(units, part_alt):
    """Return the alternative unit lists for one question (one list if no internal choice)."""
    pairs = [(a, b) for a, b in part_alt if a["q"] == units[0]["q"]]
    if not pairs:
        return [units]
    # Build alternative sets keyed by label prefixes.
    sets = []
    for a, b in pairs:
        depth, pa, pb = diverge(a, b)
        prefix = lambda u, parts: re.findall(r"\(([a-z]+)\)", u["label"])[:len(parts)] == parts
        block_a = [u for u in units if prefix(u, pa)]
        block_b = [u for u in units if prefix(u, pb)]
        merged = None
        for s in sets:
            if any(set(map(id, blk)) == set(map(id, block_a)) for blk in s):
                merged = s
        if merged is not None:
            merged.append(block_b)
        else:
            sets.append([block_a, block_b])
    in_sets = {id(u) for s in sets for blk in s for u in blk}
    fixed = [u for u in units if id(u) not in in_sets]
    combos = []
    for choice in product(*sets):
        chosen = {id(u) for blk in choice for u in blk}
        combos.append([u for u in units if id(u) in chosen or id(u) in [id(f) for f in fixed]])
    return combos


def sitting(paper_total, order, questions, sections, q_alt, part_alt, context_starts=(), rubrics=None):
    """Return choice groups and choose counts reproducing the printed paper total."""
    qopts = {q: question_options(questions[q], part_alt) for q in order}
    for q, opts in qopts.items():
        if len({sum(u["marks"] for u in o) for o in opts}) != 1:
            raise ValueError(f"Q{q}: alternatives carry different marks")
    qmarks = {q: sum(u["marks"] for u in qopts[q][0]) for q in order}
    chains = []
    for a, b in q_alt:
        for c in chains:
            if a in c:
                c.append(b)
                break
        else:
            chains.append([a, b])
    for c in chains:
        if len({qmarks[q] for q in c}) != 1:
            raise ValueError(f"OR alternatives {c} carry different marks")
    first_of = {c[0]: c for c in chains}
    chained = {q for c in chains for q in c}
    items = defaultdict(list)  # section -> [(questions, is_chain)]
    for q in order:
        if q in first_of:
            items[sections[q]].append((first_of[q], True))
        elif q not in chained:
            items[sections[q]].append(([q], False))

    def marks_of(item):
        return qmarks[item[0][0]]

    def options_of(item):
        qs, chain = item
        if chain:
            return [o for q in qs for o in options_of(([q], False))]
        return [[u["qid"] for u in o] for o in qopts[qs[0]]]

    def block_options(block):
        return [[x for o in combo for x in o] for combo in product(*(options_of(i) for i in block))]

    def partitions(its):
        yield [[i] for i in its]
        cuts = [n for n, i in enumerate(its) if n and not i[1] and i[0][0] in context_starts]
        if cuts and len(cuts) < len(its) - 1:
            bounds = [0, *cuts, len(its)]
            yield [its[bounds[n]:bounds[n + 1]] for n in range(len(bounds) - 1)]

    choices = []
    for sec, its in items.items():
        opts = [(sec, None, None)]
        for blocks in partitions(its):
            sums = {sum(marks_of(i) for i in blk) for blk in blocks}
            if len(blocks) > 1 and len(sums) == 1:
                opts += [(sec, blocks, k) for k in range(1, len(blocks))]
        choices.append(opts)

    def total_for(combo):
        t = 0
        for sec, blocks, k in combo:
            t += sum(marks_of(i) for i in items[sec]) if k is None else k * sum(marks_of(i) for i in blocks[0])
        return t

    solutions = [c for c in product(*choices) if total_for(c) == paper_total]
    secs = list(items)
    sec_sums = {sec: sum(marks_of(i) for i in items[sec]) for sec in secs}
    if not solutions and len(secs) > 1 and len(set(sec_sums.values())) == 1 \
            and paper_total % sec_sums[secs[0]] == 0 and paper_total < sum(sec_sums.values()):
        # Whole sections are alternatives (e.g. comprehension OR prose composition).
        k = paper_total // sec_sums[secs[0]]
        return [[o for sec in secs for o in block_options(items[sec])]], [k]
    if not solutions:
        raise ValueError(f"No sitting reproduces the printed {paper_total} marks")
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "1": 1, "2": 2, "3": 3, "4": 4}
    expected = {}
    for sec, its in items.items():
        text = (rubrics or {}).get(its[0][0][0], "")
        if m := re.search(r"\bAnswer\s+(?:any\s+|ONE\s+question\s+from\s+)?(one|two|three|four|[1-4])\b", text, re.I):
            expected[sec] = words[m[1].lower()]

    def rank(c):
        miss = sum(1 for sec, blocks, k in c if sec in expected
                   and (k if k is not None else len(items[sec])) != expected[sec])
        return (miss, sum(1 for x in c if x[2] is not None),
                -sum(len(b) for x in c if x[1] for b in x[1] if len(b) > 1))
    solutions.sort(key=rank)
    if len(solutions) > 1 and rank(solutions[0]) == rank(solutions[1]):
        raise ValueError("Ambiguous choice structure")
    groups, choose = [], []
    for sec, blocks, k in solutions[0]:
        if k is None:
            for item in items[sec]:
                if len(opts := options_of(item)) > 1:
                    groups.append(opts)
                    choose.append(1)
        else:
            groups.append([o for blk in blocks for o in block_options(blk)])
            choose.append(k)
    return groups, choose


# ---------------------------------------------------------------- mark schemes

SCHEME_LABEL = re.compile(r"^(?:Question\s+)?Q?(\d{1,2})[.:]?\s*((?:\(?[a-z]{1,4}\)\s*)*)[*#]*$", re.I)


def scheme_labels(words):
    tokens = [w[4] for w in words[:5]]
    if words[0][0] > 140:
        return None
    joined = ""
    i = 0
    if tokens[0].lower() == "question" and len(tokens) > 1:
        i = 1
    head = tokens[i]
    m = re.fullmatch(r"Q?(\d{1,2})[.:]?((?:\([a-z]{1,4}\))*)[*#]*", head, re.I)
    if not m:
        return None
    q, parts = int(m[1]), re.findall(r"\(([a-z]{1,4})\)", m[2])
    for token in tokens[i + 1:i + 3]:
        if pm := re.fullmatch(r"\(([a-z]{1,4})\)[*#]*", token):
            parts.append(pm[1])
        else:
            break
    level = []
    for p in parts:
        prev = level[-1] if level else None
        if p in ROMAN and prev and prev not in ROMAN and not (p == "i" and prev == "h"):
            level.append(p)
        elif p in ROMAN and prev in ROMAN:
            level[-1] = p
        else:
            level = [p]
    return label_of(q, level), joined


def words_of(text):
    return {w for w in re.findall(r"[a-z]{4,}", text.lower())}


def similarity(unit, lines, index):
    following = " ".join(" ".join(w[4] for w in l[3]) for l in lines[index:index + 3])
    prompt = words_of(re.sub(r"\[\d+\]", "", unit["text"])[:400])
    found = words_of(following)
    return len(prompt & found) / max(1, min(len(prompt), 12))


def locate_schemes(path, source, units):
    docs = source["documents"]["mark_scheme"]
    cover = docs["cover_page"]
    wanted = {u["label"] for u in units}
    qlevel = {str(u["q"]) for u in units}
    with fitz.open(path) as doc:
        lines, generic_pages, end = [], [], len(doc)
        for page in doc:
            if page.number + 1 <= cover:
                continue
            page_rows = rows(page)
            text = " ".join(" ".join(w[4] for w in r) for r in page_rows[:8])
            if SCHEME_END.search(text) and lines:
                end = page.number
                break
            for r in page_rows:
                lines.append((page.number, min(w[1] for w in r), max(w[3] for w in r), r))
        table_pages = {l[0] for l in lines if re.search(r"^Question\b.*\b(?:Answer|Marks|Guidance|Indicative)",
                                                         " ".join(w[4] for w in l[3]), re.I)}
        candidates = defaultdict(list)
        for i, (p, top, bottom, r) in enumerate(lines):
            found = scheme_labels(r)
            if found and (found[0] in wanted or found[0] in qlevel):
                bare = [w[4] for w in r[1:3]]
                if found[0] in qlevel and bare and re.fullmatch(r"[a-h]|[ivx]{1,4}", bare[0]):
                    # Bare part letters ("7 a Dative") when the paper prints 7(a).
                    alt = f"{found[0]}({bare[0]})"
                    if len(bare) > 1 and re.fullmatch(r"[ivx]{1,4}", bare[1]) and f"{alt}({bare[1]})" in wanted:
                        alt = f"{alt}({bare[1]})"
                    if alt in wanted:
                        candidates[alt].append(i)
                candidates[found[0]].append(i)
        tabled = lambda i: lines[i][0] in table_pages
        states = []
        for u in units:
            opts = [(i, False, similarity(u, lines, i) + (.4 if tabled(i) else 0)) for i in candidates[u["label"]]]
            if not opts and "(" in u["label"]:
                # Some schemes print the parent label once for all parts.
                opts = [(i, True, .2 + (.4 if tabled(i) else 0)) for i in candidates[str(u["q"])]]
            if not opts:
                raise ValueError(f"No scheme locator for {u['label']}")
            states.append(opts)
        best = [{} for _ in units]  # option position -> (score, previous position)
        for n, opts in enumerate(states):
            for k, (i, shared, score) in enumerate(opts):
                if n == 0:
                    best[n][k] = (score, None)
                    continue
                prev = [(best[n - 1][j][0] - (2 if lines[i][0] - lines[pi][0] > 5 else 0), j)
                        for j, (pi, ps, _) in enumerate(states[n - 1])
                        if j in best[n - 1] and (pi < i or (shared and pi == i))]
                if prev:
                    top = max(prev, key=lambda x: (x[0], -x[1]))
                    best[n][k] = (top[0] + score, top[1])
        if not best[-1]:
            raise ValueError("No ordered scheme locators")
        k = max(best[-1], key=lambda j: (best[-1][j][0], -j))
        chosen = []
        for n in range(len(units) - 1, -1, -1):
            chosen.append(k)
            k = best[n][k][1]
        chosen.reverse()
        starts = [(u["label"], states[n][k][0], states[n][k][1]) for n, (u, k) in enumerate(zip(units, chosen))]
        distinct = sorted({s[1] for s in starts})
        first_start = lines[distinct[0]][0]
        # Shared level grids: pages after the subject-specific heading and before the first answer.
        for n in range(cover, first_start):
            if GENERIC.search(doc[n].get_text()) and re.search(r"Level\s*\d|Band\s*\d|\d+\s*[–-]\s*\d+\s*marks", doc[n].get_text()):
                generic_pages.append(n)
        generic_pages = generic_pages[-6:]
        output = {}
        for label, index, shared in starts:
            nxt = [i for i in distinct if i > index]
            stop = nxt[0] if nxt else None
            p0, top = lines[index][0], lines[index][1] - 4
            if stop is not None:
                p1, bottom = lines[stop][0], lines[stop][1] - 3
                above = [l for l in lines if l[0] == p1 and bottom - 70 < l[1] < bottom
                         and (p1 > p0 or l[1] > top + 8) and re.search(
                    r"^(?:Question\b.*\b(?:Answer|Marks|Guidance)|Section\s+[A-D]\b|SECTION\s+[A-D]\b|Y\d{3}$|H\d{3}/)",
                    " ".join(w[4] for w in l[3]))]
                if above:
                    bottom = min(l[1] for l in above) - 3
            else:
                p1 = min(p0 + 3, (end - 1) if end else len(doc) - 1)
                tail = [l for l in lines if l[0] == p1]
                bottom = max((l[2] for l in tail), default=doc[p1].rect.height - 40) + 3
            regions = []
            for n in range(p0, p1 + 1):
                body = [l for l in lines if l[0] == n]
                if not body:
                    continue
                upper = top if n == p0 else min(l[1] for l in body) - 3
                lower = bottom if n == p1 else max(l[2] for l in body) + 3
                if lower - upper > 8:
                    regions.append(region(doc[n], upper, lower))
            if not regions:
                raise ValueError(f"No scheme crop for {label}")
            if p1 - p0 > 6:
                raise ValueError(f"Scheme crop for {label} spans {p1 - p0 + 1} pages")
            output[label] = {"regions": regions, "generic": [region(doc[n], 40, doc[n].rect.height - 30) for n in generic_pages]}
    return output


# ---------------------------------------------------------------- packs

def spec_for(cfg, code, inventory, papers_sections):
    sections = []
    codes = cfg.get("component_codes")
    for c, (title, *_rest) in zip(codes, cfg["components"]):
        secs = sorted(papers_sections.get(c, {None}), key=lambda s: str(s))
        topic = {"id": f"OCR_{code}_{c}_TOPIC", "code": c, "title": title, "points": []}
        for s in secs:
            pid = f"OCR_{code}_{c}_{s or 'ALL'}"
            topic["points"].append({"id": pid, "code": f"{c} {s or ''}".strip(),
                                    "title": f"{title} · Section {s}" if s else title, "kind": "specification"})
        sections.append({"id": f"OCR_{code}_{c}", "code": c, "title": title, "topics": [topic]})
    spec = inventory["specification"]
    return {"subject_id": cfg["id"], "title": f'OCR A level {cfg["subject"]} ({code})',
            "source_url": spec["url"], "source_sha256": spec["sha256"],
            "specification_version": spec["version"], "sections": sections,
            "point_order": [p["id"] for s in sections for t in s["topics"] for p in t["points"]]}


def make_paper(source, paper, cfg, cache, output):
    pid = source["paper_id"]
    code, component = paper["qualification_code"], paper["paper_code"]
    docs = source["documents"]
    paths = {k: cache / d["file_name"] for k, d in docs.items() if d.get("sha256")}
    for kind, path in paths.items():
        if kind in ("question_paper", "mark_scheme", "insert") and sha256(path) != docs[kind]["sha256"]:
            raise ValueError(f"{pid}: {kind} differs from the source ledger")
    qp, ms = paths["question_paper"], paths["mark_scheme"]
    events, units, contexts, rubrics = layout(qp, source)
    if not units:
        raise ValueError("No printed tariffs found")
    labels = [u["label"] for u in units]
    if len(set(labels)) != len(labels):
        raise ValueError(f"Repeated printed label {sorted({l for l in labels if labels.count(l) > 1})}")
    for u in units:
        u["qid"] = f"{pid}_Q{u['label'].replace('(', '').replace(')', '').upper()}"
        if not re.fullmatch(r"[A-Z0-9_]+", u["qid"]):
            raise ValueError(f"Unsupported label {u['label']}")
    order, questions, sections, q_alt, part_alt = structure(events, units)
    groups, choose = sitting(paper["total_marks"], order, questions, sections, q_alt, part_alt,
                             set(contexts) | {q for q, t in rubrics.items() if re.search(r"\bPart\s+[1-4]\b|\bOption\s+[1-9A-D]\b", t)}, rubrics)
    scheme = locate_schemes(ms, source, units)
    assets, records = {}, []
    prefix = f'assets/{cfg["slug"]}/{pid}/'
    insert_pages = []
    with ExitStack() as stack:
        qpdf = stack.enter_context(pdfium.PdfDocument(qp))
        mpdf = stack.enter_context(pdfium.PdfDocument(ms))
        ipdf = None
        if "insert" in paths and paths["insert"] != qp:
            ipdf = stack.enter_context(pdfium.PdfDocument(paths["insert"]))
            with fitz.open(paths["insert"]) as ins:
                insert_pages = [p.number for p in ins if p.number > 0 and p.rect.height > p.rect.width
                                and len(p.get_text().strip()) > 40][:12]

        def image(name, pdf, regions):
            name += ".webp"
            if name not in assets:
                assets[name] = render(pdf, regions)
            return prefix + name

        for u in units:
            q = u["label"]
            slug = u["qid"].removeprefix(pid + "_")
            figures = []
            if ctx := contexts.get(u["q"]):
                figures.append({"label": "Official source material", "source": "question_paper",
                                "image_url": image(f"Q{u['q']:02}_context", qpdf, ctx["regions"])})
            if u["stem_regions"] and u["regions"] and u["stem_regions"][0] != u["regions"][0]:
                figures.append({"label": f"Question {u['q']}", "source": "question_paper",
                                "image_url": image(f"Q{u['q']:02}_stem", qpdf, u["stem_regions"])})
            for n in insert_pages:
                figures.append({"label": f"Official insert page {n + 1}", "source": "insert",
                                 "image_url": image(f"INSERT_P{n + 1:02}", ipdf,
                                                    [{"page": n + 1, "bbox": [.04, .045, .96, .955]}])})
            evidence = scheme[q]
            scheme_regions = evidence["regions"] + (evidence["generic"] if u["marks"] >= 8 else [])
            marks = u["marks"]
            preview = re.sub(r"^\d+\s*(?:\([a-z]+\)\s*)*[*#]*\s*|\s*\[\d+\]$", "", u["text"])
            record = {
                "question_id": u["qid"], "source_type": "real_past_paper", "paper_id": pid,
                "subject_id": cfg["id"], "board": "OCR", "subject": cfg["subject"], "level": "A-Level",
                "qualification_code": code, "spec_code": code, "is_as": False, "is_sample": False,
                "is_official_sample": paper["is_official_sample"], "year": paper["year"], "series": paper["series"],
                "component": f"{code}/{component}", "question_number": q, "marks": marks,
                "section": u["section"] or "A", "subject_category": cfg["category"],
                "difficulty": "easy" if marks <= 6 else "medium" if marks <= 16 else "hard",
                "estimated_minutes": max(1, round(marks * paper["duration_minutes"] / paper["total_marks"])),
                "primary_spec_points": [f"OCR_{code}_{component}_{u['section'] or 'ALL'}"],
                "crossover_spec_points": [], "preview_text": preview[:180], "include_in_custom_pool": True,
                "extended_response": u["extended"] or marks >= 10, "scheme_scope": "part",
                "scheme_question_number": q, "context": {"figures": figures} if figures else {},
                "content": {
                    "question_image_url": image(slug, qpdf, u["regions"]),
                    "mark_scheme_image_url": image(f"{slug}_scheme", mpdf, scheme_regions),
                },
                "provenance": {
                    "review_status": "model_reviewed", "reviewer_type": "model",
                    "qualification_code": code, "specification_version": cfg["version"],
                    "question_source_url": docs["question_paper"]["url"],
                    "question_source_sha256": docs["question_paper"]["sha256"],
                    "scheme_source_url": docs["mark_scheme"]["url"],
                    "scheme_source_sha256": docs["mark_scheme"]["sha256"],
                    "source_regions": u["regions"], "scheme_regions": scheme_regions,
                    "original_parts": [q], "original_tariff_indices": [0],
                    "difficulty_basis": "Official mark tariff and extended-response demand",
                },
            }
            records.append(record)
    finished = {**paper, "resources_only": False, "coverage_status": "complete",
                "question_ids": [r["question_id"] for r in records]}
    if groups:
        finished["choice_groups"] = groups
        finished["choice_choose"] = choose
        finished["choice_note"] = "Answer the compulsory questions and the printed number of optional questions."
    reviewed_material.apply(cfg["slug"], finished, records, assets, qp, ms)
    entry = write_pack(cfg["slug"], finished, records, assets, repo=output)
    return entry, finished, records


def build(code, cache, output, only):
    cfg = read_json(CONFIG)[code]
    directory = ROOT / "data/imports" / cfg["slug"]
    inventory = read_json(directory / "inventory.json")
    archive = {r["paper_id"]: r for r in read_json(directory / "archive-fragment.json")}
    packs, failures, sections, total = [], {}, defaultdict(set), 0
    for paper in inventory["papers"]:
        pid = paper["paper_id"]
        if pid not in archive or (only and pid not in only):
            continue
        try:
            entry, runtime, records = make_paper(paper, archive[pid], cfg, cache, output)
        except (KeyError, ValueError, IndexError) as error:
            failures[pid] = str(error)[:200]
            continue
        for r in records:
            sections[paper["component"]].add(None if r["primary_spec_points"][0].endswith("_ALL") else r["section"])
        packs.append(entry)
        total += len(records)
        print(f"{pid}: {len(records)} scored units", flush=True)
    subject_dir = output / "data/imports" / cfg["slug"]
    if not only:
        write_json(output / "data/specs" / f'{cfg["id"]}.json', spec_for(cfg, code, inventory, sections))
        subject = read_json(directory / "subject.json")
        subject["practice_modes"] = ["picker", "timed_test"] if packs else []
        write_json(subject_dir / "subject.json", subject)
        write_json(subject_dir / "pack-index-fragment.json", {"packs": packs})
        write_json(subject_dir / "practice-coverage.json",
                   {"papers_listed": len(archive), "papers_built": len(packs), "units_built": total,
                    "failures": failures})
    return packs, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--code", required=True)
    parser.add_argument("--output", type=Path, default=ROOT)
    parser.add_argument("--paper", action="append")
    args = parser.parse_args()
    packs, failures = build(args.code, args.cache, args.output, args.paper)
    for pid, reason in failures.items():
        print(f"FAIL {pid}: {reason}")
    print(f"{args.code}: {len(packs)} papers built, {len(failures)} link-only")


if __name__ == "__main__":
    main()
