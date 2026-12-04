#!/usr/bin/env python3
"""Index selected GCSE resources listed on AQA's public qualification pages."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
import re
import sys
from urllib.request import urlopen


AQA = "https://www.aqa.org.uk"
QUALIFICATIONS = {
    "8300": "mathematics/gcse/mathematics-8300",
    "8461": "biology/gcse/biology-8461",
    "8462": "chemistry/gcse/chemistry-8462",
    "8463": "physics/gcse/physics-8463",
    "8464": "science/gcse/science-8464",
    "8465": "science/gcse/science-8465",
    "8525": "computer-science/gcse/computer-science-8525",
}
KINDS = {
    "C": "board_notice",
    "CM": "candidate_material",
    "DB": "data_booklet",
    "ES": "equations_sheet",
    "INS": "insert",
    "INS1": "insert",
    "INS2": "insert",
    "MS": "mark_scheme",
    "PT": "periodic_table",
    "QP": "question_paper",
    "SMS": "mark_scheme",
    "SQP": "question_paper",
    "WRE": "examiner_report",
}
MONTHS = {"JAN": "01", "MAR": "03", "MAY": "05", "JUN": "06", "OCT": "10", "NOV": "11"}
FLIGHT_DATA = re.compile(r"<script>self\.__next_f\.push\((.*?)\)</script>", re.DOTALL)
FILE_PREFIX = re.compile(r"^AQA-(\d{4})([BCP]?[1-6](?:ABC|[A-Z][FH]?)?|[FH])?-(?:W-)?([A-Z0-9]+)(?:-|\.|$)")
FILE_MONTH = re.compile(r"(?:^|-)(JAN|MAR|MAY|JUN|OCT|NOV)(\d{2})(?:-|\.|$)")
TITLE_MONTH = re.compile(r"\b(January|March|May|June|October|November)\s+(20\d{2})\b", re.I)
SAMPLE = re.compile(r"\bsample set\s+(\d+)\b", re.I)
SHEET = re.compile(r"\b(formulae|equations)\s+sheet\b|\bperiodic table\b", re.I)
YEAR = re.compile(r"\b20\d{2}\b")
VARIANT = re.compile(r"(?:^|-)(M[QA]P-?\d+[A-Z0-9]+|CR)(?=-|\.|$)")
TITLE_KINDS = {
    "candidate material": "candidate_material",
    "data booklet": "data_booklet",
    "examiner report": "examiner_report",
    "insert": "insert",
    "mark scheme": "mark_scheme",
    "question paper": "question_paper",
}
TITLE_KIND = re.compile(r"\b(" + "|".join(TITLE_KINDS) + r")\b", re.I)
NUMERIC_MATHS = re.compile(r"^8300/([1-3][FH])\b", re.I)
TRILOGY_FINAL_SCHEME = re.compile(r"^AQA-8464-([BCP])-([12][FH])-FINAL-MS-")


def qualification_resources(html, spec_code):
    """Read the qualification's assessment records from Next.js page data."""
    for match in FLIGHT_DATA.finditer(html):
        payload = json.loads(match.group(1))
        if len(payload) < 2 or not isinstance(payload[1], str):
            continue
        for line in payload[1].splitlines():
            if '"type":"assessment"' not in line or '"resources":[' not in line:
                continue
            _, _, data = line.partition(":")
            try:
                component = json.loads(data)
            except json.JSONDecodeError:
                continue
            if not isinstance(component, list) or len(component) != 4:
                continue
            props = component[3]
            if not isinstance(props, dict) or props.get("type") != "assessment":
                continue
            qualification = props["qualification"]
            if str(qualification["specificationNumber"]) == spec_code:
                return qualification["resources"]
    raise ValueError(f"Public assessment resource list for {spec_code} was not found")


