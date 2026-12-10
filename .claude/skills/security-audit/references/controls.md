# Canonical security controls

Screen the project against each domain below. Open only relevant modules and verify only applicable rows. Record confirmed absent domains as N/A with profile evidence, and retain partially known domains or out-of-scope surfaces under the evidence rules.

| Load | Scope |
| --- | --- |
| [Identity](controls/identity.md) | Accounts, sessions, privileges, ownership, tenant isolation |
| [Web and data](controls/web-data.md) | Screen secret handling in every project. Select input, API, DB, backup/data paths, storage, files, privacy and crypto by functionality. |
| [Infrastructure](controls/infrastructure.md) | Screen build/dependencies and deployment exposure in every project. Select HTTP/edge, cloud, CI/CD and operations as applicable. |
| [Transactions](controls/transactions.md) | Payments, retries, inventory, credits, discounts and entitlements |
| [AI and mobile](controls/ai-mobile.md) | Open only corresponding rows when LLM/Agent/MCP, native mobile or PWA appears. |

The domain is the ID prefix. Origin lists legacy IDs and extension sections X8.1–X8.14. Trigger and priority guide design and audit ordering; adjust priority to actual threat. The threat/objective and expected outcome together define the requirement. Inspect/verify links the check to the actual code or effective setting; collect the row's evidence with scope, limits and status as specified by [evidence rules](decisions.md). Evaluate each applicable route/principal/subcondition independently. An ambiguous result stays open. Fix by the correction principle under approved remediation.

See [coverage matrix](coverage-matrix.md) for the reverse legacy lookup and [standards](standards.md) for the basis and its version. IDs here are local, with links to official standards as supporting context.
