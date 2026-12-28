# Standard Workflow

For moderate engineering tasks such as a new feature across a few files, a new API endpoint, a bug requiring investigation, or a behavior change with design choices.

## Use when

- Multiple files or modules are affected, but the change is bounded.
- Targeted research is needed into existing behavior or conventions.
- Design decisions may exist.
- Security review may apply (auth, input, dependencies, file/network boundaries, secrets).

## Sequence

```mermaid
flowchart LR
    O[Orchestrator] --> R[Researcher] --> A{Architect?} --> S1[Stage 1]
    S1 --> I[Implementer] --> T[Tester] --> SEC{Security?}
    SEC --> J[Judge Stage 2/3]
    J -->|REJECT < 3| I
    J -->|PASS| F[Final report]
```

1. **M0 — Requirements**: Orchestrator records acceptance criteria and assumptions.
2. **M1 — Research**: Researcher investigates the bounded domain; Orchestrator runs trivial discovery directly when cheaper.
3. **M2 — Design**: Architect produces a design when design decisions are involved; otherwise Orchestrator records a brief plan. Stage 1 architecture verification runs and blocking findings are resolved.
4. **M3 — Implementation**: Implementer executes the approved plan within owned files and adds tests.
5. **M4 — Testing and security**: Tester executes/extends tests with real evidence; Security Reviewer runs when the change touches security-relevant surfaces.
6. **M5 — Independent verification**: Judge inspects actual changes and evidence for Stage 2 and final acceptance Stage 3. On `REJECT`, remediate and re-verify (max 3 iterations).
7. **M6 — Acceptance**: Update docs/README if required; update handoff; final report.

## Artifacts

`plan.md`, research report, architecture decision (if design involved), test report, optional security report, judge verdict(s), updated progress/handoff.

## Exit criteria

- All acceptance criteria verified.
- Tests executed with recorded evidence.
- Judge verdict is `PASS` or `PASS_WITH_WARNINGS`.
- Security findings triaged; no blocking findings unresolved.
- Documentation and handoff updated.
