"""Fail closed if a new OCR extraction invalidates a reviewed row."""
import copy
import json
import unittest
from pathlib import Path

from tools.boards.ocr.science_reviews import LAYOUT, apply_layout


class ScienceReviewTest(unittest.TestCase):
    def setUp(self):
        self.pid = 'OCR_J247_2018_JUNE_01'
        pack = json.loads((Path(__file__).resolve().parents[1] / 'data' / 'packs' /
                           'ocrgcsebioa' / (self.pid + '.json')).read_text())
        self.result = dict(paper=pack['papers'][0], questions=pack['questions'], assets={})

    def test_regions_are_repeatable(self):
        expected = copy.deepcopy(self.result)
        key = next(iter(LAYOUT[self.pid]['grids']))
        question = next(q for q in self.result['questions'] if q['question_id'] == f'{self.pid}_{key}')
        question['provenance']['scheme_regions'] = []
        apply_layout(self.result)
        self.assertEqual(self.result, expected)

    def test_changes_to_tariff_order_or_source_need_rechecking(self):
        for edit in ('marks', 'order', 'question_paper_sha256', 'mark_scheme_sha256'):
            with self.subTest(edit=edit):
                result = copy.deepcopy(self.result)
                questions = result['questions']
                if edit == 'marks':
                    questions[-1][edit] += 1
                elif edit == 'order':
                    questions.reverse()
                else:
                    questions[-1]['provenance'][edit] = '0' * 64
                original = copy.deepcopy(result)
                with self.assertRaisesRegex(ValueError, 'OCR'):
                    apply_layout(result)
                self.assertEqual(result, original)
