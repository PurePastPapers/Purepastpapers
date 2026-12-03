#!/usr/bin/env python3
"""Write native pack-index fragments and release coverage for these two banks."""
import json

from catalogue import ROOT, SUBJECTS, write_json


def read(path):
    return json.loads(path.read_text())


def exam_scope(paper, units):
    if paper["spec_code"] == "9SP0" and paper["paper_code"] == "P2":
        return "source_pdf_sitting_with_sampled_practice_candidates"
    marks = sum(question["marks"] for question in units)
    if not paper.get("choice_groups") and marks != paper["total_marks"]:
        return "partial_interactive"
    return "interactive"


def main():
    for subject, (sid, code, *_rest) in SUBJECTS.items():
        slug = "edexcel" + subject
        imports = ROOT / "data/imports" / f"edexcel-{subject}"
        base_papers = read(ROOT / "data/papers" / f"{sid}.json")
        reports = read(imports / "report-index.json")["papers"]
        index = []
        coverage = {}
        for path in sorted((ROOT / "data/packs" / slug).glob("*.json")):
            pack = read(path)
            paper = pack["papers"][0]
            units = pack["questions"]
            index.append({"file": f"{slug}/{path.name}", "subject_id": sid})
            coverage[paper["paper_id"]] = {
                "written_practice_units": len(units),
                "unit_marks_before_choices": sum(question["marks"] for question in units),
                "paper_marks": paper["total_marks"],
                "sitting": exam_scope(paper, units),
                "model_review_statuses": sorted({unit["provenance"]["review_status"] for unit in units}),
            }
        write_json(imports / "pack-index.json", {"packs": index})
        written = [paper for paper in base_papers if not paper.get("resources_only")]
        write_json(imports / "coverage.json", {
            "qualification": code, "subject_id": sid,
            "written_source_booklets": len(written),
            "official_written_samples": sum(paper.get("is_official_sample", False) for paper in written),
            "resource_only_assessments": sum(bool(paper.get("resources_only")) for paper in base_papers),
            "written_examiner_report_links": sum(bool(paper.get("examiner_report_url")) for paper in written),
            "reports_with_scoped_extraction": len(reports),
            "scoped_report_sections": sum(entry["sections"] for entry in reports.values()),
            "practice_packs": len(index),
            "practice_units": sum(item["written_practice_units"] for item in coverage.values()),
            "archive_only": [paper["paper_id"] for paper in written if paper["paper_id"] not in coverage],
            "papers": coverage,
        })
        print(code, len(index), "practice packs;", len(written), "source booklets;",
              sum(item["written_practice_units"] for item in coverage.values()), "units")


if __name__ == "__main__":
    main()
