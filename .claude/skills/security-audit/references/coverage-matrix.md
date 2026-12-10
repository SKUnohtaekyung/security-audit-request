# Coverage matrix

Local control ID mappings. See [control index](controls.md) for semantics. Each row maps to one or more local controls. This inventory alone does not establish complete semantic or runtime verification.

## Legacy items

| Source | Requirement | Controls |
| --- | --- | --- |
| 01 | 관리자 경로 직접 접근 | AUTHZ-01 |
| 02 | URL 및 요청의 객체 ID 변경 | AUTHZ-02 |
| 03 | 브라우저 내 API 키 노출 | SECRET-01 |
| 04 | 가격 조작 | PAYMENT-01 |
| 05 | 음수 주문 및 비정상 수량 | PAYMENT-01, INPUT-02 |
| 06 | 결제 성공 위조 | PAYMENT-02 |
| 07 | 쿠폰 중복 사용 | BIZ-01 |
| 08 | 회원가입 또는 요청을 통한 관리자 권한 획득 | AUTHZ-03 |
| 09 | 인증번호 무차별 대입 | AUTHN-01 |
| 10 | AI 프롬프트 인젝션 | AI-01, AGENT-01 |
| 11 | 닉네임 등 사용자 입력을 통한 XSS | INPUT-01 |
| 12 | 허용되지 않은 파일 업로드 | INPUT-02, UPLOAD-01 |
| 13 | GitHub 및 Git 이력의 환경변수 노출 | SECRET-01 |
| 14 | 데이터베이스 직접 접근 및 쿼리 실행 | INPUT-03, DB-01 |
| 15 | HTTPS 및 전송 구간 보호 | MOBILE-07, INFRA-01 |
| 16 | CORS 정책 검증 | API-01 |
| 17 | CSP, HSTS 등 적절한 보안 헤더 | INFRA-02 |
| 18 | 운영 환경의 디버그 및 개발자 모드 비활성화 | INFRA-03 |
| 19 | 오류 응답의 민감한 내부 정보 노출 방지 | INFRA-03 |
| 20 | 사용 라이브러리 및 패키지의 알려진 취약점 | SUPPLY-01 |
| 21 | API 요청 횟수 및 자원 소비 제한 | API-03 |
| 22 | 개발용 API, 테스트 계정, 테스트 환경 노출 방지 | INFRA-03, API-03 |
| 23 | 외부 URL 요청 및 SSRF 위험 검증 | API-04 |
| 24 | 안전한 비밀번호 저장 및 해시 | AUTHN-02 |
| 25 | 로그인 반복 시도 및 자동화된 인증 공격 방지 | AUTHN-03 |
| 26 | 세션 및 토큰 만료 정책 | SESSION-01 |
| 27 | 로그아웃 및 세션 폐기 정책 | SESSION-02 |
| 28 | 비밀번호 재설정 토큰의 일회성 및 만료 | AUTHN-04 |
| 29 | 토큰 서명, 발급자, 대상 및 만료 검증 | AUTHN-05 |
| 30 | 쿠키 기반 인증 등에 대한 CSRF 방어 | AUTHN-06 |
| 31 | OAuth 및 소셜 로그인 흐름 검증 | AUTHN-07 |
| 32 | 관리자 등 고권한 계정의 다중 인증 | AUTHN-08 |
| 33 | 계정 존재 여부의 불필요한 노출 방지 | AUTHN-03 |
| 34 | SQL Injection 및 안전한 쿼리 처리 | INPUT-03 |
| 35 | 사용자별 DB 조회, 수정, 삭제 권한 검증 | AUTHZ-02, DB-01 |
| 36 | API 응답의 과도한 데이터 노출 방지 | API-02, PRIVACY-01 |
| 37 | 파일 저장소의 비공개 접근 정책 | STORAGE-01 |
| 38 | 데이터 민감도에 적합한 저장 시 암호화 | CRYPTO-01 |
| 39 | 브라우저 저장소의 인증정보 및 민감정보 관리 | SESSION-01, PRIVACY-01 |
| 40 | 개인정보 삭제 요청 및 데이터 보존 정책 | PRIVACY-02 |
| 41 | 데이터 백업 및 실제 복구 가능성 | OPS-02 |
| 42 | 중복 결제 및 주문 처리 방지 | PAYMENT-03 |
| 43 | 결제 웹훅의 서명 및 진위 검증 | PAYMENT-02, API-05 |
| 44 | 동시 요청에 의한 재고, 포인트, 쿠폰 상태 오류 방지 | PAYMENT-03, BIZ-01 |
| 45 | 미결제 사용자의 유료 기능 및 콘텐츠 접근 방지 | BIZ-02 |
| 46 | 결제 실패와 시스템 오류 발생 시 상태 무결성 유지 | OPS-03, PAYMENT-02 |
| 47 | AI를 통한 개인정보 및 내부 정보 유출 방지 | AI-02 |
| 48 | AI의 외부 도구 실행 및 작업 권한 제한 | AGENT-01 |
| 49 | AI 생성 결과, 명령, 코드, 구조화된 출력 검증 | AI-03, INPUT-01, INPUT-03 |
| 50 | AI 요청량, 토큰 및 비용 제한 | AI-04 |
| 51 | 기기 내부 민감정보 저장 보안 | MOBILE-01 |
| 52 | 앱 설치 파일 내부 비밀키 노출 방지 | MOBILE-02 |
| 53 | 앱 위변조 및 역공학 위험 대응 | MOBILE-03 |
| 54 | 카메라, 위치, 연락처 등 최소 권한 요청 | MOBILE-04 |
| 55 | 딥링크 및 앱 간 통신 보안 | MOBILE-05 |
| 56 | WebView 보안 설정 | MOBILE-06 |
| 57 | 앱 로그, 캐시, 임시 파일의 개인정보 보호 | MOBILE-01 |
| 58 | 앱 업데이트 및 배포 서명 무결성 | MOBILE-07 |

