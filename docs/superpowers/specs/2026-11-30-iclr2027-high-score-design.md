# ICLR 2027 고득점 제출 논문 정리 — 설계

작성일 2026-11-30. NeurIPS 2026 정리(`interests.html`, `explorer.html`, `medical_qa.html`, `opsd.html`, `med_datasets.html`)와 같은 방식으로 **ICLR 2027 제출 논문 중 리뷰 점수가 확실히 높은 논문**을 정리해, 결정 발표 전에 ICLR의 연구 흐름을 파악한다.

## 1. 의도

사용자는 ICLR 2027에서 지금 어떤 연구 흐름이 보이는지 알고 싶다. 채택 발표(12-16 예정, 미확인)를 기다리지 않고, 리뷰어 전원이 accept 쪽으로 본 논문만 골라 NeurIPS 2026 때처럼 분야 → 세부 주제 → 관심 분야(의료·RAG·on-policy/self-distillation) → 연구 흐름 지도 순서로 본다.

## 2. 목표

1. **대상 논문 표.** ICLR 2027 심사 중 제출 논문에서 §5.2 기준을 통과한 논문(스냅샷 기준 5,215편)을 하나의 표로 만든다. 열: OpenReview id, 제목, 초록, TLDR, 키워드, `primary_area`, 리뷰어별 점수와 평균, OpenReview 링크.
2. **분석 리포트 페이지.** NeurIPS `interests.html`에 대응하는 페이지. 전체 구성 → 분야 → 키워드 트렌드 → 관심 분야 → 관심 분야 논문 목록 → 하이라이트 → 관찰과 다음 연구 주제 제안.
3. **탐색기 페이지.** NeurIPS `explorer.html`에 대응. 5,215편 전체를 분야·세부 주제·키워드 주제·점수로 걸러 본다.
4. **연구 흐름 지도 3개.** NeurIPS `medical_qa.html`·`opsd.html`에 대응하는 갈래 트리 페이지: 의료 LLM, RAG·검색 에이전트, on-policy·self-distillation.

## 3. 비목표 (이번에 하지 않는다)

- **저자·기관.** 심사 중이라 데이터에 저자가 없다(§4). arXiv 제목 매칭으로 저자를 붙이는 것도 하지 않는다. 이 저장소의 페이지는 GitHub Pages로 공개되므로, 심사 중인 논문을 저자와 공개적으로 잇지 않기 위해서다. "잘 알려진 기관이 이끈 연구" 섹션도 같은 이유로 뺀다. 결정 뒤 후속 작업에서 다룬다(§8).
- **채택 여부.** 결정 뒤 후속 작업.
- **심사 중 33,296편 전체의 LLM 분류.** 전체 제출 논문은 키워드 정규식 비교의 분모로만 쓴다.
- **Medical QA 벤치마크 실험 여부 판정**(NeurIPS의 `scripts/medqa_bench/`). arXiv 본문이 필요하다. 그리고 고득점 논문 중 의료 QA 용어가 나오는 논문은 10편뿐이다(§4).
- **데이터셋 트랙 의료 페이지**(NeurIPS `med_datasets.html`). ICLR에는 별도 트랙이 없다. `primary_area = datasets and benchmarks`의 의료 논문은 LLM 계열이면 의료 LLM 흐름 지도 안에 들어간다.
- **`trends.html`(학회 연구 동향)에 ICLR 2027 추가.** 그 페이지는 학회별 채택 main 논문을 센다. 고득점 제출 논문을 섞으면 기준이 달라진다.
- **NeurIPS 스크립트의 일반화.** §6 접근 방식 참고.

## 4. 데이터 원천 (2026-11-30 직접 받아 확인한 값)

