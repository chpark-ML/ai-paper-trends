"""Select the target papers (every reviewer rated 3 or higher) from the pinned 2027 snapshot.
Writes data/iclr2027/targets.json once; later runs only compare against it.
Usage: python3 -I scripts/iclr2027/targets.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import OUT, SNAPSHOTS, is_target, is_top, load_raw  # noqa: E402

TARGETS = OUT / 'targets.json'


def target_ids(rows):
    return sorted(r['id'] for r in rows if is_target(r))


def check_targets(rows):
    """The committed target list is the source of truth; stop if the snapshot no longer yields it."""
    want = json.load(open(TARGETS))['ids']
    got = target_ids(rows)
    if got != want:
        a, b = set(want), set(got)
        raise SystemExit(f'target ids differ from {TARGETS}: {len(b - a)} new, {len(a - b)} missing '
                         f'({len(got)} vs {len(want)}); is the raw snapshot the pinned one?')
    return want


if __name__ == '__main__':
    rows = load_raw(2027)
    if TARGETS.exists():
        ids = check_targets(rows)
    else:
        ids = target_ids(rows)
        OUT.mkdir(parents=True, exist_ok=True)
        json.dump(dict(sha256=SNAPSHOTS[2027]['sha256'], ids=ids), open(TARGETS, 'w'), indent=0)
    print(f'{len(ids)} targets ({sum(map(is_top, rows))} top)')
