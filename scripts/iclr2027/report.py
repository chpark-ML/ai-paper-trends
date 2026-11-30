"""Render iclr2027/report.html: the ICLR 2027 high-score submission report (spec §2-2, plan Task 9).
Inputs: data/iclr2027/{trends,interest_labels,top_labels,branch_*}.json, the pinned snapshot, scripts/iclr2027/insights.py.
Every number quoted in insights.py is a {placeholder} filled from facts(); a missing key stops the build.
Usage: python3 -I scripts/iclr2027/report.py"""
import collections
import html
import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from iclr2027.common import AREA_KO, CAVEAT_KO, OUT, SNAPSHOTS, SOURCE_KO, is_top, load_raw, openreview_url, ratings  # noqa: E402
from iclr2027.targets import check_targets  # noqa: E402
from iclr2027.validate import CAT_NAME, KEYS, OPD_NAME, RAG_SUB_NAME, members  # noqa: E402

e = html.escape
TEMPLATE = pathlib.Path(__file__).with_name('report_template.html')
KEY_NAME = {'medical_llm': '의료 LLM', 'rag': 'RAG·검색 에이전트', 'opsd': 'On-policy·Self-distillation'}
slug = lambda s: re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


def fill(template, facts):
    return template.format(**facts)


def facts(trends, interest, top, extra=None):
    f = {f'n_{k}': f'{v:,}' for k, v in trends['N'].items()}
    f.update(extra or {})
    for t in trends['topics']:
        for k in ('n_t', 'n_r27', 'n_r26', 's_t', 's_r27', 's_r26', 'lift', 'growth'):
            f[f't_{slug(t["topic"])}_{k}'] = t[k]
    for a in trends['areas']:
        for k in ('n_t', 'n_r27', 's_t', 's_r27', 'lift'):
            f[f'a_{slug(a["area"])[:24]}_{k}'] = a[k]
    cats = collections.Counter(c for r in interest for c in r['cats'])
    f.update({f'c_{c}': cats[c] for c in CAT_NAME})
    f.update({f'm_{k}': len(members(interest, k)) for k in KEYS})
    f['n_interest'] = sum(1 for r in interest if r['cats'] or r.get('opd_type'))
    f['n_top_summ'] = len(top)
    return f


def clean(t):
    return ' '.join((t or '').replace('$', '').split())


def score(row):
    r = ratings(row)
    return '·'.join(f'{x:g}' for x in r) + f' ({sum(r) / len(r):.2f})'


def bars(rows, val_t, val_r, name, right):
    m = max(max(val_t(r), val_r(r)) for r in rows) or 1
    return ''.join(f'<div class="brow"><span class="bname" title="{e(name(r))}">{e(name(r))}</span><span class="bplot">'
                   f'<span class="bar t" style="width:{val_t(r) / m * 100:.1f}%"></span><span class="bar r" style="width:{val_r(r) / m * 100:.1f}%"></span></span>'
                   f'<span class="bval">{right(r)}</span></div>' for r in rows)


def ratio_html(x):
    if x is None:
        return '—'
    cls = 'up' if x >= 1.2 else 'down' if x <= 0.83 else ''
    return f'<span class="{cls}">×{x:.2f}</span>'


