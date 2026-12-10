# Security Audit

A reusable Agent Skill for defensive security review of web, API, database, SaaS, mobile, AI and cloud applications. Start with [SKILL.md](SKILL.md). The audit defaults to read-only and uses observed evidence.

## Local use

The package folder can be moved intact. For Codex project discovery, copy `security-audit` under `<project>/.agents/skills/` if the destination is unoccupied. For reusable user-level discovery use `~/.agents/skills/` when authorized. Keep existing skills and config. Check Skills or `/skills` in a session rooted at that project. If necessary restart Codex after copying. Codex supports explicit `$security-audit` and can match the description implicitly. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)

Claude Code uses `.claude/skills/security-audit/` for project or `~/.claude/skills/security-audit/` for user installs. Check the installed version and invoke `/security-audit` where enabled. In the requests below, type `/security-audit` in place of `$security-audit`. Text after the name reaches the skill as its arguments. [Claude Code skill documentation](https://code.claude.com/docs/en/skills)

Claude Code reads one extra frontmatter field, `when_to_use`, that other hosts do not define. Smaller Claude models may skip the skill on a plain-language audit request without it. In the Claude Code copy only, add this line directly below `description`:

```yaml
when_to_use: Use when the user asks for a security audit, security review, vulnerability check, pre-release or pre-deployment security check, release security gate, secure design review, or verification of a security fix, in any language (for example 보안 감사, 보안 점검, 취약점 점검, 배포 전 보안 검토), even if this skill is not named. Load it before inspecting the target.
```

Keep the portable package without that line so hosts with a strict frontmatter schema still accept it. Claude Code has no Bash sandbox on native Windows, and `allowed-tools` pre-approves tools instead of restricting them. Read-only behavior there depends on the session's permission mode, so record it as procedural unless the host shows enforcement.

## Requests

- `$security-audit QUICK AUDIT for this project. Check pre-release essentials, read-only.`
- `$security-audit FULL AUDIT of this repository. Use local synthetic tests and report missing evidence.`
- `$security-audit TARGETED AUDIT of admin access, RLS and tenant isolation.`
- `$security-audit SECURE DESIGN review of this PRD. Write security acceptance criteria.`
- `$security-audit REMEDIATE approved finding F-01 only. Check current changes and verify allowed and denied behavior.`
- `$security-audit RELEASE GATE for this build and environment. Give a decision without deploying.`
- `$security-audit REGRESSION AUDIT against the previous report. Recheck changed trust boundaries.`

Report format and evidence instructions are packaged with the skill. This checkout keeps production and evaluation records under `build/` beside the portable skill. Use those records to reproduce validation of this build. Security decisions are scoped to the evidence and target revision.
