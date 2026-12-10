# Security Audit 스킬 제작 요청문 패키지

이 폴더는 앞서 작성한 **재사용 가능한 웹·앱·AI 서비스 보안 검증 Agent Skill 제작 요청**의 본문 1~28절을 목적에 따라 27개 Markdown 파일로 분리한 제작 명세 패키지다. 설치 가능한 완성 스킬이 아니다. 기존 답변에서 제안한 `security-audit/` 구조는 Agent가 이 요청을 수행하며 생성할 대상이며, 이 패키지 자체의 구조와는 구분한다.

## 사용 방법

1. ZIP을 풀고 이 폴더 전체를 스킬을 제작할 Agent가 읽을 수 있는 작업 환경에 둔다.
2. 아래 요청문을 전달한다.
3. Agent는 `01-`부터 `27-`까지 순서대로 읽고, 전체 계약과 요구사항을 반영하여 실제 스킬을 제작한다.

```text
현재 폴더의 00-READ-ME-FIRST.md를 먼저 읽고, 거기에 열거된 01~27번 Markdown 제작 요청문을 순서대로 모두 읽어 줘. 각 파일의 내용을 하나의 통합 제작 계약으로 취급하고 일부 파일만 참고하거나 요구사항을 생략하지 마. 원문 1~28절에 따라 security-audit 스킬을 실제로 설계·제작·검증해 줘. 특히 01번의 핵심 작업 계약과 25~27번의 완료 및 실행 조건을 지켜 줘. 실제 환경과 공식 자료를 확인하고, 구현과 검증 결과를 근거로 완료 여부를 판단해 줘. 이 폴더는 완성 스킬이 아니라 제작 요청문이야.
```

## 파일별 목적 및 읽는 순서

| 파일 | 원문 절 | 목적 |
|---|---:|---|
| `01-purpose-and-contract.md` | 1~2 | 제작 목적, 적용 범위, 핵심 계약 및 절대 준수 조건 |
| `02-official-standards.md` | 3 | 공식 보안 표준·Agent Skills 규격 조사 및 출처 관리 |
| `03-skill-architecture.md` | 4 | 스킬 폴더 구조, 역할 분리, 점진적 공개 및 호환성 |
| `04-execution-modes.md` | 5 | 7개 실행 모드의 적용 조건과 범위 |
| `05-project-analysis-and-applicability.md` | 6 | 프로젝트 인벤토리, 위협 모델링, 적용 여부 판정 |
| `06-legacy-security-checklist.md` | 7 | 최초 14개를 포함한 기존 58개 보안 요구사항 및 매핑 |
| `07-expanded-security-domains.md` | 8 | 14개 확장 보안 영역과 세부 검사 요구사항 |
| `08-stack-specific-verification.md` | 9 | 7개 기술 스택별 적응형 검증 |
| `09-requirement-data-schema.md` | 10 | 보안 요구사항 필드, 식별자, 작성 예시 |
| `10-audit-workflow.md` | 11 | PHASE 0~10 실제 감사·수정·재검증 절차 |
| `11-security-tool-policy.md` | 12 | 정적·동적 검사 도구 선택과 사용 제한 |
| `12-evidence-and-verification-status.md` | 13 | 적용 여부, 검증 상태, 증거 및 확신도 관리 |
| `13-risk-and-priority.md` | 14 | 취약점 심각도 및 조치 우선순위 |
| `14-agent-orchestration.md` | 15 | 단일·멀티 Agent 선택, 역할, 권한, 전달 계약 |
| `15-remediation-and-regression.md` | 16 | 근본 원인 중심 수정, 금지 사항, 회귀 검증 |
| `16-release-gates.md` | 17 | 배포 차단 조건, 판정 상태, 예외·위험 수용 |
| `17-security-report-requirements.md` | 18 | 프로젝트 보안 감사 보고서의 필수 구성 |
| `18-development-lifecycle-and-reuse.md` | 19 | 개발 생명주기별 재사용 및 변경 기반 검사 |
| `19-skill-self-security.md` | 20 | 스킬 자체의 권한, 인젝션, 스크립트 및 자원 보안 |
| `20-evaluation-scenarios.md` | 21 | 20개 합성 평가 시나리오와 기대 결과 |
| `21-skill-quality-evaluation.md` | 22 | 스킬 품질 지표, 호출 평가, 사용 전후 비교 |
| `22-maintenance-and-feedback.md` | 23 | 공식 기준 갱신, 반복 문제 환류 및 변경 검증 |
| `23-skill-md-authoring-rules.md` | 24 | SKILL.md의 frontmatter, 핵심 본문 및 로딩 규칙 |
| `24-deliverables-and-installation.md` | 25 | 필수 산출물, 설치 위치 및 사용 예시 |
| `25-completion-criteria.md` | 26 | 구조·보안·실행·사용성·평가 완료 기준 |
| `26-skill-production-workflow.md` | 27 | 스킬 제작 자체의 STEP 1~8 작업 절차 |
| `27-final-request.md` | 28 | 최종 제작 요청 및 성공 상태 |

## 원문 보존 범위

- 이전 두 답변의 WritingBlock 안에 있던 제작 요청문 본문을 대상으로 한다. 답변 바깥의 설명, UI 도식 및 Self-Check는 제작 요청문에 포함하지 않는다.
- 원래 절 번호와 순서를 유지하고 목적별 파일 경계만 추가했다. 첫 답변에서 잘린 Firebase App Check 항목은 다음 답변의 완성 문장으로 이어 붙였다.
- 이 안내 파일과 `PACKAGING-VERIFICATION.md`는 이번 패키징을 위해 별도로 추가한 문서이며, 기존 제작 요청문의 일부가 아니다.
- 원본 메시지의 원시 Markdown 파일을 별도로 내려받을 수 없어 대화에 표시된 본문을 옮겼다. 따라서 원본과의 바이트 단위 일치 검증은 수행하지 못했다. 구조와 주요 항목의 연속성 검증 결과는 `PACKAGING-VERIFICATION.md`에 기록했다.
