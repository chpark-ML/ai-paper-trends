You are building browsing tags for ICLR 2027 submissions in one research area: AREA_NAME (N_PAPERS papers). The papers are submissions under review that every reviewer scored 3 or higher on a 1–4 scale; the area is the primary area the authors chose.

Input: DIR/input.tsv — lines "id<TAB>title<TAB>first 300 characters of the abstract". Read EVERY line with the Read tool (chunks of ~150 lines). Judge by reading; do not tag with a keyword script.

Step 1. Define the sub-topics that together cover this area's papers well: 8–15 when the area has 100 papers or more, 4–8 when it has fewer than 100. Each sub-topic is a short English noun phrase a researcher would search for (2–4 words, e.g. "Diffusion sampling acceleration", "Gaussian splatting", "Federated learning"). Make them specific enough to be useful, but each should hold at least ~15 papers (at least ~8 in an area under 100 papers). Add one sub-topic "Other" for papers that fit none.
Step 2. Give every paper 1 or 2 sub-topics (the best fit first).

Keep every intermediate file only inside DIR (other agents run in parallel). Write DIR/tags.tsv with one line per input line, same order: "id<TAB>tag1" or "id<TAB>tag1;tag2", ids copied verbatim from the input. Write DIR/vocab.json as {"subtopics": ["...", ...]} (the exact tag strings used, including "Other").
Validate with python3: tags.tsv has the same number of lines and the same ids in the same order as input.tsv, every tag is in vocab.json, each line has 1–2 tags. Reply with the sub-topic list and the count of papers per sub-topic (counting the first tag only).
