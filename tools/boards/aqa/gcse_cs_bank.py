#!/usr/bin/env python3
"""Turn AQA GCSE Computer Science 8525 link-only papers into interactive practice packs.

python3 tools/boards/aqa/gcse_cs_bank.py 8525 --cache DIR [--paper PAPER_ID ...] [--dry-run]

Runs tools/boards/aqa/gcse_stem_bank.py with two 8525 readers:
- schemes: 8525 mark schemes print one "Qu | Part | Marking guidance | Total marks"
  table per part (question and part numbers on the first row, the tariff in the right
  column). Each table is one scheme row; a table that runs onto the next page without
  a new label continues the same row.
- topics: 8525 schemes print no specification references, so each part is tagged by
  keyword rules over its own printed text (then its scheme), limited to the sections
  its paper assesses (Paper 1: 3.1-3.2, Paper 2: 3.3-3.8). A part with no keyword hit
  takes the topic of an earlier part of the same question, otherwise it stays on the PDF.
Packs record provenance review_status "auto_reconciled" with topic_basis "keyword".
"""
import re
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.boards.aqa import gcse_stem_bank as bank  # noqa: E402

HEADER = re.compile(r"^(?:Qu|Question)\b", re.I)
FOOTER = 0.935

# (leaf code, regex) in priority order within each paper (specific topics before broad ones).
RULES = {
    "1": [
        ("3.1.3", r"linear search|binary search"),
        ("3.1.4", r"merge sort|bubble sort|\bsort(?:ed|ing)?\b"),
        ("3.1.2", r"efficien|time complexity|fewer (?:steps|comparisons)"),
        ("3.2.9", r"\brandom\b|RANDOM_INT|randint"),
        ("3.2.11", r"validat|authenticat|test data|erroneous|boundary data|normal data|syntax error|logic error|robust"),
        ("3.2.8", r"SUBSTRING|LEN\s*\(|POSITION\s*\(|string handling|concatenat|character code|CHAR_TO_CODE|CODE_TO_CHAR"),
        ("3.2.10", r"subroutine|parameter|local variable|global variable|return(?:s|ed)? (?:a |the )?value|structured programming|\bfunction\b|\bprocedure\b"),
        ("3.2.6", r"\barray\b|\brecord\b|two-dimensional|2D array|\blist\b|data structure"),
        ("3.2.3", r"\bDIV\b|\bMOD\b|(?i:integer division|remainder|arithmetic operat)"),
        ("3.2.4", r"relational operat|less than or equal|greater than or equal"),
        ("3.2.5", r"(?i:Boolean operat)|\bNOT\b|\bAND\b|\bOR\b"),
        ("3.2.1", r"data type|\binteger\b|\breal\b|\bBoolean\b|\bcharacter\b|\bstring\b"),
        ("3.2.7", r"user input|input from the user|USERINPUT|\binput\b|\boutput\b"),
        ("3.2.2", r"(?i:iteration|selection|definite|indefinite|nested|\bloop\b|\bconstant\b|\bvariable\b)|\bFOR\b|\bWHILE\b|\bREPEAT\b|\bIF\b"),
        ("3.1.1", r"algorithm|trace table|pseudo-?code|flowchart|flow chart|decomposition|abstraction|program|code"),
    ],
    "2": [
        ("3.7.2", r"\bSQL\b|\bSELECT\b|\bINSERT\b|\bUPDATE\b|DELETE FROM|\bWHERE\b"),
        ("3.7.1", r"database|primary key|foreign key|relational|data redundancy|inconsisten"),
        ("3.6.2.1", r"phishing|blagging|pharming|shouldering|social engineering"),
        ("3.6.2.2", r"malware|virus|trojan|spyware|ransomware|worm"),
        ("3.6.3", r"biometric|CAPTCHA|password system|email confirmation|automatic software update|anti-?malware"),
        ("3.6.2", r"penetration test|weak (?:and default )?password|misconfigured|removable media|unpatched"),
        ("3.6.1", r"cyber ?security|cyber attack|cyber crime"),
        ("3.8", r"ethical|legal|environmental|privacy|cultural|Data Protection|Computer Misuse|surveillance|copyright|licen[cs]e|open source|proprietary"),
        ("3.5", r"network|\bLAN\b|\bWAN\b|\bPAN\b|protocol|\bTCP\b|\bHTTPS?\b|\bFTP\b|\bSMTP\b|\bIMAP\b|Ethernet|Wi-?Fi|topology|\brouter\b|firewall|encryption|MAC address|\blayer\b|wired|wireless|Bluetooth"),
        ("3.3.4", r"binary addition|add(?:ing)? (?:together )?(?:the |two |three )?(?:following )?(?:\w+ )?binary|binary shift|\bshift|overflow"),
        ("3.3.8", r"compress|Huffman|run length|\bRLE\b"),
        ("3.3.7", r"\bsound\b|sampl|analogue|audio"),
        ("3.3.6", r"pixel|bitmap|colour depth|\bimage\b|resolution"),
        ("3.3.5", r"\bASCII\b|Unicode|character set|character code"),
        ("3.4.2", r"logic gate|truth table|logic circuit|Boolean expression|\bXOR\b|\bNAND\b|\bAND gate|\bOR gate|\bNOT gate"),
        ("3.4.4", r"low-level|high-level|machine code|assembly|compiler|interpreter|assembler|translator"),
        ("3.4.3", r"operating system|utility|system software|application software"),
        ("3.4.5", r"\bCPU\b|processor|\bRAM\b|\bROM\b|\bcache\b|register|clock speed|\bcores?\b|fetch|secondary storage|solid state|\bSSD\b|magnetic|optical|embedded|Von Neumann|\bALU\b|control unit|main memory|virtual memory|cloud storage|\bbus\b"),
        ("3.4.1", r"hardware|software"),
        ("3.3.3", r"kilobyte|megabyte|gigabyte|terabyte|nibble|\bbytes?\b|\bkB\b|\bMB\b|\bGB\b|\bTB\b"),
        ("3.3.2", r"convert|hexadecimal|decimal|binary (?:number|value|representation)"),
        ("3.3.1", r"number base|binary|base 2|base 16"),
    ],
}
CASED = {"3.2.2", "3.2.3", "3.2.5", "3.7.2"}  # code keywords: match capitals only
RULES = {k: [(code, re.compile(rx, 0 if code in CASED else re.I)) for code, rx in v] for k, v in RULES.items()}


