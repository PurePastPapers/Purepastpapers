import base64
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/parts"))
import audit_answer_space as scanner


def response_image():
    image = Image.new("L", (600, 225), "white")
    draw = ImageDraw.Draw(image)
    draw.text((60, 20), "Calculate the answer.", fill="black")
    draw.text((515, 50), "(3)", fill="black")
    for y in (80, 110, 140, 170):
        for x in range(35, 565, 5):
            draw.line((x, y, x + 1, y), fill=125)
    data = io.BytesIO()
    image.save(data, format="WEBP", lossless=True)
    return data.getvalue()


class CheckpointAuditTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "root"
        self.root.mkdir()
        self.checkpoint = Path(self.temp.name) / "checkpoint"
        self.url = "assets/demo/PAPER_01/prompt.webp"
        self.image = response_image()
        self._write_pack("PAPER_01", ["Q1"])
        self._write_catalog(self.image)

    def tearDown(self):
        self.temp.cleanup()

    def _write_pack(self, paper, question_ids):
        directory = self.root / "data/packs/demo"
        directory.mkdir(parents=True, exist_ok=True)
        questions = [{
            "question_id": question_id,
            "content": {"question_image_url": f"assets/demo/{paper}/prompt.webp"},
        } for question_id in question_ids]
        (directory / f"{paper}.json").write_text(json.dumps({"questions": questions}))
        index = {"packs": [{"file": f"demo/{paper}.json", "subject_id": "DEMO"}]}
        (self.root / "data/packs/index.json").write_text(json.dumps(index))

    def _write_catalog(self, image):
        directory = self.root / "data/demo-assets"
        directory.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256(image).hexdigest()
        value = {"assets": {"prompt.webp": {
            "base64": base64.b64encode(image).decode("ascii"), "sha256": digest,
        }}}
        (directory / "PAPER_01.json").write_text(json.dumps(value))

    def _run(self, *, checkpoint=True):
        return scanner.audit(
            self.root, {"DEMO"}, set(),
            self.checkpoint if checkpoint else None,
            baseline_sha="ee69a62a2235e9424840fdebdd22c66223557203",
        )

    def test_checkpoint_resume_reuses_only_verified_complete_pack(self):
        first = self._run()
        legacy = self._run(checkpoint=False)
        self.assertEqual(first["counts"], legacy["counts"])
        self.assertEqual(first["candidates"], legacy["candidates"])
        with patch.object(scanner, "Image") as pillow, \
                patch.object(scanner, "response_bands", side_effect=AssertionError("warm rerender")):
            second = self._run()
        self.assertEqual(first["counts"], second["counts"])
        self.assertEqual(first["candidates"], second["candidates"])
        pillow.open.assert_not_called()
        record = next((self.checkpoint / "packs").glob("*.json"))
        self.assertTrue(json.loads(record.read_text())["complete"])
        revisions = json.loads((self.checkpoint / "catalogue-revisions.json").read_text())
        digest = hashlib.sha256((self.root / "data/demo-assets/PAPER_01.json").read_bytes()).hexdigest()
        self.assertIn(digest, revisions["catalogue_revisions_by_sha256"])
        self.assertEqual(first["coverage"]["baseline_sha"], "ee69a62a2235e9424840fdebdd22c66223557203")
        self.assertEqual(first["coverage"]["selected_subject_ids"], ["DEMO"])
        self.assertEqual(first["coverage"]["packs_scanned"], 1)
        self.assertEqual(first["coverage"]["packs_reused"], 0)
        self.assertEqual(second["coverage"]["packs_reused"], 1)

    def test_checkpoint_is_portable_between_equivalent_checkouts(self):
        self._run()
        other_root = Path(self.temp.name) / "other-root"
        shutil.copytree(self.root, other_root)
        result = scanner.audit(
            other_root, {"DEMO"}, set(), self.checkpoint,
            baseline_sha="ee69a62a2235e9424840fdebdd22c66223557203",
        )
        self.assertEqual(result["coverage"]["packs_reused"], 1)
        self.assertEqual(result["coverage"]["packs_scanned"], 0)

    def test_source_webp_sha_is_checked_and_change_invalidates_cached_detector_result(self):
        self._run()
        changed = response_image() + b"different source bytes"
        self._write_catalog(changed)
        with patch.object(scanner, "response_bands", wraps=scanner.response_bands) as detector:
            result = self._run()
        detector.assert_called_once()
        self.assertEqual(result["counts"]["images_checked"], 1)
        self.assertNotIn("invalid_images", result["counts"])

    def test_declared_sha_mismatch_is_invalid_and_cannot_reuse_cached_flags(self):
        self._run()
        catalog_path = self.root / "data/demo-assets/PAPER_01.json"
        catalog = json.loads(catalog_path.read_text())
        catalog["assets"]["prompt.webp"]["sha256"] = "0" * 64
        catalog_path.write_text(json.dumps(catalog))
        with patch.object(scanner, "response_bands", wraps=scanner.response_bands) as detector:
            result = self._run()
        detector.assert_not_called()
        self.assertEqual(result["counts"]["invalid_images"], 1)
        self.assertNotIn("candidate_images", result["counts"])

    def test_changed_pack_hash_invalidates_cached_result_and_merges_question_ids(self):
        self._run()
        self._write_pack("PAPER_01", ["Q1", "Q2"])
        with patch.object(scanner, "response_bands", wraps=scanner.response_bands) as detector:
            result = self._run()
        detector.assert_called_once()
        self.assertEqual(result["counts"]["candidate_units"], 2)
        self.assertEqual(result["counts"]["unique_image_references"], 1)
        self.assertEqual(result["candidates"][0]["question_ids"], ["Q1", "Q2"])

    def test_changed_catalogue_revision_invalidates_cached_result(self):
        self._run()
        catalog_path = self.root / "data/demo-assets/PAPER_01.json"
        catalog_path.write_bytes(catalog_path.read_bytes() + b" \n")
        with patch.object(scanner, "response_bands", wraps=scanner.response_bands) as detector:
            result = self._run()
        detector.assert_called_once()
        self.assertEqual(result["coverage"]["packs_scanned"], 1)
        self.assertEqual(result["coverage"]["packs_reused"], 0)

    def test_global_image_dedup_merges_ids_across_packs(self):
        self._run()
        second_path = self.root / "data/packs/demo/PAPER_02.json"
        second_path.write_text(json.dumps({"questions": [{
            "question_id": "Q2",
            "content": {"question_image_url": self.url},
        }]}))
        index_path = self.root / "data/packs/index.json"
        index = json.loads(index_path.read_text())
        index["packs"].append({"file": "demo/PAPER_02.json", "subject_id": "DEMO"})
        index_path.write_text(json.dumps(index))
        result = scanner.audit(
            self.root, {"DEMO"}, set(), self.checkpoint,
            baseline_sha="ee69a62a2235e9424840fdebdd22c66223557203",
        )
        self.assertEqual(result["counts"]["packs_selected"], 2)
        self.assertEqual(result["counts"]["images_checked"], 1)
        self.assertEqual(result["counts"]["unique_image_references"], 1)
        self.assertEqual(result["counts"]["candidate_units"], 2)
        self.assertEqual(result["candidates"][0]["question_ids"], ["Q1", "Q2"])

    def test_malformed_catalogue_fails_with_source_path(self):
        catalog_path = self.root / "data/demo-assets/PAPER_01.json"
        catalog_path.write_text("{")
        with self.assertRaisesRegex(ValueError, "data/demo-assets/PAPER_01.json"):
            self._run()

    def test_incomplete_pack_is_retried_and_checkpoint_version_is_immutable(self):
        (self.root / "data/demo-assets/PAPER_01.json").unlink()
        first = self._run()
        self.assertEqual(first["counts"]["missing_images"], 1)
        record = next((self.checkpoint / "packs").glob("*.json"))
        self.assertFalse(json.loads(record.read_text())["complete"])
        self._write_catalog(self.image)
        with patch.object(scanner, "response_bands", wraps=scanner.response_bands) as detector:
            self._run()
        detector.assert_called_once()
        header = json.loads((self.checkpoint / "checkpoint.json").read_text())
        header["detector_version"] = "different-detector"
        (self.checkpoint / "checkpoint.json").write_text(json.dumps(header))
        with self.assertRaisesRegex(ValueError, "does not match"):
            self._run()


if __name__ == "__main__":
    unittest.main()
