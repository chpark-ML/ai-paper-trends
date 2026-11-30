# ICLR 2027 고득점 제출 논문 정리 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** ICLR 2027 심사 중 제출 논문 가운데 리뷰어 전원이 3점 이상을 준 5,215편을 NeurIPS 2026 정리처럼 분야·세부 주제·관심 분야·연구 흐름 지도로 정리한 정적 페이지 다섯 개(`iclr2027/`)를 만든다.

**Architecture:** `scripts/iclr2027/`에 독립 파이프라인을 둔다. 순서는 고정 스냅샷 받기(`fetch.py`) → 대상 고르기(`select.py`) → 키워드·분야 집계(`trends.py`) → LLM 입력 만들기(`workfiles.py`) → LLM 판독(서브에이전트) → 판독 결과 검증·병합(`validate.py`) → 페이지 렌더(`branchmap.py`, `explorer.py`, `report.py`)다. 원본은 `data/raw/`(git 제외), 커밋하는 결과는 `data/iclr2027/`, 페이지는 `iclr2027/`에 둔다. NeurIPS 스크립트는 `scripts/build.py`의 README 생성 부분 말고는 건드리지 않는다.

**Tech Stack:** Python 3.9.6 표준 라이브러리(스크립트), pytest 8.4.2(테스트), 정적 HTML/CSS/JS(GitHub Pages), Claude Code `Agent` 도구(LLM 판독).

**Spec:** `docs/superpowers/specs/2026-11-30-iclr2027-high-score-design.md`

## Global Constraints

- 파이썬은 시스템 `python3`(3.9.6)다. `match` 문과 실행 시점의 `X | Y` 타입을 쓰지 않는다. 새 의존성을 넣지 않는다.
- 원본을 읽는 실행은 `python3 -I`로 한다. 그래서 `scripts/iclr2027/`의 CLI는 맨 위에서 `sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))`로 `scripts/`를 넣고 `iclr2027.common`, `topic_trends`를 import한다. 테스트는 `tests/conftest.py`가 같은 경로를 넣는다.
- 스냅샷(스펙 §4)은 아래 값으로 고정한다. 다른 해시면 멈춘다.
  - 2027: `https://media.githubusercontent.com/media/papercopilot/paperlists/6a411a913f80d4ddca813ce35e479949357b2f73/iclr/iclr2027.json` → `data/raw/papercopilot/iclr2027.json`, SHA-256 `e42978e1f830d5afa457265c1984cd9a6ca50f107d511bf69e42c4da818c6955`.
  - 2026: `https://media.githubusercontent.com/media/papercopilot/paperlists/c1972ecffe42c402c3b840052d65a9d2159df6ae/iclr/iclr2026.json` → `data/raw/papercopilot_iclr2026/iclr2026.json`, SHA-256 `3f5dd3a3b6279b8807cc2390974f2073fbb42cce7c52c8aa4a937c661a602165`.
- 기준(스펙 §5.2, §5.7):
  - **심사 중(2027):** `status == "Active"`이고 리뷰가 3개 이상.
  - **대상:** 심사 중이면서 모든 rating ≥ 3.
  - **최고 점수:** 대상이면서 평균 ≥ 3.5.
  - **2026 심사 완료:** `status`가 `Reject`·`Poster`·`Oral` 중 하나.
- 스냅샷 기준 편수: 원본 42,789, Active 33,451, 심사 중 33,296, 대상 5,215, 최고 점수 292, 2026 심사 완료 13,696.
- 논문 본문 텍스트는 `title + ' . ' + abstract`다. 키워드 정규식(`scripts/topic_trends.py`의 `T`)과 후보 정규식 모두 `re.I`로 이 텍스트에 돌린다.
- 페이지:
  - 한국어 UI. 논문 링크는 `https://openreview.net/forum?id=<id>`만 쓴다.
  - 저자 이름·소속은 어디에도 넣지 않는다. 렌더러는 원본의 `author`, `aff`, `authorids` 등 저자 필드를 읽지 않는다.
  - 모든 페이지에 "출처: Paper Copilot(papercopilot/paperlists) 2026-11-30 스냅샷"과 "ICLR 2027 심사 중 제출 논문이며 채택 여부와 다를 수 있다"를 적는다.
  - `scripts/explorer_template.html`의 `:root` 색 토큰, 다크 모드 블록, 글꼴을 쓴다. 휴대폰 너비에서 좌우 여백 16px, 가로 스크롤이 없어야 한다.
- 바뀌면 안 되는 기존 파일: NeurIPS 페이지 다섯 개(`interests.html`, `explorer.html`, `medical_qa.html`, `opsd.html`, `med_datasets.html`), `HIGHLIGHTS.md`, `REPORT.md`, `data/` 아래 기존 파일, 기존 `scripts/` 파일. 예외는 `scripts/build.py`의 README 생성 부분(287–345행)과 생성된 `README.md`다.
- LLM 판독(세부 주제, 관심 분야, 요약, 흐름 트리)은 서브에이전트가 파일을 읽고 판단한 결과다. 키워드 스크립트로 대신하지 않는다. 한 번에 띄우는 서브에이전트는 9개 이하로 한다. 판독 작업 파일은 `data/raw/iclr2027_work/`(git 제외)에 둔다.
- 브랜치는 `feat-iclr2027-high-score`다. 커밋 제목은 동사로 시작한다. AI 표기(`Co-Authored-By` 등)는 넣지 않는다. 푸시와 PR은 사용자가 요청할 때만 한다.

## Review Focus

1. **원본이 스냅샷과 다를 때.** `main` 주소로 받은 새 파일처럼 해시나 대상 id 집합이 다르면 빌드가 멈춰야 한다. → Task 1 `test_check_targets_mismatch_exits`.
2. **제목·초록의 TeX와 HTML 특수문자.** `$\alpha$`, `<`, `&`, `"`가 페이지를 깨거나 스크립트로 실행되면 안 된다. → Task 7 `test_card_escapes_html`, Task 8 `test_rows_strip_tex`.
3. **저자 필드가 채워진 원본.** 결정 뒤 받은 파일에는 `author`가 채워져 있다(2026 파일에서 확인). 그래도 페이지에 저자가 나오면 안 된다. → Task 7 `test_no_author_in_page`, Task 10 grep.
4. **한 논문이 두 흐름 지도에 걸림.** 의료 RAG 논문은 의료 LLM 지도와 RAG 지도 양쪽에 나와야 한다. 한 지도 안에서는 한 번만 나와야 한다. → Task 3 `test_tree_duplicate_id`, `test_members_medical_rag_in_both`.
5. **리뷰 점수 문자열의 빈칸·`-`·리뷰 4개 이상.** → Task 1 `test_ratings_*`, `test_is_target_four_reviews`.

