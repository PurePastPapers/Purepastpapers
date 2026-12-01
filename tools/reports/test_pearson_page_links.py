"""Regression cases from identified Pearson report layouts."""
import unittest

from pearson_page_links import explicit_heading, parse_targets, target_parts


class PearsonHeadings(unittest.TestCase):
    def test_romans_in_printed_range_cover_each_sibling(self):
        self.assertEqual(parse_targets('Question 4 (a)(ii–iv)'), [
            {'q': '4', 'part': '(a)(ii)'},
            {'q': '4', 'part': '(a)(iii)'},
            {'q': '4', 'part': '(a)(iv)'},
        ])

    def test_literature_number_words(self):
        line = {'text': 'Questions Thirteen and Fourteen', 'bold': True, 'paragraph_start': True}
        self.assertEqual(explicit_heading(line)[1], [{'q': '13', 'part': ''}, {'q': '14', 'part': ''}])

    def test_prose_heading_can_start_in_previous_pdf_text_block(self):
        line = {'text': 'Question 4. Although many scored full marks', 'bold': False, 'paragraph_start': False}
        self.assertEqual(explicit_heading(line), ('Question 4', [{'q': '4', 'part': ''}], True))
        line['text'] = 'question 4 was also mentioned in the introduction'
        self.assertIsNone(explicit_heading(line))

    def test_tariff_part_conversion_needs_a_printed_context_review(self):
        unit = {'question_number': '7', 'part_label': '(b)', 'provenance': {'original_parts': ['(a)(ii)']}}
        self.assertEqual(target_parts([unit]), {'7': {'(a)(ii)'}})
        unit['provenance']['context_reviewed'] = 'Approved printed card'
        self.assertEqual(target_parts([unit]), {'7': {'(b)'}})
