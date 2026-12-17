#!/usr/bin/env python3
"""Preview staged exam boards through the normal PPP app on localhost.

python tools/boards/preview.py aqamaths ocrfmaths
Use --fragments data/imports/<bank> for a worker handoff. Legacy STEM previews
limit scored sessions to reviewed, source-complete questions.
The source checkout and live catalogue are never rewritten.
"""
import argparse
import json
import re
from io import BytesIO
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
CANDIDATES = ("aqamaths", "aqabiology", "aqachem", "aqaphysics", "aqacs",
              "ocrbiology", "ocrphysics", "ocrfmaths")


def read(path):
    return json.loads(path.read_text())


def partial_coverage(paper, ids, questions):
    """Retain complete choice groups when only compulsory material is missing."""
    partial = {**paper, "question_ids": ids, "coverage_status": "partial"}
    groups = paper.get("choice_groups") or []
    choose = paper.get("choice_choose", [1] * len(groups))
    options = [item for group in groups for item in group]
    # Shared options and choices of sets need the full route calculation.
    # Do not infer an available total if any of those options is incomplete.
    if groups and (paper.get("choice_rule") or len(choose) != len(groups)
                   or not all(isinstance(item, str) and item in ids for item in options)
                   or len(set(options)) != len(options)
                   or any(not 1 <= n <= len(group) for group, n in zip(groups, choose))):
        for field in ("available_marks", "choice_groups", "choice_choose", "choice_rule"):
            partial.pop(field, None)
        return partial

    marks = sum(questions[key]["marks"] for key in ids if key not in options)
    for group, n in zip(groups, choose):
        marks += sum(sorted((questions[key]["marks"] for key in group), reverse=True)[:n])
    partial["available_marks"] = marks
    if (paper.get("spec_code") == "7402" and choose == [1] and len(options) == 2
            and all(questions[key]["marks"] == 25 for key in options)):
        partial["choice_note"] = "In Section B, answer one essay from the two listed. Each is worth 25 marks."

    # The archived AQA packs identify individual parts for which essential
    # figures or program files were unavailable. A pending topic review alone
    # cannot establish that a source is missing.
    if any(key not in questions for key in paper["question_ids"]):
        return partial
    withheld = [questions[key] for key in paper["question_ids"] if key not in ids]
    if (paper.get("spec_code") in {"7402", "7517"} and not paper.get("excluded_questions")
            and withheld and all(q.get("context", {}).get("required_stimulus_unavailable") for q in withheld)
            and marks + sum(q["marks"] for q in withheld) == paper["total_marks"]):
        partial["excluded_questions"] = [
            {"question_number": q.get("part_label") or q["question_number"], "marks": q["marks"],
             "compulsory": True, "reason": q["context"]["required_stimulus_unavailable"]}
            for q in withheld
        ]
        if paper["spec_code"] == "7402":
            labels = ", ".join(q["question_number"] for q in partial["excluded_questions"])
            partial["practice_coverage_note"] = f"AQA’s public booklet omits material needed for {labels}."
        else:
            partial["practice_coverage_note"] = (
                "Practice excludes tasks that need missing program files or figures from the original exam."
            )
    return partial


def reviewed_pack(pack):
    """Filter once before the app loads content, including direct paper routes."""
    questions = {q["question_id"]: q for q in pack["questions"]
                 if q.get("provenance", {}).get("review_status") == "model_reviewed"
                 and not q.get("context", {}).get("required_stimulus_unavailable")}
    while True:
        blocked = [key for key, q in questions.items()
                   if any(dep not in questions for dep in q.get("depends_on_question_ids", []))]
        if not blocked:
            break
        for key in blocked:
            del questions[key]
    if len(questions) == len(pack["questions"]):
        return pack
    papers = []
    for paper in pack["papers"]:
        ids = [key for key in paper["question_ids"] if key in questions]
        if ids == paper["question_ids"]:
            papers.append(paper)
            continue
        partial = partial_coverage(paper, ids, {q["question_id"]: q for q in pack["questions"]})
        if not ids:
            partial.update(resources_only=True, catalogue_verified=True, available_marks=0)
        papers.append(partial)
    return {**pack, "papers": papers, "questions": list(questions.values())}


