"""Reviewed options and task boundaries for published Eduqas source editions."""
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
import re

REVIEWS = Path(__file__).with_name("reviewed-sections.json")


@lru_cache(maxsize=1)
def reviews():
    return json.loads(REVIEWS.read_text())


def correct_units(review, paper, questions, qr, mr, asset, assets):
    pid = paper["paper_id"]
    # The source order is significant. In some editions a digit in a box was
    # read after its tariff, so IDs alone cannot tell us the printed number.
    sequence = [[q["question_id"].removeprefix(pid + "_"), q["part_label"], q["marks"]] for q in questions]
    if sequence != review["units"]:
        raise ValueError(f"{pid}: reviewed parts or tariffs changed")
    for q in questions:
        v = q["provenance"]
        if (v["question_source_sha256"], v["scheme_source_sha256"]) != (review["qp"], review["ms"]):
            raise ValueError(f"{pid}: section choices belong to a different edition")

    by_id = {q["question_id"]: q for q in questions}
    unused = set()
    leads = {name: asset(f"{name}_lead.webp", qr.crop(regions))
             for name, regions in review.get("lead", {}).items()}
    rubrics = {name: asset(f"{name}_scheme.webp", mr.crop(spec["regions"]))
               for name, spec in review.get("rubrics", {}).items()}
    for key, rule in review.get("parts", {}).items():
        uid = f"{pid}_{key}"
        label = rule["label"]
        number = re.match(r"^\d+", label).group()
        if "insert" in rule:
            # Supply only the previously absent unit. Its ID must not displace
            # the IDs of later questions, even when the first part was missing.
            if uid in by_id or not all(field in rule for field in ("source", "scheme", "points", "preview")):
                raise ValueError(f"{uid}: incomplete or duplicate restored unit")
            q = deepcopy(next(item for item in questions if item["marks"] == rule["marks"]))
            q.update(question_id=uid, context={}, crossover_spec_points=[], scheme_scope="part",
                     content={"question_html": "", "mark_scheme_html": ""})
            for field in ("scheme_source_note", "depends_on_question_ids", "scheme_pdf_pages"):
                q.pop(field, None)
            q["provenance"].pop("scheme_source_url", None)
            questions.insert(rule["insert"], q)
            by_id[uid] = q
        else:
            q = by_id[uid]
            if [q["part_label"], q["marks"]] != rule["original"] or rule["marks"] != q["marks"]:
                raise ValueError(f"{uid}: cannot reassign an existing tariff")
        q.update(part_label=label, question_number=number, parent_question_id=f"{pid}_Q{int(number):02d}")
        if q["scheme_scope"] == "part":
            q["scheme_question_number"] = label
        if rule.get("pinned_render"):
            q["provenance"]["extraction_version"] = "eduqas-boxed-numbers-v2"
        context = q["context"]
        if rule.get("drop_stem"):
            unused.add(context.pop("stem_image_url"))
        if figure := rule.get("figure"):
            regions = figure["regions"]
            source = paper["full_paper_pdf_url"].split("#", 1)[0]
            context["figures"] = [dict(label=figure["label"], source="question_paper",
                                       image_url=asset(figure["file"], qr.crop(regions)),
                                       official_url=f"{source}#page={regions[0]['page']}")]
            q["provenance"]["context_regions"] = regions
        if "lead" in rule:
            context["lead_in_image_url"] = leads[rule["lead"]]
            q["provenance"]["lead_in_regions"] = review["lead"][rule["lead"]]
        if "stem_from" in rule:
            context["stem_image_url"] = by_id[f"{pid}_{rule['stem_from']}"]["context"]["stem_image_url"]
        if "note" in rule:
            q["scheme_source_note"] = rule["note"]
        if "option" in rule:
            q.update(section=rule["section"], study_option=rule["option"])
        if rule.get("resit"):
            q["resit_only"] = True
        if rubric := rule.get("rubric"):
            if previous := q["content"].get("mark_scheme_image_url"):
                unused.add(previous)
            spec = review["rubrics"][rubric]
            q["content"]["mark_scheme_image_url"] = rubrics[rubric]
            q["provenance"]["scheme_regions"] = spec["regions"]
            q.update(scheme_scope="part", scheme_question_number=label)
        if pages := (review["rubrics"][rubric]["pages"] if rubric else rule.get("pages")):
            source = paper["full_mark_scheme_pdf_url"].split("#", 1)[0]
            grid, start, end = pages
            q["scheme_pdf_pages"] = dict(grid=grid, indicative=start, end=end)
            q["provenance"]["scheme_source_url"] = f"{source}#page={grid}"
        if "requires" in rule:
            earlier = {item["question_id"] for item in questions[:questions.index(q)]}
            required = [f"{pid}_{key}" for key in rule["requires"]]
            if not set(required) <= earlier or q.get("depends_on_question_ids", required) != required:
                raise ValueError(f"{uid}: earlier investigation task changed")
            q["depends_on_question_ids"] = required
        if "preview" in rule:
            q["preview_text"] = rule["preview"]
        if "points" in rule:
            q["primary_spec_points"] = rule["points"]
            v = q["provenance"]
            v.pop("tag_confidence", None)
            v.update(tag_review="source_reviewed", tag_basis="Reviewed printed task and section")
        for field, image, suffix, renderer in (
            ("source", "question_image_url", ".webp", qr),
            ("scheme", "mark_scheme_image_url", "_scheme.webp", mr),
        ):
            if field in rule:
                if old := q["content"].get(image):
                    unused.add(old)
                q["provenance"][field + "_regions"] = rule[field]
                q["content"][image] = asset(key + suffix, renderer.crop(rule[field]))
                if field == "scheme":
                    q.update(scheme_scope="part", scheme_question_number=label)
    # Never remove shared crops still needed by a different task.
    for path in unused:
        if not any(path in q["content"].values() or path in q["context"].values() for q in questions):
            assets.pop(path.rsplit("/", 1)[-1], None)


