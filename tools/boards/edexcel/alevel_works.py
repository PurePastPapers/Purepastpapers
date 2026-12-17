"""Source-pinned translation and written responses in the Pearson language papers."""
import hashlib
import json
from pathlib import Path

REVIEWS = json.loads(Path(__file__).with_name("alevel-work-reviews.json").read_text())


def reviewed_works(paper, qp_path, ms_path):
    pid = paper["paper_id"]
    review = REVIEWS["papers"].get(pid)
    if not review:
        return None
    for path, key in ((qp_path, "qp"), (ms_path, "ms")):
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != review[key]:
            raise ValueError(f"{pid}: the assessed works and grids require the reviewed {key} edition")
    code = paper["spec_code"]
    titles = REVIEWS["works"][code]
    if len(titles) != len(set(titles)) or len(titles) + 1 != len(review["regions"]):
        raise ValueError(f"{pid}: incomplete or duplicate set works")
    # The translation key also contains numbers 1–20. Use the question
    # headings in the essay section, including both (a) and (b) alternatives.
    rows, schemes = [], {}
    for n, (regions, scheme) in enumerate(review["regions"], 1):
        if not regions or not scheme:
            raise ValueError(f"{pid}: missing question or guidance for {n}")
        section = "A" if n == 1 else "B" if n <= 14 else "C"
        title = f"Translate into {paper['subject']}" if n == 1 else titles[n - 2]
        rows.append(dict(number=n, marks=20 if n == 1 else 50, regions=regions, text=title, section=section))
        schemes[n] = scheme
    paper.update(duration_minutes=160, total_marks=120)
    return rows, schemes, review


def label_work(unit, row, review):
    n, section = row["number"], row["section"]
    # The cover recommends 30 minutes for Section A. Divide the remaining
    # 130 minutes equally between the two 50-mark responses.
    unit.update(estimated_minutes=30 if n == 1 else 65, section=f"Section {section}", preview_text=row["text"])
    v = unit["provenance"]
    v.update(question_source_sha256=review["qp"], scheme_source_sha256=review["ms"])
    if n == 1:
        return
    kind = "text" if section == "B" else "film"
    unit["work"] = dict(id=f"{unit['spec_code']}-{kind}-{n:02d}", type=kind, title=row["text"])
    unit["context"]["shared_stem_html"] = (
        f"<p>Write 300–350 words in {unit['subject']}. Answer either (a) or (b).</p>"
    )
    regions = v["scheme_regions"]
    unit["scheme_pdf_pages"] = dict(grid=review["grid"], indicative=regions[0]["page"], end=regions[-1]["page"])


def select_works(paper, units):
    if len(units) != 26 or [q["marks"] for q in units] != [20] + [50] * 25:
        raise ValueError(f"{paper['paper_id']}: missing a translation or essay choice")
    paper.update(choice_groups=[[q["question_id"] for q in units[1:]]], choice_choose=[2],
                 choice_rule="two_distinct_works",
                 choice_note="Question 1 is compulsory. Choose two different literary texts, or one literary text and one film. Answer one essay on each work.")
