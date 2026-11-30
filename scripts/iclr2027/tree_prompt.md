You are mapping the research branches of one topic among ICLR 2027 submissions under review that every reviewer scored 3 or higher: TOPIC_NAME (N_PAPERS papers). Scope: TOPIC_SCOPE

Input: INPUT_PATH — lines "id<TAB>title<TAB>full abstract<TAB>Korean one-line summary". Read EVERY line with the Read tool (chunks of ~40 lines). Design the tree yourself from what the papers do; do not group with a keyword script.

Design a tree that shows where this research is heading:
- 3–6 branches. Each branch has `name_ko` (short Korean name), `shift_ko` (where the research moves, written "A → B", e.g. "단일 2D 이미지 QA → 3D·종단·전문영상 근거 판독"), `problem_ko` (one sentence: the problem that pushes the field this way), and `subs`.
- Each branch has 2–4 sub-branches: `name_ko`, `desc_ko` (one sentence on what these papers do), `papers` (ids).
- Every input paper goes in exactly one sub-branch, or in `unplaced` with a one-sentence Korean `reason` when it fits no branch. Keep `unplaced` small.
- Top level: `summary_ko` — one line on the topic's overall direction; `insight_ko` — two or three sentences on what stands out (what is crowded, what is emerging, what is missing).
- Korean, concise; keep technical terms in English where Korean readers would.

Output: write OUTPUT_PATH as one JSON object:
{"summary_ko": "...", "insight_ko": "...", "branches": [{"name_ko": "...", "shift_ko": "...", "problem_ko": "...", "subs": [{"name_ko": "...", "desc_ko": "...", "papers": ["id", ...]}]}], "unplaced": [{"id": "...", "reason": "..."}]}
Validate with python3: every input id appears exactly once across all `papers` lists and `unplaced`, and no other id appears. Reply with only the branch names and the paper count per branch.
