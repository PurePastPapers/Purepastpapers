"""Immutable source cache for public board downloads."""
import hashlib
import os
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def fetch_bytes(url, *, timeout=25):
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "PurePastPapers public assessment importer/1.0"})
            with urlopen(request, timeout=timeout) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code not in {408, 429, 500, 502, 503, 504} or attempt == 2:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def cache_resource(record, directory, cache):
    """Check the publisher digest before installing content, and share by SHA-256."""
    name = record["file_name"]
    if Path(name).name != name:
        raise ValueError(f"Invalid published filename: {name!r}")
    path = directory / name
    raw = path.read_bytes() if path.exists() else b""
    expected = record["publisher_sha1"]
    if not raw or hashlib.sha1(raw).hexdigest() != expected:
        raw = fetch_bytes(record["url"])
    if len(raw) != record["bytes"] or hashlib.sha1(raw).hexdigest() != expected:
        raise ValueError(f"{name}: publisher size or SHA-1 mismatch")
    if name.lower().endswith(".pdf") and not raw.startswith(b"%PDF-"):
        raise ValueError(f"{name}: not a PDF")
    if name.lower().endswith((".zip", ".xlsx", ".docx")) and not raw.startswith(b"PK"):
        raise ValueError(f"{name}: invalid ZIP container")
    digest = hashlib.sha256(raw).hexdigest()
    blob = cache / digest[:2] / digest
    blob.parent.mkdir(parents=True, exist_ok=True)
    if not blob.exists():
        with tempfile.NamedTemporaryFile(dir=blob.parent, delete=False) as temp:
            temp.write(raw)
        os.replace(temp.name, blob)
    if not path.exists() or path.read_bytes() != raw:
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as temp:
            tmp = Path(temp.name)
        try:
            tmp.unlink()
            os.link(blob, tmp)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    return dict(record, sha256=digest, local_path=str(path.resolve()))
