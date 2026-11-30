"""Render the ICLR 2027 branch-map pages: iclr2027/{medical_llm,rag,opsd}.html.
Each page shows one topic's high-score submissions as a tree (topic -> branches -> sub-branches -> papers).
Trees: data/iclr2027/branch_<key>.json (designed by an LLM reading every abstract). Paper facts: the pinned
Paper Copilot snapshot and data/iclr2027/interest_labels.json. Links go to OpenReview only; no author data is read.
Usage: python3 -I scripts/iclr2027/branchmap.py [key ...]"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import CAVEAT_KO, OUT, SOURCE_KO, is_top, load_raw, openreview_url, ratings  # noqa: E402
from iclr2027.targets import check_targets  # noqa: E402
from iclr2027.validate import CAT_NAME, OPD_NAME, RAG_SUB_NAME  # noqa: E402

e = html.escape
TEMPLATE = pathlib.Path(__file__).with_name('branchmap_template.html')
# copied from scripts/branchmap.py (importing it reads the NeurIPS data)
TEX = {'\\chi': 'χ', '\\alpha': 'α', '\\beta': 'β', '\\delta': 'δ', '\\gamma': 'γ', '\\epsilon': 'ε', '\\lambda': 'λ', '\\pi': 'π', '\\phi': 'φ', '\\Phi': 'Φ', '\\mu': 'μ', '\\sigma': 'σ', '\\tau': 'τ'}


def clean(t):
    t = t or ''
    for k, v in TEX.items():
        t = t.replace(k, v)
    return ' '.join(t.replace('$', '').replace('{', '').replace('}', '').split())


def score_tag(row):
    r = ratings(row)
    return '·'.join(f'{x:g}' for x in r) + f' · 평균 {sum(r) / len(r):.2f}'


def topic_tags(key, lab):
    if key == 'rag':
        return [('sub', RAG_SUB_NAME[lab['rag_sub']])]
    if key == 'opsd':
        return [('type', OPD_NAME[lab['opd_type']]), ('set', lab['opd_setting'])]
    return [('cat', CAT_NAME[c]) for c in lab['cats'] if c.startswith('medical_')]


SCOPE_TAIL = ' 리뷰어 전원이 3점 이상(1–4점 척도)을 준 ICLR 2027 심사 중 제출 논문 5,215편에서 골랐다.'
PAGES = {
    'medical_llm': dict(title='ICLR 2027 고득점 제출 · 의료 LLM 연구 지도', kicker='ICLR 2027 · 고득점 제출 · MEDICAL LLM',
                        h1='의료 LLM 연구는 어디로 가고 있나',
                        scope='의료 질의응답(Medical QA·VQA), 의료 RAG, 의료 에이전트, 의료용 언어·비전-언어 모델의 학습·정렬·안전·평가를 핵심 기여로 다룬 논문이다. LLM이 없는 의료 영상·EHR 예측 모델은 뺐다.' + SCOPE_TAIL,
                        legend=[('score', '리뷰 점수'), ('cat', '의료 범주')]),
    'rag': dict(title='ICLR 2027 고득점 제출 · RAG·검색 에이전트 연구 지도', kicker='ICLR 2027 · 고득점 제출 · RAG / AGENTIC SEARCH',
                h1='RAG·검색 에이전트 연구는 어디로 가고 있나',
                scope='검색증강 생성(RAG)과 agentic search·deep research를 핵심 기여로 다룬 논문이다. RAG를 baseline으로만 쓴 논문과 생성이 없는 순수 검색·임베딩 논문은 뺐다.' + SCOPE_TAIL,
                legend=[('score', '리뷰 점수'), ('sub', 'RAG 세부 분야')]),
    'opsd': dict(title='ICLR 2027 고득점 제출 · On-policy·Self-distillation 연구 지도', kicker='ICLR 2027 · 고득점 제출 · ON-POLICY / SELF-DISTILLATION',
                 h1='On-policy·Self-distillation 연구는 어디로 가고 있나',
                 scope='학생 모델이 직접 만든 출력에 교사가 신호를 주는 on-policy distillation과, 모델이 자기 자신(정답·피드백·힌트를 본 자신, 이전의 자신)을 교사로 쓰는 self-distillation을 핵심 기여로 다룬 논문이다. 고전적인 오프라인 지식 증류와 비전 자기지도학습의 self-distillation은 뺐다.' + SCOPE_TAIL,
                 legend=[('score', '리뷰 점수'), ('type', '증류 유형'), ('set', '적용 분야')]),
}


def render(key, tree, rows, labels):
    cfg = PAGES[key]
    ids = [i for b in tree['branches'] for s in b['subs'] for i in s['papers']]
    allids = ids + [u['id'] for u in tree.get('unplaced', [])]
    nb = lambda b: sum(len(s['papers']) for s in b['subs'])
    maxb = max(nb(b) for b in tree['branches'])

    def card(i, why=None):
        row, lab = rows[i], labels[i]
        badge = '<span class="dec top">최고 점수</span>' if is_top(row) else ''
        tags = ''.join(f'<span class="tag {k}">{e(v)}</span>' for k, v in [('score', score_tag(row))] + topic_tags(key, lab))
        why = f'<p class="why">{e(why)}</p>' if why else ''
        return (f'<article class="paper"><div class="ph"><a href="{e(openreview_url(i))}" target="_blank" rel="noopener">{e(clean(row["title"]))}</a>{badge}</div>'
                f'<p>{e(lab.get("summary_ko") or "")}</p>{why}<div class="tags">{tags}</div></article>')

    tree_html = ''
    for bi, b in enumerate(tree['branches'], 1):
        subs = ''.join(f'<li><a href="#b{bi}s{si}"><span class="sn">{e(s["name_ko"])}</span><span class="sc">{len(s["papers"])}</span></a></li>' for si, s in enumerate(b['subs'], 1))
        tree_html += (f'<li class="br"><a class="bn" href="#b{bi}"><span class="bi">{bi}</span><span class="bt"><b>{e(b["name_ko"])}</b><span class="shift">{e(b["shift_ko"])}</span></span>'
                      f'<span class="bc"><span class="bar" style="width:{nb(b) / maxb * 100:.0f}%"></span><em>{nb(b)}편</em></span></a><ul class="subs">{subs}</ul></li>')
    secs = ''
    for bi, b in enumerate(tree['branches'], 1):
        subs = ''.join(f'<div class="sub" id="b{bi}s{si}"><h3><span class="sid">{bi}.{si}</span>{e(s["name_ko"])} <span class="cnt">{len(s["papers"])}편</span></h3>'
                       f'<p class="sd">{e(s["desc_ko"])}</p><div class="papers">{"".join(card(i) for i in s["papers"])}</div></div>' for si, s in enumerate(b['subs'], 1))
        secs += (f'<section class="branch" id="b{bi}"><header><span class="bnum">{bi}</span><div><h2>{e(b["name_ko"])}</h2><p class="shiftbig">{e(b["shift_ko"])}</p></div></header>'
                 f'<p class="problem"><b>왜 이쪽으로 가나</b> {e(b["problem_ko"])}</p>{subs}</section>')
    if tree.get('unplaced'):
        secs += ('<section class="branch" id="other"><header><span class="bnum">·</span><div><h2>어느 갈래에도 두지 않은 논문</h2></div></header><div class="papers">'
                 + ''.join(card(u['id'], u['reason']) for u in tree['unplaced']) + '</div></section>')
    legend = ''.join(f'<span><span class="tag {k}">{e(v)}</span></span>' for k, v in cfg['legend'])
    page = TEMPLATE.read_text()
    for k, v in {'{{TITLE}}': e(cfg['title']), '{{KICKER}}': e(cfg['kicker']), '{{H1}}': e(cfg['h1']), '{{SUMMARY}}': e(tree['summary_ko']),
                 '{{SCOPE}}': e(cfg['scope'] + ' ' + CAVEAT_KO + '.'), '{{N}}': str(len(allids)), '{{NB}}': str(len(tree['branches'])),
                 '{{NS}}': str(sum(len(b['subs']) for b in tree['branches'])), '{{NHL}}': str(sum(is_top(rows[i]) for i in allids)),
                 '{{INSIGHT}}': e(tree['insight_ko']), '{{TREE}}': tree_html, '{{SECTIONS}}': secs, '{{LEGEND}}': legend,
                 '{{SOURCE}}': e(SOURCE_KO), '{{CAVEAT}}': e(CAVEAT_KO)}.items():
        page = page.replace(k, v)
    return page


if __name__ == '__main__':
    raw = load_raw(2027)
    ids = set(check_targets(raw))
    rows = {r['id']: r for r in raw if r['id'] in ids}
    labels = {r['id']: r for r in json.load(open(OUT / 'interest_labels.json'))}
    pathlib.Path('iclr2027').mkdir(exist_ok=True)
    for key in (sys.argv[1:] or PAGES):
        tree = json.load(open(OUT / f'branch_{key}.json'))
        page = render(key, tree, rows, labels)
        out = pathlib.Path('iclr2027') / f'{key}.html'
        out.write_text(page)
        n = sum(len(s['papers']) for b in tree['branches'] for s in b['subs']) + len(tree.get('unplaced', []))
        print(f'{out} {n} papers, {len(tree["branches"])} branches, {len(page) // 1024} KB')
