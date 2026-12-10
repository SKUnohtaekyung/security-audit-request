## 4. 스킬 아키텍처

Agent Skills의 점진적 공개(Progressive Disclosure) 방식을 적용한다.

모든 보안 지식과 검증 절차를 하나의 거대한 `SKILL.md`에 넣지 않는다.

`SKILL.md`는 스킬의 핵심 계약, 호출 조건, 실행 모드, 절대 준수 조건, 작업 흐름, 참조 파일 선택 기준, 종료 조건을 담는 진입점으로 구성한다.

상세 체크리스트, 기술 스택별 검증 규칙, 테스트 방법론, 보고서 양식, 실행 스크립트 등은 별도로 분리한다.

다음은 권장 구조다. 실제 제작 과정에서 더 효율적인 구조가 발견되면 근거를 기록하고 조정할 수 있다.

```text
security-audit/
├── SKILL.md
├── README.md
├── CHANGELOG.md
│
├── references/
│   ├── SECURITY_CHECKLIST.md
│   ├── SECURITY_AUDIT.md
│   ├── standards-and-sources.md
│   ├── coverage-matrix.md
│   ├── applicability-rules.md
│   ├── threat-modeling.md
│   ├── risk-classification.md
│   ├── evidence-policy.md
│   ├── agent-orchestration.md
│   ├── release-gates.md
│   │
│   ├── domains/
│   │   ├── authentication.md
│   │   ├── authorization.md
│   │   ├── input-output-security.md
│   │   ├── api-security.md
│   │   ├── database-storage.md
│   │   ├── secrets-cryptography.md
│   │   ├── server-deployment.md
│   │   ├── supply-chain.md
│   │   ├── privacy-data-protection.md
│   │   ├── payment-business-logic.md
│   │   ├── file-upload.md
│   │   ├── ai-llm-agent.md
│   │   ├── mobile-security.md
│   │   └── operations-incident-response.md
│   │
│   └── stacks/
│       ├── supabase.md
│       ├── firebase.md
│       ├── nextjs-react.md
│       ├── nodejs.md
│       ├── python.md
│       ├── mobile.md
│       └── cloud-serverless.md
│
├── assets/
│   ├── audit-plan-template.md
│   ├── SECURITY_REPORT.template.md
│   ├── finding-template.md
│   ├── threat-model-template.md
│   ├── release-decision-template.md
│   └── handoff-template.md
│
├── scripts/
│   └── 필요한 경우에만 검증용 스크립트 추가
│
└── evals/
    ├── scenarios.md
    ├── expected-results.md
    └── 테스트용 합성 프로젝트 또는 안전한 테스트 fixture
```

위 파일 구조를 기계적으로 전부 생성할 필요는 없다. 실제 내용이 중복되거나 독립적으로 분리할 실효성이 낮다면 통합할 수 있다.

다만 다음 책임은 명확하게 분리한다.

- `SKILL.md`: 실행 및 판단 절차
- 보안 체크리스트: 무엇을 검증하는지
- 검증 규칙: 어떤 방법과 근거로 판단하는지
- 공식 자료 매핑: 어떤 표준을 근거로 하는지
- 보고서 양식: 결과를 어떤 구조로 기록하는지
- 평가 시나리오: 스킬 자체가 정상 작동하는지

스킬에 공통으로 적용되는 정본 체크리스트는 한 곳에서 관리한다. 여러 문서에서 동일한 보안 요구사항을 반복 정의하지 않는다.

기술 스택별 문서는 공통 요구사항을 재정의하는 대신 해당 기술에 특화된 검증 방법과 예외를 설명한다.

스킬 자체의 폴더에는 실제 프로젝트의 민감한 보안 보고서를 누적하지 않는다. 프로젝트별 감사 산출물은 해당 프로젝트의 적절한 위치에 별도로 관리한다.

### 4.1. 설치 및 호환성

- 실제 작업 환경의 스킬 저장 위치와 기존 스킬 목록을 먼저 확인한다.
- 기존 스킬이나 설정 파일을 임의로 덮어쓰지 않는다.
- Agent Skills 공통 규격을 우선 사용한다.
- `SKILL.md`의 YAML frontmatter와 이름, 설명, 디렉터리 이름이 공식 규격에 맞는지 검증한다.
- Claude Code와 Codex 등 다른 Agent 환경에서도 재사용할 수 있도록 핵심 로직을 특정 도구 호출 방식에 과도하게 종속시키지 않는다.
- 특정 환경에서만 지원하는 모델 설정, 서브에이전트, 권한 선언 등의 기능은 공통 로직과 분리한다.
- 환경별 설치 방식과 실행 방법은 공식 문서와 실제 로컬 환경을 확인한 뒤 README에 기록한다.
- 특정 Agent의 기능을 사용할 수 없다면 단일 Agent 방식으로 대체 가능하도록 한다.
- 가능하다면 사용자 수준에서 여러 프로젝트에 재사용할 수 있게 구성하되, 사용자가 승인하지 않은 전역 설정 변경은 하지 않는다.

---

