"""Download cache for board PDFs: PPP_PDF_CACHE (default /tmp/ppp-pdf-cache), keyed by URL."""
import hashlib
import os
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(os.environ.get("PPP_PDF_CACHE", "/tmp/ppp-pdf-cache"))


def path_for(url):
    return CACHE / (hashlib.sha1(url.encode()).hexdigest()[:16] + "-" + url.rsplit("/", 1)[-1].split("?")[0])


def fetch(url, retries=3):
    path = path_for(url)
    if path.exists():
        return path.read_bytes()
    CACHE.mkdir(parents=True, exist_ok=True)
    for _ in range(retries):
        try:
            safe = urllib.parse.quote(url, safe=":/?=&%")
            data = urllib.request.urlopen(urllib.request.Request(safe, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
            path.write_bytes(data)
            return data
        except OSError:
            continue
    return None
