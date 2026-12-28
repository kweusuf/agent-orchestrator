# Security Review Process

## When a security review is required

- **Mandatory**: authentication, authorization, session management, cryptography, secrets/credentials, payments, file/path handling, deserialization, network boundaries, permission changes, security-sensitive concurrency, dependency additions or upgrades, and any Comprehensive-mode change.
- **Risk-based**: Standard-mode changes touching input validation, templating, HTML/JSON rendering, shell invocation, external APIs, environment configuration, logging of user data, or data storage.
- **Optional/rare**: Lightweight localized changes with no security surface.

The Orchestrator records the decision (required: yes/no and reason) in `plan.md`.

## Reviewer workflow

1. Read requirements, architecture decisions, and actual diff.
2. Identify the trust boundaries and data flows affected.
3. Review against the checklist: authentication/authorization, input validation/output encoding, injection (SQL/command/shell/template/path traversal), SSRF, XSS, unsafe deserialization, dependency vulnerabilities, secrets exposure, insecure defaults, permission boundaries, TOCTOU/race conditions, OWASP-relevant concerns, insecure configuration.
4. Inspect dependency changes and credential-handling files.
5. Classify each finding by severity with `path:line` evidence, impact, and recommendation.
6. Separate out-of-scope observations; do not fix code or expand scope.
7. Write `.agent-ops/reports/security/<topic>.md` using `.agent-ops/templates/security-report.md`.

## Severity classification

| Severity | Meaning | Gate behavior |
|---|---|---|
| `CRITICAL` | Exploitable now with severe impact, or critical secret exposure | Requires `REJECT`; blocks acceptance |
| `HIGH` | Significant vulnerability or unsafe assumption needing fix | Blocks acceptance (`PASS_WITH_WARNINGS` and `PASS` disallowed) |
| `MEDIUM` | Real weakness with limited exploitability/impact | Blocks clean `PASS`; requires triage or fix |
| `LOW` | Minor weakness or defense-in-depth gap | Non-blocking; may yield `PASS_WITH_WARNINGS` |
| `INFO` | Observation | Non-blocking |

The Judge enforces consistency between severities and verdicts in `orchestrator_state.py verdict`.

## Out-of-scope findings

Security improvements outside the task are recorded under **Out-of-scope observations** in the report and summarized to the user. They are not implemented silently and do not expand the task scope without user approval.

## Remediation

Security findings returned with a `REJECT` verdict are routed by the Orchestrator to the responsible specialist (usually Implementer, occasionally Architect for design flaws), re-tested by Tester, and re-reviewed by Security Reviewer and Judge within the three-iteration limit.

## Commit security audit

Before any commit explicitly authorized by the user, audit the complete staged changeset for:

- Secrets and credentials (keys, tokens, passwords, credential files).
- Unsafe or unexpected dependencies and lockfile changes.
- Vulnerable code patterns introduced in the diff.
- Accidental sensitive files, environment files, dumps, logs, or local configuration.
- Insecure configuration changes (debug modes, permissive CORS/headers, relaxed permissions).
- Unintended modifications or unrelated changes.
- Generated files with unresolved placeholders.

The framework never commits without explicit user authorization.