def leaves_of(spec):
    """Points plus topics that have no points (3.5 networks, 3.8 impacts)."""
    codes = bank.leaf_codes(spec)
    for section in spec["sections"]:
        for topic in section["topics"]:
            if not topic["points"]:
                code = topic.get("code") or topic["id"].rsplit("_", 1)[-1]
                codes[code] = {**topic, "title": topic["title"]}
    return codes


def text_of(doc, regions):
    out = []
    for region in regions:
        page = doc[region["page"] - 1]
        w, h = page.rect.width, page.rect.height
        x0, y0, x1, y1 = region["bbox"]
        out.append(page.get_text(clip=fitz.Rect(x0 * w, y0 * h, x1 * w, y1 * h)))
    return " ".join(out)


def _lines(page):
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if text:
                yield fitz.Rect(line["bbox"]), text


def read_scheme(mpath, units):
    """Rows keyed by printed label ("07.2", "03") from the Qu/Part tables."""
    wanted = {u["label"] for u in units}
    rows, errors, current = {}, [], None
    with fitz.open(mpath) as doc:
        for page in doc:
            w, h = page.rect.width, page.rect.height
            lines = list(_lines(page))
            heads = sorted(((r, t) for r, t in lines if HEADER.match(t) and r.x0 < w * .2), key=lambda x: x[0].y0)
            heads = [(r, t) for i, (r, t) in enumerate(heads) if not i or r.y0 - heads[i - 1][0].y0 > 8]
            if not heads:
                continue
            headers = [r.y0 for r, t in heads]
            bounds = headers + [h * FOOTER]
            for (hbox, htext), top, bottom in zip(heads, bounds, bounds[1:]):
                near = [(r, t) for r, t in lines if abs(r.y0 - top) < 10]
                pbox = next((r for r, t in near if re.search(r"\bPart$", t)), hbox)
                tbox = next((r for r, t in near if t == "Total"), fitz.Rect(w * .84, 0, w, 0))
                band = [(r, t) for r, t in lines if top + 14 <= r.y0 < bottom - 2]
                if not band:
                    continue
                starts = sorted({round(r.y0) for r, t in band if r.x0 < pbox.x0 + 10 and re.fullmatch(r"\d{2}", t)})
                cuts = [top - 2] + [y - 3 for y in starts if y - 3 > top + 14] + [bottom - 2]
                for seg_top, seg_bottom in zip(cuts, cuts[1:]):
                    seg = [(r, t) for r, t in band if seg_top <= r.y0 < seg_bottom]
                    if not seg:
                        continue
                    first = min(r.y0 for r, t in seg)
                    row1 = [(r, t) for r, t in seg if abs(r.y0 - first) < 4]
                    qu = next((t for r, t in row1 if r.x0 < pbox.x0 + 10 and re.fullmatch(r"\d{2}", t)), None)
                    part = next((t for r, t in row1 if pbox.x0 - 20 < r.x0 < pbox.x1 + 8 and r.x0 > hbox.x0 + 10
                                 and re.fullmatch(r"\d{1,2}", t)), None)
                    mark = [t for r, t in seg if r.x0 > tbox.x0 - 12 and re.fullmatch(r"\d{1,2}", t)]
                    region = {"page": page.number + 1,
                              "bbox": [.06, round(seg_top / h, 6), .96,
                                       round(min(seg_bottom - 2, max(r.y1 for r, t in seg) + 6) / h, 6)]}
                    if qu:
                        label = f"{qu}.{int(part)}" if part else qu
                        if label in rows and current == label:  # repeated label on a continuation page
                            rows[label]["regions"].append(region)
                        elif label in rows:
                            errors.append(f"{label}: duplicate scheme table")
                            current = None
                            continue
                        else:
                            rows[label] = {"marks": 0, "regions": [region]}
                            current = label
                    elif current:
                        rows[current]["regions"].append(region)
                    else:
                        continue
                    if mark and not rows[current]["marks"]:
                        rows[current]["marks"] = int(mark[0])
    for label in wanted - set(rows):
        errors.append(f"{label}: marking row missing")
    return rows, errors


def make_tagger():
    inherited = {}

    def tag(qdoc, sdoc, unit, row, leaves):
        paper = "1" if "85251" in Path(qdoc.name or "").name else "2"
        own = text_of(qdoc, unit["regions"])
        lead = text_of(qdoc, unit["lead_in_regions"] + unit["stem_regions"]) if unit.get("stem_regions") is not None else ""
        scheme = text_of(sdoc, row["regions"])
        for text in (own, lead + " " + own, scheme):
            hit = next((code for code, rx in RULES[paper] if code in leaves and rx.search(text)), None)
            if hit:
                inherited[(qdoc.name, unit["parent"])] = hit
                return [hit]
        prior = inherited.get((qdoc.name, unit["parent"]))
        return [prior] if prior else []

    return tag


if __name__ == "__main__":
    bank.main(codes={"8525": bank.SUBJECTS["8525"]}, doc=__doc__, leaves_of=leaves_of,
              read_scheme=read_scheme, tag=make_tagger())