- **OpenReview 직접 수집은 못 한다.** 로그인 없는 API 요청이 `ChallengeRequiredError (Challenge verification required)`로 막힌다(curl, `openreview-py` 둘 다 확인). 사용자는 OpenReview 계정을 만들지 않기로 했다. 이 확인 장치를 우회하지 않는다.
- **Paper Copilot 공개 데이터를 쓴다.** GitHub `papercopilot/paperlists`의 `iclr/iclr2027.json`(Git LFS).
  - 받은 곳: `https://media.githubusercontent.com/media/papercopilot/paperlists/main/iclr/iclr2027.json`
  - 크기 210,876,342바이트, SHA-256 `e42978e1f830d5afa457265c1984cd9a6ca50f107d511bf69e42c4da818c6955`(LFS 포인터의 oid와 일치). 저장소 마지막 push 2026-11-30T00:16:13Z.
  - 저장소에 라이선스가 없다(`gh api repos/papercopilot/paperlists` → `license: null`). 데이터 자체는 OpenReview 공개 페이지에서 온 것이다. 원본 파일은 재배포하지 않고(`data/raw/`, git 제외), 페이지에 출처로 Paper Copilot을 밝힌다.
  - 이 파일은 매일 갱신된다. 이번 작업은 위 스냅샷에 고정한다(§5.10). 이 스냅샷을 담은 커밋은 `6a411a913f80d4ddca813ce35e479949357b2f73`(2026-11-30T00:14:30Z)이다. 그 커밋의 LFS 포인터 oid가 위 SHA-256과 같고, 커밋을 박은 주소 `https://media.githubusercontent.com/media/papercopilot/paperlists/6a411a913f80d4ddca813ce35e479949357b2f73/iclr/iclr2027.json`이 응답한다(HTTP 206, 앞 100바이트 요청).
