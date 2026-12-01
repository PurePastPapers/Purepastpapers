#!/usr/bin/env python3
"""Preview staged exam boards through the normal PPP app on localhost.

python tools/boards/preview.py aqamaths ocrfmaths
This server lists the selected candidates and limits scored sessions to reviewed,
source-complete questions.
The source checkout and live catalogue are never rewritten.
"""
import argparse
import json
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
        partial = {**paper, "question_ids": ids, "coverage_status": "partial"}
        if not paper.get("choice_groups"):
            partial["available_marks"] = sum(questions[key]["marks"] for key in ids)
        else:
            partial.pop("available_marks", None)
            for field in ("choice_groups", "choice_choose", "choice_rule"):
                partial.pop(field, None)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", choices=CANDIDATES, nargs="+")
    parser.add_argument("--port", type=int, default=5174)
    args = parser.parse_args()
    overrides = preview_catalogues(args.slugs)

    class Preview(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)

        def translate_path(self, path):
            resolved = Path(super().translate_path(path))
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
        print(f"Previewing {', '.join(args.slugs)} at http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
