"""Validate catalogue entries from inventory.mjs using the system libwebp."""
import base64
import ctypes
import hashlib
import json
import sys
from collections import Counter
from ctypes.util import find_library
from pathlib import Path


def check(entry):
    data = base64.b64decode(entry['base64'], validate=True)
    if hashlib.sha256(data).hexdigest() != entry['sha256']:
        raise ValueError('checksum mismatch')
    if data[:4] != b'RIFF' or data[8:12] != b'WEBP' or int.from_bytes(data[4:8], 'little') + 8 != len(data):
        raise ValueError('incomplete WebP container')
    width, height = ctypes.c_int(), ctypes.c_int()
    if not probe(data, len(data), ctypes.byref(width), ctypes.byref(height)) or min(width.value, height.value) <= 0:
        raise ValueError('invalid WebP dimensions')


if __name__ == '__main__':
    lib = find_library('webp')
    if not lib:
        sys.exit('Install libwebp to read the image dimensions.')
    probe = ctypes.CDLL(lib).WebPGetInfo
    probe.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
    directory = Path(sys.argv[1])
    counts = Counter()
    problems, skipped, seen = [], [], set()
    with (directory / 'asset-refs.jsonl').open() as source:
        for line in source:
            filename, items = json.loads(line)
            path = Path(filename)
            if not path.is_file():
                skipped.append(filename)
                continue
            counts['catalogues'] += 1
            catalogue = json.loads(path.read_bytes())
            for key, ids in items.items():
                counts['referencedKeys'] += 1
                seen.update(ids)
                try:
                    check(catalogue['assets'][key])
                    counts['verifiedKeys'] += 1
                except (KeyError, TypeError, ValueError) as error:
                    problems.append([filename, key, ids, str(error)])
    summary = dict(counts, distinctIdsWithAtLeastOneKeyChecked=len(seen), skippedCatalogueCount=len(skipped),
                   problemCount=len(problems), pixelDecode=False)
    result = dict(summary=summary, skipped=skipped, problems=problems)
    print(summary)
    (directory / 'header-results.json').write_text(json.dumps(result, indent=2) + '\n')
    sys.exit(1 if skipped or problems else 0)