- **구성.** 42,789편: `status` Active 33,451, Withdraw 7,132, Desk Reject 2,206. `track`은 모두 `main`.
- **필드.** `title`, `abstract`, `tldr`, `keywords`(`;` 구분), `primary_area`(21종), `site`(OpenReview forum URL), `rating`·`confidence`·`soundness`·`informativeness`·`presentation`(리뷰어별 값, `;` 구분), `id`(= OpenReview forum id). `author`·`aff` 등 저자 필드는 모두 빈 문자열이다.
- **점수 척도는 1–4다.** 데이터의 개별 rating 값은 1(13,834개), 2(46,974), 3(38,970), 4(3,898)뿐이다. 각 값의 뜻은 공식 문서로는 확인하지 못했다(iclr.cc 접속 불가). r/MachineLearning 글의 미러([prismix.dev](https://prismix.dev/news/06803887a0b1))에 1: Clear rejection, 2: Weak rejection, 3: Weak acceptance, 4: Clear acceptance로 나온다.
- **리뷰 수.** Active 논문 중 리뷰 2개 155편, 3개 30,136, 4개 2,855, 5개 이상 305. 리뷰 3개 이상은 33,296편이다.
- **비교용 작년 데이터.** 두 가지가 있다.
  - `data/venues/iclr2026.json.gz`: ICLR 2026 채택 5,351편. 열은 `venue, year, id, title, track, decision, url, authors, inst`이고 **초록이 없다**. 이번 작업에는 쓰지 않는다.
  - Paper Copilot `iclr/iclr2026.json`: 커밋 `c1972ecffe42c402c3b840052d65a9d2159df6ae`(2026-11-14T05:50:40Z), 109,546,539바이트, SHA-256 `3f5dd3a3b6279b8807cc2390974f2073fbb42cce7c52c8aa4a937c661a602165`. 2026-11-30에 `data/raw/papercopilot_iclr2026/`로 받았다. 22,748편이고, main 심사를 끝까지 거친 논문은 `status` Reject 8,345 + Poster 5,127 + Oral 224 = 13,696편이다(그 밖에 Withdraw 5,210, Desk Reject 908, 워크숍 항목들). 초록은 22,662편에 있다. 점수는 0–10 척도라 2027과 직접 비교할 수 없다. **결정 뒤에도 `author`는 채워져 있지만 `aff`는 13,696편 모두 비어 있다.** 이 파일을 쓰는 것은 빌더 검토 뒤 내가 정했다(§5.8).

## 5. 결정한 것

### 5.1 접근 방식

| | 방식 | 장점 | 단점 |
|---|---|---|---|
| **A (선택)** | ICLR 2027 전용 파이프라인을 따로 둔다: `scripts/iclr2027/`, `data/iclr2027/`, 페이지는 `iclr2027/` 폴더 | NeurIPS 스크립트·페이지를 건드리지 않아 회귀 위험이 없다 | 코드가 일부 중복된다 |
| B | 기존 스크립트를 학회 파라미터로 일반화 | 다음 학회 추가가 쉽다 | Oral·Spotlight, 2025 대비, 트랙 같은 NeurIPS 전용 가정이 스크립트 12개에 박혀 있어 손댈 곳이 많고 기존 페이지 회귀 위험이 있다 |

A를 골랐다(내 판단, 사용자 승인). 기존 템플릿(`scripts/explorer_template.html`, `scripts/branchmap_template.html`, `scripts/interests_template.html`)과 키워드 사전(`scripts/topic_trends.py`의 `T`)은 가져다 쓴다. 템플릿을 고쳐야 하면 복사본을 `scripts/iclr2027/`에 두고 고친다. 원본 템플릿은 그대로 둔다.

### 5.2 대상 논문 (사용자 결정)

- `status == "Active"`이고, 리뷰가 3개 이상이며, **모든 리뷰어의 rating이 3 이상**인 논문.
- 스냅샷 기준 **5,215편**이다(리뷰 3개 이상 33,296편의 15.7%).
- 비교용 다른 기준(같은 스냅샷): 전원 3점 이상이면서 4점이 하나 이상 1,491편, 전원 3점 이상이면서 평균 3.5 이상 292편, 전원 4점 38편.

### 5.3 분야

- 저자가 고른 `primary_area` 21개를 그대로 쓴다. LLM 분야 분류는 하지 않는다. 페이지에는 한국어 짧은 이름을 붙인다.
- 대상 5,215편의 분포는 foundation or frontier models 814편부터 causal reasoning 34편까지다.
- NeurIPS의 14개 분야와는 기준이 달라서, 분야 비중을 학회 간에 비교하지 않는다.

### 5.4 세부 주제

- NeurIPS `scripts/subtopic_prompt.md`와 같은 방식이다. LLM이 분야별로 제목 + 초록 앞 300자를 모두 읽고 세부 주제 어휘를 만든 뒤, 논문마다 1–2개를 붙인다. 키워드 스크립트로 붙이지 않는다.
- 작은 분야(100편 미만)는 세부 주제 수를 줄인다. 구체적인 개수는 빌더가 정한다.

### 5.5 관심 분야 판독

- 1차 후보: NeurIPS `scripts/candidates.py`의 정규식 `MED`, `LLM`, `RET`을 그대로 쓰고, on-policy·self-distillation 정규식 `(on-?policy distill\w*|self-?distill\w*)`(대소문자 무시)를 더한다. 제목 + ` . ` + 초록에 돌린다. 2026-11-30 스냅샷에서 센 편수(`candidates.py`의 정규식 줄을 그대로 실행해 셌다):

  | 범주 | 대상 5,215편 중 | 심사 중 33,296편 중 |
  |---|---:|---:|
  | `MED` | 323 | 2,786 |
  | `MED` 그리고 `LLM` | 206 | 1,682 |
  | `MED` 그리고 `LLM` 아님 | 117 | 1,104 |
  | `RET` | 470 | 3,270 |
  | on-policy·self-distillation | 166 | 860 |

  초안의 151·90·468은 `candidates.py`와 다른 정규식으로 센 값이라 버렸다. 의료 QA 용어(MedQA·PubMedQA·USMLE 등)가 나오는 논문이 10편뿐이라는 관찰은 그대로다.

- 2차: LLM이 후보의 제목과 초록 전체를 읽고 판정한다. NeurIPS 때처럼 두 번 읽는다.
  - 범주: NeurIPS `data/papers.json`과 같은 `medical_qa`, `medical_llm`, `medical_agent`, `medical_rag`, `rag`(+ `rag_sub` 세분), 그리고 on-policy·self-distillation(NeurIPS `opd_papers.json`의 `on-policy` / `self` / `both` 구분). NeurIPS의 의료 범주는 모두 LLM 계열이었다(`data/papers.json`: medical_llm 70, medical_agent 26, medical_qa 25, medical_rag 5).
  - **의료 범위는 LLM 계열만이다(사용자 결정).** NeurIPS와 같다. 의료 1차 후보는 `MED` 그리고 `LLM`인 206편이다. LLM 계열이 아닌 의료 ML(영상·병리·EHR·생체신호 등, `MED`만 걸리는 117편)은 관심 분야에 넣지 않는다.
  - 판정과 함께 한국어 한 줄 요약(`summary_ko`)을 붙인다.

### 5.6 연구 흐름 지도

- 세 주제: 의료 LLM(의료 QA·의료 LLM·의료 에이전트·의료 RAG), RAG·검색 에이전트, on-policy·self-distillation.
- 각 주제의 2차 판정 논문 초록을 LLM이 모두 읽고 트리를 설계한다. 구조는 NeurIPS `data/branch_medical_qa.json`과 같다(`summary_ko`, `insight_ko`, `branches[{name_ko, shift_ko, problem_ko, subs[{name_ko, desc_ko, papers}]}]`, `unplaced`).
- 의료 QA만으로는 10편이라 따로 지도를 만들지 않고 의료 LLM 지도 안의 갈래로 둔다.
- 리포트 페이지의 "관심 분야" 섹션에는 NeurIPS `data/research_flows.json`처럼 주제별 흐름 요약(한 줄 + 대표 논문)을 둔다.

### 5.7 하이라이트

- Oral·Spotlight 정보가 없다. 대신 **전원 3점 이상이면서 평균 3.5 이상인 292편**(대상의 5.6%)을 하이라이트로 쓴다. 비율이 NeurIPS 2026의 Oral·Spotlight 비율 5.27%(README, 7,688편 중 405편)와 비슷하다. *(내 판단)*
- 292편 모두에 한국어 한 줄 요약을 붙인다(NeurIPS `data/highlight_labels.json`처럼).
- 페이지에서는 "하이라이트"가 아니라 "최고 점수 논문"처럼 실제 기준이 드러나는 이름을 쓴다.

### 5.8 키워드 트렌드

`scripts/topic_trends.py`의 키워드 주제마다 아래 두 비교를 낸다.

1. **리뷰어 선호.** 같은 정규식을 제목+초록에 돌려, 리뷰 3개 이상인 심사 중 33,296편 안의 비중과 대상 5,215편 안의 비중을 비교한다. 비(lift)와 95% 신뢰구간(Wilson)을 함께 낸다.
2. **작년 대비.** 같은 정규식을 제목+초록에 돌려, ICLR 2026에서 main 심사를 끝까지 거친 13,696편(Paper Copilot 2026 파일의 Reject + Poster + Oral) 안의 비중과 ICLR 2027 심사 중 33,296편 안의 비중을 비교한다. 같은 단계(제출 후 심사)의 논문끼리 비교하려는 것이다. 2027 쪽에는 앞으로 철회될 논문이 섞여 있다는 점을 페이지에 적는다. *(내 판단, 빌더 검토 뒤 바꿈. 초안은 채택 5,351편의 제목만 비교했는데, 58개 키워드 중 28개가 어느 한 해에 20편 미만으로만 걸려 비교가 대부분 잡음이었다.)*

두 비교 모두, 어느 쪽이든 해당 편수가 20편 미만인 키워드는 표에는 두되 차트와 관찰 문장에는 쓰지 않는다. *(내 판단)*

NeurIPS의 "커진 주제와 주목받은 주제" 산점도는 x = 작년 대비, y = 리뷰어 선호로 바꿔 만든다. *(내 판단)*

### 5.9 페이지

- 위치: 저장소 루트의 `iclr2027/` 폴더. GitHub Pages가 `main` 루트에서 배포하므로 `https://chpark-ml.github.io/ai-paper-trends/iclr2027/<이름>.html`로 열린다.
- 페이지 다섯 개: 리포트, 탐색기, 흐름 지도 3개. 파일 이름은 빌더가 정한다.
- NeurIPS 페이지처럼 한국어 UI, 정적 HTML, 휴대폰에서 열림, 서로 독립적이다. 논문 링크는 OpenReview forum으로만 건다.
- 논문마다 리뷰어별 점수와 평균을 보여 준다.
- 모든 페이지에 데이터 출처(Paper Copilot, 스냅샷 날짜)와 "심사 중 제출 논문이며 채택 여부와 다를 수 있다"를 적는다.
- 저자 이름·소속은 어느 페이지에도 넣지 않는다(§3).
- README는 `scripts/build.py`가 통째로 생성한다(2026-11-12 설계 §6.4). 그래서 ICLR 2027 페이지 링크는 `build.py`의 README 생성 부분에 넣는다. NeurIPS 쪽에서 바뀌는 파일은 이것과 생성된 `README.md`뿐이다.

### 5.10 데이터 보관과 재현

- **스냅샷에 고정한다. 점수가 바뀌어도 다시 고르지 않는다.** *(내 판단, 빌더 검토 뒤 정함)* 목적이 "지금 보이는 흐름"이고, 다시 고를 때마다 새로 들어온 논문을 판독하고 트리를 다시 그리는 일은 결정 뒤 후속 작업(§8)에서 한 번에 하는 편이 낫다.
- 원본: `data/raw/papercopilot/iclr2027.json`, `data/raw/papercopilot_iclr2026/iclr2026.json`(git 제외). 받는 스크립트는 `main`이 아니라 §4의 **커밋을 박은 주소**에서 받고, SHA-256이 §4 값과 다르면 멈춘다.
- 커밋하는 것: `data/iclr2027/` 아래의 대상 논문 표(5,215편의 id와 페이지에 필요한 열), LLM 판독 결과(세부 주제, 관심 분야, 요약, 흐름 트리), 집계. 빌드는 커밋된 대상 논문 표를 기준으로 삼는다. 원본에서 §5.2 기준으로 다시 고른 id 집합이 이 표와 다르면 멈춘다.
- 그래서 고정된 원본 두 개를 다시 받으면 LLM 판독 없이 페이지를 다시 만들 수 있다(NeurIPS와 같은 원칙).
- LLM 판독에 쓴 프롬프트는 `scripts/iclr2027/`에 남긴다(NeurIPS의 `area_prompt.md`, `subtopic_prompt.md`처럼).

## 6. 이렇게 되면 실패다 (반목표)

- **심사 중 논문에 저자를 공개적으로 붙인다.** 저자 이름이나 소속이 ICLR 2027 페이지 어디에든 나오면 실패다.
- **NeurIPS 페이지가 바뀐다.** 기존 다섯 HTML과 `data/` 아래 기존 파일의 git diff가 비어 있어야 한다.
- **대상 논문이 조용히 바뀐다.** 페이지는 §4 스냅샷의 5,215편만 다룬다. 원본이 스냅샷과 다르면 빌드가 멈춰야 한다(§5.10).
- **채택 논문인 것처럼 보인다.** 페이지 제목과 설명에 "제출 논문"이 드러나야 한다.
- **LLM 판독을 키워드 스크립트로 대신한다.** 세부 주제·관심 분야·흐름 트리는 LLM이 읽고 판단한 결과여야 한다(NeurIPS 프롬프트와 같은 원칙).

## 7. 빌더에게 맡기는 것

- 스크립트 구조와 파일 이름. 단, §5.1의 폴더 구분은 지킨다.
- 페이지 파일 이름과 페이지 안 차트 형태.
- LLM 판독 작업을 나누는 방법(배치 크기, 병렬 수). 한 번에 띄우는 서브에이전트는 10개 미만으로 한다.
- 탐색기에서 초록을 얼마나 넣을지(페이지 크기와 맞바꿈).
- `primary_area`의 한국어 이름.
- 관찰과 다음 연구 주제 제안의 문장. NeurIPS `scripts/insights.py`처럼 손으로 쓴 분석이고, 인용하는 숫자는 집계 파일과 맞아야 한다.

## 8. 이후 (이번 범위 밖, 기록만)

- 12-16 결정 뒤 Paper Copilot 파일을 다시 받으면 채택 여부(`status`)와 저자 이름(`author`)은 채워질 것이다. 소속(`aff`)은 비어 있을 가능성이 크다. ICLR 2026 파일이 결정 뒤에도 그랬다(§4). 기관은 iclr.cc 채택 목록(`scripts/venues/fetch.py`가 쓰는 저자 문자열의 소속), arXiv PDF, OpenAlex 중에서 그때 고른다. id를 OpenReview forum id로 유지하는 이유다.
- 그때 대상 논문을 다시 고를지(최종 점수 기준), 새로 들어온 논문만 판독할지도 함께 정한다.
- iclr.cc 채택 목록이 열리면 `scripts/venues/fetch.py iclr 2027`로 `trends.html`에 ICLR 2027 채택 논문을 넣는다.

## 9. 완료 확인

- 커밋을 박은 주소에서 받은 원본의 SHA-256이 §4 값과 같고, 거기에 §5.2 기준을 돌린 id 집합이 커밋된 대상 논문 표(5,215편)와 같다.
- 대상 논문 모두에 세부 주제가 1–2개 붙어 있고, 모두 해당 분야의 어휘 안에 있다(스크립트로 검증).
- 관심 분야 판정을 무작위 20편 골라 제목·초록과 대조했을 때 틀린 것이 없다. 틀린 것이 있으면 보고에 적는다.
- 흐름 트리의 모든 논문 id가 해당 주제의 2차 판정 논문 안에 있고, 판정 논문은 모두 트리나 `unplaced`에 있다.
- 키워드 트렌드 표의 숫자를 정규식으로 다시 세면 같다.
- ICLR 2027 페이지 다섯 개를 grep해서 저자 이름·소속 필드가 나오지 않는다.
- 기존 NeurIPS 다섯 페이지와 기존 `data/` 파일의 git diff가 비어 있다. 바뀐 기존 파일은 `scripts/build.py`(README 생성 부분)와 `README.md`뿐이다. 이를 위해 먼저 고치지 않은 `build.py`를 실행해 diff가 비는지 확인한다. 비지 않으면 멈추고 보고한다.
- 휴대폰 너비에서 다섯 페이지 모두 가로 스크롤 없이 열린다.
