"""Replay checked part boundaries, scale pages and prerequisites on exact source editions."""
import json
from pathlib import Path

REVIEWS = Path(__file__).with_name("reviewed-parts.json")
ELECTRONICS = Path(__file__).with_name("reviewed-electronics.json")


def apply_reviewed_parts(paper, questions, qr, mr, asset, assets):
    apply_boundaries(REVIEWS, paper, questions, qr, mr, asset, assets)
    if paper["paper_id"].startswith(("EDUQAS_A490QS_", "EDUQAS_C490QS_")):
        apply_boundaries(ELECTRONICS, paper, questions, qr, mr, asset, assets)


def apply_boundaries(path, paper, questions, qr, mr, asset, assets):
    pid = paper["paper_id"]
    review = json.loads(path.read_bytes()).get(pid)
    if not review:
        return
    by_id = {q["question_id"]: q for q in questions}
    for key, correction in review["parts"].items():
        unit = f"{pid}_{key}"
        q = by_id.get(unit)
        if not q or [q["part_label"], q["marks"]] != correction["original"]:
            raise ValueError(f"{unit}: reviewed label or tariff changed")
        v, content = q["provenance"], q["content"]
        if v["question_source_sha256"] != review["qp"] or v["scheme_source_sha256"] != review["ms"]:
            raise ValueError(f"{unit}: reviewed page boundaries belong to a different edition")
        if "label" in correction:
            q["part_label"] = correction["label"]
        if "preview" in correction:
            q["preview_text"] = correction["preview"]
        if note := correction.get("note"):
            q["scheme_source_note"] = note
        if point := correction.get("point"):
            q["primary_spec_points"] = [f"EDUQAS_{q['spec_code']}_{point}"]
            v["tag_basis"] = "Printed task and assessment grid"
        if regions := correction.get("source"):
            v["source_regions"] = regions
            content["question_image_url"] = asset(f"{key}.webp", qr.crop(regions))
        if regions := correction.get("context"):
            previous = q["context"].get("stem_image_url")
            v["context_regions"] = regions
            q["context"]["stem_image_url"] = asset(f"{key}_context.webp", qr.crop(regions))
            if previous and not any(other.get("context", {}).get("stem_image_url") == previous
                                    for other in questions):
                assets.pop(previous.rsplit("/", 1)[-1], None)
        if regions := correction.get("scheme"):
            if q.get("context", {}).get("official_scheme_required"):
                raise ValueError(f"{unit}: keep the reviewed official grid link")
            previous = content["mark_scheme_image_url"]
            content["mark_scheme_image_url"] = asset(f"{key}_scheme.webp", mr.crop(regions))
            v["scheme_regions"] = regions
            q["scheme_scope"] = "part"
            q["scheme_question_number"] = q["part_label"]
            if not any(other["content"].get("mark_scheme_image_url") == previous for other in questions):
                assets.pop(previous.rsplit("/", 1)[-1], None)
        if required := correction.get("required"):
            # The SPaG grid grades the essay that immediately precedes it. It
            # has its own four-mark cap and cannot be attempted independently.
            index = questions.index(q)
            if (not index or questions[index - 1]["question_id"] != required
                    or questions[index - 1]["part_label"] + " SPaG" != q["part_label"]
                    or q["marks"] != 4):
                raise ValueError(f"{unit}: expected an essay followed by its SPaG scale")
            q["depends_on_question_ids"] = [required]

    if pair := review.get("printed_order"):
        # A rotated axis label led to OCR finding (ii) before (i). Preserve
        # each ID and its history while restoring the paper's printed order.
        first, second = (by_id[f"{pid}_{key}"] for key in pair)
        left, right = sorted((questions.index(first), questions.index(second)))
        if right != left + 1:
            raise ValueError(f"{pid}: expected adjacent graph and explanation")
        questions[left:right + 1] = [first, second]
    # An earlier answer is different from an unscored stem. Only link the
    # reviewed work, in its corrected printed order and on the same question.
    for key, correction in review["parts"].items():
        if not (requires := correction.get("requires")):
            continue
        q = by_id[f"{pid}_{key}"]
        if any(by_id[uid]["question_number"] != q["question_number"]
               or questions.index(by_id[uid]) >= questions.index(q) for uid in requires):
            raise ValueError(f"{pid} {key}: earlier work has changed")
        q["depends_on_question_ids"] = requires
    if review.get("section_b"):
        # The six published C111 component 1/2 covers require both compulsory
        # questions followed by one of two equal-tariff options.
        options = [[q["question_id"] for q in questions if q["question_number"] == number]
                   for number in ("3", "4")]
        marks = [sum(by_id[unit]["marks"] for unit in ids) for ids in options]
        if marks != [16, 16] or sum(q["marks"] for q in questions) - 16 != paper["total_marks"]:
            raise ValueError(f"{pid}: option tariffs no longer match the cover")
        paper["choice_groups"] = [options]
        paper["choice_choose"] = [1]

    if review.get("unseen"):
        if [q["marks"] for q in questions] != [50, 50, 30, 30] or paper["duration_minutes"] != 120:
            raise ValueError(f"{pid}: unseen prose and poetry tariffs or timing changed")
        paper["total_marks"] = 80
        paper["choice_groups"] = [[q["question_id"] for q in questions[:2]],
                                  [q["question_id"] for q in questions[2:]]]
        paper["choice_choose"] = [1, 1]
        for q in questions:
            q["estimated_minutes"] = 75 if q["marks"] == 50 else 45