---

### Task 1: 공통 모듈, 스냅샷 받기, 대상 고르기

**Files:**
- Create: `scripts/iclr2027/__init__.py` (빈 파일)
- Create: `scripts/iclr2027/common.py`
- Create: `scripts/iclr2027/fetch.py`
- Create: `scripts/iclr2027/select.py`
- Create: `data/iclr2027/targets.json` (생성물, 커밋)
- Test: `tests/iclr2027/test_common.py`

**Interfaces:**
- Produces (`iclr2027/common.py`):
  - `SNAPSHOTS: dict` — `{2027: dict(url=..., sha256=..., path=...), 2026: dict(...)}`. 값은 Global Constraints 그대로.
  - `ratings(row: dict) -> list` — `row['rating']`을 `;`로 나눠 float 목록으로 만든다. 빈 칸과 `-`는 건너뛰고, 값이 `None`이거나 빈 문자열이면 `[]`이다.
  - `is_reviewed_2027(row) -> bool`, `is_target(row) -> bool`, `is_top(row) -> bool`, `is_reviewed_2026(row) -> bool`.
  - `text(row) -> str` — `row['title'] + ' . ' + row['abstract']`.
  - `load_raw(year: int) -> list` — `SNAPSHOTS[year]['path']`의 JSON. 파일이 없으면 `fetch.py`를 먼저 돌리라는 메시지로 `SystemExit`.
  - `openreview_url(pid: str) -> str`.
  - `AREA_KO: dict` — `primary_area` 21개 → 한국어 짧은 이름. 이름은 구현자가 정한다.
  - `WORK = pathlib.Path('data/raw/iclr2027_work')`, `OUT = pathlib.Path('data/iclr2027')`.
- Produces (`iclr2027/select.py`):
  - `target_ids(rows: list) -> list` — 대상 id 정렬 목록.
  - `check_targets(rows: list) -> list` — `data/iclr2027/targets.json`의 id 목록과 `target_ids(rows)`가 다르면 차이 편수를 담아 `SystemExit`. 같으면 그 id 목록을 돌려준다. 이후 모든 렌더러가 이 함수로 대상을 얻는다.
- `targets.json` 형식: `{"sha256": "<2027 해시>", "ids": [...5,215개...]}`.

- [ ] **Step 1: 브랜치를 만들고 스펙과 계획을 커밋한다**

```bash
git switch -c feat-iclr2027-high-score
git add docs/superpowers/specs/2026-11-30-iclr2027-high-score-design.md docs/superpowers/plans/2026-11-30-iclr2027-high-score.md
git commit -m "Add design and plan for ICLR 2027 high-score submission pages"
```

- [ ] **Step 2: 실패하는 테스트를 쓴다** (`tests/iclr2027/test_common.py`)

```python
from iclr2027.common import ratings, is_target, is_top, is_reviewed_2026
from iclr2027 import select

R = lambda s, st='Active': dict(status=st, rating=s)

def test_ratings_parse():
    assert ratings(R('3;3;2')) == [3.0, 3.0, 2.0]
    assert ratings(R('')) == [] and ratings(dict(status='Active', rating=None)) == []
    assert ratings(R('4;-;3')) == [4.0, 3.0]

def test_is_target():
    assert is_target(R('3;3;4'))
    assert not is_target(R('3;3'))            # fewer than 3 reviews
    assert not is_target(R('3;2;4'))          # one reviewer below 3
    assert not is_target(R('4;4;4', 'Withdraw'))

def test_is_target_four_reviews():
    assert is_target(R('3;4;3;3')) and not is_target(R('3;4;3;1'))

def test_is_top_boundary():
    assert is_top(R('4;3;4;3'))               # mean exactly 3.5
    assert not is_top(R('3;3;4'))             # mean 3.33
    assert not is_top(R('4;4;2'))             # not a target

def test_reviewed_2026():
    assert all(is_reviewed_2026(dict(status=s)) for s in ('Reject', 'Poster', 'Oral'))
    assert not is_reviewed_2026(dict(status='Withdraw')) and not is_reviewed_2026(dict(status='ICLR 2026 AIWILD'))

def test_check_targets_mismatch_exits(tmp_path, monkeypatch):
    import json, pytest
    (tmp_path / 'targets.json').write_text(json.dumps(dict(sha256='x', ids=['a'])))
    monkeypatch.setattr(select, 'TARGETS', tmp_path / 'targets.json')
    rows = [dict(id='a', status='Active', rating='3;3;3'), dict(id='b', status='Active', rating='4;4;4')]
    with pytest.raises(SystemExit):
        select.check_targets(rows)
    assert select.check_targets(rows[:1]) == ['a']
```

(`select.TARGETS`는 `targets.json` 경로를 담는 모듈 상수다. 테스트가 바꿔 끼울 수 있게 함수 안에서 읽는다.)

- [ ] **Step 3: 실패를 확인한다**

Run: `python3 -m pytest tests/iclr2027/test_common.py -q`
Expected: FAIL (`ModuleNotFoundError: iclr2027`)

- [ ] **Step 4: `common.py`와 `select.py`를 구현한다**

`select.py`를 CLI로 실행하면 `load_raw(2027)`로 대상을 골라 `targets.json`을 쓴다. 이미 파일이 있으면 `check_targets`로 비교만 한다. 마지막에 `<n> targets (<m> top)`을 출력한다.

- [ ] **Step 5: `fetch.py`를 구현한다**

인자 없이 두 스냅샷을 받는다. 파일이 이미 있고 해시가 맞으면 받지 않는다. 받은 뒤 해시가 다르면 파일을 지우고 `SystemExit`한다. `urllib.request`만 쓴다.

- [ ] **Step 6: 테스트와 실제 실행을 확인한다**

Run: `python3 -m pytest tests/iclr2027/test_common.py -q && python3 -I scripts/iclr2027/fetch.py && python3 -I scripts/iclr2027/select.py`
Expected: 테스트 통과. fetch는 두 파일이 이미 있으므로 `ok (cached)` 두 줄. select는 `5215 targets (292 top)`.

- [ ] **Step 7: Commit**

```bash
git add scripts/iclr2027/__init__.py scripts/iclr2027/common.py scripts/iclr2027/fetch.py scripts/iclr2027/select.py tests/iclr2027/test_common.py data/iclr2027/targets.json
git commit -m "Pin the ICLR 2027 Paper Copilot snapshot and select high-score submissions"
```

---

