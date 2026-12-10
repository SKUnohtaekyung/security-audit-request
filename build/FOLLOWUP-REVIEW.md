# 독립 후속 검토

수정 전 `security-audit` 1.0.0에서 릴리스 판정과 입력·실행 경계를 정적으로 검토했다. 감사 대상 접근, 스크립트 실행, 네트워크 호출, 실제 자격증명 사용 없이 아래 분기와 문서의 차이를 확인했다.

## 릴리스 판정

1. **높음 — 필수 항목 지정에서 빠진 차단 위험을 건너뛴다.** 과거에 확인된 HIGH/CRITICAL 위반의 최신 근거가 없어 `UNVERIFIED`가 되거나 정책상 차단 통제의 증거가 불충분한 경우, `essential=false`이면 다른 필수 항목만으로 `READY`가 가능하다. 현재 위반이 입증되면 `BLOCKED`를 유지하고, 이전에 확인된 중대 위험과 필수 정책 통제는 현재 후보에서 해소 여부를 확인할 때까지 `INCONCLUSIVE`로 남겨야 한다. 통제의 일반 점검 우선순위는 실제 발견의 심각도와 구분한다. [판정 분기](../security-audit/scripts/release_gate.py#L26) · [누락 처리](../security-audit/scripts/release_gate.py#L66) · [원문 게이트](../original/16-release-gates.md#L49)
2. **높음 — 불완전한 적용 여부와 중복 입력이 `READY`의 근거가 된다.** `NOT_APPLICABLE`에 최신 근거가 있어도 `scope_complete=false`이면 전체 명시 범위의 기능 부재를 입증하지 못한다. 구현은 `N/A`로 처리한다. 중복 JSON 속성도 마지막 값으로 덮어쓰므로, 이전에 기록된 상태나 검증 플래그가 입력 오류 없이 교체된다. 전체 레코드의 필드와 타입을 분기 전에 검증하고 중복 키를 거부한다. [적용 여부 분기](../security-audit/scripts/release_gate.py#L18) · [JSON 로딩](../security-audit/scripts/release_gate.py#L91) · [증거 규칙](../security-audit/references/decisions.md#L5)
3. **중간 — 확인된 권고 사항을 증거 부족으로 처리한다.** 프로젝트 정책의 통상 허용 범위에 든 비필수 LOW/MEDIUM `FAIL`도 예외가 없으면 `gaps`에 들어가 `INCONCLUSIVE`가 된다. 근거가 충분하다면 해당 `FAIL`을 표에 유지하고, 차단기준과 승인된 조건을 별도로 적용한다. 또한 `BLOCKED`에서 `ready_evidence`가 참일 수 있고, 정상 파싱된 모든 판정에서 프로세스가 0을 반환한다. 자동화가 사용할 판정 필드는 `verdict`로 명시하고 증거 충족 플래그와 종료 코드의 의미를 분명히 한다. [판정 및 출력](../security-audit/scripts/release_gate.py#L66) · [준비도 기준](../security-audit/references/decisions.md#L16)

## 신뢰 경계와 자격증명

4. **중간 — 정상 입력의 식별자가 출력으로 그대로 나간다.** 형식만 맞은 임의의 `/operation` 접미사를 출력하므로, 경로 대신 자격증명 등 비공개 문자열을 잘못 넣으면 기록에 남을 수 있다. 목록에 있는 검증된 통제 ID와 감사자가 생성한 공개 별칭을 사용하고, 근거 수집부터 도구 출력·보고서·인계에 이르기까지 비밀값을 마스킹한다. 예외 승인과 후보 일치는 검토한 원본 근거에서 산출한다. 저장소·스캐너·다른 Agent의 자체 판정, 일반 제공자 문서, 이전 릴리스의 요약은 그 근거를 대체할 수 없다. [식별자·출력](../security-audit/scripts/release_gate.py#L54) · [입력 계약](../security-audit/references/decisions.md#L24) · [입력 신뢰 경계](../security-audit/references/workflow.md#L3)
5. **중간 — 읽기 전용 Git 명령에도 대상 설정의 간접 실행 경로가 있다.** `git status`에서 외부 fsmonitor, `git diff`에서 외부 diff 또는 textconv 설정을 사용할 수 있다. 테스트의 전이 훅 점검을 Git과 스캐너에도 적용해 대상 설정의 실행 가능한 확장을 차단한다. 실행 격리를 확보할 수 없는 경우 사용 가능한 읽기 전용 근거로 계속 검토한다. [Git 상태 요구](../security-audit/SKILL.md#L8) · [도구 정책](../security-audit/references/workflow.md#L7) · [차이 검토](../security-audit/references/changes.md#L5)
6. **중간 — Supabase 키 분류와 요청의 유효 역할을 함께 기록할 필요가 있다.** 문서는 공개 키·고권한 키를 따로 판정하고 CRUD·테넌시를 구분한다. 각 CRUD 근거에 API 키 분류, 실제 전달된 사용자 토큰의 유무, 최종 DB 역할과 정상 허용·교차 테넌트 거부 결과를 남겨야 한다. 한 요청에서 RLS가 적용된 근거로 고권한 키 노출을 해제하거나, 공개 키라는 이유로 격리 검증을 생략하면 잘못된 판정이 된다. [Supabase 지침](../security-audit/references/stacks.md#L5) · [CRUD 통제](../security-audit/references/controls/web-data.md#L16)

단일 Agent 전환은 조사·판단·검증의 논리적 분리, 독립 검토 제한 기록, 실제 도구 권한 확인을 요구한다. 예외 문서도 승인 근거, 범위, 보완 통제, 만료, 취소와 재검증을 요구하며 승인 이후 `FAIL`을 보존한다. [단일 Agent 전환](../security-audit/references/changes.md#L9) · [예외 기록](../security-audit/references/decisions.md#L18)
