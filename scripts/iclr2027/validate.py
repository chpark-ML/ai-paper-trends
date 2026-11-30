"""Validate LLM labeling output for the ICLR 2027 pages and merge it into data/iclr2027/.
Usage: python3 -I scripts/iclr2027/validate.py subtopics|interest|top|tree <medical_llm|rag|opsd>
Inputs come from data/raw/iclr2027_work/ (written by workfiles.py and the labeling subagents).
Exits 1 and prints every error when a check fails; writes nothing in that case."""
import collections
import glob
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import OUT, WORK  # noqa: E402

# same keys and wording as scripts/build.py CATS / SUBS (the NeurIPS 2026 labels)
CATS = ['medical_qa', 'medical_rag', 'medical_agent', 'medical_llm', 'rag']
CAT_NAME = {'medical_qa': 'Medical QA', 'medical_rag': 'Medical RAG', 'medical_agent': 'Medical Agent',
            'medical_llm': 'Medical LLM / VLM', 'rag': 'RAG'}
RAG_SUB = ['agentic-search', 'method', 'graph-rag', 'multimodal-rag', 'robustness-security', 'benchmark-eval', 'efficiency', 'other']
RAG_SUB_NAME = {'agentic-search': 'Agentic search / Deep research', 'method': 'RAG 방법론', 'graph-rag': 'GraphRAG / KG',
                'multimodal-rag': 'Multimodal RAG', 'robustness-security': '강건성·보안·프라이버시', 'benchmark-eval': '벤치마크·평가',
                'efficiency': '효율 (KV cache·압축·지연)', 'other': '기타 (비텍스트 생성 등)'}
OPD_TYPES = ['on-policy', 'self', 'both']
OPD_NAME = {'on-policy': 'On-policy distillation (외부 교사)', 'both': 'On-policy self-distillation', 'self': 'Self-distillation'}
KEYS = ['medical_llm', 'rag', 'opsd']


def validate_subtopics(vocab, labels, area_of):
    errs = []
    for area, words in vocab.items():
        if 'Other' not in words:
            errs.append(f'vocab of {area!r} has no "Other"')
    for i in sorted(set(area_of) - set(labels)):
        errs.append(f'{i}: no sub-topic')
    for i in sorted(set(labels) - set(area_of)):
        errs.append(f'{i}: not a target paper')
    for i, tags in labels.items():
        if i not in area_of:
            continue
        if not 1 <= len(tags) <= 2:
            errs.append(f'{i}: {len(tags)} tags (need 1-2)')
        for t in tags:
            if t not in vocab.get(area_of[i], []):
                errs.append(f'{i}: tag {t!r} not in the vocab of {area_of[i]!r}')
    return errs


def validate_interest(recs, candidate_ids):
    errs = []
    seen = collections.Counter(r.get('id') for r in recs)
    for i in sorted(candidate_ids - set(seen)):
        errs.append(f'{i}: candidate not judged')
    for i, n in seen.items():
        if n > 1:
            errs.append(f'{i}: judged {n} times')
        if i not in candidate_ids:
            errs.append(f'{i}: not a candidate')
    for r in recs:
        i, cats = r.get('id'), r.get('cats') or []
        for c in cats:
            if c not in CATS:
                errs.append(f'{i}: unknown category {c!r}')
        if 'rag' in cats and r.get('rag_sub') not in RAG_SUB:
            errs.append(f'{i}: rag needs rag_sub in {RAG_SUB}, got {r.get("rag_sub")!r}')
        if 'rag' not in cats and r.get('rag_sub') is not None:
            errs.append(f'{i}: rag_sub {r.get("rag_sub")!r} without the rag category')
        if r.get('opd_type') not in (None, *OPD_TYPES):
            errs.append(f'{i}: opd_type {r.get("opd_type")!r} not in {OPD_TYPES}')
        if r.get('opd_type') and not (r.get('opd_setting') or '').strip():
            errs.append(f'{i}: opd_type without opd_setting')
        if (cats or r.get('opd_type')) and not (r.get('summary_ko') or '').strip():
            errs.append(f'{i}: positive judgment without summary_ko')
    return errs


def members(recs, key):
    test = {'medical_llm': lambda r: any(c.startswith('medical_') for c in r['cats']),
            'rag': lambda r: 'rag' in r['cats'], 'opsd': lambda r: bool(r.get('opd_type'))}[key]
    return sorted(r['id'] for r in recs if test(r))


def validate_summaries(recs, ids):
    errs = []
    seen = collections.Counter(r.get('id') for r in recs)
    for i in sorted(ids):
        if seen[i] != 1:
            errs.append(f'{i}: {seen[i]} summaries (need 1)')
    for r in recs:
        if r.get('id') not in ids:
            errs.append(f'{r.get("id")}: not expected')
        elif not (r.get('summary_ko') or '').strip():
            errs.append(f'{r.get("id")}: empty summary_ko')
    return errs


