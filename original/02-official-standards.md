## 3. 스킬 제작 전 공식 자료 조사

기존 지식이나 인터넷의 비공식 체크리스트에만 의존하지 말고, 다음 공식 보안 표준과 공식 스킬 제작 문서를 직접 확인한다.

### 3.1. 웹 및 API 보안 기준

- OWASP Top 10:2025  
  https://top10.owasp.org/2025/

- OWASP Application Security Verification Standard, ASVS  
  https://asvs.owasp.org/

- OWASP Web Security Testing Guide, WSTG  
  https://wstg.owasp.org/

- OWASP API Security Top 10  
  https://owasp.org/www-project-api-security/

- OWASP Cheat Sheet Series  
  https://cheatsheetseries.owasp.org/

### 3.2. 모바일 보안 기준

- OWASP Mobile Application Security Verification Standard, MASVS  
  https://mas.owasp.org/MASVS/

- OWASP Mobile Application Security Testing Guide, MASTG  
  https://mas.owasp.org/MASTG/

### 3.3. AI 및 Agent 보안 기준

- OWASP Top 10 for LLM Applications  
  https://genai.owasp.org/llm-top-10/

- OWASP GenAI Security Project  
  https://genai.owasp.org/

- OWASP LLM Security Verification Standard, LLMSVS
- OWASP의 AI Agent 및 Agentic AI 보안 관련 공식 프로젝트와 최신 공개 기준
- 프로젝트에 사용된 AI 모델 제공사, Agent 프레임워크 및 MCP의 공식 보안 문서

### 3.4. 개발 및 공급망 보안 기준

- NIST Secure Software Development Framework, SSDF
- CISA Secure by Design
- MITRE CWE
- CVSS 공식 심각도 평가 기준
- GitHub 공식 보안 문서
- 사용 중인 언어, 프레임워크, 데이터베이스, 클라우드 및 배포 서비스의 공식 보안 문서

### 3.5. Agent Skill 제작 기준

- Agent Skills 공식 규격  
  https://agentskills.io/specification

- Claude Code 공식 Skills 문서  
  https://code.claude.com/docs/en/skills

- OpenAI Codex 공식 Skills 문서
- 현재 작업 환경에서 제공하는 공식 Skill Creator 또는 이에 준하는 스킬 제작 도구

공식 Skill Creator가 실제로 설치되어 있다면 해당 지침을 먼저 읽고 활용한다. 존재하지 않는 도구나 기능을 사용했다고 보고하지 않는다.

### 3.6. 공식 자료 활용 원칙

- OWASP Top 10은 주요 위험에 대한 인식 및 분류 기준으로 활용한다.
- ASVS는 웹 애플리케이션의 구체적인 보안 검증 요구사항을 설계하는 중심 기준으로 활용한다.
- WSTG는 실제 테스트 방법론과 검사 절차를 설계하는 기준으로 활용한다.
- API Security Top 10은 객체, 속성, 기능 수준 접근 제어와 API 자원 소비 등을 검증하는 데 활용한다.
- MASVS 및 MASTG는 모바일 애플리케이션에 적용한다.
- LLM 및 Agent 관련 기준은 일반 웹 보안으로 충분하지 않은 AI 특화 위험을 검증하는 데 활용한다.
- SSDF 및 공급망 관련 기준은 개발 과정, 의존성, CI/CD, 빌드, 배포, 유지보수 검증에 활용한다.

조사한 공식 자료의 실제 버전, URL, 확인 날짜, 적용 범위를 기록한다.

요청문에 언급된 버전보다 최신 안정 버전이 있다면 공식 릴리스 상태와 변경 사항을 확인한 뒤 채택 여부를 결정한다. 초안과 정식 버전을 구분한다.

공식 표준에 존재하지 않는 요구사항 번호를 만들어 내지 않는다. 공식 요구사항과 자체적으로 추가한 실무 권장사항을 구분한다.

공식 자료를 직접 확인할 수 없다면 해당 매핑은 미검증 상태로 남기고 추후 확인 방법을 기록한다.

---

