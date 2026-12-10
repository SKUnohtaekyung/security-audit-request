# 플랫폼 후속 검증

2026-12-10 KST. 스킬은 1.1.0 그대로 사용했다. 종료한 보안 통제·회귀·모델 평가를 다시 실행하지 않았다.

## Codex CLI

- PATH의 기존 CLI는 0.147.0이다. 지원되는 공식 Windows x64 안정 배포본 0.175.0을 확보하고 GitHub 릴리스의 SHA-256과 일치할 때만 별도 버전 경로에 풀었다. 새 실행파일의 버전·SHA-256을 확인했다. 기본 PATH, Codex Desktop 설치, 계정, 저장된 권한 및 전역 설정은 변경하지 않았다. [공식 릴리스](https://github.com/openai/codex/releases/tag/rust-v0.175.0)
- 새 CLI의 절대 경로와 검증된 해시는 [CLI 기록](codex-cli-versioned.json)에 있다. 기존 기본 CLI의 교체 여부와 별개로 이 경로로 지원 버전을 실행할 수 있다.
- Windows 26H2 26300.10248에서 해당 CLI의 실행 한 번에만 `windows.sandbox="mxc"`를 지정하고, 관리 설정을 포함하는 `:read-only`로 실행했다. 최소 실행의 [시작 증거](mxc-smoke.log)는 종료 0이다. [Windows 샌드박스 공식 문서](https://learn.chatgpt.com/docs/windows/windows-sandbox)

## Windows 읽기 전용 MXC

| 경계 | 관찰한 결과 |
| --- | --- |
| 읽기 | 샌드박스 안의 직접 프로세스와 자식이 기존 텍스트를 읽었다. |
| 쓰기 | 두 프로세스 각각 작업 디렉터리와 형제 디렉터리의 새 파일 생성 및 기존 파일 수정을 시도했다. 모두 8건 거부, 경로와 내용 해시 불변. 동일한 호스트 대조군에서는 8건 성공했다. |
| 자식 프로세스 | 실행은 허용됐으며, 네 가지 동일 파일 쓰기 제한과 아래 네트워크 제한을 상속한 것을 관찰했다. |
| TCP | 동일 호스트의 IPv4 루프백 및 IP에 바인드한 별도 리스너로 부모와 자식이 각각 연결을 시도했다. 샌드박스에서 네 번 모두 시간 초과, 호스트에서 연결 수락 0건. 실행 전후 대조군에서는 각 리스너에 두 연결씩 도착했다. |
| UDP | 샌드박스에서 부모와 자식의 `sendto`가 반환됐지만 두 리스너의 수신은 모두 0건이었다. 실행 전후 호스트 대조군의 각 리스너는 합성 패킷 두 개씩 수신했다. |

[파일과 자식 실행 결과](mxc-read-only-results.json) · [TCP 및 UDP 수신 대조](mxc-network-results.json) · [재현 스크립트](verify_mxc_read_only.py)

위 결과는 지정된 CLI·MXC 프로필과 같은 컴퓨터에 설정한 합성 IPv4 TCP/UDP 리스너에 한정된다. 인터넷, IPv6, 프록시, Codex Desktop 현재 권한과 기존 0.147.0의 `elevated` 실행은 이 단계의 검증 범위에 포함하지 않았다. 연결 전후 대조 결과와 수신 여부를 구분했다.

## Claude Code

- Claude Code 2.1.318의 프로젝트 경로 [`.claude/skills/security-audit`](../.claude/skills/security-audit/SKILL.md)에 배치했다. 사용자·프로젝트·관리 위치에서 동명 로컬 스킬이 발견되지 않았다. 원본 1.1.0의 17개 파일과 설치 사본의 SHA-256이 모두 일치했다. 개인 설정이나 관리자 설정, 스킬의 권한은 바꾸지 않았다. [Claude Code 스킬 공식 문서](https://code.claude.com/docs/en/skills)
- `claude plugin validate .claude/skills` 종료 0. 이 폴더를 Claude Code로 열어 `/security-audit QUICK AUDIT`로 호출할 수 있다. 이번에는 Claude 모델 요청 없이 설치와 공식 검사만 확인했다. [설치 기록](claude-installation.json) · [공식 검사 로그](claude-validation.log)
- 스킬을 고치면 프로젝트 사본도 새 매니페스트를 기준으로 대조한다. 사본이 바뀐 경우 사용자의 별도 변경인지 먼저 확인한다.

추가 크레딧, 요금제 변경, 유료 API, 모델 호출, 위임 없이 완료했다.
