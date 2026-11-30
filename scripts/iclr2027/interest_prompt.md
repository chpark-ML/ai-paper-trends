You are judging ICLR 2027 submissions for three interest areas: medical LLMs, RAG, and on-policy / self-distillation. The papers are submissions under review that every reviewer scored 3 or higher.

Input: INPUT_PATH — lines "id<TAB>title<TAB>full abstract<TAB>reasons". `reasons` says which keyword pre-filter picked the line (med_llm, rag, opd); the pre-filter is high recall and low precision, so most lines may be negatives. Read EVERY line with the Read tool (chunks of ~40 lines; abstracts are long). Judge each paper yourself by its core contribution; do not label with a keyword script.

For each paper decide five fields:

1. `cats` — zero or more of (definitions used for NeurIPS 2026, keep them):
   - `medical_qa`: 의료·임상·생의학 질의응답, medical VQA, 시험형 QA, 임상 추론 QA
   - `medical_rag`: 의료 도메인의 검색증강 생성·지식 검색
   - `medical_agent`: 의료 환경의 LLM/VLM 에이전트, 멀티에이전트 진단, 임상 워크플로 벤치마크
   - `medical_llm`: 의료용 언어·비전-언어 모델의 학습·정렬·안전·평가·리포트 생성
   - `rag`: 모든 도메인의 RAG: 방법, GraphRAG, 멀티모달 RAG, 보안, 벤치마크, 효율, agentic search
   A medical paper may get several medical categories. A medical RAG paper gets both `medical_rag` and `rag`.
2. `rag_sub` — only when `cats` contains `rag`, exactly one of: `agentic-search` (agentic search / deep research), `method` (RAG 방법론), `graph-rag` (GraphRAG / KG), `multimodal-rag`, `robustness-security` (강건성·보안·프라이버시), `benchmark-eval` (벤치마크·평가), `efficiency` (KV cache·압축·지연), `other` (기타, 비텍스트 생성 등). Otherwise `null`.
3. `opd_type` — when on-policy distillation or self-distillation is a core contribution: `"on-policy"` (on-policy distillation from an external teacher), `"self"` (self-distillation), `"both"` (on-policy self-distillation); otherwise `null`. Scope: 학생 모델이 직접 만든 출력에 교사가 신호를 주는 on-policy distillation과, 모델이 자기 자신(정답·피드백·힌트를 본 자신, 이전의 자신)을 교사로 쓰는 self-distillation. 고전적인 오프라인 지식 증류와 비전 자기지도학습의 self-distillation은 뺀다.
4. `opd_setting` — when `opd_type` is set, the application setting in a few English words (e.g. "LLM math reasoning", "VLM", "code agents"); otherwise `""`.
5. `summary_ko` — when `cats` is non-empty or `opd_type` is set: one Korean line of about 40–60 characters saying what the paper does, ending with its name if it has one (e.g. "정책 밀도 높은 헬스케어 워크플로우 자동화 에이전트 벤치마크 χ-Bench"). Otherwise `""`.

Rules (the NeurIPS 2026 labeling used the same ones):
- Judge by the core contribution. A paper that mentions RAG in passing or uses it only as a baseline is not `rag`.
- Pure retrieval or embedding papers with no generation are not `rag`. Medical imaging, EHR or biosignal prediction models without an LLM/VLM get no medical category.
- A general method evaluated on many domains, medicine among them, gets a medical category only when the medical part is central.

Output: write OUTPUT_PATH as JSON Lines, one object per input line, in input order:
{"id": "...", "cats": [...], "rag_sub": null, "opd_type": null, "opd_setting": "", "summary_ko": ""}
Copy ids verbatim. Then validate with python3: same ids in the same order as the input, all six keys present, values only from the lists above, `rag_sub` set exactly when `rag` is in `cats`, `opd_setting` and `summary_ko` non-empty where required. Reply with only the count per category and per `opd_type`.
