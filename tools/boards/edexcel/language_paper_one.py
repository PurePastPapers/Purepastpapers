"""Source-pinned reading and translation runs for Pearson A level Paper 1."""
import hashlib
import json
import re
from pathlib import Path

REVIEWS = json.loads(Path(__file__).with_name("paper1-language.json").read_text())


def apply_written_sections(paper, questions, schemes, qp, ms):
    """Separate Q9 from translation principles and Q10 from the audio transcript."""
    pid = paper["paper_id"]
    review = REVIEWS.get(pid)
    if not review:
        return False
    for path, key in ((qp, "qp_sha256"), (ms, "ms_sha256")):
        if hashlib.sha256(path.read_bytes()).hexdigest() != review[key]:
            raise ValueError(f"{pid}: different source for the reviewed written sections")
    by_number = {q["number"]: q for q in questions}
    if (paper["total_marks"] != 80 or sorted(by_number) != list(range(1, 11))
            or [by_number[n]["marks"] for n in range(5, 11)] != [4, 4, 6, 8, 8, 20]):
        raise ValueError(f"{pid}: review Paper 1 tariffs")
    # The reading text can quote a listening instruction (German, June 2024, Q9).
    # Use the printed section boundaries, never a phrase inside a passage.
    passage, bottom = review["passage"]
    for n in range(5, 11):
        q = by_number[n]
        q["section"] = "C" if n == 10 else "B"
        start = re.search(r"\b(?:Lisez|Lesen)\b" if n < 10 else r"\bTranslate\b", q["text"])
        if not start:
            raise ValueError(f"{pid} Q{n}: missing written instruction")
        q["text"] = q["text"][start.start():]
        if n == 5:
            q["regions"] = [r for r in q["regions"] if r["page"] >= 8]
        if str(n) in review.get("prompt_ends", {}):
            # Keep the reviewed edge above a neighbouring total or footer.
            q["regions"][-1]["bbox"][3] = review["prompt_ends"][str(n)]
        if n == 10:
            q["regions"] = [{"page": passage, "bbox": [.08, .045, .92, bottom]}]
        # Pearson recommends 50 minutes for 30 reading marks, 20 for translation.
        q["minutes"] = round(q["marks"] * 50 / 30) if n < 10 else 20

    last, limit = review["reading_end"]
    schemes[9] = [r for r in schemes[9] if r["page"] <= last]
    if schemes[9][-1]["page"] != last:
        raise ValueError(f"{pid}: missing final reading answers")
    box = schemes[9][-1]["bbox"]
    box[3] = min(box[3], limit)
    first, top = review["scheme_start"]
    end, stop = review["scheme_end"]
    schemes[10] = [{"page": n, "bbox": [.02, top if n == first else .03, .98, stop if n == end else .97]}
                   for n in range(first, end + 1)]
    paper["practice_coverage_note"] = (
        "Practise reading (30 marks, 50 minutes) and translation into English (20 marks, 20 minutes). "
        "Section A (30 marks) needs the exam recording and is available in the full paper only."
    )
    return True


def verify_written_sections(paper, units):
    if [q["question_number"] for q in units] != ["5", "6", "7", "8", "9", "10"]:
        raise ValueError(f"{paper['paper_id']}: incomplete reading or translation section")
