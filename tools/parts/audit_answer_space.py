#!/usr/bin/env python3
"""Find likely printed response lines in the question crops learners see.

This is a review queue. A dotted rule can be part of a diagram or a worksheet.
Compare each candidate with the publisher's paper before recutting. Mark schemes,
separate resources, and full-question context are outside the selected crop audit.
"""
import argparse
import base64
import binascii
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
from collections import OrderedDict
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[2]
ASSET_PATH = re.compile(r"assets/([a-z0-9_-]+)/([A-Z0-9_]+)/([A-Za-z0-9_-]+\.webp)")
CHECKPOINT_VERSION = 1
DETECTOR_VERSION = "dotted-lines-v1"


def dotted_lines(ink):
    """Return thin, wide rows of regularly spaced dots, with their x extents."""
    height, width = ink.shape
    margin = int(width * 0.04)
    body = ink[:, margin:width - margin]
    starts = body[:, 1:] & ~body[:, :-1]
    density = body.mean(axis=1)
    possible = np.flatnonzero((starts.sum(axis=1) >= 22) & (density >= 0.14) & (density <= 0.78))
    lines = []
    for y in possible:
        edges = np.flatnonzero(np.diff(np.r_[False, body[y], False]))
        left, right = edges[0], edges[-1]
        if right - left < width * 0.66:
            continue
        lengths = edges[1::2] - edges[::2]
        gaps = edges[2::2] - edges[1:-1:2]
        step = median(gaps)
        if lengths.max() > max(5, width * 0.018) or step < 1 or step > width * 0.022:
            continue
        if np.mean(np.abs(gaps - step) <= max(1, step * 0.35)) < 0.72:
            continue
        if lines and y == lines[-1][1]:
            top, _, previous_left, previous_right = lines[-1]
            lines[-1] = top, int(y + 1), min(previous_left, left + margin), max(previous_right, right + margin)
        else:
            lines.append((int(y), int(y + 1), int(left + margin), int(right + margin)))
    return [line for line in lines if line[1] - line[0] <= max(4, height * 0.007)]


def response_bands(image):
    """Return pixel bands around likely writing lines, without changing the image."""
    if image.width < 180 or image.height < 55:
        return []
    ink = np.asarray(image.convert("L")) < 218
    lines = dotted_lines(ink)
    bands = []
    lead = 0
    while lead + 2 < len(lines):
        first, second = lines[lead:lead + 2]
        spacing = second[0] - first[0]
        if not image.width * 0.018 <= spacing <= image.width * 0.16:
            lead += 1
            continue
        end = lead + 2
        while end < len(lines):
            line, previous = lines[end], lines[end - 1]
            aligned = max(abs(line[2] - first[2]), abs(line[3] - first[3])) <= image.width * 0.035
            if not aligned or abs(line[0] - previous[0] - spacing) > max(3, spacing * 0.2):
                break
            end += 1
        if end - lead < 3:
            lead += 1
            continue
        cluster = lines[lead:end]
        left, right = max(line[2] for line in cluster), min(line[3] for line in cluster)
        gaps = [ink[upper[1]:lower[0], left:right] for upper, lower in zip(cluster, cluster[1:])]
        # A graph or table can have horizontal dotted rules. Its vertical lines, marks,
        # and labels usually cross these gaps, which makes it unsafe to infer writing space.
        if left < right and all(gap.size and not gap.any() for gap in gaps):
            bands.append({
                "top": cluster[0][0], "bottom": cluster[-1][1],
                "line_count": len(cluster), "image_height": image.height,
            })
            lead = end
        else:
            lead += 1
    return bands


