"""Write a reviewed booklet in the same runtime format as the existing STEM banks."""
import base64
import hashlib
import io
import json
import os
import re
import tempfile
from pathlib import Path

from PIL import Image

if __package__:
    from . import coverage_notes, official_awards, stimulus_review
else:  # legacy board builders add this directory to sys.path
    import coverage_notes
    import official_awards
    import stimulus_review

ROOT = Path(__file__).resolve().parents[3]


def write_json(path, value, *, compact=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        try:
            json.dump(value, stream, ensure_ascii=False,
                      separators=(",", ":") if compact else None, indent=None if compact else 2)
            stream.write("\n")
            stream.close()
            os.replace(stream.name, path)
        finally:
            Path(stream.name).unlink(missing_ok=True)


def write_pack(slug, paper, questions, assets, *, repo=ROOT):
    """Write one booklet's native pack and its checksum-verified WebP catalogue.

    Asset keys may be filenames or their complete runtime paths. A repeated build
    may add assets but must not reinterpret published unit identities.
    """
    repo = Path(repo)
    pid, sid = paper["paper_id"], paper["subject_id"]
    if not re.fullmatch(r"[a-z]+", slug) or not re.fullmatch(r"[A-Z0-9_]+", pid):
        raise ValueError(f"Unsupported source image path: {slug}/{pid}")
    all_ids = [q["question_id"] for q in questions]
    ids = [q["question_id"] for q in questions if not q.get("historical_only")]
    if not ids or len(set(all_ids)) != len(all_ids) or ids != paper.get("question_ids", ids):
        raise ValueError(f"{pid}: missing, duplicate or out-of-order question IDs")
    if any(q["subject_id"] != sid or q["paper_id"] != pid or q.get("marks", 0) <= 0 for q in questions):
        raise ValueError(f"{pid}: inconsistent unit")
    stimulus_review.apply(paper, questions)
    official_awards.apply(paper, questions)
    coverage_notes.apply(paper, questions)
    pack = {"pack_id": pid.lower(), "papers": [{**paper, "question_ids": ids}], "questions": questions}
    prefix = f"assets/{slug}/{pid}/"
    references = set(re.findall(re.escape(prefix) + r"([A-Za-z0-9_]+\.webp)", json.dumps(pack)))
    entries = {}
    for key, raw in sorted(assets.items()):
        name = str(key).removeprefix(prefix)
        if not re.fullmatch(r"[A-Za-z0-9_]+\.webp", name) or name in entries:
            raise ValueError(f"{pid}: invalid or duplicate asset name {name}")
        if name not in references:
            continue
        with Image.open(io.BytesIO(raw)) as im:
            if im.format != "WEBP" or im.convert("L").getextrema()[0] > 225:
                raise ValueError(f"{pid}/{name}: invalid or blank crop")
        entries[name] = {"sha256": hashlib.sha256(raw).hexdigest(),
                         "base64": base64.b64encode(raw).decode("ascii")}
    if references != entries.keys():
        raise ValueError(f"{pid}: missing source crops {sorted(references - entries.keys())}")
    target = repo / "data" / "packs" / slug / f"{pid}.json"
    if target.exists():
        previous = json.loads(target.read_text())["questions"]
        current = {q["question_id"]: q for q in questions}
        for old in previous:
            new = current.get(old["question_id"])
            if not new or any(old.get(k) != new.get(k) for k in ("marks", "parent_question_id", "question_number")):
                raise ValueError(f"{pid}: changed existing unit identity {old['question_id']}")
    catalogue = {"format": "lossless-webp-catalogue-v1", "paper_id": pid, "assets": entries}
    write_json(repo / "data" / f"{slug}-assets" / f"{pid}.json", catalogue, compact=True)
    write_json(target, pack)
    return {"file": f"{slug}/{pid}.json", "subject_id": sid}