def religious_studies(review, paper, questions, assets):
    labels = [f"{n}({letter})" for n in range(1, 6) for letter in "ab"]
    if [q["part_label"] for q in questions] != labels or [q["marks"] for q in questions] != [20, 30] * 5:
        raise ValueError(f"{paper['paper_id']}: expected five 20/30-mark pairs")
    source = paper["full_mark_scheme_pdf_url"].split("#", 1)[0]
    pairs = []
    for i, q in enumerate(questions):
        grid = review["grid"][i % 2]
        start, end = review["indicative"][i]
        regions = q["provenance"]["scheme_regions"]
        if (regions[0]["page"], regions[-1]["page"]) != (start, end):
            raise ValueError(f"{q['question_id']}: incorrect marking pages")
        label = q["part_label"]
        if note := review.get("notes", {}).get(label):
            q["scheme_source_note"] = note
        if conflict := review.get("conflict", {}).get(label):
            # The publisher's example answer addresses a different topic.
            # Retain the general AO grid, never present that answer as a key.
            previous = q["content"].pop("mark_scheme_image_url")
            if not any(t["content"].get("mark_scheme_image_url") == previous for t in questions):
                assets.pop(previous.rsplit("/", 1)[-1], None)
            q["provenance"].pop("scheme_regions")
            q["context"]["official_scheme_required"] = True
            q["scheme_source_note"] = conflict
            start = end = grid
        q["scheme_pdf_pages"] = dict(grid=grid, indicative=start, end=end)
        q["provenance"]["scheme_source_url"] = f"{source}#page={grid}"
        if i % 2 == 0:
            pairs.append([])
        pairs[-1].append(q["question_id"])
    paper.update(choice_groups=[pairs[:2], pairs[2:]], choice_choose=[1, 1],
                 choice_group_labels=["Section A · Choose one question", "Section B · Choose one question"],
                 choice_note="Answer both parts of each chosen question.")


def sociology(review, paper, questions):
    first = paper["paper_code"] == "1"
    ordered = questions[2:] if first else questions
    tariffs = [15, 35, 35] if first else [20, 40, 40]
    if [q["marks"] for q in ordered] != tariffs * 5:
        raise ValueError(f"{paper['paper_id']}: unexpected option tariffs")
    if first and [q["marks"] for q in questions[:2]] != [5, 15]:
        raise ValueError("Component 1 requires both introductory tasks")
    blocks = [ordered[i:i + 3] for i in range(0, 15, 3)]
    # Component 3 section A and the introductory item in component 1
    # are compulsory. Keep each option's shorter task with either essay.
    topics = review["options"] if first else ["Social inequalities", *review["options"]]
    groups, labels = [], []
    split = 2 if first else 1
    for indices in (range(split), range(split, 5)):
        group, names = [], []
        for i in indices:
            short, *essays = blocks[i]
            for essay in essays:
                option = [short, essay] if first or i else [essay]
                group.append([q["question_id"] for q in option])
                numbers = " + ".join(q["part_label"] for q in option)
                names.append(f"{topics[i]} · {numbers}")
        groups.append(group)
        labels.append(names)
    sections = "BC" if first else "AB"
    paper.update(choice_groups=groups, choice_choose=[1, 1], choice_option_labels=labels,
                 choice_group_labels=[f"Section {s} · Choose one" for s in sections],
                 choice_note="Choose an option and one of its two essays in each section. Both parts of the opening item are included."
                 if first else "Answer the compulsory inequalities question and one essay in Section A. In Section B, choose a topic and one of its two essays.")


