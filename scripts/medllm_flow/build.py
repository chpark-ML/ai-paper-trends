"""Build medical_llm_flow.html: medical LLM papers from five venues and arXiv (2025-2026) by research branch -
how each branch's share moved, six research flows with papers per stage, a card per branch, and a searchable list.
Input: data/medllm/papers.json.gz (judged venue + arXiv papers). Usage: python3 -I scripts/medllm_flow/build.py"""
import collections, gzip, html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from branches import B  # noqa: E402

R = json.load(gzip.open(ROOT / 'data' / 'medllm' / 'papers.json.gz', 'rt'))
AP = ['a25H1', 'a25H2', 'a26H1', 'a26H2']


def aid(r):
    m = re.search(r'/(\d{4}\.\d{4,5})', r['u'])
    return m.group(1) if m else ''


def period(r):
    a = aid(r)
    if r['v'] == 'arXiv':
        return f'a{a[:2]}H{1 if int(a[2:4]) <= 6 else 2}'
    return f'c{r["y"]}'


for r in R:
    r['pe'] = period(r)
    r['br'] = [i for i, (_, _, rx) in enumerate(B) if rx.search(r['t'] + ' ' + r.get('a', ''))]
    r['bt'] = [i for i, (_, _, rx) in enumerate(B) if rx.search(r['t'])]
DEN = collections.Counter(r['pe'] for r in R)

OUT = ROOT
DATA = 'medical_llm_flow.json'
e = html.escape
FLOWS = json.load(open(HERE / 'flows.json'))
SUMS = json.load(open(HERE / 'summaries.json'))
MV_H2 = '근거 검증·불확실성·도구 에이전트·루브릭 평가가 커지고, RAG·임상 기록 텍스트·시험형 QA가 줄었다'
GROUPS = list(dict.fromkeys(g for g, _, _ in B))
NAMES = [b for _, b, _ in B]
VORDER = {('ICLR', 2025): 2504, ('ICML', 2025): 2507, ('ACL', 2025): 2507, ('EMNLP', 2025): 2511, ('NeurIPS', 2025): 2512,
          ('ICLR', 2026): 2604, ('ICML', 2026): 2607, ('ACL', 2026): 2607, ('EMNLP', 2026): 2611, ('NeurIPS', 2026): 2612, ('ICLR', 2027): 2610}

for r in R:
    for pre, s in SUMS.items():
        if r['t'].startswith(pre) and not r.get('s'):
            r['s'] = s
    a = aid(r)
    r['o'] = float(a) if a else VORDER[(r['v'], r['y'])]
    r['mo'] = f'20{a[:2]}.{a[2:4]}' if a else ''
    r['rc'] = (a >= '2610') if a else r['y'] == 2027

# ---- shares -------------------------------------------------------------------------------------------------
def counts(i, key):
    return collections.Counter(r['pe'] for r in R if i in r[key])
D = {p: DEN[p] for p in AP + ['c2025', 'c2026', 'c2027']}
DA25, DA26 = D['a25H1'] + D['a25H2'], D['a26H1'] + D['a26H2']
S = []
for i in range(len(B)):
    c = counts(i, 'br')
    S.append(dict(i=i, c=c, h=[c[p] / D[p] * 100 for p in AP],
                  a25=(c['a25H1'] + c['a25H2']) / DA25 * 100, a26=(c['a26H1'] + c['a26H2']) / DA26 * 100,
                  c25=c['c2025'] / D['c2025'] * 100, c26=c['c2026'] / D['c2026'] * 100, n=sum(c.values())))
for s in S:
    s['d'] = s['a26'] - s['a25']
f1 = lambda x: f'{x:.1f}'

def spark(vals, cls, w=64, h=20):
    m = max(max(vals), 0.5)
    pts = [(round(k * w / (len(vals) - 1), 1), round(h - v / m * (h - 2) - 1, 1)) for k, v in enumerate(vals)]
    poly = ' '.join(f'{x},{y}' for x, y in pts)
    return (f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true"><polyline points="{poly}" fill="none" '
            f'stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="2.4" fill="currentColor"/></svg>')