def source_papers(slug, subject, indexed):
    """Show official downloads while an individual question bank is under review."""
    folder = DATA / "imports" / slug
    if slug.startswith("aqa"):
        register = read(folder / "assessment-sources.json")
        config_path = ROOT / "tools" / slug / "config.json"
        components = read(config_path).get("components", {}) if config_path.exists() else {}
        papers = register["papers"]
        archive = folder / "archive-sources.json"
        if archive.is_file():
            published_ids = {row["paper_id"] for row in papers if not row.get("missing_from_register")}
            papers = [*papers, *(row for row in read(archive)["papers"] if row["paper_id"] not in published_ids)]
    else:
        register = read(folder / "inventory.json")
        components = {}
        papers = register["papers"]

    def source(row, kind):
        found = row["documents"].get(kind)
        if isinstance(found, list):
            options = [register["resources"][key] for key in found]
            found = options[0] if len(options) == 1 else None
        return found if found and found.get("sha256") and found["url"].startswith("https://") else None

    for row in papers:
        pid = row["paper_id"]
        question, scheme = source(row, "question_paper"), source(row, "mark_scheme")
        if pid in indexed or not question or not scheme:
            continue
        indexed.add(pid)
        component = row["component"]
        settings = components.get(component, {})
        code = subject["spec_code"]
        title = settings.get("name") or row.get("component_title") or f"Paper {component}"
        maximum = row.get("max_marks") or settings.get("marks") or 100
        duration = row.get("duration_minutes") or settings.get("duration") or (150 if code == "7517" else 120)
        paper = {key: subject[key] for key in ("subject_id", "subject", "level", "board", "spec_code")}
        paper.update(paper_id=pid, paper_type="real_past_paper", qualification_code=code,
                     resources_only=True, catalogue_verified=True, is_sample=bool(row.get("is_sample")),
                     year=row["year"], series=row["series"], paper_code=component,
                     official_paper_code=f"{component}/01" if code == "H645" else f"{code}/{component}",
                     title=f"{row['series']} {row['year'] or ''} · {title}", total_marks=maximum,
                     duration_minutes=duration, question_ids=[], official_source_url=question["url"],
                     full_paper_pdf_url=question["url"], full_mark_scheme_pdf_url=scheme["url"])
        if code == "H645":
            paper["module_ids"] = [component]
        if report := source(row, "examiner_report"):
            paper["examiner_report_url"] = report["url"]
        if insert := source(row, "insert") or row.get("data_sheet"):
            if insert.get("sha256"):
                paper["data_sheet_url"] = insert["url"]
        yield paper


def preview_catalogues(slugs):
    subjects = read(DATA / "subjects.json")
    packs = read(DATA / "packs/index.json")
    reports = read(DATA / "reports/index.json")
    overlays = {"/data/subjects.json": subjects, "/data/packs/index.json": packs,
                "/data/reports/index.json": reports}
    subject_ids = {subject["subject_id"] for subject in subjects}
    pack_names = {entry["file"] for entry in packs["packs"]}
    for slug in dict.fromkeys(slugs):
        subject = read(DATA / "imports" / slug / "subject.json")
        sid = subject["subject_id"]
        if sid in subject_ids:
            raise ValueError(f"{sid} already exists in the subject catalogue")
        if read(DATA / "specs" / f"{sid}.json")["subject_id"] != sid:
            raise ValueError(f"Specification identity mismatch for {sid}")
        files = sorted((DATA / "packs" / slug).glob("*.json"))
        if not files:
            raise ValueError(f"{slug} has no staged packs")
        indexed = set()
        for path in files:
            name = f"{slug}/{path.name}"
            pack = read(path)
            if name in pack_names or not pack["papers"] or not pack["questions"] or any(
                    record["subject_id"] != sid for record in [*pack["papers"], *pack["questions"]]):
                raise ValueError(f"{name} is duplicated, empty or belongs to another qualification")
            packs["packs"].append({"file": name, "subject_id": sid})
            pack_names.add(name)
            visible = reviewed_pack(pack)
            if visible is not pack:
                overlays[f"/data/packs/{name}"] = visible
            for paper in pack["papers"]:
                pid = paper["paper_id"]
                indexed.add(pid)
                report_path = DATA / "imports" / slug / "reports" / f"{pid}.json"
                if not report_path.is_file():
                    continue
                report = read(report_path)
                if report["paper_id"] != pid or report["subject_id"] != sid or pid in reports["papers"]:
                    raise ValueError(f"Wrong or duplicate examiner report for {pid}")
                reports["papers"][pid] = {"file": f"{slug}/{pid}.json",
                                          "sections": len(report["sections"]),
                                          "source_url": report["source_url"]}
        subjects.append(subject)
        subject_ids.add(sid)
        paper_path = f"data/papers/{sid}.json"
        base_papers = read(ROOT / paper_path) if (ROOT / paper_path).exists() else []
        archived = list(source_papers(slug, subject, indexed | {row["paper_id"] for row in base_papers}))
        overlays[f"/{paper_path}"] = [*base_papers, *archived]
        question_path = f"data/questions/{sid}.json"
        if not (ROOT / question_path).exists():
            overlays[f"/{question_path}"] = []
    return {path: json.dumps(value, ensure_ascii=False).encode() for path, value in overlays.items()}


