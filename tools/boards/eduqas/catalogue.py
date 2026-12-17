#!/usr/bin/env python3
"""Register Eduqas GCSE and A-level specifications as official-link catalogues.

python3 tools/boards/eduqas/catalogue.py --refresh [CODE ...]   # read Eduqas's public tabs, check covers
python3 tools/boards/eduqas/catalogue.py [CODE ...]             # write data/ from the saved index

Codes and subject details live in catalogue_quals.json beside this file. --refresh reads the
Past Papers and Key Documents tabs of each qualification page (the same endpoints as
gcse_english_language.py), keeps English-medium past papers and mark schemes (modified, braille
and Welsh-medium editions are left out), reads time and maximum mark from each question paper
cover (with --covers; pastpapers.download.wjec.co.uk must be reachable, otherwise they stay empty), and merges the result into docs/audits/gcse-board-expansion/eduqas-resources.json.
Components are keyed by the "Comp N" label in Eduqas's file names. A second Past Paper file in a
sitting whose name or file marks it as resource material is linked as an insert. Examiners'
reports are per series and linked on every component of that series.
"""
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from urllib.parse import quote, urlsplit
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gcse_english_language import SITE, get, tab  # noqa: E402
from listening import review_listening  # noqa: E402
from booklets import link_booklet  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
INDEX = ROOT / "docs/audits/gcse-board-expansion/eduqas-resources.json"
QUALS = json.loads(Path(__file__).with_name("catalogue_quals.json").read_text())
WELSH = re.compile(r"[A-Z]\d{3}N\d{2}|cydran|cymraeg", re.I)
RESOURCE = re.compile(r"resource|insert|source booklet|pre-release|-1a(?:[-.]|$)|-0\da\.|-res", re.I)
COMP = re.compile(r"\bComp(?:onent)?\.?\s*(\d[A-Z]?)\b", re.I)
REPORT = re.compile(r"Examiners'? Report\W+(Summer|Autumn|November)\s+(\d{4})", re.I)
KEEP_DOCS = re.compile(r"Specification$|Specimen Assessment Materials|\bSAMs?\b", re.I)


def cover(url):
    from boards_cache import fetch  # noqa: E402
    data = fetch(url)
    if data is None:
        return None, None
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        tmp.write(data)
        tmp.flush()
        text = subprocess.run(["pdftotext", "-l", "2", tmp.name, "-"], capture_output=True, text=True).stdout
    text = re.sub(r"\s+", " ", text)
    hours = re.search(r"\b(\d)\s*(¼|½|¾)?\s*hours?(?: (?:and )?(\d+) minutes)?", text)
    mins = re.search(r"\b(\d+) minutes\b", text)
    minutes = int(hours.group(1)) * 60 + {"¼": 15, "½": 30, "¾": 45}.get(hours.group(2) or "", 0) + int(hours.group(3) or 0) \
        if hours else (int(mins.group(1)) if mins else None)
    marks = re.search(r"\bTotal (\d{2,3})\b", text) or re.search(r"(?:total (?:number of )?marks?(?: available)?(?: for this (?:paper|component))? (?:is|=)|maximum mark (?:for this paper )?is)\s*(\d+)", text, re.I) \
        or re.search(r"\b(\d{2,3}) marks\b(?= )", text)
    total = section_total(text) or (int(marks.group(1)) if marks else None)
    if total is None:
        total = cover_total(text, subprocess.run(["pdftotext", tmp_name(data), "-"], capture_output=True, text=True).stdout)
    return minutes, total


WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "1": 1, "2": 2, "3": 3, "4": 4}


def tmp_name(data):
    tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    tmp.write(data)
    tmp.close()
    return tmp.name


def section_total(text):
    # An isolated "50 marks" on the Unseen Texts cover is only Section A.
    split = re.search(r"Section A carries (\d+) marks and Section B carries (\d+) marks", text, re.I)
    if split and re.search(r"Answer one question in Section A and one question in Section B", text, re.I):
        return sum(map(int, split.groups()))
    return None


