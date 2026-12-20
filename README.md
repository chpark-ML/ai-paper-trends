# AI 학회 논문 동향 — NeurIPS·ICML·ICLR·ACL·EMNLP

NeurIPS·ICML·ICLR·ACL·EMNLP 2025–2026 main 논문에서 키워드를 고르면 학회·연도별 편수와 그 연구를 낸 기관을 보여 주는 동향 페이지가 있다.
그리고 NeurIPS 2026 채택 논문 9,089편을 분야·주제로 나누고, 의료 QA·의료 RAG·의료 에이전트·의료 LLM·RAG·on-policy/self-distillation 논문을 골라 정리했다.
ICLR 2027은 결정 발표 전, 리뷰어 전원이 3점 이상을 준 심사 중 제출 논문을 같은 방식으로 정리했다.

[Codex와 Claude Code 공통 작업 지침](INTENT.md)

## 논문 리뷰와 학회 참관 기록

[논문 리뷰 안내](reviews/README.md)에서 원문 PDF, 한영 대조 번역, 영어 발표 자료와 재생성 방법을 확인할 수 있다.

- [MA-RAG](reviews/ma-rag/summary.md)에서 여러 에이전트가 서로 다른 의료 추론 결과를 조정하는 방법을 다룬다.
- [TCF-EHR](reviews/tcf-ehr/summary.md)에서 불규칙하게 기록된 진료 데이터로 다음 사건과 시점을 예측하는 방법을 다룬다.
- [ICML 2026 참관 보고서](reviews/icml_2026/report/report.pdf)와 [관련 논문 목록](reviews/icml_2026/papers/README.md)을 함께 볼 수 있다.

## 웹 페이지