def media(review, paper, questions):
    groups, labels = [], []
    sections = ["Television", "Magazines", "Online media"]
    for i, size in enumerate(review["groups"]):
        rows = [q for q in questions if q["section"] == "Section " + "ABC"[i]]
        options = list(dict.fromkeys(q["study_option"] for q in rows))
        if len(options) != size:
            raise ValueError("Wrong number of set-product options")
        if size == 1:
            continue  # The online comparison is compulsory in the newer editions.
        group, names = [], []
        for name in options:
            parts = [q for q in rows if q["study_option"] == name]
            if sum(q["marks"] for q in parts) != 30:
                raise ValueError(f"{name}: expected a 30-mark option")
            group.append([q["question_id"] for q in parts])
            numbers = " + ".join(q["part_label"] for q in parts)
            names.append(f"{numbers} · {name}")
        groups.append(group)
        labels.append(names)
    paper.update(choice_groups=groups, choice_choose=[1] * len(groups), choice_option_labels=labels,
                 choice_group_labels=[f"{s} · Choose one option" for s in sections[:len(groups)]],
                 choice_note="Answer the questions for your chosen products in each section." if len(groups) == 3
                 else "Question 70 is included. Choose one product from each of its two printed groups.")


def literature(review, paper, questions):
    # A has one two-part question per set text. B has two alternative
    # essays per pair of texts. Both sections are worth 60 marks.
    n = review["count"]
    first = [questions[i:i + 2] for i in range(0, n * 2, 2)]
    second = [[q] for q in questions[n * 2:]]
    if len(second) != n * 2 or any(sum(q["marks"] for q in tasks) != 60 for tasks in first + second):
        raise ValueError("Literature requires two 60-mark sections")

    def name(tasks):
        q = tasks[0]
        suffix = " (resit only)" if q.get("resit_only") else ""
        return f"{q['question_number']} · {q['study_option']}{suffix}"

    paper.update(choice_groups=[[[q["question_id"] for q in option] for option in group] for group in (first, second)],
                 choice_choose=[1, 1], choice_option_labels=[[name(option) for option in group] for group in (first, second)],
                 choice_group_labels=["Section A · Choose one set text", "Section B · Choose one comparison"],
                 choice_note="Answer both parts in Section A and one essay in Section B."
                 + (" Use clean copies of the prescribed poetry texts." if paper["paper_code"] == "1" else ""))


def apply_reviewed_sections(paper, questions, qr, mr, asset, assets):
    review = reviews().get(paper["paper_id"])
    if not review:
        return
    correct_units(review, paper, questions, qr, mr, asset, assets)
    if questions[0]["spec_code"] == "A120QS":
        religious_studies(review, paper, questions, assets)
    elif questions[0]["spec_code"] == "A200QS":
        sociology(review, paper, questions)
    elif questions[0]["spec_code"] == "A290QS" and paper["paper_code"] == "3":
        options = [[q["question_id"] for q in questions if q["question_number"] == str(n)] for n in range(1, 9)]
        labels = [f"{n} · {topic}" for n, topic in enumerate(review["options"], 1)]
        if any(sum(q["marks"] for q in questions if q["question_id"] in option) != 25 for option in options):
            raise ValueError("Psychology requires eight complete 25-mark options")
        paper.update(choice_groups=[options[:6], options[6:]], choice_choose=[3, 1],
                     choice_group_labels=["Section A · Choose three applications", "Section B · Choose one controversy"],
                     choice_option_labels=[labels[:6], labels[6:]],
                     choice_note="Answer each chosen application in full.")
    elif questions[0]["spec_code"] == "A680QS":
        media(review, paper, questions)
    elif questions[0]["spec_code"] == "A720QS":
        literature(review, paper, questions)
