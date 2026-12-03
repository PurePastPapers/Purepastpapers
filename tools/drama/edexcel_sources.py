"""Inventory Pearson's public 9DR0/03 catalogue and verify source bytes.

Run from the repo root:
  python -m tools.drama.edexcel_sources --cache /path/to/9dr0-cache --refresh
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

import fitz

from tools.biology import inventory as pearson
from tools.boards.common.packs import ROOT, write_json

SLUG = "edxdrama"
SPEC_CATEGORY = "Pearson-UK:Specification-Code/al16-dramatheatre"
COURSE = (
    "https://qualifications.pearson.com/en/qualifications/edexcel-a-levels/"
    "drama-and-theatre-2016.coursematerials.html"
)
SPEC_NAME = "a-level-drama-spec.pdf"
SAM_NAME = "a-level_drama_sams.pdf"
FORMAT_NAME = "50252-gce-drama-and-theatre-qp-september-2016.pdf"
BOOKLET_NAME = "a-level-booklet-drama-9dr0-03-2020.pdf"
EXAM_FILE = re.compile(r"9dr0[-_]03[-_](que|rms|msc|pef)[-_]\d{8}\.pdf")
DOCUMENT_TYPES = {
    "que": "question_paper", "rms": "mark_scheme", "msc": "mark_scheme",
    "pef": "examiner_report",
}
NO_REPORT = (2021, "November")
A_LEVEL_MODIFIED = re.compile(r"modified-papers-9dr0-.+\.zip")
EXPECTED = [(2018, "June"), (2019, "June"), (2020, "October"), NO_REPORT,
            *((year, "June") for year in range(2022, 2027))]
RANK_SOURCES = [
    ("Pearson Edexcel", "9DR0", 2686, "https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf"),
    ("AQA", "7262", 2086, "https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf"),
    ("WJEC Eduqas", "A690QS", 1559, "https://www.eduqas.co.uk/media/b2sjrr2n/gce-eduqas-a-level-provisional-results-june-2026.pdf"),
    ("WJEC (Wales)", "1690", 593, "https://www.wjec.co.uk/media/we2gzyjn/gce-a-level-provisional-results-june-2026.pdf"),
    ("Cambridge OCR", "H459", 495, "https://www.ocr.org.uk/Images/760864-as-a-level-cambridge-advanced-nationals-core-maths-extended-project-fsmq-and-the-level-3-certificate-in-sustainability-provisional-results-statistics-june-2026.pdf"),
]


def fetch_resource(resource, cache):
    if resource["availability"] == "restricted":
        return resource
    name = resource["file_name"]
    if name.endswith(".zip"):
        from tools.boards.common.cache import fetch_bytes

        path = cache / name
        if not path.exists():
            raw = fetch_bytes(resource["url"])
            if not raw.startswith(b"PK"):
                raise ValueError(f"{name}: invalid ZIP")
            temporary = path.with_suffix(".part")
            temporary.write_bytes(raw)
            temporary.replace(path)
        raw = path.read_bytes()
        with ZipFile(path) as archive:
            members = [member.filename for member in archive.infolist()
                       if member.filename.lower().endswith(".pdf")]
        resource.update(availability="verified_public_zip", bytes=len(raw),
                        sha256=sha256(raw).hexdigest(), format_members=members)
        return resource
    result = pearson.download(resource, cache, name)
    if result["availability"] == "verified_public_pdf":
        with fitz.open(cache / name) as pdf:
            if pdf.needs_pass:
                raise ValueError(f"{name}: PDF is encrypted")
            result["pages"] = len(pdf)
    return result


def classify(record):
    name = record.get("url", "").rsplit("/", 1)[-1].lower()
    series = pearson.categories(record, "Exam-Series")
    sitting = pearson.series_of(series[0]) if len(series) == 1 else None
    if found := EXAM_FILE.fullmatch(name):
        return sitting, DOCUMENT_TYPES[found[1]]
    if A_LEVEL_MODIFIED.fullmatch(name):
        return sitting, "modified_formats"
    if name == BOOKLET_NAME:
        return sitting, "source_booklet"
    if name in (SPEC_NAME, SAM_NAME, FORMAT_NAME, "additional-sample-assessment-material.pdf"):
        return None, name
    return None


def inventory(cache, refresh=False):
    cache.mkdir(parents=True, exist_ok=True)
    catalogue = cache / "catalogue.json"
    if refresh or not catalogue.exists():
        pearson.SPEC_CATEGORY = SPEC_CATEGORY
        pearson.fetch(catalogue)
    original = json.loads(catalogue.read_text())
    papers = {(year, series): {
        "paper_id": f"EDX_9DR0_{year}_{series.upper()}_03",
        "year": year, "series": series, "component": "03", "documents": {},
    } for year, series in EXPECTED}
    references = {}
    jobs = []
    for record in original["records"]:
        result = classify(record)
        if result is None:
            continue
        sitting, kind = result
        if sitting is not None and sitting not in papers:
            raise ValueError(f"New Pearson catalogue series {sitting}")
        if sitting is None and kind in DOCUMENT_TYPES.values():
            raise ValueError(f"Missing sitting tag for {record['title']}")
        resource = pearson.document(record)
        resource["file_name"] = record["url"].rsplit("/", 1)[-1].lower()
        jobs.append((sitting, kind, resource))
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = pool.map(lambda job: fetch_resource(job[2], cache), jobs)
        for (sitting, kind, _), resource in zip(jobs, results, strict=True):
            bucket = references if sitting is None else papers[sitting]["documents"]
            if kind in bucket:
                raise ValueError(f"Duplicate resource kind {sitting}: {kind}")
            bucket[kind] = resource
    for sitting, paper in papers.items():
        if not {"question_paper", "mark_scheme", "examiner_report"} <= paper["documents"].keys():
            raise ValueError(f"Missing catalogue document for {sitting}")
        if sitting == NO_REPORT:
            report = paper["documents"]["examiner_report"]
            with fitz.open(cache / report["file_name"]) as document:
                if "insufficient entries" not in document[0].get_text():
                    raise ValueError("November 2021 report has changed")
            report["document_role"] = "publisher_notice_no_examiner_report"
    sample = references[SAM_NAME]
    papers["sample"] = {
        "paper_id": "EDX_9DR0_SAM_03", "year": None, "series": "Sample assessment",
        "component": "03", "is_official_sample": True,
        "documents": {"question_paper": sample, "mark_scheme": sample,
                      "question_paper_only": references[FORMAT_NAME]},
    }
    return {
        "qualification": "9DR0", "catalogue_source": COURSE,
        "catalogue_query": original["query_url"], "catalogue_date": original["fetched_at"],
        "ranking": {
            "series": "June 2026", "metric": "provisional qualification candidates",
            "cohort_note": "UK qualification-specific awarding-body totals. Welsh WJEC and Eduqas are distinct awards; their combined total would be 2,152, but they are different specifications with different papers.",
            "candidates": [dict(board=b, qualification=c, candidates=n, url=u)
                           for b, c, n, u in RANK_SOURCES],
        },
        "specification": references[SPEC_NAME],
        "restricted_specimen": references["additional-sample-assessment-material.pdf"],
        "papers": list(papers.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    register = inventory(args.cache, args.refresh)
    write_json(ROOT / "data/imports" / SLUG / "inventory.json", register)
    for row in register["papers"]:
        states = ", ".join(f"{kind}={doc['availability']}" for kind, doc in row["documents"].items())
        print(f"{row['paper_id']}: {states}")


if __name__ == "__main__":
    main()
