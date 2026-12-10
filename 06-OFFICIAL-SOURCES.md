# 공식 OpenAI 자료 및 설계 근거

확인 기준일: 2026-12-10 (한국 시간). 아래 자료는 제작 방식에 대한 근거이며, 웹/AI/모바일 보안 표준의 상세 버전 검증은 실제 제작 단계에서 원문 02번 파일에 따라 별도로 수행해야 한다.

| 자료 | 적용 |
|---|---|
| [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) | 저장소·명령·테스트 중심 작업이므로 Codex Local 우선 |
| [Model selection](https://developers.openai.com/api/docs/guides/model-selection) | Plus 예산에서는 Sol 우선, 반복 작업은 가용 Luna/스크립트, Astra 미사용 |
| [Models](https://learn.chatgpt.com/docs/models) | 모델 및 추론도 지원 확인, Max/Ultra 구분 |
| [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) | 독립 조사 병렬화, 결과 요약, 모델/추론도 설정, 쓰기 충돌 관리 |
| [Build skills](https://learn.chatgpt.com/docs/build-skills) | $skill-creator, SKILL.md, 명시/암묵 호출, .agents/skills 경로 |
| [Harness engineering](https://openai.com/index/harness-engineering/) | 가벼운 진입점, 구조화된 정본, 기계적 검증 |
| [Rethinking skills and prompts](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) | 과도한 지시 제거, 단계적 문서 로딩, 명확한 호출 범위 |
| [Using Goals in Codex](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex) | 지속 목표, 검증 근거, 예산 및 중단 조건 |
| [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills) | 결과·과정·효율 평가, trace 및 산출물 기반 검증 |
| [Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex) | 작업 상태, 변경 이력, 반복 가능한 제작 워크플로 |
| [Building security review into your SDLC with Codex Security](https://developers.openai.com/blog/building-security-review-into-your-sdlc-with-codex-security) | 재사용 가능한 위협 모델, 코드만으로 확인할 수 없는 가정 검토 |

Plus 사용량 참고: [Managing usage](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex). Work/Codex는 기본 제공량을 공유하며 실제 잔여량과 모델별 처리 가능 작업량은 계정 및 작업에 따라 다르다.

위 자료의 구체적 역할 수, 모델 배분, 동시 실행 한도, 게이트 구조는 이번 제작 작업에 맞춘 권장 설계다. 공식 문서의 일반 원칙을 이 작업에 적용한 것이며 최고 성능을 실험적으로 입증한 것은 아니다. API의 multi-agent/orchestration 기능을 Codex 클라이언트에서 직접 호출할 수 있다고 가정하지 않는다. Symphony와 별도 Agents SDK 앱은 이번 단일 스킬 제작에 필요하지 않으므로 기본 도입하지 않는다.