def scatter(topics):
    pts = [t for t in topics if not t['small_lift'] and not t['small_growth'] and t['lift'] and t['growth']]
    W, H, P = 720, 460, 46
    lo, hi = -2.0, 2.0   # log2 range on both axes: ×0.25 .. ×4
    cl = lambda v: max(lo, min(hi, math.log2(v)))
    X = lambda v: P + (cl(v) - lo) / (hi - lo) * (W - 2 * P)
    Y = lambda v: H - P - (cl(v) - lo) / (hi - lo) * (H - 2 * P)
    g = [f'<line class="ax" x1="{P}" y1="{H - P}" x2="{W - P}" y2="{H - P}"/><line class="ax" x1="{P}" y1="{P}" x2="{P}" y2="{H - P}"/>',
         f'<line class="mid" x1="{X(1)}" y1="{P}" x2="{X(1)}" y2="{H - P}"/><line class="mid" x1="{P}" y1="{Y(1)}" x2="{W - P}" y2="{Y(1)}"/>']
    for v in (0.25, 0.5, 1, 2, 4):
        g.append(f'<text x="{X(v):.0f}" y="{H - P + 16}" font-size="11" text-anchor="middle">×{v:g}</text>')
        g.append(f'<text x="{P - 6}" y="{Y(v) + 4:.0f}" font-size="11" text-anchor="end">×{v:g}</text>')
    g.append(f'<text x="{W / 2}" y="{H - 8}" font-size="12" text-anchor="middle">작년 대비 (2027 심사 중 비중 ÷ 2026 심사 비중)</text>')
    g.append(f'<text x="14" y="{H / 2}" font-size="12" text-anchor="middle" transform="rotate(-90 14 {H / 2})">리뷰어 선호 (고득점 비중 ÷ 심사 중 비중)</text>')
    for t in pts:
        x, y = X(t['growth']), Y(t['lift'])
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"><title>{e(t["topic"])} — 작년 대비 ×{t["growth"]}, 리뷰어 선호 ×{t["lift"]} (고득점 {t["n_t"]}편)</title></circle>')
        if abs(math.log2(t['lift'])) > 0.35 or abs(math.log2(t['growth'])) > 0.6:
            anchor = 'end' if x > W - 170 else 'start'
            g.append(f'<text x="{x + (-6 if anchor == "end" else 6):.1f}" y="{y - 5:.1f}" font-size="10.5" text-anchor="{anchor}">{e(t["topic"][:34])}</text>')
    return f'<div class="chart scatter"><svg viewBox="0 0 {W} {H}" role="img" aria-label="키워드 주제별 작년 대비와 리뷰어 선호">{"".join(g)}</svg></div>', len(pts)