### Task 2: 키워드·분야 집계

**Files:**
- Create: `scripts/iclr2027/trends.py`
- Create: `data/iclr2027/trends.json` (생성물, 커밋)
- Test: `tests/iclr2027/test_trends.py`

**Interfaces:**
- Consumes: `common.load_raw`, `common.is_reviewed_2027`, `common.is_reviewed_2026`, `common.is_top`, `common.text`, `common.ratings`, `select.check_targets`, `topic_trends.T`.
- Produces:
  - `wilson(k: int, n: int, z=1.96) -> list` — 백분율 `[lo, hi]`, 소수 둘째 자리. 공식은 `scripts/areas.py`의 `wilson`과 같다.
  - `topic_counts(texts: list) -> list` — `list(T)` 순서의 편수.
  - `trend_rows(target: list, reviewed27: list, reviewed26: list) -> list` — 인자는 본문 텍스트 목록이다. 행 키: `topic, n_t, n_r27, n_r26, s_t, s_r27, s_r26`(비중 %, 둘째 자리), `ci_t`(= `wilson(n_t, len(target))`), `lift`(= `s_t / s_r27`, 둘째 자리; `n_r27 == 0`이면 `None`), `growth`(= `s_r27 / s_r26`; `n_r26 == 0`이면 `None`), `small_lift`(= `min(n_t, n_r27) < 20`), `small_growth`(= `min(n_r27, n_r26) < 20`).
  - `area_rows(target_rows: list, reviewed27_rows: list) -> list` — 인자는 원본 행이다. 키: `area, name_ko, n_t, n_r27, s_t, s_r27, lift`. `n_t` 내림차순.
  - `trends.json`: `{"N": {raw, active, reviewed27, target, top, reviewed26}, "score_hist": {"<평균 0.25 단위>": 편수}, "topics": [...], "areas": [...]}`. `score_hist`는 심사 중 33,296편의 평균 점수 분포다.

- [ ] **Step 1: 실패하는 테스트를 쓴다**

```python
from iclr2027.trends import wilson, trend_rows, topic_counts
from topic_trends import T

def test_wilson():
    assert wilson(5, 10) == [23.66, 76.34] and wilson(0, 10)[0] == 0.0

def test_trend_rows_lift_and_flags():
    rag = 'we propose a retrieval-augmented generation method'
    target = [rag] * 30 + ['x'] * 70          # 30%
    r27 = [rag] * 100 + ['x'] * 900           # 10%
    r26 = [rag] * 5 + ['x'] * 995             # 0.5%
    row = next(r for r in trend_rows(target, r27, r26) if r['topic'] == 'RAG')
    assert (row['n_t'], row['n_r27'], row['n_r26']) == (30, 100, 5)
    assert row['lift'] == 3.0 and row['growth'] == 20.0
    assert row['small_lift'] is False and row['small_growth'] is True

def test_topic_counts_aligned_with_T():
    assert len(topic_counts(['a CLINICAL study'])) == len(T)
    assert topic_counts(['a CLINICAL study'])[list(T).index('Medical / clinical')] == 1
```

- [ ] **Step 2: 실패를 확인한다** — Run: `python3 -m pytest tests/iclr2027/test_trends.py -q` / Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: `trends.py`를 구현한다.** CLI는 두 원본을 읽고 `check_targets`로 대상을 얻어 `trends.json`을 쓴다. `N`과 RAG·`Medical / clinical` 두 행을 출력한다.

- [ ] **Step 4: 확인한다**

Run: `python3 -m pytest tests/iclr2027/test_trends.py -q && python3 -I scripts/iclr2027/trends.py`
Expected: 테스트 통과. 출력의 N은 `raw 42789, active 33451, reviewed27 33296, target 5215, top 292, reviewed26 13696`.

- [ ] **Step 5: 손으로 한 번 다시 센다.** `RAG` 행의 `n_t`를 `python3 -I -c`로 원본에 정규식을 직접 돌려 센 값과 비교한다(스펙 §9). 같아야 한다.

- [ ] **Step 6: Commit** — `git add scripts/iclr2027/trends.py tests/iclr2027/test_trends.py data/iclr2027/trends.json && git commit -m "Compute keyword and area shares for ICLR 2027 high-score submissions"`

---

### Task 3: LLM 입력 파일, 프롬프트, 검증기

**Files:**
- Create: `scripts/iclr2027/workfiles.py`
- Create: `scripts/iclr2027/validate.py`
- Create: `scripts/iclr2027/subtopic_prompt.md`, `scripts/iclr2027/interest_prompt.md`, `scripts/iclr2027/summary_prompt.md`, `scripts/iclr2027/tree_prompt.md`
- Test: `tests/iclr2027/test_validate.py`

**Interfaces:**
- Consumes: Task 1의 `common`, `select.check_targets`.
- Produces (`workfiles.py`):
  - `MED`, `LLM`, `RET` — `scripts/candidates.py`의 정규식 줄을 **글자 그대로** 복사한다. 원본 스크립트는 import하면 NeurIPS 원본을 읽으므로 import하지 않는다. `OPD = re.compile(r'(on-?policy distill\w*|self-?distill\w*)', re.I)`.
  - `candidate_reasons(text: str) -> list` — `['med_llm', 'rag', 'opd']` 중 해당하는 것. `med_llm`은 `MED`와 `LLM`이 모두 걸릴 때다.
  - CLI 하위 명령 네 개(모두 `WORK` 아래에 쓴다):
    - `subtopics`: `subtopics/<slug>/input.tsv`. `id\t제목\t초록 앞 300자`, `primary_area`마다 하나.
    - `interest`: `interest/input_NN.tsv`. 100줄씩 나누고, 열은 `id\t제목\t초록 전체\t이유(쉼표)`.
    - `top`: `top/input.tsv`. 292편, `id\t제목\t초록 전체`.
    - `tree <key>`: `tree/<key>/input.tsv`. Task 5의 판독 결과로 고른 해당 주제 논문, `id\t제목\t초록 전체\tsummary_ko`.
  - 탭·줄바꿈은 공백으로 바꾼다.
