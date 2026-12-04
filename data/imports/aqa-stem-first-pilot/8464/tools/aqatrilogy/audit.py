"""Verify pilot identity, inlined scoping, rights holds and delivered crop digests."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
import io
import re

import fitz
from PIL import Image

from .build import CREDITED, FORMS, IMPORTS, SLUG, check_rights_register, load_json, source_file
from .layout import printed_scheme_label, text_in
from .sources import INVENTORY
from .spec import ROOT, SPEC_FILE

BUNDLE_BYTES = 25 * 1024 * 1024
LABEL = re.compile(r"\b(\d)\s*(\d)\s*\.\s*(\d{1,2})\b")
TARIFF = re.compile(r"\[(\d{1,2})\s+marks?\]", re.I)


def check_pack(form, inventory, coverage, spec_ids):
    paper_id = f"AQA_8464_2025_JUNE_{form}"
    pack = load_json(ROOT / "data" / "packs" / SLUG / f"{paper_id}.json")
    data = ROOT / "data"
    bundle_path = data / f"{SLUG}-assets" / f"{paper_id}.json"
    report = load_json(data / "reports" / SLUG / f"{paper_id}.json")
    bundle = load_json(bundle_path)
    paper, = pack["papers"]
    units = pack["questions"]
    assert paper["paper_id"] == paper_id == report["paper_id"] == bundle["paper_id"]
    assert paper["total_marks"] == coverage["official_cap"] == 70 and paper["duration_minutes"] == 75
    assert sum(q["marks"] for q in units) == coverage["candidate_marks"] == paper["available_marks"]
    assert len(units) == coverage["candidate_parts"]
    assert paper["coverage_status"] == ("complete" if paper["available_marks"] == 70 else "partial")
    assert paper["examiner_report_url"] == report["source_url"] == inventory["examiner_report"]["url"]
    assert all(not section.get("paras") and not section.get("img") for section in report["sections"])
    assert bundle_path.stat().st_size < BUNDLE_BYTES
    assert paper["question_ids"] == [q["question_id"] for q in units]
    assert len(set(paper["question_ids"])) == len(units)
    assert all(q["part_label"] not in coverage["held_parts"] for q in units)
    earlier, names = set(), set()
    with fitz.open(source_file(inventory["question_paper"])) as qp, fitz.open(source_file(inventory["mark_scheme"])) as ms:
        for unit in units:
            label = unit["part_label"]
            evidence, ctx = unit["provenance"], unit["context"]
            printed = text_in(qp, evidence["source_regions"])
            references = {"".join(m.groups()[:2]) + "." + m[3] for m in LABEL.finditer(printed)}
            assert label in references, f"{form} {label}: official label outside the crop"
            assert int(TARIFF.search(printed)[1]) == unit["marks"], (form, label, "tariff")
            assert printed_scheme_label(ms, evidence["scheme_regions"], label) == unit["scheme_question_number"]
            assert set(unit["depends_on_question_ids"]) <= earlier, (form, label, "dependency/order")
            assert set(unit["primary_spec_points"]) <= spec_ids, (form, label, "tags")
            assert evidence["question_source_url"].split("#")[0] == inventory["question_paper"]["url"]
            assert evidence["scheme_source_url"].split("#")[0] == inventory["mark_scheme"]["url"]
            assert evidence["review_status"] == "source_aligned"
            for _, actual, _ in CREDITED.get(form, []):
                rendered_context = text_in(qp, evidence["source_regions"] + evidence["context_regions"])
                assert not re.search(rf"\bFigure\s+{actual}\b", rendered_context, re.I), (form, label, actual)
            if "insert" in inventory:
                assert [r["url"] for r in ctx["official_resources"]] == [inventory["insert"]["url"]]
            names.update(path.rsplit("/", 1)[1] for path in [
                unit["content"]["question_image_url"], unit["content"]["mark_scheme_image_url"],
                ctx.get("full_question_image_url"), ctx.get("stem_image_url")] if path)
            earlier.add(unit["question_id"])
    assert names == bundle["assets"].keys()
    for name in names:
        record = bundle["assets"][name]
        payload = b64decode(record["base64"], validate=True)
        assert sha256(payload).hexdigest() == record["sha256"]
        with Image.open(io.BytesIO(payload)) as image:
            assert image.format == "WEBP" and image.width >= 100 and image.height > 10
    return len(units), len(names), bundle_path.stat().st_size


def main():
    inventory = load_json(INVENTORY)
    check_rights_register(inventory)
    scope = load_json(IMPORTS / "june-2025-coverage.json")["coverage"]
    spec = load_json(SPEC_FILE)
    ids = {point["id"] for sec in spec["sections"] for topic in sec["topics"] for point in topic["points"]}
    totals = Counter()
    for form in FORMS:
        parts, assets, bytes_ = check_pack(form, inventory["papers"][form], scope[form], ids)
        print(f"{form} {parts} parts, {assets} verified crops, catalogue {bytes_:,} bytes")
        totals.update(parts=parts, assets=assets, bytes=bytes_)
    print(f"Total {totals['parts']} parts, {totals['assets']} crops, {totals['bytes']:,} catalogue bytes")


if __name__ == "__main__":
    main()