**[한 화면에서 모두 보기](https://chpark-ml.github.io/ai-paper-trends/)** — 열두 페이지를 메뉴로 오가며 본다. 휴대폰에서도 열리고, 각 페이지는 아래 링크로 따로 열어도 된다.

| 페이지 | 내용 |
|---|---|
| [학회 연구 동향](https://chpark-ml.github.io/ai-paper-trends/trends.html) | 다섯 학회 2025–2026 main 논문에서 키워드별 학회·연도 편수와 기관 순위 |
| [의료 LLM 연구 흐름](https://chpark-ml.github.io/ai-paper-trends/medical_llm_flow.html) | 다섯 학회와 arXiv 2025–2026의 의료 LLM 5,211편: 27개 갈래의 비중 변화, 연구 흐름 6가지, 갈래별 대표·최신 연구, 전체 논문 검색 |
| [관심 분야 리포트](https://chpark-ml.github.io/ai-paper-trends/interests.html) | 학회 전체 → 분야 → 트렌드 → 의료·RAG 순서의 분석, 관심 분야 논문 목록, 하이라이트, 연구 제안 |
| [논문 탐색기](https://chpark-ml.github.io/ai-paper-trends/explorer.html) | 전체 9,089편을 분야·세부 주제(212개)·키워드·발표 형식으로 걸러 보기 |
| [Medical QA 연구 지도](https://chpark-ml.github.io/ai-paper-trends/medical_qa.html) | Medical QA 논문을 갈래로 나눈 연구 흐름 |
| [On-policy·Self-distillation 연구 지도](https://chpark-ml.github.io/ai-paper-trends/opsd.html) | OPD·OPSD 논문을 갈래로 나눈 연구 흐름 |
| [데이터셋 트랙 의료 논문](https://chpark-ml.github.io/ai-paper-trends/med_datasets.html) | Evaluations & Datasets 트랙의 의료 논문 69편을 데이터·평가 종류별 갈래로 정리 |
| [ICLR 2027 고득점 제출 리포트](https://chpark-ml.github.io/ai-paper-trends/iclr2027/report.html) | 분야·키워드 트렌드·관심 분야·최고 점수 논문 |
| [ICLR 2027 고득점 제출 탐색기](https://chpark-ml.github.io/ai-paper-trends/iclr2027/explorer.html) | 고득점 제출 논문을 분야·세부 주제·키워드·점수로 걸러 보기 |
| [ICLR 2027 고득점 제출 · 의료 LLM 연구 지도](https://chpark-ml.github.io/ai-paper-trends/iclr2027/medical_llm.html) | 의료 LLM 논문을 갈래로 나눈 연구 흐름 |
| [ICLR 2027 고득점 제출 · RAG·검색 에이전트 연구 지도](https://chpark-ml.github.io/ai-paper-trends/iclr2027/rag.html) | RAG·검색 에이전트 논문을 갈래로 나눈 연구 흐름 |
| [ICLR 2027 고득점 제출 · On-policy·Self-distillation 연구 지도](https://chpark-ml.github.io/ai-paper-trends/iclr2027/opsd.html) | OPD·OPSD 논문을 갈래로 나눈 연구 흐름 |

## 숫자로 보기

| 항목 | 편수 |
|---|---:|
| NeurIPS 2026 전체 | 9,089 |
| 관심 분야 (의료 100 · RAG 122, 일부 겹침) | 216 |
| On-policy·Self-distillation | 74 |
| 기존 의료 QA 벤치마크로 실험 (그중 의료 QA가 주 타깃) | 51 (10) |
| Oral·Spotlight (발표 형식을 아는 8,865편 중) | 451 |

## 주요 관찰

- **LLM 에이전트만 크게 커졌다.** 14개 분야 중 'LLM 에이전트·도구·검색'의 비중이 2.99% → 6.84%로 오차를 넘어 늘어난 유일한 큰 변화다.
- **의료는 작고 하이라이트가 적다.** 의료·헬스케어 분야는 2.79%이고, Oral·Spotlight 비율이 2.39%(6/251편)로 14개 분야 중 가장 낮다(학회 기준선 5.09%).
- **의료는 데이터셋 트랙에 몰린다.** Evaluations & Datasets 트랙 970편 중 69편(7.1%)이 의료로, Main 트랙(2.5%)의 약 3배다. 그중 40편이 의료 LLM 벤치마크다.
- **의료 LLM 연구의 질문이 '근거'로 옮겨갔다.** 의료×LLM 논문 중 근거·귀속·환각을 다루는 비율이 22.4% → 47.6%, 검색(RAG)은 3.9% → 16.3%.
- **RAG는 agentic search로 흡수되는 중이다.** 'RAG'라는 말을 쓰는 논문 비중은 그대로(×0.95)인데 deep research·search agent는 ×3.67.
- **MedQA 류 벤치마크 실험 논문 51편 중 대부분은 일반 LLM 논문이다.** 의료 QA 자체를 목표로 한 것은 10편이다.

## 파일

| 파일 | 내용 |
|---|---|
| [`REPORT.md`](REPORT.md) | 상세판: 분야·트렌드 표, 관심 분야별 연구 흐름, 216편·의료 QA 벤치마크 논문 목록과 성능 표, 연구 제안 |
| [`HIGHLIGHTS.md`](HIGHLIGHTS.md) | 학회 전체 Oral·Spotlight 451편, 분야별 |
| `interests.html`, `explorer.html`, `medical_qa.html`, `opsd.html`, `med_datasets.html` | 위 웹 페이지의 원본 |
| `trends.html`, `trends/` | 학회 연구 동향 페이지와 그 데이터 (학회·연도별 JSON) |
| `index.html` | 열한 페이지를 한 화면에서 오가는 첫 페이지 (`scripts/site_index.py`가 생성) |
| `data/venues/` | 학회·연도별 정규화 논문 표 (저자별 소속, 정규화된 기관; gzip JSON) |
| `iclr2027/`, `data/iclr2027/`, `scripts/iclr2027/` | ICLR 2027 페이지, 판독·집계 결과, 생성 코드 |
| `data/` | 모든 집계와 분류 결과 (JSON·CSV). 파일별 설명은 REPORT.md 끝에 있다 |
| `scripts/` | 데이터 수집·분류·집계·페이지 생성 코드 |

## 어떻게 만들었나

- 원천: neurips.cc 공식 포스터 목록(2026 9,089편, 2025 5,860편)과 발표 형식 정보, 공개된 arXiv 본문.
- 분야·세부 주제·관심 분야 분류와 한 줄 요약은 LLM이 제목·초록(일부는 본문)을 읽고 붙였다. 사람이 검수하지 않았다.
- 트렌드는 주제별 키워드 정규식으로 센 비율이고, 하이라이트 비율에는 95% 신뢰구간을 함께 봤다.
- 의료 QA 벤치마크 실험 여부는 arXiv 본문을 읽어 판정했고, 성능 수치는 본문에 그대로 있는 값만 남겼다. arXiv 판이 없는 논문은 확인하지 못했다.

## 재현

```bash
bash scripts/fetch.sh && python3 scripts/decisions.py && python3 scripts/topic_trends.py && python3 scripts/highlights.py && python3 scripts/areas.py
python3 scripts/build.py && python3 scripts/explorer.py && python3 scripts/branchmap.py
for v in neurips icml iclr acl emnlp; do for y in 2025 2026; do python3 scripts/venues/fetch.py $v $y; done; done
python3 scripts/venues/build.py
python3 -I scripts/iclr2027/fetch.py && python3 -I scripts/iclr2027/targets.py && python3 -I scripts/iclr2027/trends.py
python3 -I scripts/iclr2027/branchmap.py && python3 -I scripts/iclr2027/explorer.py && python3 -I scripts/iclr2027/report.py
python3 -I scripts/site_index.py
```

LLM 판독 단계의 결과는 `data/`에 저장돼 있어, 위 명령만으로 페이지와 문서를 다시 만들 수 있다. 의료 QA 벤치마크 본문 검색은 `scripts/medqa_bench/`에 따로 있다.

