"""Keyword-topic and area shares for the ICLR 2027 pages (spec §5.8).
Reviewer preference: share among the 5,215 targets vs. among the 33,296 submissions under review.
Year over year: share among 2027 submissions under review vs. among the 13,696 ICLR 2026 papers that went
through review (Reject + Poster + Oral). Regexes: scripts/topic_trends.py `T`, on title + ' . ' + abstract.
Output: data/iclr2027/trends.json. Usage: python3 -I scripts/iclr2027/trends.py"""
import collections
import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import AREA_KO, OUT, is_reviewed_2026, is_reviewed_2027, is_top, load_raw, ratings, text  # noqa: E402
from iclr2027.targets import check_targets  # noqa: E402
from topic_trends import T  # noqa: E402

RX = [re.compile(v, re.I) for v in T.values()]
SMALL = 20


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d * 100, 2), round((c + h) / d * 100, 2)]


def topic_counts(texts):
    return [sum(1 for t in texts if r.search(t)) for r in RX]


def _ratio(a, b):
    return round(a / b, 2) if b else None


def trend_rows(target, reviewed27, reviewed26):
    rows = []
    for topic, nt, n27, n26 in zip(T, topic_counts(target), topic_counts(reviewed27), topic_counts(reviewed26)):
        st, s27, s26 = nt / len(target) * 100, n27 / len(reviewed27) * 100, n26 / len(reviewed26) * 100
        rows.append(dict(topic=topic, n_t=nt, n_r27=n27, n_r26=n26, s_t=round(st, 2), s_r27=round(s27, 2), s_r26=round(s26, 2),
                         ci_t=wilson(nt, len(target)), lift=_ratio(st, s27), growth=_ratio(s27, s26),
                         small_lift=min(nt, n27) < SMALL, small_growth=min(n27, n26) < SMALL))
    return rows


def area_rows(target_rows, reviewed27_rows):
    ct = collections.Counter(r['primary_area'] for r in target_rows)
    c27 = collections.Counter(r['primary_area'] for r in reviewed27_rows)
    rows = []
    for area, name in AREA_KO.items():
        st, s27 = ct[area] / len(target_rows) * 100, c27[area] / len(reviewed27_rows) * 100
        rows.append(dict(area=area, name_ko=name, n_t=ct[area], n_r27=c27[area], s_t=round(st, 2), s_r27=round(s27, 2), lift=_ratio(st, s27)))
    return sorted(rows, key=lambda r: -r['n_t'])


if __name__ == '__main__':
    raw27, raw26 = load_raw(2027), load_raw(2026)
    ids = set(check_targets(raw27))
    tgt = [r for r in raw27 if r['id'] in ids]
    r27 = [r for r in raw27 if is_reviewed_2027(r)]
    r26 = [r for r in raw26 if is_reviewed_2026(r)]
    hist = collections.Counter(round(sum(ratings(r)) / len(ratings(r)) * 4) / 4 for r in r27)
    N = dict(raw=len(raw27), active=sum(r['status'] == 'Active' for r in raw27), reviewed27=len(r27), target=len(tgt),
             top=sum(map(is_top, tgt)), reviewed26=len(r26))
    topics = trend_rows([text(r) for r in tgt], [text(r) for r in r27], [text(r) for r in r26])
    out = dict(N=N, score_hist={f'{k:.2f}': v for k, v in sorted(hist.items())}, topics=topics, areas=area_rows(tgt, r27))
    json.dump(out, open(OUT / 'trends.json', 'w'), ensure_ascii=False, indent=1)
    print('N', ', '.join(f'{k} {v}' for k, v in N.items()))
    for t in topics:
        if t['topic'] in ('RAG', 'Medical / clinical'):
            print(t)