- Produces (`validate.py`):
  - `CATS = ['medical_qa', 'medical_rag', 'medical_agent', 'medical_llm', 'rag']`. `scripts/build.py` 13–19행과 같은 키다.
  - `RAG_SUB = ['agentic-search', 'method', 'graph-rag', 'multimodal-rag', 'robustness-security', 'benchmark-eval', 'efficiency', 'other']`. `scripts/build.py` 21–24행과 같은 키다.
  - `OPD_TYPES = ['on-policy', 'self', 'both']`.
  - `validate_subtopics(vocab: dict, labels: dict, area_of: dict) -> list` — 오류 문장 목록. 다음을 잡는다:
    - `area_of`의 id 누락, 남는 id
    - 태그 0개 또는 3개 이상
    - 그 분야 어휘에 없는 태그
    - 분야 어휘에 `Other` 없음
  - `validate_interest(recs: list, candidate_ids: set) -> list` — 레코드 키는 `id, cats, rag_sub, opd_type, opd_setting, summary_ko`. 다음을 잡는다:
    - 후보마다 레코드가 정확히 하나가 아님
    - `CATS` 밖의 범주
    - `'rag' in cats`인데 `rag_sub`이 `RAG_SUB` 밖, 또는 rag가 아닌데 `rag_sub`이 `None`이 아님
    - `opd_type`이 `None`·`OPD_TYPES` 밖
    - `opd_type`이 있는데 `opd_setting`이 빔
    - `cats` 또는 `opd_type`이 있는데 `summary_ko`가 빔
    - `cats`가 비고 `opd_type`이 `None`인 레코드는 '해당 없음' 판정으로 남긴다.
  - `members(recs: list, key: str) -> list` — `medical_llm`이면 `medical_`로 시작하는 범주가 하나라도 있는 레코드, `rag`이면 `'rag' in cats`, `opsd`이면 `opd_type`이 있는 레코드. 돌려주는 값은 id 정렬 목록이다.
  - `validate_summaries(recs: list, ids: set) -> list` — id마다 `summary_ko`가 비지 않은 레코드가 정확히 하나인지.
  - `validate_tree(tree: dict, ids: set) -> list` — 다음을 잡는다:
    - 키 `summary_ko, insight_ko, branches, unplaced` 누락
    - 갈래에 `name_ko, shift_ko, problem_ko, subs` 누락, 세부 갈래에 `name_ko, desc_ko, papers` 누락
    - `ids` 밖의 id
    - `ids`의 id가 갈래·`unplaced` 전체에서 정확히 한 번이 아님
    - `unplaced` 항목에 `reason`이 없음
  - CLI `validate.py subtopics|interest|top|tree <key>`: `WORK`의 판독 결과를 모아 검증하고, 통과하면 아래로 쓴다. 오류가 있으면 오류를 출력하고 exit 1.
    - `subtopics` → `data/iclr2027/subtopic_labels.json` = `{vocab: {area: [...]}, labels: {id: [...]}}`
    - `interest` → `interest_labels.json` (레코드 목록)
    - `top` → `top_labels.json` (`[{id, summary_ko}]`)
    - `tree <key>` → `branch_<key>.json`
- 프롬프트 네 개(스펙 §5.4–§5.6). 각 파일은 서브에이전트에 그대로 보낼 지시문이고, 대문자 자리표시자(`INPUT_PATH`, `OUTPUT_PATH`, `AREA_NAME`, `N_PAPERS`, `DIR`)를 디스패치 때 바꾼다.
  - `subtopic_prompt.md`: `scripts/subtopic_prompt.md`를 ICLR 2027용으로 고친다. 100편 미만 분야는 세부 주제 4–8개, 각 8편 이상으로 둔다.
  - `interest_prompt.md`: 범주 정의는 `scripts/build.py` 13–24행의 설명을 그대로 옮긴다. NeurIPS 판정 원칙(`REPORT.md` 45·51행)도 옮긴다.
    - 핵심 기여 기준으로 판정한다. RAG를 baseline으로만 쓰거나 지나가듯 언급한 논문은 뺀다.
    - 순수 검색·임베딩 논문과, LLM이 없는 의료 영상·EHR 예측 모델은 뺀다.
    - on-policy/self-distillation 정의는 `scripts/branchmap.py`의 opsd `scope` 문장을 그대로 쓴다. 고전 오프라인 KD와 비전 SSL의 self-distillation은 뺀다.
    - 출력은 `OUTPUT_PATH`에 JSONL 한 줄씩, 입력 순서대로 쓴다. `summary_ko`는 한국어 한 줄이고 60자 안팎이다.
  - `summary_prompt.md`: 최고 점수 292편의 `summary_ko` 한 줄. 문체는 NeurIPS `data/highlight_labels.json`과 같다.
  - `tree_prompt.md`: 출력 스키마는 `data/branch_medical_qa.json`과 같다. 규칙은 다음과 같다.
    - 큰 갈래 3–6개, 갈래마다 세부 갈래 2–4개.
    - `shift_ko`는 "A → B" 꼴로 쓴다.
    - 모든 입력 논문이 갈래나 `unplaced` 중 정확히 한 곳에 들어간다.
    - `summary_ko`(흐름 한 줄), `insight_ko`(두세 문장)를 쓴다.

- [ ] **Step 1: 실패하는 테스트를 쓴다** (`tests/iclr2027/test_validate.py`). 검증기마다 통과 사례 하나와 실패 사례를 둔다. 반드시 들어갈 것:

```python
import re
from iclr2027.workfiles import candidate_reasons
from iclr2027.validate import validate_tree, validate_interest, validate_subtopics, members

def test_regexes_copied_verbatim():
    src = open('scripts/candidates.py').read(); mine = open('scripts/iclr2027/workfiles.py').read()
    for name in ('MED', 'LLM', 'RET'):
        line = next(l for l in src.splitlines() if l.startswith(f'{name} = re.compile'))
        assert line in mine

def test_candidate_reasons():
    assert candidate_reasons('Clinical LLM agents for patients') == ['med_llm']
    assert candidate_reasons('patient outcome prediction from EHR') == []      # medical but no LLM term
    assert 'rag' in candidate_reasons('retrieval-augmented generation')
    assert candidate_reasons('On-Policy Distillation of reasoning') == ['opd']

TREE = lambda papers, unplaced=(): dict(summary_ko='s', insight_ko='i', unplaced=[dict(id=u, reason='r') for u in unplaced],
    branches=[dict(name_ko='b', shift_ko='a → b', problem_ko='p', subs=[dict(name_ko='s', desc_ko='d', papers=list(papers))])])

def test_tree_ok():
    assert validate_tree(TREE(['a', 'b'], ['c']), {'a', 'b', 'c'}) == []

def test_tree_duplicate_id():
    assert any('a' in e for e in validate_tree(TREE(['a', 'a', 'b']), {'a', 'b'}))

def test_tree_missing_and_foreign():
    errs = validate_tree(TREE(['a', 'z']), {'a', 'b'})
    assert any('b' in e for e in errs) and any('z' in e for e in errs)

def rec(i, cats=(), rag_sub=None, opd_type=None, opd_setting='', summary_ko='요약'):
    return dict(id=i, cats=list(cats), rag_sub=rag_sub, opd_type=opd_type, opd_setting=opd_setting, summary_ko=summary_ko)

def test_interest_rules():
    assert validate_interest([rec('a', ['rag'], 'method'), rec('b')], {'a', 'b'}) == []
    assert validate_interest([rec('a', ['rag'])], {'a'})                                  # rag without rag_sub
    assert validate_interest([rec('a', opd_type='self')], {'a'})                          # opd without setting
    assert validate_interest([rec('a', ['medical_qa'], summary_ko='')], {'a'})            # positive without summary
    assert validate_interest([rec('a')], {'a', 'b'})                                      # candidate b not judged

def test_members_medical_rag_in_both():
    recs = [rec('a', ['medical_rag', 'rag'], 'method'), rec('b', ['medical_qa']), rec('c', opd_type='both', opd_setting='LLM')]
    assert members(recs, 'medical_llm') == ['a', 'b'] and members(recs, 'rag') == ['a'] and members(recs, 'opsd') == ['c']

def test_subtopics_rules():
    vocab = {'X': ['T1', 'Other']}; area_of = {'a': 'X', 'b': 'X'}
    assert validate_subtopics(vocab, {'a': ['T1'], 'b': ['T1', 'Other']}, area_of) == []
    assert validate_subtopics(vocab, {'a': ['T9']}, area_of)                              # unknown tag and missing b
    assert validate_subtopics({'X': ['T1']}, {'a': ['T1'], 'b': ['T1']}, area_of)         # vocab without Other
```

