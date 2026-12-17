"""OCR GCSE marking tables can contain a fraction aligned beside a question reference."""
import unittest

import fitz

from tools.boards.ocr.gcse_written import find_schemes


class OcrMarkingColumns(unittest.TestCase):
    def test_denominator_cannot_skip_three_rows(self):
        # November 2023 J560/01 scheme page 9. The denominator occupies
        # a line on its own in the answer column, directly above part (b).
        order = [('3', '(a)'), ('3', '(b)'), ('4', '(a)'), ('4', '(b)'), ('5', '')]
        units = [dict(question=q, part=label) for q, label in order]
        with fitz.open() as doc:
            page = doc.new_page(width=842, height=595)
            for y, fields in [
                (80, [(56, 'Question'), (139, 'Answer')]),
                (110, [(56, '3'), (83, '(a)'), (139, '3')]),
                (126, [(139, '5')]),
                (158, [(83, '(b)'), (139, 'Three squares')]),
                (193, [(56, '4'), (83, '(a)'), (139, '1 5 25')]),
                (237, [(83, '(b)'), (139, '49 or 64')]),
                (275, [(56, '5'), (139, '5.1')]),
            ]:
                for x, text in fields:
                    page.insert_text((x, y), text, fontsize=10)
            schemes = find_schemes(doc, units)
            self.assertEqual(list(schemes), order)
            self.assertGreater(schemes[('3', '(a)')][0]['bbox'][3], 126)
            self.assertGreater(schemes[('5', '')][0]['bbox'][1], 255)