def cover_total(cover, full):
    """Covers without a mark grid: "This paper carries 40 marks", "Each question carries 50 marks" with
    "Answer two questions", "Both Section A and Section B carry 60 marks", or, where every question is
    compulsory, the sum of the bracketed tariffs."""
    if total := section_total(cover):
        return total
    m = re.search(r"Total Marks (\d{2,3})\b", cover) or re.search(r"This paper carries (\d+) marks", cover)
    if m:
        return int(m.group(1))
    m = re.search(r"Each question carries (\d+) marks", cover)
    n = re.search(r"Answer (one|two|three|four|[1-4]) questions?\b", cover)
    if m and (n or re.search(r"Answer either (?:question|Question)", cover)):
        return int(m.group(1)) * (WORDS[n.group(1)] if n else 1)
    m = re.search(r"(?:Both Section A and Section B|Each section) carr(?:y|ies) (\d+) marks", cover)
    if m:
        return int(m.group(1)) * 2
    if re.search(r"Answer all (?:the )?questions\.", cover) and not re.search(r"\b(?:either|one question from|choose)\b", cover, re.I):
        tariffs = [sum(int(n) for n in t.split("+")) for t in re.findall(r"\[(\d{1,2}(?:\s*\+\s*\d{1,2})*)\]", full)]   # "[1 + 2]" too
        return sum(tariffs) or None
    return None


def refresh(codes):
    index = json.loads(INDEX.read_text()) if INDEX.exists() else {"qualifications": {}}
    index["asOf"] = date.today().isoformat()
    known = {r["url"]: r for q in index["qualifications"].values() for r in q["pastPapers"] if r.get("minutes") and r.get("marks")}
    for code, qual in QUALS.items():
        if codes and code not in codes:
            continue
        page = f"{SITE}/qualifications/{qual['slug']}/"
        qid = re.search(r'QualificationId"[^>]*value="(\d+)"', get(page)).group(1)
        rows = []
        for item in tab("pastpapers", qid):
            ref, name, url = item["ProductReference"], item["FileName"], item["Url"]
            unit = re.search(r"\b([ABC])\d{3}U\d", url.rsplit("/", 1)[-1], re.I)
            if qual.get("level") == "A-Level" and ((unit and unit.group(1).upper() == "B") or re.search(r"\bAS\b", name)):
                continue  # AS components share the A-level page
            if ref not in ("Past Paper", "Mark Scheme") or WELSH.search(name + " " + url) or re.search(r"-brl|braille", url, re.I):
                continue
            head, _, title = re.sub(r"^[^-]+ - \w+ - ", "", name).partition(":")
            comp = COMP.search(head) or COMP.search(title)
            comp = qual.get("comp_alias", {}).get(comp.group(1).upper(), comp.group(1).upper()) if comp else None
            if comp is None or comp in qual.get("skip_comps", []):
                continue
            resource = ref == "Past Paper" and bool(RESOURCE.search(title + " " + url.rsplit("/", 1)[-1]))
            row = {"year": int(item["Year"]), "series": item["Series"], "component": comp, "kind": ref, "resource": resource,
                   "title": re.sub(r"\s*\[.*$", "", title).strip() or head.strip(), "url": url}
            if ref == "Past Paper" and not resource:
                old = known.get(url)
                row["minutes"], row["marks"] = (old["minutes"], old["marks"]) if old else cover(url) if "--covers" in sys.argv else (None, None)
            rows.append(row)
        docs = [{"name": d["Name"], "url": SITE + d["Link"] if d["Link"].startswith("/") else d["Link"]} for d in tab("keydocuments", qid)]
        index["qualifications"][code] = {"source": page, "qualificationId": qid, "pastPapers": rows, "keyDocuments": docs}
        print(code, len(rows), "files,", len(docs), "key documents")
    INDEX.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")


def scheme_url(url):
    """The WJEC server requires literal plus signs in these file names to be escaped."""
    parts = urlsplit(url)
    if parts.hostname != 'pastpapers.download.wjec.co.uk' or '+' not in parts.path:
        return url
    return parts._replace(path=quote(parts.path, safe='/%')).geturl()


