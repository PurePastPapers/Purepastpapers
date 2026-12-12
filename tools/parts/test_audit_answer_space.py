import base64
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from audit_answer_space import audit, response_bands


def writing_lines():
    image = Image.new("L", (600, 225), "white")
    draw = ImageDraw.Draw(image)
    draw.text((60, 20), "Calculate the answer.", fill="black")
    draw.text((515, 50), "(3)", fill="black")
    for y in (80, 110, 140, 170):
        for x in range(35, 565, 5):
            draw.line((x, y, x + 1, y), fill=125)
    draw.text((420, 200), "Answer = ............", fill="black")
    return image


class AnswerSpaceAuditTest(unittest.TestCase):
    def test_reports_candidate_without_changing_prompt_or_tariff(self):
        image = writing_lines()
        before = image.tobytes()
        self.assertEqual(response_bands(image), [
            {"top": 80, "bottom": 171, "line_count": 4, "image_height": 225},
        ])
        self.assertEqual(image.tobytes(), before)

    def test_dotted_graph_grid_is_not_a_writing_candidate(self):
        image = writing_lines()
        draw = ImageDraw.Draw(image)
        for x in (35, 135, 235, 335, 435, 535):
            draw.line((x, 80, x, 170), fill=140)
        self.assertEqual(response_bands(image), [])

    def test_intervening_printed_data_is_not_a_writing_candidate(self):
        image = writing_lines()
        draw = ImageDraw.Draw(image)
        for y in (90, 120, 150):
            draw.text((100, y), "A row of the data table", fill="black")
        self.assertEqual(response_bands(image), [])

    def test_only_audits_the_selected_question_crop(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            packs = root / "data/packs/crops"
            packs.mkdir(parents=True)
            (packs.parent / "index.json").write_text(json.dumps({
                "packs": [{"file": "crops/TEST_01.json", "subject_id": "DEMO"}],
            }))
            stem = "assets/crops/TEST_01/"
            (packs / "TEST_01.json").write_text(json.dumps({
                "questions": [{
                    "question_id": "Q1",
                    "content": {"question_image_url": stem + "prompt.webp", "mark_scheme_image_url": stem + "scheme.webp"},
                    "context": {"stem_image_url": stem + "context.webp", "full_question_image_url": stem + "full.webp"},
                }],
            }))
            data = io.BytesIO()
            writing_lines().save(data, format="WEBP", lossless=True)
            assets = root / "data/crops-assets"
            assets.mkdir()
            (assets / "TEST_01.json").write_text(json.dumps({
                "assets": {name: {"base64": base64.b64encode(data.getvalue()).decode()}
                           for name in ("prompt.webp", "scheme.webp", "context.webp", "full.webp")},
            }))
            result = audit(root, {"DEMO"}, set())
            self.assertEqual(result["counts"]["images_checked"], 1)
            self.assertEqual([item["image"] for item in result["candidates"]], [stem + "prompt.webp"])

    def test_prompt_with_tariff_and_an_isolated_blank_is_kept(self):
        image = writing_lines()
        self.assertEqual(response_bands(image.crop((0, 0, 600, 100))), [])
        self.assertEqual(response_bands(image.crop((0, 176, 600, 225))), [])


if __name__ == "__main__":
    unittest.main()
