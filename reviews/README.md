# 논문 리뷰와 학회 참관 기록

[학회 연구 동향](https://chpark-ml.github.io/ai-paper-trends/trends.html)에서 찾은 논문을 한 편씩 읽고 정리한다. 아래 두 편의 요약과 번역, 발표 자료는 초안이다.

| 논문 | 원문 | 한국어 요약 | 한영 대조 번역 | 영어 발표 자료 |
|---|---|---|---|---|
| MA-RAG · 의료 추론 | [PDF](assets/2603.03292v3.pdf) | [요약](ma-rag/summary.md) | [번역](ma-rag/translation.md) | [Beamer 소스](ma-rag/slides/slide.tex) |
| TCF-EHR · 진료 기록 예측 | [PDF](assets/20012_Time_Conditioned_Foresee.pdf) | [요약](tcf-ehr/summary.md) | [번역](tcf-ehr/translation.md) | [Beamer 소스](tcf-ehr/slides/slide.tex) |

TCF-EHR은 ICML 2026 포스터 제목을 사용했다. 실험 수치는 [메타데이터](tcf-ehr/meta.yaml)에 기록한 대로 ICLR 2026 제출본에서 가져왔다.

## ICML 2026

[참관 보고서](icml_2026/report/report.pdf)와 [논문 목록](icml_2026/papers/README.md)을 함께 볼 수 있다. 보고서 소스와 사진은 [report](icml_2026/report/)에 있다.

## 새 논문 리뷰

저장소 루트에서 Codex와 Claude Code 모두 [review-orchestrator](../.claude/skills/review-orchestrator/SKILL.md)에 PDF 경로와 원하는 결과물을 지정한다. Claude Code에서는 [리뷰 명령](../.claude/commands/review.md)도 쓸 수 있다. PDF는 `reviews/assets/`에 넣고 논문별로 짧은 이름을 정한다. 기존 리뷰를 갱신할 때는 같은 이름을 쓴다.

```text
/review reviews/assets/2603.03292v3.pdf ma-rag
/review reviews/assets/2603.03292v3.pdf ma-rag --only summary
```

결과는 `reviews/<slug>/` 아래에 저장한다. 추출 텍스트가 있는 `_workspace/`와 빌드 결과가 있는 `slides/build/`는 Git에서 제외한다. [작업 가이드](AGENTS.md)와 [Claude Code 스킬](../.claude/skills/)에 각 단계의 절차가 있다.

## 슬라이드 빌드

Python 3, PyMuPDF, Pillow, XeLaTeX, GNU Make를 사용한다. 저장소 루트에서 다음 명령을 실행하면 PDF를 만들고 분량을 확인한다.

```sh
make slide-check PAPER=ma-rag
make slide-check PAPER=tcf-ehr
```

PDF는 `reviews/<slug>/slides/build/<slug>.pdf`에 생성된다. `make slide PAPER=ma-rag`를 실행하면 빌드 후 파일이 열린다.