def build(trends, interest, top, trees, rows, notes, ideas, extra=None):
    N = trends['N']; F = facts(trends, interest, top, extra)
    lab = {r['id']: r for r in interest}; tsum = {r['id']: r['summary_ko'] for r in top}
    sec = []
    # 1. funnel and score distribution
    hist = trends['score_hist']; hm = max(hist.values())
    hrows = ''.join(f'<div class="hrow{" hi" if float(k) >= 3 else ""}"><span>{k}</span><span class="bar" style="width:{v / hm * 100:.1f}%"></span><span class="v">{v:,}</span></div>'
                    for k, v in sorted(hist.items(), key=lambda kv: -float(kv[0])))
    sec.append(('all', '전체 구성', f"""<div class="funnel"><div><b>{N['raw']:,}</b><span>Paper Copilot에 있는 제출 (철회·데스크 리젝 포함)</span></div>
<div><b>{N['active']:,}</b><span>심사 중</span></div><div><b>{N['reviewed27']:,}</b><span>리뷰 3개 이상</span></div>
<div><b>{N['target']:,}</b><span>리뷰어 전원 3점 이상 — 이 리포트의 대상</span></div><div><b>{N['top']:,}</b><span>그중 평균 3.5 이상 (최고 점수)</span></div></div>
<p class="note">점수는 1–4점 척도다(1 Clear rejection, 2 Weak rejection, 3 Weak acceptance, 4 Clear acceptance — 공식 문서가 아닌 공개 게시글 기준). 아래는 리뷰 3개 이상인 {N['reviewed27']:,}편의 평균 점수 분포다. 대상 논문은 모두 평균 3.0 이상 구간(파란 막대)에 있지만, 그 구간에는 한 명이 2점 이하를 준 논문도 섞여 있다.</p>
<div class="chart">{hrows}</div>"""))
    # 2. areas
    A = trends['areas']
    arows = ''.join(f'<tr><td>{e(a["name_ko"])}</td><td class="n">{a["n_t"]:,}</td><td class="n">{a["s_t"]}%</td><td class="n">{a["s_r27"]}%</td><td class="n">{ratio_html(a["lift"])}</td></tr>' for a in A)
    sec.append(('areas', f'{len(A)}개 분야', f"""<p class="note">분야는 저자가 제출할 때 고른 primary area다. 파란 막대는 대상 {N['target']:,}편 안의 비중, 주황 막대는 심사 중 {N['reviewed27']:,}편 안의 비중이고, 오른쪽 숫자는 두 비중의 비(리뷰어 선호)다. 1보다 크면 그 분야가 고득점 논문에 상대적으로 많다는 뜻이다.</p>
<div class="legend"><span><i style="background:var(--series-1)"></i>고득점 대상</span><span><i style="background:var(--series-2)"></i>심사 중 전체</span></div>
<div class="chart">{bars(A, lambda a: a['s_t'], lambda a: a['s_r27'], lambda a: a['name_ko'], lambda a: ratio_html(a['lift']))}</div>
<details><summary>표로 보기</summary><div class="tablewrap"><table><thead><tr><th>분야</th><th class="n">대상 편수</th><th class="n">대상 비중</th><th class="n">심사 중 비중</th><th class="n">리뷰어 선호</th></tr></thead><tbody>{arows}</tbody></table></div></details>"""))
    # 3. keyword trends
    T = trends['topics']; svg, npts = scatter(T)
    trows = ''.join(f'<tr><td>{e(t["topic"])}</td><td class="n">{t["n_t"]}</td><td class="n">{t["s_t"]}%</td><td class="n">{t["s_r27"]}%</td><td class="n">{ratio_html(t["lift"])}</td>'
                    f'<td class="n">{t["s_r26"]}%</td><td class="n">{ratio_html(t["growth"])}</td><td>{"표본 작음" if t["small_lift"] or t["small_growth"] else ""}</td></tr>'
                    for t in sorted(T, key=lambda t: -(t['lift'] or 0)))
    sec.append(('trends', '키워드 트렌드', f"""<p class="note">키워드 주제 {len(T)}개(NeurIPS 정리와 같은 정규식, 제목+초록)마다 두 비를 냈다. <b>리뷰어 선호</b>는 고득점 대상 안의 비중 ÷ 심사 중 전체 안의 비중, <b>작년 대비</b>는 2027 심사 중 비중 ÷ ICLR 2026에서 심사를 끝까지 거친 {N['reviewed26']:,}편(Reject·Poster·Oral) 안의 비중이다. 어느 쪽이든 20편 미만으로 걸리는 키워드는 차트에서 뺐다(차트 {npts}개). 2027 쪽에는 앞으로 철회될 논문이 섞여 있고, 2026과는 점수 척도가 달라 점수끼리는 비교하지 않았다.</p>
{svg}<details><summary>키워드 {len(T)}개 전체 표</summary><div class="tablewrap"><table><thead><tr><th>키워드</th><th class="n">고득점 편수</th><th class="n">고득점 비중</th><th class="n">2027 심사 중</th><th class="n">리뷰어 선호</th><th class="n">2026 심사</th><th class="n">작년 대비</th><th></th></tr></thead><tbody>{trows}</tbody></table></div></details>"""))
    # 4. interest areas
    blocks = []
    for k in KEYS:
        t = trees[k]; ids = members(interest, k)
        brs = []
        for b in t['branches']:
            refs = [s['papers'][j] for j in range(max(len(s['papers']) for s in b['subs'])) for s in b['subs'] if j < len(s['papers'])][:3]
            n = sum(len(s['papers']) for s in b['subs'])
            brs.append(f'<div class="br"><b>{e(b["name_ko"])} <span class="note">({n}편)</span></b><span class="sh">{e(b["shift_ko"])}</span>'
                       f'<span class="refs">대표: ' + ' · '.join(f'<a href="{e(openreview_url(i))}" target="_blank" rel="noopener">{e(clean(rows[i]["title"])[:70])}</a>' for i in refs) + '</span></div>')
        blocks.append(f'<div class="topic"><h3><a href="{k}.html">{e(KEY_NAME[k])} — {len(ids)}편 →</a></h3><p>{e(t["summary_ko"])}</p><p class="note">{e(t["insight_ko"])}</p>{"".join(brs)}</div>')
    sec.append(('interest', '관심 분야: 의료 LLM · RAG · On-policy/Self-distillation', f"""<p class="note">대상 논문에서 키워드로 후보를 고른 뒤 LLM이 제목·초록을 읽어 핵심 기여 기준으로 판정했다(두 번 읽기). 의료는 LLM 계열(의료 QA·의료 RAG·의료 에이전트·의료 LLM/VLM)만 본다. 각 주제의 갈래는 LLM이 판정된 논문의 초록을 모두 읽고 나눴고, 제목을 누르면 그 주제의 연구 지도가 열린다.</p>{"".join(blocks)}"""))
    # 5. interest paper list (rendered by the page script from D.papers)
    pos = [r for r in interest if r['cats'] or r.get('opd_type')]
    sec.append(('papers', f'관심 분야 논문 {len(pos)}편', '<div class="controls"><input id="q" type="search" placeholder="제목·요약 검색" aria-label="관심 분야 논문 검색"><span class="note" id="cnt"></span></div><div class="controls" id="chips"></div><div class="plist" id="plist"></div>'))
    # 6. top-score papers by area
    tops = [rows[i] for i in rows if is_top(rows[i])]
    by = collections.defaultdict(list)
    for r in tops:
        by[r['primary_area']].append(r)
    det = []
    for n, (area, rs) in enumerate(sorted(by.items(), key=lambda kv: -len(kv[1]))):
        items = ''.join(f'<article class="paper"><a href="{e(openreview_url(r["id"]))}" target="_blank" rel="noopener">{e(clean(r["title"]))}</a><p>{e(tsum[r["id"]])}</p><div class="tags"><span class="tag sc">점수 {e(score(r))}</span></div></article>'
                        for r in sorted(rs, key=lambda r: -sum(ratings(r)) / len(ratings(r))))
        det.append(f'<details{" open" if n < 2 else ""}><summary>{e(AREA_KO[area])} ({len(rs)}편)</summary><div class="plist">{items}</div></details>')
    sec.append(('top', f'최고 점수 논문 {len(tops)}편', f'<p class="note">리뷰어 전원이 3점 이상을 주고 평균이 3.5 이상인 논문이다. 대상의 {len(tops) / N["target"] * 100:.1f}%로, NeurIPS 2026에서 Oral·Spotlight가 차지한 비율(5.27%)과 비슷한 크기다. 분야별로 묶고 평균 점수 순으로 놓았다.</p>{"".join(det)}'))
    # 7. notes and ideas
    sec.append(('notes', '관찰과 다음 연구 주제', '<h3>관찰</h3><ul class="notes">' + ''.join(f'<li>{fill(n, F)}</li>' for n in notes) + '</ul><h3>다음 연구 주제 제안</h3><div class="ideas">'
                + ''.join(f'<div><b>{e(fill(i["title"], F))}</b><p>{fill(i["why"], F)}</p></div>' for i in ideas) + '</div>'))
    # 8. method
    sec.append(('method', '어떻게 모았나', f"""<ul class="notes"><li>원천: Paper Copilot(github.com/papercopilot/paperlists)이 OpenReview 공개 페이지에서 모은 ICLR 2027 제출 목록. 커밋을 고정해 받았다(SHA-256 <code>{SNAPSHOTS[2027]['sha256'][:12]}…</code>, 2026-11-30). 작년 비교는 같은 곳의 ICLR 2026 목록(<code>{SNAPSHOTS[2026]['sha256'][:12]}…</code>)이다.</li>
<li>대상: 심사 중(Active)이고 리뷰가 3개 이상이며 모든 리뷰어가 3점 이상을 준 논문 {N['target']:,}편. 점수는 스냅샷 시점 값이고 이후 바뀔 수 있다.</li>
<li>분야는 저자가 고른 primary area, 세부 주제·관심 분야 판정·한 줄 요약·연구 갈래는 LLM이 제목과 초록을 읽고 붙였다. 사람이 검수하지 않았다.</li>
<li>키워드 트렌드는 NeurIPS 정리와 같은 정규식으로 센 비율이다.</li>
<li>심사 중인 논문이라 저자·기관 정보는 싣지 않았다. 채택 결정 뒤에 다룬다.</li></ul>"""))
    rail = ''.join(f'<li><a href="#{sid}">{e(title.split(":")[0])}</a></li>' for sid, title, _ in sec)
    body = (f'<nav class="rail" aria-label="섹션"><ol>{rail}</ol></nav><div class="wrap"><header class="top"><div class="kicker">ICLR 2027 · 고득점 제출 논문</div>'
            f'<h1>ICLR 2027 고득점 제출 논문 리포트</h1><p class="lead">리뷰어 전원이 3점 이상(1–4점 척도)을 준 ICLR 2027 심사 중 제출 논문 {N["target"]:,}편을 분야 → 키워드 트렌드 → 관심 분야 순서로 정리했다. '
            f'{e(CAVEAT_KO)}.</p><p class="note">{e(SOURCE_KO)}. 탐색기에서 {N["target"]:,}편 전체를 걸러 볼 수 있다: <a href="explorer.html">ICLR 2027 논문 탐색기</a></p></header>'
            + ''.join(f'<section class="lvl" id="{sid}"><h2>{e(title)}</h2>{inner}</section>' for sid, title, inner in sec)
            + f'<footer>{e(SOURCE_KO)}. {e(CAVEAT_KO)}. 분류와 요약은 LLM 판독이며 사람이 검수하지 않았다.</footer></div>')
    keys = [(c, CAT_NAME[c]) for c in CAT_NAME] + [('opsd', 'On-policy·Self-distillation')]
    papers = [dict(id=r['id'], t=clean(rows[r['id']]['title']), s=r['summary_ko'], sc=score(rows[r['id']]),
                   k=r['cats'] + (['opsd'] if r.get('opd_type') else []),
                   tags=[CAT_NAME[c] for c in r['cats']] + ([RAG_SUB_NAME[r['rag_sub']]] if r.get('rag_sub') else [])
                   + ([OPD_NAME[r['opd_type']], r['opd_setting']] if r.get('opd_type') else [])) for r in sorted(pos, key=lambda r: clean(rows[r['id']]['title']).lower())]
    page = TEMPLATE.read_text().replace('{{TITLE}}', 'ICLR 2027 고득점 제출 리포트').replace('{{BODY}}', body)
    return page.replace('/*DATA*/null', json.dumps(dict(papers=papers, keys=keys), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))


if __name__ == '__main__':
    from iclr2027.insights import NEXT_TOPICS, NOTES
    raw = load_raw(2027)
    ids = set(check_targets(raw))
    rows = {r['id']: r for r in raw if r['id'] in ids}
    J = lambda n: json.load(open(OUT / n))
    # NeurIPS 2026 counts for comparison, read from the committed NeurIPS data (data/topic_trends.json, opd_papers.json, papers.json)
    nips = dict(nips_n=f"{json.load(open('data/topic_trends.json'))['N2026']:,}", nips_opsd=len(json.load(open('data/opd_papers.json'))['papers']),
                nips_med=sum(1 for p in json.load(open('data/papers.json')) if any(c.startswith('medical') for c in p['cats'])))
    page = build(J('trends.json'), J('interest_labels.json'), J('top_labels.json'), {k: J(f'branch_{k}.json') for k in KEYS}, rows, NOTES, NEXT_TOPICS, nips)
    out = pathlib.Path('iclr2027') / 'report.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    print(f'{out} {len(page) // 1024} KB')
