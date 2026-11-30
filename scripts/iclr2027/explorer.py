"""Render iclr2027/explorer.html: every ICLR 2027 high-score submission with browsable tags.
Tags: primary area (author-chosen, 21), sub-topic within the area (data/iclr2027/subtopic_labels.json, LLM-labeled),
keyword topic (regexes in scripts/topic_trends.py) and score tier. No author data is read.
Usage: python3 -I scripts/iclr2027/explorer.py"""
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import AREA_KO, CAVEAT_KO, OUT, SOURCE_KO, is_top, load_raw, ratings, script_json, text  # noqa: E402
from iclr2027.targets import check_targets  # noqa: E402
from topic_trends import T  # noqa: E402

TEMPLATE = pathlib.Path(__file__).with_name('explorer_template.html')
CODE = {area: f'{k:02d}' for k, area in enumerate(AREA_KO)}
TRX = [re.compile(v, re.I) for v in T.values()]


def score_str(row):
    r = ratings(row)
    return '·'.join(f'{x:g}' for x in r) + f' ({sum(r) / len(r):.2f})'


def explorer_rows(ids, raw, sub):
    sub_vocab, sub_index = [], {}
    for area in AREA_KO:
        for name in sub['vocab'].get(area, []):
            sub_index[(area, name)] = len(sub_vocab); sub_vocab.append([CODE[area], name])
    rows = []
    for i in ids:
        x = raw[i]; area = x['primary_area']
        ab = ' '.join(x['abstract'].split())
        rows.append([i, ' '.join(x['title'].replace('$', '').split()), '', ab[:420] + ('…' if len(ab) > 420 else ''),
                     0 if is_top(x) else 1, 0, CODE[area], [sub_index[(area, t)] for t in sub['labels'][i]],
                     [k for k, r in enumerate(TRX) if r.search(text(x))], [], [], score_str(x)])
    return dict(rows=rows, areas={CODE[a]: n for a, n in AREA_KO.items()}, subs=sub_vocab, topics=list(T), cats=[],
                fmts=['최고 점수 (평균 3.5+)', '전원 3점 이상'], trks=['ICLR 2027'], benches=[],
                source=SOURCE_KO, caveat=CAVEAT_KO)


def render_page(data):
    return TEMPLATE.read_text().replace('/*DATA*/null', script_json(data))


if __name__ == '__main__':
    raw_rows = load_raw(2027)
    ids = check_targets(raw_rows)
    raw = {r['id']: r for r in raw_rows}
    data = explorer_rows(ids, raw, json.load(open(OUT / 'subtopic_labels.json')))
    out = pathlib.Path('iclr2027') / 'explorer.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(render_page(data))
    print(f'{out} {len(data["rows"])} papers, {len(data["subs"])} sub-topics, {len(data["topics"])} keyword topics, {os.path.getsize(out) // 1024} KB')
