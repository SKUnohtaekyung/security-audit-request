# Project audit artifacts

Store them in an approved project-local restricted location. Use the sections that fit the mode.

## Audit plan and threat model

- Mode, owner, scope, exclusions, permitted operations/tools, time limit, environment and candidate hash.
- Entry routes, principal and roles, asset/classification, destination, trust boundary, authorization point, alternate route, threat, impact and control IDs.
- Evidence plan per control with applicability, expected legitimate and denied outcomes, fixture/authority and stop condition.
- Open assumptions and invalidating changes.

## Security report

1. Executive summary with decision and immediate actions in plain language.
2. Scope, excluded/unsampled parts, candidate, date, evidence lineage and method. State which file, process and network limits the host enforced and which were followed only as procedure.
3. Security profile and threat model covering assets and boundaries.
4. Coverage by applicability and verification status, with distinct potential and confirmed findings.
5. Detailed findings and control rows.
6. Ordered remediation plan with owner, dependencies, expected outcome and priority.
7. Actual security, normal-operation and independent verification results, with environment and limits.
8. Residual risks, acceptances and readiness decision.
9. Handoff with outstanding prerequisites, next owner, retest trigger and artifact locations.

## Control row and finding

| Control ID and scope | Applicability + basis | Verification + method | Expected / observed | Masked evidence and confidence | Limit |
| --- | --- | --- | --- | --- | --- |

- Finding ID and title, severity, controls, confirmed/potential, affected path/principal/environment.
- Root cause, impact, prerequisites, counterevidence and safe evidence references.
- Correction principle, priority and validation plan including normal behavior.
- Approval, accountable owner and due date, actual verification and residual risk.

## Release record

Candidate hash, environment and effective settings, scope verdict, overall verdict and reasoning, gates and associated evidence, unverified dependencies, exceptions (approval, safeguard checked, scope, expiry, revocation and retest), owners, next actions and reassessment time. Keep execution/deployment authorization separate.

## Handoff

Scope + baseline, work preserved, completed and pending IDs, masked evidence locations, assumptions, access/tools limitations, exact next safe step and condition for stopping/reopening.
