#!/usr/bin/env python3
"""Register AQA GCSE STEM boards as official-link catalogues from the audited public index.

python3 tools/boards/aqa/gcse_stem_catalogue.py [CODE ...]

Source: docs/audits/gcse-aqa-stem/official-resources.json (public AQA URLs, HEAD-verified in #219).
Writes data/papers/<ID>.json (resources_only records, one per standard question paper),
an empty data/questions/<ID>.json, and the subject record in data/subjects.json.
The spec tree data/specs/<ID>.json must already exist. Modified (MQP) and copyright-removed
editions and papers from predecessor specifications are left out. Idempotent.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
INDEX = ROOT / "docs/audits/gcse-aqa-stem/official-resources.json"
AQA = "https://www.aqa.org.uk/subjects"
TIERS = ["Foundation", "Higher"]
SERIES = {"06": "June", "11": "November"}
EXTRA = {"insert": "Official insert (PDF)", "equations_sheet": "Physics equations sheet (PDF)",
         "periodic_table": "Periodic table (PDF)", "formulae_sheet": "Formulae sheet (PDF)",
         "data_booklet": "Data booklet (PDF)", "candidate_material": "Pre-release material (PDF)"}


def sci(code, subject, page, notes, marks, minutes, **extra):
    return dict(code=code, subject=subject, page=page, notes=notes, marks=marks, minutes=minutes, **extra)


QUALS = {
    "8300": sci("8300", "Mathematics", "mathematics/gcse/mathematics-8300", "Paper 1 non-calculator, Papers 2 and 3 calculator; Foundation and Higher",
                80, 90, sid="AQA_GCSE_MATH_8300", category="STEM"),
    "8461": sci("8461", "Biology (Triple / Separate Science)", "biology/gcse/biology-8461",
                "Paper 1 covers topics 4.1–4.4, Paper 2 covers topics 4.5–4.7", 100, 105, sid="AQA_GCSE_BIOL_8461"),
    "8462": sci("8462", "Chemistry (Triple / Separate Science)", "chemistry/gcse/chemistry-8462",
                "Paper 1 (topics 4.1–4.5) and Paper 2 (topics 4.6–4.10)", 100, 105, sid="AQA_GCSE_CHEM_8462"),
    "8463": sci("8463", "Physics (Triple / Separate Science)", "physics/gcse/physics-8463",
                "Paper 1 (topics 4.1–4.4) and Paper 2 (topics 4.5–4.8)", 100, 105, sid="AQA_GCSE_PHYS_8463"),
    "8464": sci("8464", "Combined Science (Double Award)", "science/gcse/combined-science-trilogy-8464",
                "Trilogy: two Biology, two Chemistry and two Physics papers", 70, 75, sid="AQA_GCSE_COMBSCI_8464",
                grade_scheme="gcse_combined", family="Combined Science"),
    "8465": sci("8465", "Combined Science (Double Award)", "science/gcse/combined-science-synergy-8465",
                "Synergy: Papers 1 and 3 life and environmental sciences, Papers 2 and 4 physical sciences", 100, 105,
                sid="AQA_GCSE_COMBSCI_8465", grade_scheme="gcse_combined", family="Combined Science"),
    "8525": sci("8525", "Computer Science", "computer-science/gcse/computer-science-8525",
                "Paper 1 programming (C#, Python or VB.NET) and Paper 2 computing concepts", 90, None,
                sid="AQA_GCSE_CS_8525", minutes_by_paper={"1": 120, "2": 105}, untiered=True),
}


def read(path):
    return json.loads(path.read_text())


def component_title(qual, component, title):
    name = re.sub(r"^.*?:\s*", "", title)
    name = re.sub(r"\s+-\s+(Specimen|Sample|June|November).*$", "", name, flags=re.I).strip()
    if qual["code"] == "8525":
        return name
    tier = TIERS[component.endswith("H")]
    return f"{name} ({tier})"


def paper_id(code, series, component):
    comp = component.zfill(2) if component.isdigit() else component
    if not re.match(r"\d{4}-\d\d$", series):
        return f"AQA_{code}_SAMPLE_{comp}", None, "Sample"
    year, month = series.split("-")
    return f"AQA_{code}_{year}_{SERIES[month].upper()}_{comp}", int(year), SERIES[month]


def tiered_code(qual):
    return not qual.get("untiered")


def packed_papers():
    """Paper IDs that an active pack supplies questions for: these are sittable, not resources only."""
    ids = set()
    for row in read(DATA / "packs/index.json")["packs"]:
        ids.update(paper["paper_id"] for paper in read(DATA / "packs" / row["file"]).get("papers", []))
    return ids


def papers(qual, resources, packed=frozenset()):
    code, sid = qual["code"], qual["sid"]
    std = [r for r in resources if not r["variant"] and r["sourceSpec"] == code]
    by = {}
    for r in std:
        by.setdefault((r["series"], r["component"]), {}).setdefault(r["kind"], []).append(r)
    # Shared sheets (periodic table, equations) may be listed against another spec of the family.
    shared = {}
    for r in resources:
        if not r["variant"] and r["kind"] in EXTRA and r["component"] in ("", None, "all"):
            shared.setdefault(r["series"], []).append(r)
    out = []
    for (series, component), kinds in sorted(by.items(), key=lambda item: (item[0][0] or "", item[0][1] or "")):
        if "question_paper" not in kinds:
            continue
        # A shared Paper 1 scheme/report (component "1") serves 1A/1B/1C unless it names another variant.
        parent = by.get((series, component[0]), {}) if len(component) > 1 and not tiered_code(qual) else {}
        for kind in ("mark_scheme", "examiner_report"):
            fits = [r for r in parent.get(kind, []) + by.get((series, component[0] + "ABC"), {}).get(kind, [])
                    if not re.search(r"Paper 1[A-C]\b", r["title"]) or f"Paper {component}" in r["title"]]
            if kind not in kinds and fits:
                kinds[kind] = fits
        latest = lambda kind: max(kinds[kind], key=lambda r: r.get("published") or "")  # revised editions win
        qp = latest("question_paper")
        pid, year, label = paper_id(code, series, component)
        tiered = not qual.get("untiered")
        tier = TIERS[component.endswith("H")] if tiered else None
        minutes = qual["minutes"] or qual["minutes_by_paper"][component[0]]
        name = component_title(qual, component, qp["title"])
        when = "Official specimen" if year is None else f"{label} {year}"
        extras = [r for kind in EXTRA for r in kinds.get(kind, [])] + shared.get(series, [])
        record = {
            "subject_id": sid, "subject": qual["subject"], "board": "AQA", "level": "GCSE", "spec_code": code,
            "paper_id": pid, "paper_type": "real_past_paper", "is_sample": False, "is_official_sample": year is None,
            "is_as": False, "qualification_code": code, "paper_code": component,
            "official_paper_code": f"{code}/{component}", "tier": tier,
            "title": f"{when} · {name}", "total_marks": qual["marks"], "duration_minutes": minutes,
            "year": year, "series": label, "resources_only": True, "catalogue_verified": True, "question_ids": [],
            "full_paper_pdf_url": qp["url"],
            "full_mark_scheme_pdf_url": latest("mark_scheme")["url"] if "mark_scheme" in kinds else None,
            "official_source_url": f"{AQA}/{qual['page']}/assessment-resources",
        }
        if pid in packed:
            del record["resources_only"]
        if "examiner_report" in kinds:
            record["examiner_report_url"] = latest("examiner_report")["url"]
        if extras:
            seen = set()
            record["assessment_resources"] = [
                {"kind": r["kind"], "label": EXTRA[r["kind"]], "url": r["url"]}
                for r in extras if not (r["url"] in seen or seen.add(r["url"]))]
        out.append(record)
    return out


def has_packs(sid):
    return any(row["subject_id"] == sid for row in read(DATA / "packs/index.json")["packs"])


def subject(qual, spec):
    first = spec["sections"][0]["topics"][0]
    point = (first.get("points") or [first])[0]["id"]
    record = {
        "subject_id": qual["sid"], "level": "GCSE", "subject": qual["subject"], "board": "AQA", "spec_code": qual["code"],
        "spec_notes": qual["notes"], "subject_category": qual.get("category", "STEM"), "category_group": "stem",
        "sp_prefix": point.rsplit("_", 1)[0], "id_stem": f"AQA_{qual['code']}",
        "official_url": f"{AQA}/{qual['page']}/assessment-resources",
        "practice_modes": ["timed_test", "individual"] if has_packs(qual["sid"]) else [], "grade_scheme": qual.get("grade_scheme", "gcse"), "has_written_exam": True,
        "extra_hard": False, "has_catalogue": True,
        "catalogue_note": "Official question paper, mark scheme and examiner report links from AQA's public assessment resources."
                          + (" Reviewed June 2025 papers can be practised here." if has_packs(qual["sid"]) else ""),
    }
    if not qual.get("untiered"):
        record["tiers"] = TIERS
        record["tier_required"] = qual["code"] != "8300"  # Maths keeps "Not decided yet", like Edexcel 1MA1
    if qual.get("family"):
        record["subject_family"] = qual["family"]
    return record


def main(codes):
    index = read(INDEX)["qualifications"]
    registry = read(DATA / "subjects.json")
    at = {row["subject_id"]: i for i, row in enumerate(registry)}
    packed = packed_papers()
    for code in codes or QUALS:
        qual = QUALS[code]
        sid = qual["sid"]
        spec = read(DATA / "specs" / f"{sid}.json")
        rows = papers(qual, index[code]["resources"], packed)
        (DATA / "papers" / f"{sid}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
        questions = DATA / "questions" / f"{sid}.json"
        if not questions.exists():
            questions.write_text("[]\n")
        record = subject(qual, spec)
        if sid in at:
            registry[at[sid]] = {**registry[at[sid]], **record}
        else:
            at[sid] = len(registry)
            registry.append(record)
        print(f"{sid}: {len(rows)} papers, {sum(bool(r['full_mark_scheme_pdf_url']) for r in rows)} with schemes, "
              f"{sum('examiner_report_url' in r for r in rows)} with reports")
    (DATA / "subjects.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