def _audit_legacy(root, subjects, papers):
    """Audit active indexed packs and resolve each selected image's actual asset bundle."""
    index = json.loads((root / "data/packs/index.json").read_text())
    counts = Counter()
    candidates = []
    assets = defaultdict(set)
    for entry in index["packs"]:
        if entry.get("enabled") is False or (subjects and entry.get("subject_id") not in subjects):
            continue
        if papers and Path(entry["file"]).stem not in papers:
            continue
        counts["packs_selected"] += 1
        path = root / "data/packs" / entry["file"]
        if not path.is_file():
            counts["missing_packs"] += 1
            continue
        pack = json.loads(path.read_text())
        for question in pack.get("questions", []):
            if question.get("historical_only"):
                continue
            counts["units"] += 1
            url = (question.get("content") or {}).get("question_image_url")
            if not url:
                continue
            counts["units_with_image"] += 1
            match = ASSET_PATH.fullmatch(url)
            if not match:
                counts["unsupported_image_references"] += 1
                continue
            assets[match.groups()].add(question["question_id"])
    bundle_key, bundle = None, {}
    counts["unique_image_references"] = len(assets)
    for (slug, paper, name), ids in sorted(assets.items()):
        if bundle_key != (slug, paper):
            path = root / "data" / f"{slug}-assets" / f"{paper}.json"
            bundle = json.loads(path.read_text())["assets"] if path.is_file() else {}
            bundle_key = (slug, paper)
        asset = bundle.get(name)
        if not asset:
            counts["missing_images"] += 1
            continue
        try:
            with Image.open(io.BytesIO(base64.b64decode(asset["base64"], validate=True))) as img:
                bands = response_bands(img)
        except (binascii.Error, UnidentifiedImageError, OSError):
            counts["invalid_images"] += 1
            continue
        counts["images_checked"] += 1
        if bands:
            counts["candidate_images"] += 1
            counts["candidate_units"] += len(ids)
            candidates.append({
                "image": f"assets/{slug}/{paper}/{name}", "sha256": asset.get("sha256"),
                "question_ids": sorted(ids), "bands": bands,
            })
    return {"counts": dict(counts), "candidates": candidates}


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _atomic_json(path, value):
    """Replace one JSON checkpoint file atomically on the same filesystem."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        try:
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError:
            pass
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _git_revision(root):
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


class CheckpointStore:
    """Per-pack immutable-version checkpoint records; incomplete packs never resume."""

    def __init__(self, directory, root, baseline_sha=None):
        self.directory = Path(directory)
        self.pack_directory = self.directory / "packs"
        self.header_path = self.directory / "checkpoint.json"
        self.revision_path = self.directory / "catalogue-revisions.json"
        self.root = Path(root).resolve()
        header = {
            "checkpoint_version": CHECKPOINT_VERSION,
            "detector_version": DETECTOR_VERSION,
            "baseline_sha": baseline_sha or _git_revision(self.root),
        }
        if self.header_path.exists():
            saved = json.loads(self.header_path.read_text())
            if saved != header:
                raise ValueError("Checkpoint version or baseline does not match this run.")
        else:
            _atomic_json(self.header_path, header)
        self.header = header
        self.pack_directory.mkdir(parents=True, exist_ok=True)

    def _path(self, pack_path):
        return self.pack_directory / f"{_sha256(pack_path.encode('utf-8'))}.json"

    def load(self, pack_path):
        path = self._path(pack_path)
        if not path.is_file():
            return None
        record = json.loads(path.read_text())
        if (record.get("pack_path") != pack_path
                or record.get("checkpoint_version") != CHECKPOINT_VERSION
                or record.get("detector_version") != DETECTOR_VERSION):
            return None
        return record

    def save(self, record):
        _atomic_json(self._path(record["pack_path"]), record)

    def write_revision_index(self):
        """Persist referenced catalogue revisions keyed by content digest."""
        revisions = defaultdict(set)
        packs = []
        for path in sorted(self.pack_directory.glob("*.json")):
            record = json.loads(path.read_text())
            packs.append({
                "pack_path": record.get("pack_path"),
                "subject_id": record.get("subject_id"),
                "paper_id": record.get("paper_id"),
                "pack_sha256": record.get("pack_sha256"),
                "complete": bool(record.get("complete")),
                "status": record.get("status"),
            })
            for catalog, digest in (record.get("catalog_digests") or {}).items():
                if digest:
                    revisions[digest].add(catalog)
        _atomic_json(self.revision_path, {
            "checkpoint_version": CHECKPOINT_VERSION,
            "detector_version": DETECTOR_VERSION,
            "packs": sorted(packs, key=lambda item: item["pack_path"] or ""),
            "catalogue_revisions_by_sha256": {
                digest: sorted(paths) for digest, paths in sorted(revisions.items())
            },
        })


MAX_DECODED_CATALOGS = 2


def _read_catalog_digest(root, path, cache):
    """Read only the catalogue bytes needed to validate a warm checkpoint."""
    if path not in cache:
        file_path = root / path
        if not file_path.is_file():
            cache[path] = None
        else:
            raw = file_path.read_bytes()
            cache[path] = _sha256(raw)
    return cache[path]


def _read_catalog(root, path, cache):
    """Decode a bounded number of source catalogues during a cold scan."""
    if path in cache:
        cache.move_to_end(path)
        return cache[path]
    file_path = root / path
    if not file_path.is_file():
        value = (None, None)
    else:
        raw = file_path.read_bytes()
        digest = _sha256(raw)
        try:
            value = (digest, json.loads(raw))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid asset catalogue JSON at {path}: {exc}") from exc
    cache[path] = value
    while len(cache) > MAX_DECODED_CATALOGS:
        cache.popitem(last=False)
    return value


def _reusable_record(prior, pack_path, pack_sha, pack_refs, catalog_digests):
    """Validate a complete pack and every referenced WebP digest without decoding assets."""
    if not (prior and prior.get("complete") is True and prior.get("pack_path") == pack_path
            and prior.get("pack_sha256") == pack_sha
            and prior.get("catalog_digests") == catalog_digests
            and set(prior.get("images", {})) == set(pack_refs)):
        return False
    for url in pack_refs:
        image = prior["images"].get(url) or {}
        slug, paper, _ = ASSET_PATH.fullmatch(url).groups()
        catalog_path = f"data/{slug}-assets/{paper}.json"
        digest = catalog_digests.get(catalog_path)
        source_sha = image.get("sha256")
        if not (digest and image.get("catalog_sha256") == digest
                and source_sha and image.get("declared_sha256") == source_sha
                and len(source_sha) == 64 and isinstance(image.get("bands"), list)):
            return False
    return True


def _audit_checkpointed(root, subjects, papers, checkpoint_directory, baseline_sha=None):
    root = Path(root)
    store = CheckpointStore(checkpoint_directory, root, baseline_sha)
    index_bytes = (root / "data/packs/index.json").read_bytes()
    try:
        index = json.loads(index_bytes)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid pack index JSON at data/packs/index.json: {exc}") from exc
    counts = Counter()
    all_refs = defaultdict(set)
    catalog_digest_cache = {}
    catalog_cache = OrderedDict()
    image_cache = {}
    packs_scanned = 0
    packs_reused = 0
    packs_complete = 0
    selected_pack_paths = []
    for entry in index["packs"]:
        if entry.get("enabled") is False or (subjects and entry.get("subject_id") not in subjects):
            continue
        if papers and Path(entry["file"]).stem not in papers:
            continue
        counts["packs_selected"] += 1
        pack_path = f"data/packs/{entry['file']}"
        selected_pack_paths.append(pack_path)
        source_path = root / pack_path
        if not source_path.is_file():
            counts["missing_packs"] += 1
            store.save({
                "checkpoint_version": CHECKPOINT_VERSION,
                "detector_version": DETECTOR_VERSION,
                "pack_path": pack_path, "pack_sha256": None,
                "catalog_digests": {}, "images": {},
                "subject_id": entry.get("subject_id"), "paper_id": Path(entry["file"]).stem,
                "complete": False, "status": "missing_pack",
            })
            continue
        pack_bytes = source_path.read_bytes()
        pack_sha = _sha256(pack_bytes)
        try:
            pack = json.loads(pack_bytes)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid pack JSON at {pack_path}: {exc}") from exc
        pack_refs = defaultdict(set)
        unsupported = False
        for question in pack.get("questions", []):
            if question.get("historical_only"):
                continue
            counts["units"] += 1
            url = (question.get("content") or {}).get("question_image_url")
            if not url:
                continue
            counts["units_with_image"] += 1
            match = ASSET_PATH.fullmatch(url)
            if not match:
                counts["unsupported_image_references"] += 1
                unsupported = True
                continue
            pack_refs[url].add(question["question_id"])
            all_refs[url].add(question["question_id"])
        prior = store.load(pack_path)
        catalog_paths = sorted({
            f"data/{match.group(1)}-assets/{match.group(2)}.json"
            for url in pack_refs for match in [ASSET_PATH.fullmatch(url)]
        })
        catalog_digests = {
            path: _read_catalog_digest(root, path, catalog_digest_cache)
            for path in catalog_paths
        }
        if not unsupported and _reusable_record(prior, pack_path, pack_sha, pack_refs, catalog_digests):
            packs_reused += 1
            packs_complete += 1
            for url, image in prior["images"].items():
                image_cache[url] = {
                    "status": "valid", "bands": image["bands"],
                    "sha256": image["sha256"],
                    "declared_sha256": image["declared_sha256"],
                    "catalog_sha256": image["catalog_sha256"],
                }
            continue

        packs_scanned += 1
        image_records = {}
        complete = not unsupported
        for url in sorted(pack_refs):
            slug, paper, name = ASSET_PATH.fullmatch(url).groups()
            catalog_path = f"data/{slug}-assets/{paper}.json"
            catalog_digest, catalog = _read_catalog(root, catalog_path, catalog_cache)
            if catalog_digest != catalog_digests.get(catalog_path):
                raise ValueError(f"Asset catalogue changed during scan: {catalog_path}")
            if not catalog:
                complete = False
                image_cache[url] = {"status": "missing", "bands": None, "sha256": None}
                continue
            asset = (catalog.get("assets") or {}).get(name)
            if not asset:
                complete = False
                image_cache[url] = {"status": "missing", "bands": None, "sha256": None}
                continue
            if (url in image_cache
                    and image_cache[url].get("catalog_sha256") == catalog_digest
                    and image_cache[url].get("status") in ("valid", "invalid")):
                cached_result = image_cache[url]
                if cached_result["status"] == "valid":
                    image_records[url] = {
                        "sha256": cached_result["sha256"],
                        "declared_sha256": cached_result["declared_sha256"],
                        "catalog_sha256": catalog_digest, "bands": cached_result["bands"],
                    }
                else:
                    complete = False
                continue
            try:
                raw = base64.b64decode(asset["base64"], validate=True)
                actual_sha = _sha256(raw)
                declared_sha = asset.get("sha256")
                if not declared_sha or actual_sha != declared_sha:
                    raise ValueError("source asset digest mismatch")
                with Image.open(io.BytesIO(raw)) as img:
                    if img.format != "WEBP":
                        raise UnidentifiedImageError("source image is not WebP")
                    img.verify()
                with Image.open(io.BytesIO(raw)) as img:
                    bands = response_bands(img)
                image_cache[url] = {
                    "status": "valid", "bands": bands,
                    "sha256": actual_sha, "declared_sha256": declared_sha,
                    "catalog_sha256": catalog_digest,
                }
                image_records[url] = {
                    "sha256": actual_sha, "declared_sha256": declared_sha,
                    "catalog_sha256": catalog_digest, "bands": bands,
                }
            except (binascii.Error, UnidentifiedImageError, OSError, KeyError, ValueError):
                complete = False
                image_cache[url] = {"status": "invalid", "bands": None, "sha256": None}
        store.save({
            "checkpoint_version": CHECKPOINT_VERSION,
            "detector_version": DETECTOR_VERSION,
            "pack_path": pack_path, "pack_sha256": pack_sha,
            "subject_id": entry.get("subject_id"), "paper_id": Path(entry["file"]).stem,
            "catalog_digests": catalog_digests,
            "catalogue_revisions_by_sha256": {
                digest: sorted(path for path, value in catalog_digests.items() if value == digest)
                for digest in sorted(set(value for value in catalog_digests.values() if value))
            },
            "images": image_records, "complete": complete,
            "status": "complete" if complete else "incomplete",
        })
        packs_complete += int(complete)
    # Build legacy-compatible aggregate counts and candidates from globally deduplicated refs.
    counts["unique_image_references"] = len(all_refs)
    candidates = []
    for url in sorted(all_refs):
        result = image_cache.get(url, {"status": "missing", "bands": None, "sha256": None})
        if result["status"] == "missing":
            counts["missing_images"] += 1
            continue
        if result["status"] == "invalid":
            counts["invalid_images"] += 1
            continue
        counts["images_checked"] += 1
        if result["bands"]:
            counts["candidate_images"] += 1
            counts["candidate_units"] += len(all_refs[url])
            candidates.append({
                "image": url, "sha256": result.get("declared_sha256"),
                "question_ids": sorted(all_refs[url]), "bands": result["bands"],
            })
    store.write_revision_index()
    selected_subjects = sorted({
        entry.get("subject_id") for entry in index["packs"]
        if entry.get("enabled") is not False
        and (not subjects or entry.get("subject_id") in subjects)
        and (not papers or Path(entry["file"]).stem in papers)
        and entry.get("subject_id")
    })
    return {
        "counts": dict(counts), "candidates": candidates,
        "coverage": {
            "baseline_sha": store.header.get("baseline_sha"),
            "pack_index_sha256": _sha256(index_bytes),
            "indexed_packs_total": len(index["packs"]),
            "selected_subject_ids": selected_subjects,
            "subject_filter": sorted(subjects) if subjects else None,
            "paper_filter": sorted(papers) if papers else None,
            "selected_pack_paths": sorted(selected_pack_paths),
            "packs_scanned": packs_scanned,
            "packs_reused": packs_reused,
            "packs_complete": packs_complete,
        },
    }


def audit(root, subjects, papers, checkpoint=None, baseline_sha=None):
    """Keep the original audit behavior unless a durable checkpoint is requested."""
    if checkpoint is None:
        return _audit_legacy(root, subjects, papers)
    return _audit_checkpointed(root, subjects, papers, checkpoint, baseline_sha)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--subject", action="append", help="Only inspect this subject ID")
    parser.add_argument("--paper", action="append", help="Only inspect this paper ID")
    parser.add_argument("--report", type=Path, help="Write candidate details to this JSON file")
    parser.add_argument("--checkpoint", type=Path, help="Resume from a verified per-pack checkpoint directory")
    parser.add_argument("--baseline-sha", help="Immutable source-data revision recorded in the checkpoint")
    args = parser.parse_args()
    result = audit(args.root, set(args.subject or []), set(args.paper or []), args.checkpoint, args.baseline_sha)
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
