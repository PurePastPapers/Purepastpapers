#!/usr/bin/env python3
"""Summarise documented standard exam forms and gaps in the AQA public inventory."""

import argparse
from collections import defaultdict
import json
from pathlib import Path


ASSESSMENT_KINDS = ("question_paper", "mark_scheme", "examiner_report")


def examined_series(code):
    first_year = {"8300": 2017, "8525": 2022}.get(code, 2018)
    june = [f"{year}-06" for year in range(first_year, 2026) if year not in {2020, 2021}]
    if code == "8300":
        return sorted(june + [f"{year}-11" for year in range(first_year, 2026)])
    if code == "8525":
        return june
    return sorted(june + ["2020-11", "2021-11"])


def summarize(specification, resources):
    code = specification["specification"]
    components = {component.replace("/", ""): component for component in specification["components"]}
    known_series = examined_series(code)
    by_series = defaultdict(list)
    for item in resources:
        if (
            item["sourceSpec"] == code
            and item["series"] in known_series
            and item["kind"] in ASSESSMENT_KINDS
            and not (set(item["variant"]) - {"CR"})
        ):
            by_series[item["series"]].append(item)

    summaries = {}
    for series in known_series:
        listed = {kind: set() for kind in ASSESSMENT_KINDS}
        redacted = set()
        conflicts = []
        for item in by_series[series]:
            component = item["component"]
            kind = item["kind"]
            if item["filenameSeries"] not in (None, series):
                conflicts.append(item["filename"])
                continue
            if code == "8525" and kind != "question_paper" and component in {"1", "1ABC"}:
                listed[kind].update(("1A", "1B", "1C"))
            elif component in components:
                listed[kind].add(component)
                if kind == "question_paper" and "CR" in item["variant"]:
                    redacted.add(components[component])

        summaries[series] = {
            kind: {
                "listed": len(seen),
                "unresolved": [label for key, label in components.items() if key not in seen],
            }
            for kind, seen in listed.items()
        }
        if redacted:
            summaries[series]["copyrightRedactedForms"] = sorted(redacted)
        if conflicts:
            summaries[series]["catalogueFilenameConflicts"] = sorted(set(conflicts))

    return {"expectedFormsPerSeries": len(components), "examinedSeries": summaries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_inventory", type=Path)
    parser.add_argument("release_holds", type=Path)
    args = parser.parse_args()
    inventory = json.loads(args.source_inventory.read_text(encoding="utf-8"))
    holds = json.loads(args.release_holds.read_text(encoding="utf-8"))
    if inventory["asOf"] != holds["asOf"]:
        parser.error("source inventory and release holds use different snapshot dates")
    coverage = {
        row["specification"]: summarize(row, inventory["qualifications"][row["specification"]]["resources"])
        for row in holds["qualifications"]
    }
    print(json.dumps({"asOf": holds["asOf"], "qualifications": coverage}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