- [ ] **Step 2: 실패를 확인한다** — Run: `python3 -m pytest tests/iclr2027/test_validate.py -q` / Expected: FAIL (`ModuleNotFoundError`)

- [ ] **Step 3: `workfiles.py`, `validate.py`, 프롬프트 네 개를 구현한다**

- [ ] **Step 4: 확인한다**

Run: `python3 -m pytest tests/iclr2027 -q && python3 -I scripts/iclr2027/workfiles.py subtopics && python3 -I scripts/iclr2027/workfiles.py interest && python3 -I scripts/iclr2027/workfiles.py top`
Expected: 테스트 통과.
- `subtopics`는 21개 폴더를 만들고, 줄 수 합계가 5215다.
- `interest`는 후보 합집합 편수와 이유별 편수를 출력한다. 이유별로 `med_llm 206`, `rag 470`, `opd 166`이 나와야 한다(스펙 §5.5).
- `top`은 292줄이다.

- [ ] **Step 5: Commit** — `git add scripts/iclr2027/workfiles.py scripts/iclr2027/validate.py scripts/iclr2027/*_prompt.md tests/iclr2027/test_validate.py && git commit -m "Add LLM labeling inputs, prompts and validators for ICLR 2027"`

---

### Task 4: 세부 주제 판독 (LLM)

**Files:**
- Create: `data/iclr2027/subtopic_labels.json` (`validate.py subtopics`의 출력)

**Interfaces:**
- Consumes: `WORK/subtopics/<slug>/input.tsv`, `scripts/iclr2027/subtopic_prompt.md`.
- Produces: `subtopic_labels.json` = `{vocab: {primary_area: [태그...]}, labels: {id: [태그 1–2개]}}`. Task 8이 쓴다.

- [ ] **Step 1: 판독 묶음을 정한다.** 21개 분야를 묶음 9개 이하로 나눈다. 묶음마다 대략 500–800편이 되게 한다. 814·767편 분야는 혼자 하나씩 맡는다.
- [ ] **Step 2: 서브에이전트를 띄운다.** `Agent`(general-purpose)로 묶음마다 하나씩, 한 메시지에 동시에 띄운다. 프롬프트는 `subtopic_prompt.md` 내용에 분야별 `AREA_NAME`, `N_PAPERS`, `DIR`(= `WORK/subtopics/<slug>`)을 채운 것이다. 한 묶음에 분야가 여럿이면 분야 순서대로 처리하라고 덧붙인다.
- [ ] **Step 3: 병합하고 검증한다**

Run: `python3 -I scripts/iclr2027/validate.py subtopics`
Expected: 오류 없이 `5215 papers, <k> sub-topics in 21 areas`. 오류가 난 분야는 그 분야만 다시 맡긴다.
- [ ] **Step 4: 눈으로 확인한다.** 무작위 10편의 제목과 태그를 출력해 읽는다. 맞지 않는 것이 3편 이상이면 그 분야를 다시 맡긴다.
- [ ] **Step 5: Commit** — `git add data/iclr2027/subtopic_labels.json && git commit -m "Label sub-topics for ICLR 2027 high-score submissions"`

---

### Task 5: 관심 분야 판독과 최고 점수 요약 (LLM)

**Files:**
- Create: `data/iclr2027/interest_labels.json`, `data/iclr2027/top_labels.json`

**Interfaces:**
- Consumes: `WORK/interest/input_NN.tsv`, `WORK/top/input.tsv`, `interest_prompt.md`, `summary_prompt.md`, `validate.members`.
- Produces: `interest_labels.json`(후보마다 레코드 하나, Task 3 형식)과 `top_labels.json`(`[{id, summary_ko}]` 292개). Task 6, 7, 9가 쓴다.

- [ ] **Step 1: 1차 판독.** `input_NN.tsv` 파일마다 서브에이전트 하나를 띄운다. 한 번에 9개 이하로, 끝나면 다음 묶음을 띄운다. 출력은 `WORK/interest/out_NN.jsonl`이다.
- [ ] **Step 2: 2차 재검토.** NeurIPS `REPORT.md` 45행 방식을 따른다. 1차에서 '해당 없음'이 된 후보 중 제목에 `MED`·`RET`·`OPD`가 걸리는 논문을 모아 `WORK/interest/recheck.tsv`로 만든다. 서브에이전트 하나가 초록 전문을 다시 읽고, 바뀐 판정만 `recheck_out.jsonl`에 쓴다. `validate.py interest`는 이 파일의 레코드로 1차 판정을 덮어쓴다.
- [ ] **Step 3: 최고 점수 요약.** `WORK/top/input.tsv`를 두 몫으로 나눠 서브에이전트 두 개를 띄운다. 출력은 `WORK/top/out_1.jsonl`, `out_2.jsonl`이다.
- [ ] **Step 4: 병합하고 검증한다**

