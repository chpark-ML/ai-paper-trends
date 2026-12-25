# AI 학회 논문 동향과 리뷰 작업 지침

Codex와 Claude Code의 공통 지침은 여기서 관리한다. 작업 전 [README](README.md)에서 대상 데이터와 생성 절차를 확인한다. 사용자 언어로 답하고 논문명과 명령어는 원문을 유지한다.

## 동향 분석과 웹 페이지

- 집계 기준, 학회, 연도, 트랙과 분모를 함께 확인한다. 심사 중인 제출 논문과 채택 논문을 구분하고, 모델이 붙인 분류와 원문에서 확인한 수치를 구별한다.
- 생성 결과를 바꿀 때는 [생성 코드](scripts/)와 입력 데이터를 확인하고 관련 출력만 다시 만든다. 웹 메뉴는 [site_index.py](scripts/site_index.py)에서 관리한다.
- 관련 변경은 루트에서 `python3 -m pytest -q`로 검증한다. 페이지를 바꾼 경우 결과와 링크를 확인한다. 재생성하지 못한 자료와 검증 범위를 알린다.

## 개별 논문과 학회 참관

- 논문 요약·번역·발표와 학회 참관 기록은 [리뷰 지침](reviews/AGENTS.md)을 먼저 읽는다. 논문 한 편은 [review-orchestrator](.claude/skills/review-orchestrator/SKILL.md), 참관 기록은 [conference-report](.claude/skills/conference-report/SKILL.md)를 따른다.
- 두 도구는 [.claude/skills](.claude/skills/)의 같은 원본을 쓴다. [.agents/skills](.agents/skills/)는 그 원본을 가리킨다. 스킬 자동 탐색이나 훅이 없는 환경에서도 원본의 검증 절차를 직접 수행한다.
