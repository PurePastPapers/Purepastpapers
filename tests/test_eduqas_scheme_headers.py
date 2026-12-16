"""Keep the assessment objective grid out of written answers."""
import unittest
from unittest.mock import patch

from tools.boards.eduqas import bank


class EduqasSchemeTest(unittest.TestCase):
    def test_objective_grid_before_numbered_answers(self):
        rows = [{"text": s, "x0": 72, "page": 5} for s in (
            "Question 2 ✓ ✓", "Question 3 ✓ ✓", "Question 4 ✓ ✓",
            "1. (a) Explore", "Level 1", "(b) Explain", "Level 2",
            "2. Discuss", "3. How", "4. Identify",
        )]
        units = [dict(q=q, part=part, sub=None, label=q + (f"({part})" if part else ""))
                 for q, part in (("1", "a"), ("1", "b"), ("2", None), ("3", None), ("4", None))]
        with patch.object(bank.pdfplumber, "open"), patch.object(bank, "lines", return_value=rows), \
                patch.object(bank, "regions", side_effect=lambda rs, _: [row["text"] for row in rs]):
            results = bank.schemes("example.pdf", units)
        self.assertEqual(results["1(a)"], (["1. (a) Explore", "Level 1"], "part"))
        self.assertEqual(results["1(b)"], (["(b) Explain", "Level 2"], "part"))
        self.assertEqual(results["2"], (["2. Discuss"], "part"))

    def test_dotted_question_prefix(self):
        rows = [{"text": s, "x0": 72, "page": 5} for s in (
            "Q.1 (a) (i) Tick three", "Grid A", "Q.1 (a) (ii) Study Fig 1.1", "Grid B",
        )]
        units = [dict(q="1", part="a", sub=roman, label=f"1(a)({roman})") for roman in ("i", "ii")]
        with patch.object(bank.pdfplumber, "open"), patch.object(bank, "lines", return_value=rows), \
                patch.object(bank, "regions", side_effect=lambda rs, _: [row["text"] for row in rs]):
            results = bank.schemes("example.pdf", units)
        self.assertEqual(results["1(a)(i)"][0][-1], "Grid A")
        self.assertEqual(results["1(a)(ii)"][0][-1], "Grid B")

    def test_two_unseen_sections_have_different_totals(self):
        from tools.boards.eduqas.catalogue import cover_total
        cover = ("Answer one question in Section A and one question in Section B. "
                 "Section A carries 50 marks and Section B carries 30 marks.")
        self.assertEqual(cover_total(cover, ""), 80)
        self.assertEqual(cover_total("Answer two questions. Each question carries 50 marks.", ""), 100)