Run: `python3 -I scripts/iclr2027/validate.py interest && python3 -I scripts/iclr2027/validate.py top`
Expected: 오류 없음. interest는 범주별 편수와 `members` 세 개(`medical_llm`, `rag`, `opsd`)의 편수를 출력하고, top은 `292 summaries`를 출력한다.
- [ ] **Step 5: 무작위 20편을 대조한다**(스펙 §9). 판정 레코드 20개를 무작위로 골라 제목·초록과 함께 출력하고, 직접 읽어 판정이 맞는지 본다. 틀린 것은 고치고, 몇 편 틀렸는지 완료 보고에 적는다.
- [ ] **Step 6: Commit** — `git add data/iclr2027/interest_labels.json data/iclr2027/top_labels.json && git commit -m "Judge ICLR 2027 interest-area papers and summarize top-score papers"`

---

### Task 6: 연구 흐름 트리 (LLM)

**Files:**
- Create: `data/iclr2027/branch_medical_llm.json`, `data/iclr2027/branch_rag.json`, `data/iclr2027/branch_opsd.json`

**Interfaces:**
- Consumes: `validate.members`, `workfiles.py tree <key>`, `tree_prompt.md`.
- Produces: 스펙 §5.6 스키마의 트리 세 개. Task 7과 Task 9가 쓴다.

- [ ] **Step 1: 입력을 만든다** — Run: `for k in medical_llm rag opsd; do python3 -I scripts/iclr2027/workfiles.py tree $k; done` / Expected: 주제별 편수 출력. 이 값은 Task 5에서 `members`가 출력한 편수와 같아야 한다.
- [ ] **Step 2: 서브에이전트 세 개를 동시에 띄운다.** 주제마다 하나다. 출력은 `WORK/tree/<key>/tree.json`이다.
- [ ] **Step 3: 검증한다** — Run: `for k in medical_llm rag opsd; do python3 -I scripts/iclr2027/validate.py tree $k; done` / Expected: 오류 없음. 오류가 나면 그 주제만 오류 문장을 붙여 다시 맡긴다.
- [ ] **Step 4: Commit** — `git add data/iclr2027/branch_*.json && git commit -m "Map research branches for ICLR 2027 medical LLM, RAG and OPSD papers"`

---

### Task 7: 흐름 지도 페이지

**Files:**
- Create: `scripts/iclr2027/branchmap_template.html` (`scripts/branchmap_template.html`을 복사해 고침)
- Create: `scripts/iclr2027/branchmap.py`
- Create: `iclr2027/medical_llm.html`, `iclr2027/rag.html`, `iclr2027/opsd.html` (생성물)
- Test: `tests/iclr2027/test_pages.py`

**Interfaces:**
- Consumes: `branch_<key>.json`, `interest_labels.json`, `top_labels.json`, `common.load_raw`, `select.check_targets`, `common.ratings`, `common.is_top`, `common.openreview_url`.
- Produces: `render(key: str, tree: dict, rows: dict, labels: dict) -> str` — 페이지 HTML. 인자는 다음과 같다.
  - `rows`: id → 원본 행.
  - `labels`: id → interest 레코드.
- 템플릿 복사본에서 고칠 것:
  - `NeurIPS 2026 · {{N}}편` → `ICLR 2027 고득점 제출 · {{N}}편`.
  - 통계 칸의 `Oral·Spotlight`를 "최고 점수(평균 3.5+)"로 바꾼다. 이 칸에는 `is_top`인 논문 수를 넣는다.
  - 출처·심사 중 문구 자리 `{{SOURCE}}`를 추가한다.
- 카드(NeurIPS `branchmap.py`의 `card`와 같은 구조)는 다음을 보여 준다.
  - 제목 링크: OpenReview.
  - `summary_ko`.
  - 태그: 점수(예: `3·3·4 · 평균 3.33`), 그리고 주제별 태그 하나. `rag`이면 `rag_sub` 이름, `opsd`이면 증류 유형과 `opd_setting`, `medical_llm`이면 의료 범주 이름.
  - `is_top`이면 배지 "최고 점수".
- 제목은 NeurIPS `branchmap.py`의 `clean`(TeX 기호 치환, `$`·`{}` 제거)을 거친 뒤 `html.escape`한다. `clean`은 import하지 않고 복사한다. `branchmap.py`는 import하면 NeurIPS 데이터를 읽기 때문이다.

- [ ] **Step 1: 실패하는 테스트를 쓴다**

```python
from iclr2027.branchmap import render

def fixture(title='A $\\alpha$ <b>RAG</b> & co', author='Jane Doe'):
    rows = {'p1': dict(id='p1', title=title, abstract='x', rating='4;4;3', status='Active', author=author, aff='Acme Univ')}
    labels = {'p1': dict(id='p1', cats=['rag'], rag_sub='method', opd_type=None, opd_setting='', summary_ko='요약')}
    tree = dict(summary_ko='흐름', insight_ko='통찰', unplaced=[], branches=[dict(name_ko='갈래', shift_ko='a → b', problem_ko='p',
                subs=[dict(name_ko='세부', desc_ko='d', papers=['p1'])])])
    return tree, rows, labels

def test_card_escapes_html():
    html = render('rag', *fixture())
    assert '<b>RAG</b>' not in html and '&lt;b&gt;RAG&lt;/b&gt;' in html and 'α' in html and '$' not in html.split('<body')[1]

def test_no_author_in_page():
    html = render('rag', *fixture())
    assert 'Jane Doe' not in html and 'Acme Univ' not in html

def test_links_and_score():
    html = render('rag', *fixture())
    assert 'https://openreview.net/forum?id=p1' in html and '평균 3.67' in html and '최고 점수' in html
    assert '{{' not in html and 'neurips.cc' not in html
```

- [ ] **Step 2: 실패를 확인한다** — Run: `python3 -m pytest tests/iclr2027/test_pages.py -q` / Expected: FAIL
- [ ] **Step 3: 템플릿 복사본과 `branchmap.py`를 구현한다.** CLI는 `iclr2027/` 폴더에 세 페이지를 쓰고, 페이지별 편수·갈래 수·KB를 출력한다.
- [ ] **Step 4: 확인한다** — Run: `python3 -m pytest tests/iclr2027 -q && python3 -I scripts/iclr2027/branchmap.py` / Expected: 테스트 통과, 세 페이지 생성. 페이지별 편수는 Task 6 Step 1의 편수와 같다.
- [ ] **Step 5: Commit** — `git add scripts/iclr2027/branchmap.py scripts/iclr2027/branchmap_template.html tests/iclr2027/test_pages.py iclr2027/*.html && git commit -m "Render ICLR 2027 research branch-map pages"`

---

### Task 8: 탐색기 페이지

