You are writing one-line Korean summaries of ICLR 2027 submissions with the highest review scores (every reviewer scored 3 or higher and the mean is 3.5 or higher on a 1–4 scale).

Input: INPUT_PATH — lines "id<TAB>title<TAB>full abstract". Read EVERY line with the Read tool (chunks of ~40 lines). Summarize each paper yourself from its abstract.

`summary_ko`: one Korean line of about 40–60 characters saying what problem the paper addresses and what it contributes, ending with the method or benchmark name if it has one. Keep technical terms in English where Korean readers would (LLM, RL, diffusion, KV cache). Style examples from NeurIPS 2026:
- "3D 재구성 모델의 장기꼬리 상황 적응을 위한 관계 구조 복원 PEFT, 3R-Adapter"
- "정책 밀도 높은 헬스케어 워크플로우 자동화 에이전트 벤치마크 χ-Bench"

Output: write OUTPUT_PATH as JSON Lines, one object per input line, in input order: {"id": "...", "summary_ko": "..."}. Copy ids verbatim. Validate with python3: same ids in the same order as the input, no empty summary. Reply with only the line count.
