"""Read each sampled reference from disk and decode every WebP with libwebp."""
import base64
import ctypes as c
from ctypes.util import find_library
from hashlib import sha256
import json
from pathlib import Path
import sys
from draw import file_hash, PIN, save_json
from ledger import DOC, sample, data
from scan import check_source


def decode(refs, output):
    check_source()
    if output.exists():
        raise FileExistsError(output)
    lib = c.CDLL(find_library('webp'))
    pixel = c.POINTER(c.c_int)
    lib.WebPDecodeRGB.argtypes = [c.c_char_p, c.c_size_t, pixel, pixel]
    lib.WebPDecodeRGB.restype = c.c_void_p
    lib.WebPFree.argtypes = [c.c_void_p]
    lib.WebPFree.restype = None
    ids = sample()
    seen, checked, failures = set(), set(), []
    digest = sha256()
    count = 0
    for line in refs.open():
        path, keys = json.loads(line)
        assets = json.loads(Path(path).read_bytes())['assets']
        for key, linked in keys.items():
            if (path,key) in seen or not linked or any(k not in ids for k in linked):
                raise ValueError('Bad reference '+path+' '+key)
            seen.add((path,key))
            checked.update(linked)
            try:
                entry = assets[key]
                raw = base64.b64decode(entry['base64'],validate=True)
                if sha256(raw).hexdigest() != entry['sha256']:
                    raise ValueError('Corrupt bytes')
                w,h = c.c_int(),c.c_int()
                ptr = lib.WebPDecodeRGB(raw,len(raw),c.byref(w),c.byref(h))
                if not ptr:
                    raise ValueError('Decode failed')
                lib.WebPFree(ptr)
                if min(w.value,h.value) <= 0:
                    raise ValueError('Invalid dimensions')
                digest.update(json.dumps([path,key,entry['sha256'],w.value,h.value]).encode()+b'\n')
                count += 1
            except (KeyError,ValueError) as exc:
                failures.append(dict(path=path,key=key,ids=linked,problem=str(exc)))
    prior = data('automation/summary.json')
    if (len(seen) != prior['assets']['referencedKeys'] or
            len(checked) != prior['assets']['distinctIdsWithAtLeastOneKeyChecked']):
        raise ValueError('Incomplete reference coverage')
    result = dict(baseline=PIN, manifestSha256=prior['manifestSha256'],
                  scope='Automated RGB decode only. No visual inspection or review credit.',
                  referencesSha256=file_hash(refs), dimensionAndAssetDigest=digest.hexdigest(),
                  sampledIdsWithKeys=len(checked), entries=len(seen), decoded=count, failures=failures)
    save_json(output,result)
    print(count,'decoded',len(failures),'failures')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Python assertions must be enabled')
    decode(*map(Path,sys.argv[1:]))