## Extension domains

| Section | Requirement | Controls |
| --- | --- | --- |
| 8.1 | 보안 아키텍처 및 접근 제어 | AUTHZ-01, AUTHZ-02, AUTHZ-03, AUTHZ-04 |
| 8.2 | 인증 및 계정 보안 심화 | AUTHN-01, AUTHN-02, AUTHN-03, SESSION-01, SESSION-02, AUTHN-04, AUTHN-05, AUTHN-07, AUTHN-08 |
| 8.3 | 입력, 출력 및 인젝션 | INPUT-01, INPUT-02, INPUT-03 |
| 8.4 | API 및 네트워크 보안 | AUTHZ-04, API-01, API-02, API-03, API-04, API-05 |
| 8.5 | 데이터베이스 및 스토리지 심화 | OPS-02, DB-01, DB-02, STORAGE-01 |
| 8.6 | 비밀정보 및 암호화 | INFRA-01, SECRET-01, CRYPTO-01 |
| 8.7 | 서버, 클라우드 및 배포 보안 | INFRA-01, INFRA-02, INFRA-03, INFRA-04, INFRA-05, OPS-03 |
| 8.8 | 소프트웨어 공급망 및 CI/CD | SUPPLY-01, SUPPLY-02 |
| 8.9 | 개인정보 및 데이터 보호 | PRIVACY-01, PRIVACY-02 |
| 8.10 | 결제 및 비즈니스 로직 심화 | PAYMENT-01, PAYMENT-02, PAYMENT-03, BIZ-01, BIZ-02, PAYMENT-04, API-05 |
| 8.11 | 파일 업로드 및 다운로드 심화 | STORAGE-01, UPLOAD-01 |
| 8.12 | 생성형 AI, RAG 및 AI Agent 보안 | AI-01, AI-02, AI-03, AGENT-01, AI-04, AI-05 |
| 8.13 | 모바일 및 PWA 보안 심화 | MOBILE-01, MOBILE-02, MOBILE-03, MOBILE-04, MOBILE-05, MOBILE-06, MOBILE-07 |
| 8.14 | 운영, 모니터링 및 사고 대응 | OPS-01, OPS-02, OPS-03 |