def catalogue_row(spec_code, record, as_of):
    record_id = record.get("_id", "")
    if record_id.lower().startswith("aam."):
        return None  # AQA routes these separately listed teaching records to access-denied.
    asset = (record.get("file") or {}).get("asset") or {}
    if asset.get("extension") != "pdf":
        return None
    published = record.get("publicationDate")
    if not published or date.fromisoformat(published[:10]) > as_of:
        return None

    title = record["title"]
    filename = asset["originalFilename"]
    canonical_name = filename.upper()
    prefix = FILE_PREFIX.match(canonical_name)
    source_spec, component, kind_code = prefix.groups() if prefix else (spec_code, None, None)
    if spec_code == "8464" and (final_scheme := TRILOGY_FINAL_SCHEME.match(canonical_name)):
        component = "".join(final_scheme.groups())
        kind_code = "MS"
    shared_science = re.search(r"(?:8462[-+])?8464[-+]8465", canonical_name)
    shared_specs = re.split(r"[-+]", shared_science[0]) if shared_science else []
    if spec_code in shared_specs:
        source_spec = spec_code
    filename_kind = KINDS.get(kind_code)
    kind = filename_kind
    if prefix and (title_type := TITLE_KIND.match(title)):
        kind = TITLE_KINDS[title_type[1].lower()]
    if spec_code == "8300" and re.fullmatch(r"\d+\.PDF", canonical_name):
        if (paper := NUMERIC_MATHS.match(title)) and (title_type := TITLE_KIND.search(title)):
            component = paper[1].upper()
            kind = TITLE_KINDS[title_type[1].lower()]
    if sheet := SHEET.search(title):
        sheet_type = (sheet[1] or "periodic").lower()
        kind = {"formulae": "formulae_sheet", "equations": "equations_sheet", "periodic": "periodic_table"}[sheet_type]
    is_legacy_computing = spec_code == "8525" and source_spec == "8520"
    if not kind or (source_spec != spec_code and not is_legacy_computing):
        return None

    filename_series = None
    if file_month := FILE_MONTH.search(canonical_name):
        filename_series = f"20{file_month[2]}-{MONTHS[file_month[1]]}"

    if month := TITLE_MONTH.search(title):
        series = f"{month[2]}-{MONTHS[month[1][:3].upper()]}"
    elif sample := SAMPLE.search(title):
        series = f"sample-{sample[1]}"
    elif kind_code in {"SMS", "SQP"} or "specimen" in title.lower():
        series = "specimen"
    elif filename_series:
        series = filename_series
    elif kind in {"formulae_sheet", "equations_sheet", "periodic_table"}:
        year = YEAR.search(title)
        series = year[0] if year else None
    else:
        return None

    sha1 = asset["sha1hash"]
    if not re.fullmatch(r"[a-f0-9]{40}", sha1) or not re.fullmatch(r"[A-Za-z0-9._-]+", record_id):
        raise ValueError(f"Unrecognised AQA asset metadata for {filename}")
    row = {
        "series": series,
        "filenameSeries": filename_series,
        "sourceSpec": source_spec,
        "sharedSpecs": shared_specs,
        "component": component,
        "kind": kind,
        "variant": VARIANT.findall(canonical_name),
        "title": title,
        "filename": filename,
        "published": published,
        "url": f"{AQA}/files/{record_id}/{sha1}.pdf",
        "sha1": sha1,
        "bytes": asset["size"],
    }
    if kind in {"formulae_sheet", "equations_sheet", "periodic_table", "insert"} and not component:
        tiers = [tier for tier in ("Foundation", "Higher") if re.search(rf"\b{tier}\b", title, re.I)]
        if tiers:
            row["applicableTiers"] = tiers
    if source_spec == "8525":
        if "first exam 2027" in title.lower() or re.fullmatch(r"20(?:2[7-9]|[3-9]\d)-\d{2}", series or ""):
            row["assessmentEdition"] = "from-2027"
        elif "last exam 2026" in title.lower() or re.fullmatch(r"20(?:1\d|2[0-6])-\d{2}", series or ""):
            row["assessmentEdition"] = "through-2026"
    if filename_kind and filename_kind != kind:
        row["filenameKind"] = filename_kind
    return row


def discover(spec_code, as_of):
    source_url = f"{AQA}/subjects/{QUALIFICATIONS[spec_code]}/assessment-resources"
    with urlopen(source_url, timeout=30) as response:
        if response.geturl() != source_url:
            raise ValueError(f"Unexpected redirect from {source_url} to {response.geturl()}")
        html = response.read().decode("utf-8")
    rows = [
        row for record in qualification_resources(html, spec_code)
        if (row := catalogue_row(spec_code, record, as_of)) is not None
    ]
    if not rows:
        raise ValueError(f"No selected PDF metadata found at {source_url}")
    rows.sort(key=lambda row: (
        row["series"] or "", row["sourceSpec"], row["component"] or "",
        row["kind"], row["filename"], row["url"],
    ))
    return spec_code, {"sourceUrl": source_url, "resources": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", required=True, type=date.fromisoformat)
    parser.add_argument("--spec", action="append", choices=QUALIFICATIONS, help="Repeat to select specific qualifications")
    args = parser.parse_args()
    codes = sorted(set(args.spec or QUALIFICATIONS))
    with ThreadPoolExecutor() as pool:
        jobs = [pool.submit(discover, code, args.as_of) for code in codes]
        qualifications = dict(job.result() for job in jobs)
    json.dump({"asOf": args.as_of.isoformat(), "qualifications": qualifications}, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
