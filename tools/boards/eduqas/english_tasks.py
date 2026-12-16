"""Reviewed C700 tasks whose printed number, source or rubric crosses a crop boundary.

Keep the original keys used by saved work. The two boxed digits in the reading
and writing sections are question numbers, even when the tariff comes before
the list of choices. The prose text for component two is *not* a writing stem.
"""
import json
from pathlib import Path

REVIEWS = Path(__file__).with_name("reviewed-english-tasks.json")


def scheme_pages(pages):
    # All reviewed English mark scheme pages have their text within these margins,
    # including the grids in landscape orientation and continuations on later pages.
    return [{"page": page, "bbox": [0.035, 0.04, 0.966, 0.94]} for page in pages]


def writing_pages(review, number):
    start, end = review["section"], review["last"] + 1
    if "guidance" not in review:
        return list(range(start, end))
    first, second = review["guidance"]
    # Descriptor grid is common to both tasks. Task-specific advice is not.
    return [*range(start, first), *(range(first, second) if number == "21" else range(second, end))]


def apply_english_tasks(paper, questions, qr, mr, asset, assets):
    pid = paper["paper_id"]
    if not pid.startswith("EDUQAS_C700QS_"):
        return
    review = json.loads(REVIEWS.read_text()).get(pid)
    if not review:
        return
    prose = paper["paper_code"] == "U10"
    if prose:
        numbers = ["1", "2", "3", "4", "5", "11"]
        marks = [5, 5, 10, 10, 10, 40]
    else:
        short = [1, 2] if len(questions) == 11 else [1, 1, 1]
        numbers = ["11"] * 3 + ["12"] + ["13"] * len(short) + ["14", "15", "16", "21", "22"]
        marks = [1, 1, 1, 10, *short, 10, 4, 10, 20, 20]
    if [q["marks"] for q in questions] != marks or sum(marks) != paper["total_marks"]:
        raise ValueError(f"{pid}: review no longer matches the printed tariffs")
    source = paper["full_paper_pdf_url"]
    booklet = (f"{source}#page={review['insert']}" if "insert" in review
               else paper["resource_booklet_pdf_url"])
    first = {"label": "Resource Material", "url": booklet}
    second = {"label": "Second extract (question paper, page 3)", "url": f"{source}#page=3"}
    rendered = {}

    def image(name, renderer, regions):
        if name not in rendered:
            rendered[name] = asset(name, renderer.crop(regions))
        return rendered[name]

    for i, (number, question) in enumerate(zip(numbers, questions), 1):
        provenance, content = question["provenance"], question["content"]
        old = "5" if prose and i == 6 else "12" if "q13" in review and i == 5 else number
        key = f"Q{int(old):02d}_P{i:02d}"
        if (question["question_id"] != f"{pid}_{key}" or question["question_number"] not in {old, number}
                or provenance["question_source_sha256"] != review["qp"]
                or provenance["scheme_source_sha256"] != review["ms"]):
            raise ValueError(f"{pid} {key}: review no longer matches the English source")
        context = question["context"]
        writing = number == "11" if prose else number in ("21", "22")
        if old != number:
            question.update(question_number=number, parent_question_id=f"{pid}_Q{number}",
                            part_label=number if prose else "13(a)", scheme_question_number=number,
                            primary_spec_points=["EDUQAS_C700QS_C1_W1" if prose else "EDUQAS_C700QS_C2_R4"])
            regions = [review["writing"] if prose else review["q13"]]
            provenance["source_regions"] = regions
            content["question_image_url"] = image(f"{key}.webp", qr, regions)
            question["preview_text"] = ("Creative prose writing. Choose one of the four printed titles."
                                        if prose else review["text"])
        if writing:
            context.pop("official_resources", None)
            context.pop("full_question_pdf_url", None)
            if not prose:
                context["stem_image_url"] = image("Q21_stem.webp", qr, [review["writing"]])
                provenance["context_regions"] = [review["writing"]]
            pages = writing_pages(review, number)
            scheme_name = f"{key}_scheme.webp" if prose else f"Q{number}_scheme.webp"
        else:
            context["official_resources"] = ([first] if prose or number in ("11", "12") else
                                             [second] if number in ("13", "14") else [first, second])
            if not prose and number in ("13", "14", "15", "16"):
                stem = "13" if number in ("13", "14") else "15"
                regions = [review["second" if stem == "13" else "both"]]
                context["stem_image_url"] = image(f"Q{stem}_stem.webp", qr, regions)
                provenance["context_regions"] = regions
            if number not in review["reading_schemes"]:
                continue
            start, end = review["reading_schemes"][number]
            pages = range(start, end + 1)
            scheme_name = "Q13_scheme.webp" if number == "13" else f"{key}_scheme.webp"
        regions = scheme_pages(pages)
        provenance["scheme_regions"] = regions
        content["mark_scheme_image_url"] = image(scheme_name, mr, regions)

    if "q13" in review:
        # The old “12(a)” was the only consumer of this duplicate Q12 grid.
        key = "Q12_scheme.webp"
        if not any(q["content"]["mark_scheme_image_url"].endswith("/" + key) for q in questions):
            assets.pop(key, None)
