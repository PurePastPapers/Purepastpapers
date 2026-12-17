"""A direct reimport must keep reviewed groupings and the IDs of earlier attempts."""
import json
from pathlib import Path
import unittest

from tools.boards.l3 import build


class VocationalReimportTest(unittest.TestCase):
    def setUp(self):
        self.slug = 'btecappsci'
        self.pid = 'BTEC_APPSCI_2022_JUNE_U1B'
        path = Path(__file__).resolve().parents[1] / 'data/packs' / self.slug / (self.pid + '.json')
        pack = json.loads(path.read_bytes())
        self.paper = pack['papers'][0]
        self.cards = pack['questions']
        self.raw = [q for q in self.cards if '_P' in q['question_id'][len(self.pid):]]
        self.assertEqual(len(self.raw), 14)

    def test_whole_questions_and_old_attempts_both_survive(self):
        result = build.reviewed_layout(self.slug, self.paper, self.raw, True)
        self.assertEqual(result['questions'], self.cards)
        self.assertEqual(result['paper']['question_ids'], [q['question_id'] for q in self.cards if not q.get('historical_only')])
        for q in self.cards:
            for key in ('question_image_url', 'mark_scheme_image_url'):
                self.assertTrue(result['assets'][q['content'][key].split('/')[-1]])

    def test_detects_edition_or_part_drift(self):
        self.raw[0]['marks'] += 1
        with self.assertRaisesRegex(ValueError, 'tariff'):
            build.reviewed_layout(self.slug, self.paper, self.raw, False)
        self.raw[0]['marks'] -= 1
        self.raw[0]['provenance']['mark_scheme_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'source'):
            build.reviewed_layout(self.slug, self.paper, self.raw, False)
