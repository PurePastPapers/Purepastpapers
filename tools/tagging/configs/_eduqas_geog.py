"""Eduqas-only skills and paper-specific tasks. Leave other Geography boards alone."""
import json
from copy import deepcopy
from pathlib import Path

from _geog import GEOG

SECTIONS = deepcopy(GEOG)
SECTIONS[-1]["topics"][0]["points"].append(
    ("SPAG", "Spelling, punctuation, grammar and geographical terminology", r"(?!)"))
REVIEWS = Path(__file__).resolve().parents[2] / "boards/eduqas/reviewed-parts.json"
POINTS = {
    f"{pid}_{key}": correction["point"]
    for pid, paper in json.loads(REVIEWS.read_text()).items()
    for key, correction in paper["parts"].items() if correction.get("point")
}
FIXED_BASIS = "Printed task and assessment grid"


def FIXED(question):
    return POINTS.get(question["question_id"])