ranked = sorted(S, key=lambda s: -s['d'])
maxd = max(abs(s['d']) for s in S)
mv = []
for s in ranked:
    up = s['d'] >= 0
    w = abs(s['d']) / maxd * 34
    lab = f"{'+' if up else '−'}{abs(s['d']):.1f}%p"
    pos = f'left:calc(50% + {w:.1f}% + 6px)' if up else f'right:calc(50% + {w:.1f}% + 6px)'
    mv.append(f'<a class="mvr" role="row" href="#b{s["i"]}"><span class="mvn"><b>{e(NAMES[s["i"]])}</b><span>{e(B[s["i"]][0])}</span></span>'
              f'<span class="sp {"up" if up else "down"}">{spark(s["h"], "")}<span><i class="vl">arXiv </i>{f1(s["h"][0])} → {f1(s["h"][-1])}%</span></span>'
              f'<span class="dv"><i class="{"p" if up else "n"}" style="width:{w:.1f}%"></i><em class="{"up" if up else "down"}" style="{pos}">{lab}</em></span>'
              f'<span class="vn"><i class="vl">학회 </i>{f1(s["c25"])}% → <b>{f1(s["c26"])}%</b> <span class="muted">({s["c"]["c2025"]}→{s["c"]["c2026"]}편)</span></span></a>')

# ---- paper lookups -------------------------------------------------------------------------------------------
def find(p):
    M = [r for r in R if r['t'].lower().startswith(p[0].lower()) and (len(p) < 2 or r['v'].startswith(p[1])) and (len(p) < 3 or r['y'] == p[2])]
    assert len(M) == 1, (p, len(M))
    return M[0]

def pmeta(r):
    if r['v'] == 'arXiv':
        bits = [f'arXiv {r["mo"]}'] + ([f'인용 {r["ci"]}'] if r.get('ci') else []) + ([r['d']] if r.get('d') else [])
    else:
        bits = [f'{r["v"]} {r["y"]}', r['d'] if r.get('d') in ('Oral', 'Spotlight') else '심사 중' if r['y'] == 2027 else '채택']
    return ' · '.join(bits)

def pli(r):
    return (f'<li><a href="{e(r["u"])}" target="_blank" rel="noopener">{e(r["t"])}</a><span class="pm">{e(pmeta(r))}</span>'
            + (f'<span class="ps">{e(r["s"])}</span>' if r.get('s') else '') + '</li>')

def chip(i):
    s = S[i]
    return (f'<a class="chip {"up" if s["d"] >= 0 else "down"}" href="#b{i}">{e(NAMES[i])} · arXiv <b>{f1(s["a25"])}→{f1(s["a26"])}%</b>'
            f' · 학회 <b>{f1(s["c25"])}→{f1(s["c26"])}%</b></a>')

flows, used = [], 0
for k, f in enumerate(FLOWS, 1):
    st = ''.join(f'<div class="stage"><span class="when">{e(x["when"])}</span><h4>{e(x["label"])}</h4><p>{e(x["text"])}</p>'
                 f'<ul class="pl">{"".join(pli(find(p)) for p in x["papers"])}</ul></div>' for x in f['stages'])
    used += sum(len(x['papers']) for x in f['stages'])
    flows.append(f'<article class="flow" id="{f["id"]}"><div class="fh"><span class="fnum">{k}</span><div><h3>{e(f["title"])}</h3><p>{e(f["thesis"])}</p></div></div>'
                 f'<div class="chips">{"".join(chip(i) for i in f["metrics"])}</div><div class="stages">{st}</div></article>')

def reps(i):
    for key in ('bt', 'br'):
        C = [r for r in R if i in r[key] and r['y'] != 2027]
        A = sorted([r for r in C if r['v'] != 'arXiv' and r.get('d') in ('Oral', 'Spotlight')], key=lambda r: -r['o'])
        X = sorted([r for r in C if r['v'] == 'arXiv' and r.get('ci')], key=lambda r: -r['ci'])
        V = sorted([r for r in C if r['v'] != 'arXiv' and r not in A], key=lambda r: (not r.get('p'), -r['o']))
        out = (A[:1] + X[:2] if A else X[:3])
        out += [r for r in A[1:] + X[2:] + V if r not in out][:3 - len(out)]
        if len(out) == 3:
            return out
    return out

def latest(i, skip):
    for key in ('bt', 'br'):
        C = sorted([r for r in R if i in r[key] and r['rc'] and r not in skip], key=lambda r: (not r.get('s'), -r['o']))
        if len(C) >= 3:
            return C[:3]
    return C[:3]

