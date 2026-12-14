"""Render index.html: one page that shows every page of the site, with a menu to switch between them.
The chosen page opens inside the index (an iframe); the address keeps it as #<path>, so a link can point at one page.
Usage: python3 -I scripts/site_index.py"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATE = pathlib.Path(__file__).with_name('site_index_template.html')
e = html.escape

GROUPS = [
    dict(name='5개 학회 동향', note='NeurIPS·ICML·ICLR·ACL·EMNLP 2025–2026 main 논문', pages=[
        dict(path='trends.html', title='학회 연구 동향', desc='키워드별 학회·연도 편수와 그 연구를 낸 기관 순위'),
    ]),
    dict(name='학회·arXiv 종합', note='다섯 학회 + arXiv 2025–2026 의료 LLM 5,211편', pages=[
        dict(path='medical_llm_flow.html', title='의료 LLM 연구 흐름', desc='27개 갈래의 비중 변화, 연구 흐름 6가지, 갈래별 대표·최신 연구, 전체 논문 검색'),
    ]),
    dict(name='NeurIPS 2026 채택 논문', note='채택 논문 9,089편', pages=[
        dict(path='interests.html', title='관심 분야 리포트', desc='학회 전체 → 분야 → 트렌드 → 의료·RAG 순서의 분석, 관심 분야 논문 목록, 하이라이트, 연구 제안'),
        dict(path='explorer.html', title='논문 탐색기', desc='전체 9,089편을 분야·세부 주제·키워드·발표 형식으로 걸러 보기'),
        dict(path='medical_qa.html', title='Medical QA 연구 지도', desc='Medical QA 논문을 갈래로 나눈 연구 흐름'),
        dict(path='opsd.html', title='On-policy·Self-distillation 연구 지도', desc='OPD·OPSD 논문을 갈래로 나눈 연구 흐름'),
        dict(path='med_datasets.html', title='데이터셋 트랙 의료 논문', desc='Evaluations & Datasets 트랙의 의료 논문 69편을 데이터·평가 종류별 갈래로 정리'),
    ]),
    dict(name='ICLR 2027 고득점 제출', note='결정 발표 전 · 리뷰어 전원 3점 이상 5,215편', pages=[
        dict(path='iclr2027/report.html', title='리포트', desc='분야·키워드 트렌드·관심 분야·최고 점수 논문'),
        dict(path='iclr2027/explorer.html', title='논문 탐색기', desc='고득점 제출 논문을 분야·세부 주제·키워드·점수로 걸러 보기'),
        dict(path='iclr2027/medical_llm.html', title='의료 LLM 연구 지도', desc='의료 LLM 논문을 갈래로 나눈 연구 흐름'),
        dict(path='iclr2027/rag.html', title='RAG·검색 에이전트 연구 지도', desc='RAG·검색 에이전트 논문을 갈래로 나눈 연구 흐름'),
        dict(path='iclr2027/opsd.html', title='On-policy·Self-distillation 연구 지도', desc='OPD·OPSD 논문을 갈래로 나눈 연구 흐름'),
    ]),
]


def render():
    nav, opts, home, data = '', '<option value="">전체 페이지 (처음 화면)</option>', '', []
    for g in GROUPS:
        nav += f'<h2>{e(g["name"])}</h2>'
        opts += f'<optgroup label="{e(g["name"])}">'
        home += f'<section><h2>{e(g["name"])}</h2><p class="note">{e(g["note"])}</p><div class="cards">'
        for p in g['pages']:
            label = f'{g["name"]} · {p["title"]}'
            nav += f'<a href="#{e(p["path"])}" data-path="{e(p["path"])}">{e(p["title"])}</a>'
            opts += f'<option value="{e(p["path"])}">{e(p["title"])}</option>'
            home += f'<a class="card" href="#{e(p["path"])}"><b>{e(p["title"])}</b><span>{e(p["desc"])}</span></a>'
            data.append(dict(path=p['path'], label=label))
        opts += '</optgroup>'
        home += '</div></section>'
    page = TEMPLATE.read_text()
    for k, v in {'{{NAV}}': nav, '{{OPTIONS}}': opts, '{{HOME}}': home,
                 '{{DATA}}': json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')}.items():
        page = page.replace(k, v)
    return page


if __name__ == '__main__':
    out = ROOT / 'index.html'
    out.write_text(render())
    print(f'{out.name} {sum(len(g["pages"]) for g in GROUPS)} pages')
