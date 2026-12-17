"""One 30-mark essay, with a different set of printed options at each sitting."""
import hashlib
import json
from pathlib import Path

ESSAYS = json.loads(Path(__file__).with_name("music-essays.json").read_text())


def apply_essay(paper, questions, schemes, qp, ms):
    pid = paper["paper_id"]
    review = ESSAYS.get(pid)
    if not review:
        return None
    for path, key in ((qp, "qp_sha256"), (ms, "ms_sha256")):
        if hashlib.sha256(path.read_bytes()).hexdigest() != review[key]:
            raise ValueError(f"{pid}: recheck essay options for changed source")
    q = questions[-1]
    if (q["number"] != 6 or q["marks"] != 30 or paper["total_marks"] != 100
            or q["text"].count("Discuss ") != len(review["options"])):
        raise ValueError(f"{pid}: review Q6 marks and alternatives")
    q["regions"] = [{"page": 14, "bbox": [.06, .05, .94, review["prompt_end"]]}]
    first, last = review["scheme_first"], review["scheme_last"]
    schemes[6] = [{"page": n, "bbox": [.02, .025, .98, review["scheme_end"] if n == last else .97]}
                  for n in range(first, last + 1)]
    paper["choice_note"] = "Answer one of the printed essays in Question 6. Use the matching letter in the mark scheme."
    paper["practice_coverage_note"] = (
        "Question 6 is available for 30 marks. The other 70 marks need the exam recording."
    )
    return review["options"]