def validate_tree(tree, ids):
    errs = [f'tree: missing key {k!r}' for k in ('summary_ko', 'insight_ko', 'branches', 'unplaced') if k not in tree]
    placed = []
    for bi, b in enumerate(tree.get('branches', []), 1):
        errs += [f'branch {bi}: missing key {k!r}' for k in ('name_ko', 'shift_ko', 'problem_ko', 'subs') if not b.get(k)]
        for si, s in enumerate(b.get('subs', []), 1):
            errs += [f'branch {bi}.{si}: missing key {k!r}' for k in ('name_ko', 'desc_ko', 'papers') if not s.get(k)]
            placed += s.get('papers', [])
    for u in tree.get('unplaced', []):
        placed.append(u.get('id'))
        if not (u.get('reason') or '').strip():
            errs.append(f'{u.get("id")}: unplaced without reason')
    c = collections.Counter(placed)
    errs += [f'{i}: not in this topic' for i in sorted(set(c) - ids, key=str)]
    errs += [f'{i}: placed {n} times' for i, n in c.items() if n > 1]
    errs += [f'{i}: not placed' for i in sorted(ids - set(c))]
    return errs


def _jsonl(paths):
    out = []
    for p in paths:
        for line in open(p):
            if line.strip():
                out.append(json.loads(line))
    return out


def _finish(errs, path, obj, summary):
    if errs:
        print('\n'.join(errs[:200]))
        raise SystemExit(f'{len(errs)} errors; nothing written')
    json.dump(obj, open(path, 'w'), ensure_ascii=False, indent=1)
    print(summary)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ''
    if cmd == 'subtopics':
        areas = json.load(open(WORK / 'subtopics' / 'areas.json'))   # slug -> primary_area
        vocab, labels, area_of = {}, {}, {}
        for slug, area in areas.items():
            d = WORK / 'subtopics' / slug
            vocab[area] = json.load(open(d / 'vocab.json'))['subtopics']
            for line in open(d / 'input.tsv'):
                area_of[line.split('\t', 1)[0]] = area
            for line in open(d / 'tags.tsv'):
                if line.strip():
                    i, tags = line.rstrip('\n').split('\t')
                    labels[i] = [t.strip() for t in tags.split(';') if t.strip()]
        _finish(validate_subtopics(vocab, labels, area_of), OUT / 'subtopic_labels.json', dict(vocab=vocab, labels=labels),
                f'{len(labels)} papers, {sum(map(len, vocab.values()))} sub-topics in {len(vocab)} areas')
    elif cmd == 'interest':
        cand = set(json.load(open(WORK / 'interest' / 'candidates.json')))
        first = _jsonl(sorted(glob.glob(str(WORK / 'interest' / 'out_*.jsonl'))))
        errs = [f'{i}: judged {n} times in pass 1' for i, n in collections.Counter(r['id'] for r in first).items() if n > 1]
        recs = {r['id']: r for r in first}
        recheck = WORK / 'interest' / 'recheck_out.jsonl'
        if recheck.exists():   # pass 2 overrides pass 1 for the papers it re-read
            recs.update({r['id']: r for r in _jsonl([recheck])})
        rs = sorted(recs.values(), key=lambda r: r['id'])
        errs += validate_interest(rs, cand)
        cats = collections.Counter(c for r in rs for c in r['cats'])
        _finish(errs, OUT / 'interest_labels.json', rs,
                f'{len(rs)} judged; ' + ', '.join(f'{c} {cats[c]}' for c in CATS) +
                f'; opd {sum(bool(r.get("opd_type")) for r in rs)}; members: ' + ', '.join(f'{k} {len(members(rs, k))}' for k in KEYS))
    elif cmd == 'top':
        ids = set(json.load(open(WORK / 'top' / 'ids.json')))
        recs = _jsonl(sorted(glob.glob(str(WORK / 'top' / 'out_*.jsonl'))))
        _finish(validate_summaries(recs, ids), OUT / 'top_labels.json', sorted(recs, key=lambda r: r['id']), f'{len(recs)} summaries')
    elif cmd == 'tree' and len(argv) > 2 and argv[2] in KEYS:
        key = argv[2]; d = WORK / 'tree' / key
        ids = set(json.load(open(d / 'ids.json')))
        tree = json.load(open(d / 'tree.json'))
        _finish(validate_tree(tree, ids), OUT / f'branch_{key}.json', tree,
                f'{key}: {len(ids)} papers, {len(tree["branches"])} branches, {len(tree["unplaced"])} unplaced')
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
