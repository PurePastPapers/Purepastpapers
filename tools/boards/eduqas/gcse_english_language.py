#!/usr/bin/env python3
"""Register Eduqas GCSE English Language (C700QS) as an official-link catalogue.

python3 tools/boards/eduqas/gcse_english_language.py --refresh   # read Eduqas's public tabs
python3 tools/boards/eduqas/gcse_english_language.py             # write data/ from the saved index

--refresh reads the Past Papers and Key Documents tabs that the public qualification page loads
(/umbraco/surface/TabSurface/Get<tab>Tab) and saves them to
docs/audits/gcse-board-expansion/C700QS-resources.json. Modified and braille editions are left out.
"<code>-1" files are the question paper and "<code>-1A" files the resource material (reading
extracts). Where Eduqas lists only one booklet for a sitting, that booklet is linked as the paper.
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
INDEX = ROOT / "docs/audits/gcse-board-expansion/C700QS-resources.json"
SITE = "https://www.eduqas.co.uk"
PAGE = f"{SITE}/qualifications/english-language-gcse/"
SID, CODE, STEM = "EDUQAS_GCSE_ENGLANG_C700QS", "C700QS", "EDUQAS_C700QS"
COMPONENTS = {
    "1": dict(unit="U10", title="Component 1 · 20th Century Literature Reading and Creative Prose Writing", marks=80, minutes=105),
    "2": dict(unit="U20", title="Component 2 · 19th and 21st Century Non-Fiction Reading and Transactional/Persuasive Writing",
              marks=80, minutes=120),
}
SERIES_MONTH = {"Summer": "Summer", "Autumn": "November"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()


def tab(name, qid):
    text = get(f"{SITE}/umbraco/surface/TabSurface/Get{name}Tab?qualificationId={qid}&cultureId=en-GB")
    return [item for blob in re.findall(r'(\{&quot;displayNameField.*?\})\s*["<]', text)
            for item in json.loads(html.unescape(blob))["listItems"]]


def refresh():
    qid = re.search(r'id="QualificationId"[^>]*value="(\d+)"', get(PAGE)).group(1)
    papers = [{k: i[k] for k in ("ProductReference", "FileName", "Year", "Series", "Url")} for i in tab("pastpapers", qid)]
    docs = [{"Name": i["Name"], "Url": SITE + i["Link"] if i["Link"].startswith("/") else i["Link"]} for i in tab("keydocuments", qid)]
    INDEX.write_text(json.dumps({"source": PAGE, "qualificationId": qid, "pastPapers": papers, "keyDocuments": docs},
                                indent=2, ensure_ascii=False) + "\n")
    print(len(papers), "past paper files,", len(docs), "key documents")


def component(item):
    return re.search(r"Component ([12])", item["FileName"]).group(1)


def is_resource(url):
    return bool(re.search(r"-0?1a(?:-resource|-\d+)?\.pdf$", url.rsplit("/", 1)[-1], re.I)) or bool(re.search(r"-0[12]a\.pdf$", url, re.I))


def reports(docs):
    out = {}
    for d in docs:
        m = re.search(r"(?:Examiners'|Examination Summary) Report (Summer|November) (\d{4})", d["Name"])
        if m and "Summary" not in d["Name"]:
            out[(m[1], int(m[2]))] = d["Url"]
    return out


def build():
    index = json.loads(INDEX.read_text())
    report = reports(index["keyDocuments"])
    by = {}
    for item in index["pastPapers"]:
        name = item["Url"].rsplit("/", 1)[-1]
        if item["ProductReference"] == "Modified Paper" or re.search(r"-brl\.pdf$", name, re.I):
            continue
        by.setdefault((int(item["Year"]), item["Series"], component(item)), {}).setdefault(item["ProductReference"], []).append(item["Url"])
    rows = []
    order = {"Summer": 0, "Autumn": 1}
    for (year, series, comp), kinds in sorted(by.items(), key=lambda k: (k[0][0], order[k[0][1]], k[0][2])):
        files = kinds.get("Past Paper", [])
        papers = [u for u in files if not is_resource(u)]
        inserts = [u for u in files if is_resource(u)]
        if not files:
            continue
        info = COMPONENTS[comp]
        month = SERIES_MONTH[series]
        record = {
            "subject_id": SID, "subject": "English Language", "board": "WJEC Eduqas", "level": "GCSE", "spec_code": CODE,
            "paper_id": f"{STEM}_{year}_{series.upper()}_{info['unit']}", "is_as": False, "paper_type": "real_past_paper",
            "qualification_code": CODE, "paper_code": info["unit"], "official_paper_code": f"C700{info['unit']}-1",
            "title": f"{series} {year} · {info['title']}", "total_marks": info["marks"], "duration_minutes": info["minutes"],
            "year": year, "series": series, "is_official_sample": False, "is_sample": False, "question_ids": [],
            "catalogue_verified": True, "resources_only": True, "official_source_url": f"{PAGE}#tab_pastpapers",
            "full_paper_pdf_url": (papers or inserts)[0],
            "full_mark_scheme_pdf_url": (kinds.get("Mark Scheme") or [None])[0],
            "assessment_note": "Open the official question paper, resource material and mark scheme to practise on paper.",
        }
        if papers and inserts:
            record["resource_booklet_pdf_url"] = inserts[-1]
        if (month, year) in report:
            record["examiner_report_url"] = report[(month, year)]
        rows.append(record)
    (DATA / "papers" / f"{SID}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
    q = DATA / "questions" / f"{SID}.json"
    if not q.exists():
        q.write_text("[]\n")
    spec = {"subject_id": SID, "title": f"WJEC Eduqas GCSE English Language ({CODE})", "source_url": f"{PAGE}#tab_pastpapers",
            "sections": [{"id": f"{STEM}_WRITTEN", "code": "", "title": "Written assessment",
                          "topics": [{"id": f"{STEM}_COMPONENTS", "code": "", "title": "Paper components",
                                      "points": [{"id": f"{STEM}_COMPONENT_{c['unit']}", "code": c["unit"],
                                                  "title": c["title"].split(" · ", 1)[1]} for c in COMPONENTS.values()]}]}]}
    (DATA / "specs" / f"{SID}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    keep = re.compile(r"^(GCSE English Language Specification|Sample Assessment Material|Additional assessment materials – Component 1|Component 2 Additional Assessment Materials)$")
    record = {
        "subject_id": SID, "level": "GCSE", "subject": "English Language", "board": "WJEC Eduqas", "spec_code": CODE,
        "spec_notes": "Component 1 (20th-century literature reading and creative prose writing), Component 2 (19th and 21st-century non-fiction reading and transactional writing)",
        "subject_category": "Humanities (Essay)", "sp_prefix": f"{STEM}_COMPONENT", "id_stem": STEM,
        "official_url": f"{PAGE}#tab_pastpapers", "category_group": "arts", "practice_modes": [], "grade_scheme": "gcse",
        "has_written_exam": True, "extra_hard": False, "has_catalogue": True,
        "catalogue_note": "Official question papers, resource material, mark schemes and examiner reports from Eduqas. "
                          "Component 3 (Spoken Language) is assessed in school.",
        "assessment_references": [{"kind": "official_resource", "label": d["Name"], "url": d["Url"]}
                                  for d in index["keyDocuments"] if keep.match(d["Name"])],
    }
    registry = json.loads((DATA / "subjects.json").read_text())
    at = {r["subject_id"]: i for i, r in enumerate(registry)}
    if SID in at:
        registry[at[SID]] = {**registry[at[SID]], **record}
    else:
        registry.append(record)
    (DATA / "subjects.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")
    print(f"{SID}: {len(rows)} papers, {sum(bool(r['full_mark_scheme_pdf_url']) for r in rows)} with schemes, "
          f"{sum('resource_booklet_pdf_url' in r for r in rows)} with resource material, {sum('examiner_report_url' in r for r in rows)} with reports")


if __name__ == "__main__":
    refresh() if "--refresh" in sys.argv else build()