def add_fragments(overrides, folders):
    """Layer worker registries onto loopback without changing tracked runtime indexes."""
    keys = ("subjects.json", "packs/index.json", "reports/index.json")
    subjects, packs, reports = (json.loads(overrides[f"/data/{key}"]) for key in keys)
    subject_ids = {subject["subject_id"] for subject in subjects}
    pack_names = {entry["file"] for entry in packs["packs"]}

    mounts = {}
    for folder in dict.fromkeys(folder.resolve() for folder in folders):
        data = folder.parent.parent
        if folder.parent.name != "imports" or data.name != "data":
            raise ValueError(f"{folder}: expected a data/imports/<bank> fragment directory")
        additions = read(folder / "catalogue-fragment.json")
        if not isinstance(additions, list):
            raise ValueError(f"{folder}: catalogue fragment must be an array")
        new_ids = set()
        for subject in additions:
            sid = subject["subject_id"]
            if not re.fullmatch(r"[A-Z0-9_]+", sid) or subject["level"] not in ("A-Level", "GCSE") or sid in subject_ids:
                raise ValueError(f"{folder}: invalid or duplicate subject {sid}")
            spec = f"specs/{sid}.json"
            if read(data / spec)["subject_id"] != sid:
                raise ValueError(f"Specification identity mismatch for {sid}")
            mounts[f"data/{spec}"] = data / spec
            if subject["subject"] in ("English Literature A", "English Literature B"):
                subject = {**subject, "subject_family": "English Literature"}
            for kind in ("papers", "questions"):
                path = f"{kind}/{sid}.json"
                if (data / path).is_file():
                    mounts[f"data/{path}"] = data / path
                else:
                    overrides[f"/data/{path}"] = b"[]"
            subjects.append(subject)
            subject_ids.add(sid)
            new_ids.add(sid)

        fragment = folder / "pack-index-fragment.json"
        new_papers = {}
        for entry in read(fragment)["packs"] if fragment.is_file() else []:
            name = entry["file"]
            sid = entry["subject_id"]
            if not re.fullmatch(r"[a-z][a-z0-9-]*/[A-Z0-9_]+\.json", name) or name in pack_names or sid not in new_ids:
                raise ValueError(f"{folder}: invalid pack registration {name}")
            pack = read(data / "packs" / name)
            mounts[f"data/packs/{name}"] = data / "packs" / name
            slug = name.split("/", 1)[0]
            mounts[f"data/{slug}-assets"] = data / f"{slug}-assets"
            mounts[f"assets/{slug}"] = data.parent / "assets" / slug
            for record in [*pack["papers"], *pack["questions"]]:
                if record["subject_id"] != sid:
                    raise ValueError(f"{name}: record belongs to another qualification")
            for paper in pack["papers"]:
                pid = paper["paper_id"]
                if pid in new_papers:
                    raise ValueError(f"{folder}: duplicate paper {pid}")
                new_papers[pid] = paper
            packs["packs"].append(entry)
            pack_names.add(name)

        fragment = folder / "report-index-fragment.json"
        if not fragment.is_file():
            continue
        for pid, entry in read(fragment)["papers"].items():
            name = entry["file"]
            if not re.fullmatch(r"[a-z][a-z0-9]*/[A-Z0-9_]+\.json", name) or pid in reports["papers"] or pid not in new_papers:
                raise ValueError(f"{folder}: invalid examiner report registration for {pid}")
            report = read(data / "reports" / name)
            mounts[f"data/reports/{name}"] = data / "reports" / name
            slug = name.split("/", 1)[0]
            mounts[f"data/reports/{slug}/img"] = data / "reports" / slug / "img"
            if (report["paper_id"] != pid or report["subject_id"] != new_papers[pid]["subject_id"]
                    or report["source_url"] != entry["source_url"]):
                raise ValueError(f"{folder}: wrong examiner report for {pid}")
            reports["papers"][pid] = entry
    for key, document in zip(keys, (subjects, packs, reports)):
        overrides[f"/data/{key}"] = json.dumps(document, ensure_ascii=False).encode()
    return overrides, mounts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", choices=CANDIDATES, nargs="*")
    parser.add_argument("--fragments", type=Path, action="append", default=[], metavar="DIRECTORY")
    parser.add_argument("--port", type=int, default=5174)
    args = parser.parse_args()
    if not args.slugs and not args.fragments:
        parser.error("supply a candidate slug or a fragment directory")
    overrides, mounts = add_fragments(preview_catalogues(args.slugs), args.fragments)

    class Preview(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)

        def translate_path(self, path):
            resolved = Path(super().translate_path(path))
            relative = resolved.relative_to(ROOT)
            for parent in (relative, *relative.parents):
                mount = mounts.get(parent.as_posix())
                if mount:
                    return str(mount / relative.relative_to(parent))
            reports = ROOT / "data/reports"
            if resolved.is_relative_to(reports):
                parts = resolved.relative_to(reports).parts
                if len(parts) >= 2 and parts[0] in args.slugs:
                    return str(DATA / "imports" / parts[0] / "reports" / Path(*parts[1:]))
            return str(resolved)

        def send_head(self):
            path = unquote(urlsplit(self.path).path)
            if path not in overrides:
                return super().send_head()
            body = overrides[path]
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return BytesIO(body)

    with ThreadingHTTPServer(("127.0.0.1", args.port), Preview) as server:
        names = [*args.slugs, *(folder.name for folder in args.fragments)]
        print(f"Previewing {', '.join(names)} at http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