def build(code, qual, entry):
    level = qual.get("level", "GCSE")
    sid, stem = qual["sid"], f"EDUQAS_{code}"
    reports = {}
    for d in entry["keyDocuments"]:
        m = REPORT.search(d["name"])
        if m and "summary" not in d["name"].lower():
            reports.setdefault(("Autumn" if m[1].title() == "November" else m[1].title(), int(m[2])), d["url"])
    by = {}
    for r in entry["pastPapers"]:
        by.setdefault((r["year"], r["series"], r["component"]), []).append(r)
    order = {"Summer": 0, "Autumn": 1}
    papers, titles = [], {}
    for (year, series, comp), files in sorted(by.items(), key=lambda k: (k[0][0], order.get(k[0][1], 2), k[0][2])):
        qps = [f for f in files if f["kind"] == "Past Paper" and not f["resource"]]
        inserts = [f for f in files if f["resource"]]
        schemes = [f for f in files if f["kind"] == "Mark Scheme"]
        if year < qual.get("first_year", 0) or not (qps or inserts):
            continue
        qp = (qps or inserts)[0]  # where Eduqas lists only a booklet marked as resource material, link it as the paper
        inserts = [f for f in inserts if f is not qp]
        name = qual.get("paper_names", {}).get(comp) or f"Component {comp}: {re.sub(r'^\d[A-Z]?\.\s*', '', qp['title'])}"
        titles.setdefault(comp, name)
        same = [f for f in entry["pastPapers"] if f["component"] == comp and f.get("marks")]
        record = {
            "subject_id": sid, "subject": qual["subject"], "board": "WJEC Eduqas", "level": level, "spec_code": code,
            "paper_id": f"{stem}_{year}_{series.upper()}_{comp}", "is_as": False, "paper_type": "real_past_paper",
            "qualification_code": code, "paper_code": comp, "official_paper_code": f"{code} Component {comp}",
            "tier": None, "title": f"{series} {year} · {titles[comp]}",
            "total_marks": qp.get("marks") or qual.get("component_marks", {}).get(comp) or (same[-1]["marks"] if same else None),
            "duration_minutes": qp.get("minutes") or (same[-1]["minutes"] if same else None),
            "year": year, "series": series, "is_official_sample": False, "is_sample": False, "question_ids": [],
            "catalogue_verified": True, "resources_only": True, "official_source_url": f"{entry['source']}#tab_pastpapers",
            "full_paper_pdf_url": qp["url"],
            "full_mark_scheme_pdf_url": scheme_url(schemes[0]["url"]) if schemes else None,
        }
        if inserts:
            record["assessment_resources"] = [{"kind": "insert", "label": "Resource material (PDF)", "url": inserts[0]["url"]}]
        if (series, year) in reports:
            record["examiner_report_url"] = reports[(series, year)]
        review_listening(record)
        link_booklet(record)
        papers.append(record)
    for record in papers:  # a cover that hides its time: use the time printed on the component's other papers
        if not record["duration_minutes"]:
            times = [r["duration_minutes"] for r in papers if r["paper_code"] == record["paper_code"] and r["duration_minutes"]]
            record["duration_minutes"] = max(set(times), key=times.count) if times else None
    (DATA / "papers" / f"{sid}.json").write_text(json.dumps(papers, indent=2, ensure_ascii=False) + "\n")
    q = DATA / "questions" / f"{sid}.json"
    if not q.exists():
        q.write_text("[]\n")
    label = "A-level" if level == "A-Level" else "GCSE"
    spec = {"subject_id": sid, "title": f"WJEC Eduqas {label} {qual['subject']} ({code})", "source_url": f"{entry['source']}#tab_pastpapers",
            "sections": [{"id": f"{stem}_WRITTEN", "code": "", "title": "Written assessment",
                          "topics": [{"id": f"{stem}_COMPONENTS", "code": "", "title": "Paper components",
                                      "points": [{"id": f"{stem}_COMPONENT_{c}", "code": c, "title": t}
                                                 for c, t in sorted(titles.items())]}]}]}
    (DATA / "specs" / f"{sid}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    record = {
        "subject_id": sid, "level": level, "subject": qual["subject"], "board": "WJEC Eduqas", "spec_code": code,
        "spec_notes": qual["notes"], "subject_category": qual["category"], "sp_prefix": f"{stem}_COMPONENT", "id_stem": stem,
        "official_url": f"{entry['source']}#tab_pastpapers", "category_group": qual["group"], "practice_modes": [],
        "grade_scheme": "alevel" if level == "A-Level" else "gcse", "has_written_exam": True, "extra_hard": False,
        "has_catalogue": True, "catalogue_note": qual.get("note") or
        "Official question paper, mark scheme and examiner report links from Eduqas's public past papers.",
    }
    refs = [{"kind": "official_resource", "label": d["name"], "url": d["url"]} for d in entry["keyDocuments"]
            if KEEP_DOCS.search(d["name"]) and d["url"].lower().endswith(".pdf")]
    if refs:
        record["assessment_references"] = refs
    print(f"{sid}: {len(papers)} papers, {sum(bool(r['full_mark_scheme_pdf_url']) for r in papers)} with schemes, "
          f"{sum('examiner_report_url' in r for r in papers)} with reports, {sum('assessment_resources' in r for r in papers)} with inserts")
    return record


def main(codes):
    index = json.loads(INDEX.read_text())["qualifications"]
    registry = json.loads((DATA / "subjects.json").read_text())
    at = {row["subject_id"]: i for i, row in enumerate(registry)}
    for code in codes or QUALS:
        record = build(code, QUALS[code], index[code])
        sid = record["subject_id"]
        if sid in at:
            registry[at[sid]] = {**registry[at[sid]], **record}
        else:
            at[sid] = len(registry)
            registry.append(record)
    (DATA / "subjects.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    refresh(args) if "--refresh" in sys.argv else main(args)
