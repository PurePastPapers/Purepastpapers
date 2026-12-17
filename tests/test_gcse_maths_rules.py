import re
import unittest

from tools.tagging.gcse_maths_rules import RULES


class MathsKeywords(unittest.TestCase):
    def test_word_fragments_do_not_become_topics(self):
        for word, wrong in [
            ('ground', 'N15'), ('around', 'N15'), ('orange', 'S4'),
            ('rearrange', 'S4'), ('meaning', 'S4'), ('plants', 'G13'),
            ('explanation', 'G13'), ('iteration', 'R4'), ('rationalise', 'R4'),
            ('acceleration', 'R4'), ('decoration', 'R4'), ('concentration', 'R4'),
            ('separation', 'R4'), ('plane', 'G13'), ('modeled', 'S4'),
            ('cubed', 'G16'), ('Please explain', 'G13'),
        ]:
            with self.subTest(word=word):
                self.assertFalse(any(re.search(pat, word, re.I) for pat, label in RULES if label == wrong))

    def test_real_topic_phrases_still_match(self):
        for text, wanted in [
            ('Round the answer', 'N15'), ('rounded to', 'N15'), ('range', 'S4'),
            ('the mean', 'S4'), ('plan and elevation', 'G13'), ('ratios', 'R4'),
            ('iteration', 'A20'), ('rearrange', 'A5'), ('rationalise', 'N8'),
            ('frequency tree', 'P1'), ('sin x', 'G20'), ('cube', 'G16'),
        ]:
            with self.subTest(text=text):
                self.assertEqual(next((label for pat, label in RULES if re.search(pat, text, re.I)), None), wanted)