**Files:**
- Create: `scripts/iclr2027/explorer_template.html` (`scripts/explorer_template.html`을 복사해 고침)
- Create: `scripts/iclr2027/explorer.py`
- Create: `iclr2027/explorer.html` (생성물)
- Modify: `tests/iclr2027/test_pages.py` (테스트 추가)

**Interfaces:**
- Consumes: `subtopic_labels.json`, `select.check_targets`, `common.*`, `topic_trends.T`.
- Produces: `explorer_rows(ids: list, raw: dict, sub: dict) -> dict` — 템플릿의 `/*DATA*/null` 자리에 넣을 데이터다. 키 구성은 NeurIPS `explorer.py`의 `data`와 같다. 칸별 내용:
  - `rows`: NeurIPS 행 구조(`scripts/explorer.py` 39–43행)를 따른다.
    - 저자 칸은 `''`이다.
    - 초록은 공백을 정리한 뒤 420자에서 자르고 `…`을 붙인다.
    - 발표 형식 칸은 점수 등급 인덱스다. 0 = 최고 점수(평균 3.5+), 1 = 그 외.
    - 트랙 칸은 0이다.
    - 분야 칸은 `primary_area` 코드다. 코드는 `AREA_KO`의 순서를 두 자리 문자열로 쓴 `'00'`–`'20'`이다.
    - 점수 문자열(예: `3·3·4 (3.33)`)을 마지막 칸 뒤에 덧붙인다.
  - `areas`: 코드 → 한국어 이름.
  - `fmts`: `['최고 점수 (평균 3.5+)', '전원 3점 이상']`.
  - `trks`: `['ICLR 2027']`.
- 템플릿 복사본에서 고칠 것:
  - 카드 링크(원본 188행의 `neurips.cc/virtual/2026/poster/${p.id}`)를 `https://openreview.net/forum?id=${p.id}`로 바꾼다.
  - 저자 줄(`.au`)을 없앤다.
  - "발표 형식" 필터 이름을 "점수"로, 트랙 필터는 숨긴다.
  - 카드에 점수 문자열을 보인다.
  - 제목·소개 문구를 ICLR 2027 고득점 제출 논문으로 바꾸고, Global Constraints의 출처·심사 중 문구를 넣는다.

- [ ] **Step 1: 실패하는 테스트를 추가한다**

```python
from iclr2027.explorer import explorer_rows

def test_rows_strip_tex_and_no_author():
    raw = {'p1': dict(id='p1', title='$\\mathcal{O}(n)$ Attention', abstract='a ' * 400, rating='4;4;3', status='Active',
                      primary_area='generative models', author='Jane Doe')}
    d = explorer_rows(['p1'], raw, {'vocab': {'generative models': ['T', 'Other']}, 'labels': {'p1': ['T']}})
    r = d['rows'][0]
    assert '$' not in r[1] and r[2] == '' and r[3].endswith('…') and len(r[3]) <= 421 and r[4] == 0
    assert 'Jane Doe' not in str(d)
```

- [ ] **Step 2: 실패를 확인한다** — Run: `python3 -m pytest tests/iclr2027/test_pages.py -q` / Expected: FAIL (`ImportError: explorer_rows`)
- [ ] **Step 3: 템플릿 복사본과 `explorer.py`를 구현한다**
- [ ] **Step 4: 확인한다** — Run: `python3 -m pytest tests/iclr2027 -q && python3 -I scripts/iclr2027/explorer.py` / Expected: 테스트 통과. `iclr2027/explorer.html 5215 papers, <k> sub-topics, 58 keyword topics, <n> KB` 출력.
- [ ] **Step 5: Commit** — `git add scripts/iclr2027/explorer.py scripts/iclr2027/explorer_template.html tests/iclr2027/test_pages.py iclr2027/explorer.html && git commit -m "Render the ICLR 2027 high-score paper explorer"`

---

### Task 9: 리포트 페이지

**Files:**
- Create: `scripts/iclr2027/report_template.html` (새 파일)
- Create: `scripts/iclr2027/insights.py`
- Create: `scripts/iclr2027/report.py`
- Create: `iclr2027/report.html` (생성물)
- Modify: `tests/iclr2027/test_pages.py`

**Interfaces:**
- Consumes: `trends.json`, `interest_labels.json`, `top_labels.json`, `branch_*.json`, `subtopic_labels.json`, `common.*`, `select.check_targets`.
- Produces:
  - `facts(trends: dict, interest: list, top: list) -> dict` — `insights.py` 문장에 끼워 넣을 숫자. 키 이름은 구현자가 정한다.
  - `fill(template: str, facts: dict) -> str` — `template.format(**facts)`이다. 없는 키는 `KeyError`로 빌드를 멈춘다. 이렇게 해서 문장 속 숫자가 집계와 어긋나지 않게 한다(스펙 §7).
  - `insights.py`의 `NOTES: list`(관찰)와 `NEXT_TOPICS: list`(다음 연구 주제 제안, `dict(title, why)`)에 들어가는 숫자는 모두 `{키}` 자리표시자로 쓴다.
- `report_template.html`: `scripts/interests_template.html`의 `<head>`(글꼴 링크), `:root` 토큰, 다크 모드 블록, 기본 타이포그래피를 복사한다. 본문은 `report.py`가 HTML로 만들어 자리표시자에 넣는다. 섹션 순서(스펙 §2-2):
  1. **전체 구성.** 원본 42,789 → 심사 중 33,451 → 리뷰 3개 이상 33,296 → 대상 5,215 → 최고 점수 292. 심사 중 논문의 평균 점수 분포(`score_hist`)와 대상 기준선을 함께 보인다.
  2. **분야.** `areas` 표(대상 편수, 대상 안 비중, 심사 중 안 비중, lift)와 막대 차트.
  3. **키워드 트렌드.** 산점도는 x = `growth`(작년 대비), y = `lift`(리뷰어 선호)다. `small_lift` 또는 `small_growth`인 키워드는 차트에서 뺀다. 전체 표는 접기 안에 둔다. 스펙 §5.8의 단서 두 개를 적는다(2027에 앞으로 철회될 논문이 섞임, 2026과 점수 척도가 다름).
  4. **관심 분야.** 세 주제마다 트리의 `summary_ko`와 `insight_ko`, 해당 흐름 지도 페이지 링크(상대 경로 `medical_llm.html` 등)를 둔다. 갈래마다 이름, `shift_ko`, 편수, 대표 논문 최대 3편을 보인다. 대표 논문은 세부 갈래마다 첫 논문을 차례로 고르고, OpenReview로 링크한다(NeurIPS `data/research_flows.json`의 한 줄 + 대표 논문 구성).
  5. **관심 분야 논문 목록.** 판정된 논문 전체. 범주 칩 필터와 검색창을 두고, 카드에 `summary_ko`와 점수를 보인다.
  6. **최고 점수 논문 292편.** 분야별로 묶고 `summary_ko`를 단다.
  7. **관찰과 다음 연구 주제.** `fill`을 거친 `NOTES`, `NEXT_TOPICS`.
  8. **어떻게 모았나.** 출처와 스냅샷 해시, 기준, LLM 판독(사람 검수 없음), 저자·기관을 뺀 이유(스펙 §3).

