# Verification Framework

Verification is independent, evidence-based, and happens in three stages. The Judge is separate from implementation and must never modify implementation code.

## Stage 1 — Architecture verification (before implementation)

Performed by the Architect (with Orchestrator review) before implementation begins:

- Confirm the proposed design addresses all requirements.
- Identify missing scenarios and edge cases.
- Check backward compatibility and migration impact.
- Evaluate complexity and unnecessary abstraction.
- Identify security implications and whether Security Reviewer involvement is mandatory.
- Record result in the architecture decision document.

Critical architectural findings must be resolved before implementation starts.

## Stage 2 — Implementation verification (after implementation)

Performed after implementation and test execution:

- Review actual code changes (diff and files), not summaries.
- Run relevant tests or independently inspect their execution evidence.
- Evaluate error handling, edge cases, reliability, and concurrency.
- Verify conformance to the approved design and repository conventions.
- Review security review findings and regression risk.
- Record the verdict with `orchestrator_state.py verdict`.

## Stage 3 — Final acceptance verification (before completion)

Performed before declaring the task complete:

- Verify every acceptance criterion against evidence.
- Verify mandatory tests were executed and passed.
- Review all security findings and confirm required fixes.
- Examine regression risk, documentation/README updates, and scope (no unrelated changes).
- Issue the final `PASS`, `PASS_WITH_WARNINGS`, or `REJECT` verdict.

## Structured Judge output

The Judge returns JSON matching `.agent-ops/templates/judge-report.json`:

```json
{
  "verdict": "REJECT",
  "score": 72,
  "stage": "implementation",
  "summary": "Implementation has unresolved reliability issues.",
  "dimensions": {
    "correctness": "pass",
    "architecture": "pass",
    "security": "pass",
    "reliability": "fail",
    "testing": "warn",
    "maintainability": "pass",
    "regression": "pass",
    "documentation": "warn",
    "scope": "pass"
  },
  "findings": [
    {
      "severity": "HIGH",
      "category": "RELIABILITY",
      "file": "src/example.ts:42",
      "description": "Retry handling is not idempotent.",
      "evidence": "POST /charges is retried without an idempotency key on timeout.",
      "recommendation": "Introduce an idempotency key persisted per request."
    }
  ],
  "required_actions": ["Fix retry idempotency", "Add timeout/retry tests"],
  "optional_improvements": ["Improve diagnostic logging"],
  "evidence_reviewed": ["git diff", "npm test (passed: 42, failed: 0)"]
}
```

### Verdict definitions

| Verdict | Meaning |
|---|---|
| `PASS` | All mandatory acceptance criteria satisfied; no CRITICAL/HIGH/MEDIUM findings; no required actions. |
| `PASS_WITH_WARNINGS` | No blocking issues remain; documented non-blocking concerns (LOW/INFO) exist; no required actions. |
| `REJECT` | One or more mandatory criteria unsatisfied; required actions present. |

### Integrity rules enforced by `orchestrator_state.py verdict`

- Every finding requires `severity`, `category`, `description`, `evidence`, and `recommendation`.
- Any `CRITICAL` finding requires `REJECT`; a numerical score never overrides a critical failure.
- `PASS` cannot contain CRITICAL/HIGH/MEDIUM findings or required actions.
- `PASS_WITH_WARNINGS` cannot contain CRITICAL/HIGH findings or required actions.
- `REJECT` requires at least one required action.

Invalid verdict files are rejected rather than recorded.

## Remediation and retry

```mermaid
stateDiagram-v2
    [*] --> Implemented
    Implemented --> Verify: Judge Stage 2/3
    Verify --> Accepted: PASS / PASS_WITH_WARNINGS
    Verify --> Remediate: REJECT (iteration < 3)
    Remediate --> Implemented: Fix + tests
    Verify --> Failed: REJECT (iteration = 3)
    Failed --> [*]: Stop automation, write failure report
    Accepted --> [*]
```

On `REJECT`:

1. Return findings to the Orchestrator.
2. Classify findings by severity and identify the responsible specialist.
3. Delegate remediation with evidence and required actions.
4. Re-run relevant tests.
5. Invoke the independent Judge again.

Maximum **three** implementation-verification iterations. On the third `REJECT`, the state CLI returns exit code 2 and marks `remediation_exhausted: true`. The Orchestrator stops automatic remediation and writes `.agent-ops/reports/failure.md` using `.agent-ops/templates/failure-report.md`, explaining unresolved issues and next recommended actions.

Never weaken acceptance criteria to obtain PASS. Never suppress legitimate findings to finish the task.
