# 공식 출처 확인

2026-12-10 KST 조회. 보안 표준별 판본·역할·URL은 패키지의 [표준 레지스터](../security-audit/references/standards.md)에 한 번만 기록한다.

- §4/24/25 스킬 구조, 이름, frontmatter, 링크, 점진적 공개. [Agent Skills Specification](https://agentskills.io/specification)
- §4/25 설치 위치, 스킬 트리거 및 기본 암묵 선택. [Codex Build Skills](https://learn.chatgpt.com/docs/build-skills), [Claude Code Skills](https://code.claude.com/docs/en/skills)
- §15/27 서브에이전트 및 실행 설정, 실제 플래그는 환경에 종속. [Codex Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference), [Models](https://learn.chatgpt.com/docs/models)
- §22/26 및 v3 G4 검증에서 호출 trace, 결과, 비용을 구별하고 예산 안에서 비교. [Systematic Skill Evals](https://developers.openai.com/blog/eval-skills)
- §27 및 v3 실행에서 지속 상태와 제한 조건. [Goals in Codex](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)
- 로컬 관찰: codex-cli 0.147.0, ChatGPT 로그인, `goals`, `multi_agent`, `skill_search` 활성. 설치된 Creator 및 검사 스크립트 존재. 실제 세션 메인 모델/추론도 및 남은 Plus 수량은 이 관찰로 증명되지 않는다. Goal 생성은 요청하지 않아 단계별 STATE로 재개를 지원한다.