- [ ] **Step 1: 실패하는 테스트를 추가한다**

```python
import pytest
from iclr2027.report import fill

def test_fill_missing_key_fails():
    assert fill('RAG ×{rag_lift}', {'rag_lift': 1.4}) == 'RAG ×1.4'
    with pytest.raises(KeyError):
        fill('{nope}', {})
```

- [ ] **Step 2: 실패를 확인한다** — Run: `python3 -m pytest tests/iclr2027/test_pages.py -q` / Expected: FAIL
- [ ] **Step 3: 집계를 읽고 `insights.py`를 쓴다.** `trends.json`, 트리 세 개, 판정 결과를 직접 읽고 관찰 4–6개와 제안 3–5개를 쓴다. 숫자는 모두 자리표시자로 둔다.
- [ ] **Step 4: 템플릿과 `report.py`를 구현한다**
- [ ] **Step 5: 확인한다** — Run: `python3 -m pytest tests/iclr2027 -q && python3 -I scripts/iclr2027/report.py` / Expected: 테스트 통과, `iclr2027/report.html <n> KB` 출력. 남은 자리표시자를 찾는 `grep -oE '\{[a-z_0-9]+\}|\{\{[A-Z_]+\}\}' iclr2027/report.html`의 결과가 비어 있어야 한다.
- [ ] **Step 6: Commit** — `git add scripts/iclr2027/report.py scripts/iclr2027/report_template.html scripts/iclr2027/insights.py tests/iclr2027/test_pages.py iclr2027/report.html && git commit -m "Render the ICLR 2027 high-score submission report"`

---

### Task 10: README 링크와 전체 검증

**Files:**
- Modify: `scripts/build.py:287-345` (README 생성 부분만)
- Modify: `README.md` (생성물)

**Interfaces:**
- Consumes: 앞 작업의 모든 생성물.

- [ ] **Step 1: 고치기 전에 `build.py`를 돌려 diff가 비는지 본다**

Run: `python3 scripts/build.py && git status --porcelain`
Expected: 출력 없음. 출력이 있으면 멈추고 보고한다. `build.py`는 `interests.html`·`REPORT.md`·`HIGHLIGHTS.md`·`data/papers.csv`도 다시 쓰므로, 이 단계에서 이미 바뀌면 ICLR 작업과 섞인다.
- [ ] **Step 2: README 생성 부분을 고친다.** 다음만 바꾼다. 표의 행에는 편수 같은 변하는 숫자를 넣지 않는다.
  - 소개 두 번째 문장 뒤에 한 문장을 더한다: `ICLR 2027은 결정 발표 전, 리뷰어 전원이 3점 이상을 준 심사 중 제출 논문을 같은 방식으로 정리했다.`
  - `여섯 페이지는` → `열한 페이지는`.
  - 웹 페이지 표의 `med_datasets` 행 뒤에 다섯 행을 넣는다:
    - `[ICLR 2027 고득점 제출 리포트]({BASE}/iclr2027/report.html)` — 분야·키워드 트렌드·관심 분야·최고 점수 논문
    - `[ICLR 2027 논문 탐색기]({BASE}/iclr2027/explorer.html)` — 고득점 제출 논문을 분야·세부 주제·키워드·점수로 걸러 보기
    - `[ICLR 2027 의료 LLM 연구 지도]({BASE}/iclr2027/medical_llm.html)`
    - `[ICLR 2027 RAG·검색 에이전트 연구 지도]({BASE}/iclr2027/rag.html)`
    - `[ICLR 2027 On-policy·Self-distillation 연구 지도]({BASE}/iclr2027/opsd.html)`
  - 파일 표에 행 하나를 넣는다: `` `iclr2027/`, `data/iclr2027/`, `scripts/iclr2027/` `` — ICLR 2027 페이지, 판독·집계 결과, 생성 코드.
  - 재현 코드 블록 끝에 두 줄을 더한다:
    - `python3 -I scripts/iclr2027/fetch.py && python3 -I scripts/iclr2027/select.py && python3 -I scripts/iclr2027/trends.py`
    - `python3 -I scripts/iclr2027/branchmap.py && python3 -I scripts/iclr2027/explorer.py && python3 -I scripts/iclr2027/report.py`
- [ ] **Step 3: 다시 생성하고 diff 범위를 확인한다**

Run: `python3 scripts/build.py && git status --porcelain`
Expected: ` M README.md`, ` M scripts/build.py` 두 줄뿐이다.
- [ ] **Step 4: 저자 유출이 없는지 확인한다.** Run: `python3 -I -c` 한 줄로 2026 원본(`author`가 채워진 파일)의 저자 이름 집합과 2027 대상 원본의 `author`·`aff` 값을 모은다. 그런 다음 `iclr2027/*.html` 다섯 파일에 그중 하나라도 들어 있는지 센다. 2027 원본은 지금 비어 있으므로 2026 이름으로 우연히 겹치는지만 본다. 3글자 이상 이름만 센다. / Expected: 0. 0이 아니면 겹친 문자열을 출력해, 저자 필드에서 온 것인지(실패) 제목 속 단어인지(무시) 판단한다.
- [ ] **Step 5: 휴대폰 너비에서 확인한다.**
  - 저장소 루트에서 `python3 -m http.server 8765`를 백그라운드로 띄운다.
  - `claude-in-chrome` 스킬로 다섯 페이지를 하나씩 연다. 창 너비는 390px로 둔다.
  - 페이지마다 `document.documentElement.scrollWidth <= window.innerWidth`가 `true`인지 JS로 확인한다.
  - 각 페이지의 링크 하나가 OpenReview forum 주소인지도 확인한다.
  - 끝나면 서버를 끈다.
- [ ] **Step 6: 전체 테스트를 돌린다** — Run: `python3 -m pytest tests -q` / Expected: 기존 `tests/venues`를 포함해 모두 통과.
- [ ] **Step 7: Commit** — `git add scripts/build.py README.md && git commit -m "Link the ICLR 2027 pages from the README"`
