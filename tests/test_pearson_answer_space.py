"""Exercise the read-only answer-space verifier without any publisher PDF fixtures."""

import base64
import hashlib
import io
import unittest

import fitz
import numpy as np
from PIL import Image
import pypdfium2

from tools.parts.prove_pearson_answer_space import ELIGIBLE, Hold, check_crop


class PearsonWritingSpaceTest(unittest.TestCase):
    def check_fixture(self, task='Describe two changes.', draw_rule=False, marks=3):
        with fitz.open() as document:
            page = document.new_page(width=600, height=800)
            page.insert_text((50, 65), task, fontsize=11)
            page.insert_text((520, 95), '(3)', fontsize=10, color=(.55, .55, .55))
            for baseline in (130, 158, 186):
                page.insert_text((50, baseline), '.' * 130, fontsize=10)
            page.insert_text((425, 228), 'Total for Question 1 = 5 marks', fontsize=9)
            if draw_rule:
                page.draw_line((60, 144), (550, 144), width=.3, color=(.65, .65, .65))
            with pypdfium2.PdfDocument(document.tobytes()) as pdf:
                raster = pdf[0].render(scale=1.6).to_pil().convert('RGB')
            output = io.BytesIO()
            raster.save(output, format='WEBP', lossless=True)
            raw = output.getvalue()
            digest = hashlib.sha256(raw).hexdigest()
            result, preview = check_crop(
                {'marks': marks, 'provenance': {'source_regions': [{'page': 1, 'bbox': [0, 0, 1, 1]}]}},
                {'sha256': digest, 'base64': base64.b64encode(raw).decode()},
                {'sha256': digest, 'bands': [{'top': 204, 'bottom': 299, 'line_count': 3}]},
                page, raster,
            )
            return raster, result, preview

    def test_removes_only_working_rows_and_keeps_the_faint_tariff(self):
        original, result, preview = self.check_fixture()
        self.assertEqual(result['detected_lines'], 3)
        self.assertLess(preview.height, original.height)
        y = 0
        pixels = np.asarray(preview)
        for index, (start, end) in enumerate(result['rows']):
            height = end - start
            self.assertTrue(np.array_equal(pixels[y:y + height], np.asarray(original)[start:end]))
            y += height
            if index < len(result['rows']) - 1:
                self.assertTrue((pixels[y:y + 12] == 255).all())
                y += 12
        self.assertEqual(preview.height, y)
        self.assertLessEqual(result['tariff_pixel_bounds'][3], result['rows'][0][1])

    def test_holds_a_worksheet_instruction(self):
        with self.assertRaisesRegex(Hold, 'worksheet'):
            self.check_fixture(task='Draw a diagram in the space.')

    def test_holds_a_vector_running_through_the_writing_band(self):
        with self.assertRaisesRegex(Hold, 'graphics'):
            self.check_fixture(draw_rule=True)

    def test_holds_a_mismatched_tariff(self):
        with self.assertRaisesRegex(Hold, 'tariff'):
            self.check_fixture(marks=4)

    def test_scope_excludes_physics_and_alevel_biology_a(self):
        self.assertIsNotNone(ELIGIBLE.fullmatch('gcsebio/EDX_1BI0_2020_NOVEMBER_1H'))
        self.assertIsNone(ELIGIBLE.fullmatch('gcsebio/EDX_9BN0_2024_JUNE_02'))
        self.assertIsNone(ELIGIBLE.fullmatch('gcsephys/EDX_1PH0_2024_JUNE_1H'))


if __name__ == '__main__':
    unittest.main()
