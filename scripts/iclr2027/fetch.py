"""Download the two pinned Paper Copilot snapshots (ICLR 2027 and 2026) into data/raw/.
Skips a file that is already present with the pinned SHA-256; stops if a download does not match it.
Usage: python3 -I scripts/iclr2027/fetch.py"""
import hashlib
import pathlib
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import SNAPSHOTS  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


for year, s in SNAPSHOTS.items():
    p = s['path']
    if p.exists() and sha256(p) == s['sha256']:
        print(f'{year}: ok (cached) {p}')
        continue
    p.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(s['url'], timeout=600) as r, open(p, 'wb') as f:
        for chunk in iter(lambda: r.read(1 << 20), b''):
            f.write(chunk)
    if sha256(p) != s['sha256']:
        p.unlink()
        raise SystemExit(f'{year}: SHA-256 mismatch for {s["url"]}; file removed')
    print(f'{year}: ok (downloaded) {p}')