cards = collections.defaultdict(list)
for s in S:
    i = s['i']
    rp = reps(i)
    lt = latest(i, rp)
    up = s['d'] >= 0
    cards[B[i][0]].append(
        f'<article class="bcard" id="b{i}"><div class="bch"><h4>{e(NAMES[i])}</h4><span class="sp {"up" if up else "down"}">{spark(s["h"], "", 72, 22)}</span></div>'
        f'<div class="bnums">arXiv 비중 {f1(s["a25"])}% → <b class="{"up" if up else "down"}">{f1(s["a26"])}%</b> · 학회 {s["c"]["c2025"]}→{s["c"]["c2026"]}편'
        + (f' · ICLR 2027 심사 중 {s["c"]["c2027"]}편' if s['c']['c2027'] else '') + '</div>'
        f'<span class="lab">대표 연구</span><ul class="pl">{"".join(pli(r) for r in rp)}</ul>'
        f'<span class="lab">최신 연구 · 2026.10–</span><ul class="pl">{"".join(pli(r) for r in lt)}</ul>'
        f'<button class="go" data-b="{i}">이 갈래 논문 {s["n"]}편 목록에서 보기</button></article>')
MAP = ''.join(f'<div class="group"><h3>{e(g)}</h3><div class="cards">{"".join(cards[g])}</div></div>' for g in GROUPS)
BOPTS = ''.join(f'<optgroup label="{e(g)}">' + ''.join(f'<option value="{i}">{e(NAMES[i])}</option>' for i in range(len(B)) if B[i][0] == g) + '</optgroup>' for g in GROUPS)

up3 = ', '.join(f'{NAMES[s["i"]]}({f1(s["a25"])}% → {f1(s["a26"])}%)' for s in ranked[:3])
dn3 = ', '.join(f'{NAMES[s["i"]]}({f1(s["a25"])}% → {f1(s["a26"])}%)' for s in ranked[::-1][:3])
rl = S[NAMES.index('RL·추론 학습 (R1 계열)')]
LEAD = (f'NeurIPS·ICML·ICLR·ACL·EMNLP 2025–2026과 같은 기간 arXiv의 의료 LLM 논문 {len(R):,}편을 27개 세부 갈래로 나눠 비중 변화를 쟀다. '
        f'arXiv에서 2025년보다 2026년에 가장 크게 늘어난 갈래는 {up3}이고, 가장 크게 줄어든 갈래는 {dn3}이다. '
        f'다섯 학회에서는 RL로 추론을 학습하는 논문의 비중이 {f1(rl["c25"])}%에서 {f1(rl["c26"])}%로 뛰었다.')

rows = []
KEEP = ('v', 'y', 't', 'u', 's', 'a', 'd', 'tr', 'ci', 'sv', 'k', 'p', 'mo', 'rc', 'o')
for r in R:
    x = {k: r[k] for k in KEEP if r.get(k)}
    if r['br']:
        x['g'] = r['br']
    rows.append(x)
nc = sum(1 for r in R if r['v'] != 'arXiv')
page = (HERE / 'template.html').read_text()
for k, v in dict(LEAD=e(LEAD), N=f'{len(R):,}', NC=f'{nc:,}', NA=f'{len(R) - nc:,}', NLATEST=f'{sum(r["rc"] for r in R):,}', MV_H2=e(MV_H2),
                 MOVERS=''.join(mv), D1=f'{D["a25H1"]:,}', D2=f'{D["a25H2"]:,}', D3=f'{D["a26H1"]:,}', D4=f'{D["a26H2"]:,}', DC25=D['c2025'], DC26=D['c2026'],
                 FLOWS=''.join(flows), MAP=MAP, BOPTS=BOPTS, NTITLE=f'{sum(1 for r in R if r.get("m") == "title"):,}',
                 NOB=f'{sum(1 for r in R if not r["br"]):,}', BNAMES=json.dumps(NAMES, ensure_ascii=False), DATA=DATA).items():
    page = page.replace('{{' + k + '}}', str(v))
assert '{{' not in page, page[page.index('{{'):page.index('{{') + 40]
(OUT / 'medical_llm_flow.html').write_text(page)
(OUT / DATA).write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
print('papers', len(R), '| flows', len(FLOWS), 'papers in flows', used, '| recent', sum(r['rc'] for r in R), '| no branch', sum(1 for r in R if not r['br']))
for s in ranked:
    print(f"  {s['d']:+5.1f}  {NAMES[s['i']]:22s} arXiv {f1(s['a25'])}→{f1(s['a26'])}  conf {f1(s['c25'])}→{f1(s['c26'])}")
print('LEAD:', LEAD)
