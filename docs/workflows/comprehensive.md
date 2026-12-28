# Comprehensive Workflow

For complex or high-risk work involving multiple modules/services, architectural modification, security-sensitive functionality, significant reliability/concurrency implications, migrations, or unclear cross-cutting scope.

## Use when

- Multiple modules or services are affected or boundaries change.
- Architecture changes, data-model changes, migrations, or new infrastructure are involved.
- Security-sensitive behavior, permissions, secrets, dependencies, or concurrency are involved.
- Independent investigations are large enough to parallelize.

## Sequence

```mermaid
flowchart TB
    O[Orchestrator] --> R1[Researcher A]
    O --> R2[Researcher B]
    O --> R3[Researcher C]
    R1 --> A[Architect]
    R2 --> A
    R3 --> A
    A --> S1[Stage 1 verification]
    S1 --> SEC[Security Reviewer pre-impl]
    S1 --> I[Implementer]
    SEC --> I
    I --> T[Tester]
    I --> SEC2[Security Reviewer post-impl]
    T --> J[Judge Stage 2]
    SEC2 --> J
    J -->|REJECT < 3| I
    J -->|PASS| J3[Judge Stage 3 final]
    J3 --> F[Final report]
```

1. **M0 — Requirements**: Orchestrator records requirements, acceptance criteria, assumptions, and risk.
2. **M1 — Parallel research**: Researchers investigate distinct bounded domains concurrently (for example authz, data consistency, API compatibility, concurrency, dependency vulnerabilities). Their findings are consolidated before design.
3. **M2 — Architecture and Stage 1**: Architect produces an implementation-ready design with alternatives, failure scenarios, and dependency order. Stage 1 verification and pre-implementation security assessment run; blocking findings are resolved before implementation.
4. **M3 — Implementation**: Implementers work sequentially or on non-overlapping file ownership. Coordinate explicitly if parallel implementation is used.
5. **M4 — Testing and security review**: Tester executes full relevant suites and adds coverage for edge/failure/concurrency scenarios. Security Reviewer performs a post-implementation review (mandatory).
6. **M5 — Independent verification**: Judge inspects actual changes and evidence. Remediate and re-verify on `REJECT`, maximum three iterations. Exhaustion produces a failure report.
7. **M6 — Final acceptance**: Judge issues final verdict; Orchestrator verifies documentation/README and scope, updates handoff, and reports.

## Artifacts

Multiple research reports, architecture decision, security report(s), test report, judge verdict history, failure report if exhausted, final handoff.

## Exit criteria

- All requirements and acceptance criteria verified with evidence.
- No unresolved CRITICAL/HIGH findings.
- Judge final verdict `PASS` or `PASS_WITH_WARNINGS`.
- Documentation/README updated; unrelated changes absent.
- Handoff complete and resumable.
