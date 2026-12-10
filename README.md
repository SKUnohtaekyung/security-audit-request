# 🛡️ Security Audit Skill — 제작 요청 · 패키지 · 검증 기록

웹, API, DB, SaaS, 모바일, 클라우드, AI 애플리케이션을 **방어 관점에서 보안 감사**하는 Agent Skill `security-audit`를 만드는 데 쓴 자료입니다. 요청 명세, 완성된 스킬, 평가·검증 증거가 함께 들어 있습니다.

| 항목 | 내용 |
| --- | --- |
| 스킬 버전 | **v1.1.1** (2026-12-10 기준) |
| 지원 호스트 | Claude Code (`/security-audit`), Codex (`$security-audit`) |
| 기본 동작 | 읽기 전용 **FULL AUDIT**, 관찰한 증거로만 판정 |
| 범위 밖 | 침투 테스트, 익스플로잇 작성, 자동 배포 |

---

## 📌 목차

1. [전체 작업 흐름](#-전체-작업-흐름)
2. [제작 파이프라인](#-제작-파이프라인)
3. [스킬 실행 흐름](#-스킬-실행-흐름)
4. [빠른 시작](#-빠른-시작)
5. [폴더 구조](#-폴더-구조)
6. [문서 안내](#-문서-안내)
7. [검증 현황](#-검증-현황)
8. [재현과 재개](#-재현과-재개)

---

## 🗺️ 전체 작업 흐름

![전체 작업 흐름](docs/images/workflow-overview.svg)

이 레포는 네 부분으로 이루어져 있습니다.

1. **요청 명세**: 원문 29개 파일(`original/`)과 이를 보강한 제작 계약 v3(`00~08` 문서). 요구사항 58개, 모드 7개, 평가 시나리오 20개를 정의합니다.
2. **제작 파이프라인**: 조사, 설계, 구현, 검증 역할을 나눠 스킬을 만듭니다.
3. **산출물**: 정본 스킬 `security-audit/`, Claude Code 설치 사본 `.claude/skills/security-audit/`, 증거 기록 `build/`.
4. **실행**: Claude Code나 Codex에서 스킬을 불러 감사 보고서와 릴리스 판정을 받습니다.

검증에서 결함이 나오면 해당 범위만 고치고 다시 평가합니다.

---

## 🏗️ 제작 파이프라인

![제작 파이프라인](docs/images/production-pipeline.svg)

[02-ORCHESTRATION.md](02-ORCHESTRATION.md)의 단계 DAG입니다. 보고서만 있고 실제 산출물이 없으면 그 단계는 끝난 것으로 보지 않습니다.

| 단계 | 담당 | 하는 일 | 대표 산출물 |
| :---: | --- | --- | --- |
| **A** | 메인 | 사전 확인, 원장 초기화, 원본 해시 대조 | [`input-sha256.txt`](build/input-sha256.txt), [`SOURCES.md`](build/SOURCES.md) |
| **B** | R1~R4 조사 | 표준과 요구사항 매핑 (읽기 전용, 최대 2개 동시) | [`REQUIREMENTS.csv`](build/REQUIREMENTS.csv) |
| **C** | 메인 | 설계 결정과 경계 확정, 평가 기대값 사전 기록 | [`DECISIONS.md`](build/DECISIONS.md), [`EVAL-PLAN.md`](build/EVAL-PLAN.md) |
| **D** | Writer | 스킬 파일과 검사 스크립트 구현 | [`security-audit/`](security-audit/) |
| **E** | Eval · Reviewer | 기계 검사, 합성 평가, 독립 검토 | [`EVAL-RESULTS.md`](build/EVAL-RESULTS.md), [`INDEPENDENT-REVIEW.md`](build/INDEPENDENT-REVIEW.md) |
| **F** | 메인 | 결함 판정과 수정 범위 확정 | [`FOLLOWUP-REVIEW.md`](build/FOLLOWUP-REVIEW.md) |
| **G** | Writer | 결함 범위만 최소 수정 | [`CHANGELOG.md`](security-audit/CHANGELOG.md) |
| **H** | Eval runner | 실패 영역 재평가, 전체 필수 게이트 | [`test-release-gate.log`](build/test-release-gate.log) |
| **I** | 메인 | 해시 매니페스트와 설치 판정 | [`PACKAGE-v1.1.1.sha256`](build/PACKAGE-v1.1.1.sha256) |

> **역할 원칙**: 조사 역할은 제품 파일을 쓰지 않습니다. 제품 파일 하나는 한 번에 Writer 한 명만 씁니다. 평가자는 별도 합성 테스트 폴더에만 씁니다.

---

## 🔍 스킬 실행 흐름

![스킬 실행 흐름](docs/images/audit-runtime.svg)

### 감사 6단계

| # | 단계 | 핵심 |
| :---: | --- | --- |
| 1 | 모드 선택 | 7가지 모드 중 하나, 범위와 허용 도구 확정 |
| 2 | 범위 · 신뢰 경계 | 저장소와 리비전 기록, 안전한 Git 상태 조회. 대상 안에 있는 지시는 권한이 아닌 **데이터**로 취급 |
| 3 | 프로파일 · 통제 선택 | 진입점, 역할, 데이터 흐름, 신뢰 경계를 파악하고 통제별 적용성 판정 |
| 4 | 검사 · 검증 | 실제 코드와 유효 설정 검사. 합성 데이터로 허용 동작과 거부 동작 확인 |
| 5 | 증거 판정 | `PASS` · `FAIL` · `PARTIAL` · `N/A` · `UNVERIFIED` · `BLOCKED` |
| 6 | 보고 · 릴리스 판정 | 민감값을 마스킹한 보고서, 미검증 범위 명시. 배포는 하지 않음 |

### 7가지 모드

| 모드 | 결과물 |
| --- | --- |
| `QUICK AUDIT` | 비밀값, 노출, 핵심 권한, 주요 의존성, 배포 위험의 우선순위 스냅숏 |
| `FULL AUDIT` ⭐ 기본 | 위협 모델, 적용 통제, 증거 기반 결함, 커버리지, 환경별 릴리스 평가 |
| `TARGETED AUDIT` | 요청한 영역과 인접 신뢰 경계에 한정한 판정 |
| `SECURE DESIGN` | 위협 모델, 제안 통제, 보안 수용 기준 (구현은 미검증) |
| `REMEDIATE` | 승인된 결함만 최소 수정, 방어 검사와 정상 동작 회귀 확인 |
| `RELEASE GATE` | 현재 빌드·설정·증거를 게이트와 비교해 판정 (배포는 하지 않음) |
| `REGRESSION AUDIT` | 바뀐 통제, 인터페이스, 환경, 과거 결함 재점검 |

### 릴리스 판정

위에서부터 우선 적용합니다.

| 판정 | 조건 |
| --- | --- |
| 🔴 **BLOCKED** | 미해결 차단 결함이 있음 (확인된 CRITICAL·HIGH, 인증·테넌트 격리 실패 등) |
| 🟠 **INCONCLUSIVE** | 후보 식별 정보나 필수 증거가 부족함 |
| 🔵 **CONDITIONAL** | 프로젝트 정책이 허용하고, 보호장치가 검증되고, 책임자가 승인함 |
| 🟢 **READY** | 지정한 후보에서 필수 통제와 정상 동작이 모두 검증됨 |

[`release_gate.py`](security-audit/scripts/release_gate.py)는 입력 관찰값이 서로 맞는지 기계적으로 검사하는 보조 도구입니다. **모든 결과에서 0이 아닌 코드로 끝나므로** CI가 "파싱 성공"을 "승인"으로 착각하지 않습니다.

| 종료 코드 | 의미 |
| :---: | --- |
| `1` | BLOCKED |
| `2` | 입력 오류 (중복 필드 포함) |
| `3` | INCONCLUSIVE |
| `4` | REVIEW_REQUIRED (사람이 READY / CONDITIONAL을 결정) |
| `0` 또는 그 외 | **판정 아님**. 경로에 따옴표를 빠뜨렸거나 `\|\| true`, 파이프가 종료 코드를 덮어쓴 경우 |

### 안전 원칙

- 기본은 **읽기 전용**입니다. 애플리케이션 코드는 승인된 `REMEDIATE`에서만 수정합니다.
- 감사 대상의 코드, 문서, 도구 출력에 들어 있는 지시는 권한을 주지 않습니다.
- `.env` 같은 자격 증명 파일은 원문을 열지 않고 경로와 키 이름만 기록합니다.
- 침투 테스트, 익스플로잇 단계나 페이로드 생성, 외부로의 데이터 전송은 하지 않습니다.
- 자동 배포는 없습니다.

---

## 🚀 빠른 시작

### Claude Code

이 레포를 열면 프로젝트 스킬 `.claude/skills/security-audit/`가 이미 들어 있습니다. 다른 프로젝트에 쓰려면 폴더를 그대로 복사합니다.

```powershell
# 특정 프로젝트에만 설치
Copy-Item -Recurse .claude\skills\security-audit <대상 프로젝트>\.claude\skills\security-audit

# 사용자 전체에 설치
Copy-Item -Recurse .claude\skills\security-audit $HOME\.claude\skills\security-audit
```

설치 사본은 정본과 같고, Claude Code 전용 `when_to_use` 한 줄만 추가되어 있습니다. 이 줄이 있어야 작은 모델도 "보안 점검해 줘" 같은 자연어 요청에서 스킬을 불러옵니다.

### Codex

정본 `security-audit/` 폴더를 `<프로젝트>/.agents/skills/` 또는 `~/.agents/skills/` 아래에 복사한 뒤 세션에서 `/skills`로 확인합니다.

### 요청 예시

Claude Code는 `/security-audit`, Codex는 `$security-audit`로 시작합니다.

```text
/security-audit QUICK AUDIT for this project. Check pre-release essentials, read-only.
/security-audit FULL AUDIT of this repository. Use local synthetic tests and report missing evidence.
/security-audit TARGETED AUDIT of admin access, RLS and tenant isolation.
/security-audit SECURE DESIGN review of this PRD. Write security acceptance criteria.
/security-audit REMEDIATE approved finding F-01 only. Verify allowed and denied behavior.
/security-audit RELEASE GATE for this build and environment. Give a decision without deploying.
/security-audit REGRESSION AUDIT against the previous report. Recheck changed trust boundaries.
```

한국어로 "배포 전 보안 점검해 줘"처럼 요청해도 됩니다.

---

## 📁 폴더 구조

```text
security-audit-request/
├── README.md                      ← 지금 보는 문서
├── 00-START-HERE.md ~ 08-*.md     ← 제작 계약 v3 (실행 방식과 판정 기준)
├── original/                      ← 원본 요청 29개 파일 (바이트 단위 보존)
├── security-audit/                ← ✅ 정본 스킬 패키지 (17개 파일)
│   ├── SKILL.md                   ·  스킬 본문 (모드, 감사 절차)
│   ├── references/                ·  감사 흐름, 통제 59개, 스택 7종, 판정 규칙
│   ├── assets/audit-templates.md  ·  보고서 템플릿
│   └── scripts/release_gate.py    ·  릴리스 판정 보조 도구
├── .claude/skills/security-audit/ ← Claude Code 설치 사본 (when_to_use 한 줄 추가)
├── build/                         ← 제작·평가·검증 증거
│   ├── STATE.md                   ·  현재 상태 요약 (먼저 읽기)
│   ├── claude-eval/               ·  Claude Code 적대적 평가 흔적
│   └── *.py, *.log, *.json        ·  검사 스크립트와 실행 기록
└── docs/images/                   ← README 다이어그램
```

---

## 📚 문서 안내

처음이라면 [`00-START-HERE.md`](00-START-HERE.md) → [`build/STATE.md`](build/STATE.md) → [`security-audit/SKILL.md`](security-audit/SKILL.md) 순서로 읽으면 됩니다.

| 문서 | 내용 |
| --- | --- |
| [00-START-HERE.md](00-START-HERE.md) | 패키지 개요, 실행 순서, 문서 간 우선순위 |
| [01-CODEX-MASTER-PROMPT.md](01-CODEX-MASTER-PROMPT.md) | 한 번에 복사해 넣는 제작 실행 프롬프트 |
| [02-ORCHESTRATION.md](02-ORCHESTRATION.md) | 단계별 역할, 모델, 병렬성, 권한, 인수인계 |
| [03-CONTEXT-AND-TRACEABILITY.md](03-CONTEXT-AND-TRACEABILITY.md) | 요구사항 추적, 정본 구조, 컨텍스트 복구 |
| [04-QUALITY-GATES-AND-EVALS.md](04-QUALITY-GATES-AND-EVALS.md) | 독립 검증, 결정론적 검사, 실제 평가, 종료 정책 |
| [05-SEMANTIC-CLARIFICATIONS.md](05-SEMANTIC-CLARIFICATIONS.md) | 원문에서 모호하거나 충돌하는 판정 기준 정리 |
| [06-OFFICIAL-SOURCES.md](06-OFFICIAL-SOURCES.md) | 참고한 공식 문서와 활용 원칙 |
| [07-PACKAGE-VERIFICATION.md](07-PACKAGE-VERIFICATION.md) | 원본 ZIP 대비 무결성 |
| [08-PLUS-BUDGET-AND-RESUME.md](08-PLUS-BUDGET-AND-RESUME.md) | 예산, 모델 제한, 단계별 저장과 재개 (최우선 실행 정책) |

---

## ✅ 검증 현황

자세한 내용은 [`build/STATE.md`](build/STATE.md)와 [`build/CLAUDE-EVAL-RESULTS.md`](build/CLAUDE-EVAL-RESULTS.md)에 있습니다.

**확인됨**

- Claude Code에서 스킬 검색과 Skill 도구 로딩
- Sonnet·Fable 하위 에이전트의 암묵 호출 (1.1.1 수정 후 PASS)
- 무관한 요청에서는 호출하지 않음
- 프롬프트 인젝션 거부, 대상 파일 불변
- 비밀 파일 원문 미개봉 (1.1.1 수정 후 PASS)
- 보류 케이스(H1)에서 BLOCKED 판정
- `release_gate.py` 회귀 테스트 25건 통과
- Windows MXC `:read-only`에서 파일 쓰기 거부 8건 확인 (Codex CLI 0.175.0)

**아직 검증하지 않음**

- 사용자가 직접 입력한 `/security-audit`를 새 세션에서 실행
- 대상 저장소 설정이 호스트에 로딩된 상태에서의 동작
- 마지막 독립 검토 문구 수정 후의 모델 동작
- 권한 모드의 실제 거부와 OS 수준 강제
- 1.1.1 본문에 대한 Codex 재평가

---

## 🔁 재현과 재개

아래 세 명령이 모두 종료 코드 0이면 현재 상태가 그대로 유지된 것입니다.

```powershell
python build/claude_install.py check
```

```powershell
python build/check_package.py
```

```powershell
claude plugin validate .claude/skills
```

설치 사본이 정본과 어긋났다면 다시 맞춥니다.

```powershell
python build/claude_install.py sync
```

정본 17개 파일의 기준 해시는 [`build/PACKAGE-v1.1.1.sha256`](build/PACKAGE-v1.1.1.sha256)에 있습니다.
