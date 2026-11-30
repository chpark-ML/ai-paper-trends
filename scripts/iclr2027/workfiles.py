"""Write the input files the LLM labeling subagents read, under data/raw/iclr2027_work/ (git-ignored).
Usage: python3 -I scripts/iclr2027/workfiles.py subtopics|interest|recheck|top|tree <medical_llm|rag|opsd>
The candidate regexes MED, LLM and RET are copied verbatim from scripts/candidates.py (that script reads the
NeurIPS raw files when imported, so it cannot be imported here)."""
import collections
import glob
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import AREA_KO, OUT, WORK, is_top, load_raw, text  # noqa: E402
from iclr2027.targets import check_targets  # noqa: E402

MED = re.compile(r'\b(medic\w*|clinic\w*|health\s?care|healthcare|biomedic\w*|patients?|hospital\w*|EHRs?|electronic health|radiolog\w*|patholog\w*|physician\w*|doctors?|nurs(e|es|ing)|surg(ery|ical|eon)\w*|MedQA|PubMedQA|MedMCQA|USMLE|oncolog\w*|psychiatr\w*|mental health|diagnos(is|tic|es))\b', re.I)
LLM = re.compile(r'\b(LLMs?|large language models?|language models?|MLLMs?|VLMs?|vision[- ]language|multimodal large|agents?|agentic|question[- ]answering|QA|VQA|chatbots?|foundation models?|GPT|reasoning models?|RAG|retrieval)\b', re.I)
RET = re.compile(r'(retriev\w*|\bRAG\b|\w*RAG\b|knowledge[- ]augmented|search[- ]augmented|deep research|agentic search|search agents?|web search|search engine)', re.I)
OPD = re.compile(r'(on-?policy distill\w*|self-?distill\w*)', re.I)
CHUNK = 100


def candidate_reasons(t):
    out = []
    if MED.search(t) and LLM.search(t):
        out.append('med_llm')
    if RET.search(t):
        out.append('rag')
    if OPD.search(t):
        out.append('opd')
    return out


def clean(s):
    return ' '.join((s or '').split())


def slug(area):
    return re.sub(r'[^a-z0-9]+', '-', area.lower()).strip('-')[:40]


def _write(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join('\t'.join(clean(c) for c in line) + '\n' for line in lines))


def _targets():
    raw = load_raw(2027)
    ids = set(check_targets(raw))
    return [r for r in raw if r['id'] in ids]


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ''
    if cmd == 'subtopics':
        rows = _targets(); areas = {}
        for area in AREA_KO:
            sel = [r for r in rows if r['primary_area'] == area]
            areas[slug(area)] = area
            _write(WORK / 'subtopics' / slug(area) / 'input.tsv', [(r['id'], r['title'], clean(r['abstract'])[:300]) for r in sel])
            print(f'{len(sel):5d}  {slug(area)}')
        json.dump(areas, open(WORK / 'subtopics' / 'areas.json', 'w'), indent=1)
        print('total', sum(1 for _ in glob.glob(str(WORK / 'subtopics' / '*' / 'input.tsv'))), 'areas,', len(rows), 'papers')
    elif cmd == 'interest':
        rows = _targets(); cand = []; why = collections.Counter()
        for r in rows:
            rs = candidate_reasons(text(r))
            if rs:
                cand.append((r['id'], r['title'], r['abstract'], ','.join(rs))); why.update(rs)
        for old in glob.glob(str(WORK / 'interest' / 'input_*.tsv')):
            pathlib.Path(old).unlink()
        for k in range(0, len(cand), CHUNK):
            _write(WORK / 'interest' / f'input_{k // CHUNK + 1:02d}.tsv', cand[k:k + CHUNK])
        json.dump([c[0] for c in cand], open(WORK / 'interest' / 'candidates.json', 'w'))
        print(f'{len(cand)} candidates in {-(-len(cand) // CHUNK)} files;', ', '.join(f'{k} {v}' for k, v in why.items()))
    elif cmd == 'recheck':
        rows = {r['id']: r for r in _targets()}
        first = [json.loads(l) for p in sorted(glob.glob(str(WORK / 'interest' / 'out_*.jsonl'))) for l in open(p) if l.strip()]
        sel = [rows[r['id']] for r in first if not r['cats'] and not r.get('opd_type')
               and (MED.search(rows[r['id']]['title']) or RET.search(rows[r['id']]['title']) or OPD.search(rows[r['id']]['title']))]
        _write(WORK / 'interest' / 'recheck.tsv', [(r['id'], r['title'], r['abstract'], ','.join(candidate_reasons(text(r)))) for r in sel])
        print(f'{len(sel)} rejected candidates with a signal in the title')
    elif cmd == 'top':
        sel = [r for r in _targets() if is_top(r)]
        _write(WORK / 'top' / 'input.tsv', [(r['id'], r['title'], r['abstract']) for r in sel])
        json.dump([r['id'] for r in sel], open(WORK / 'top' / 'ids.json', 'w'))
        print(f'{len(sel)} top-score papers')
    elif cmd == 'tree' and len(argv) > 2:
        from iclr2027.validate import KEYS, members
        key = argv[2]
        if key not in KEYS:
            raise SystemExit(__doc__)
        recs = json.load(open(OUT / 'interest_labels.json')); summ = {r['id']: r['summary_ko'] for r in recs}
        rows = {r['id']: r for r in _targets()}; ids = members(recs, key)
        _write(WORK / 'tree' / key / 'input.tsv', [(i, rows[i]['title'], rows[i]['abstract'], summ[i]) for i in ids])
        json.dump(ids, open(WORK / 'tree' / key / 'ids.json', 'w'))
        print(f'{key}: {len(ids)} papers')
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
