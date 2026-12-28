# Lightweight Workflow

For straightforward, localized changes where a full hierarchy would add overhead without value.

## Use when

- Single-file bug fix, typo, small config tweak, or narrow behavior change.
- No design decisions or cross-module impact.
- No meaningful security or concurrency surface.
- Scope and verification are obvious from the request and repository.

If research or implementation reveals hidden complexity, escalate to Standard and record the rationale.

## Sequence

```mermaid
flowchart LR
    O[Orchestrator] --> I[Implementer] --> T[Tests] --> J{Judge?}
    J -->|warranted| V[Verify & report]
    J -->|trivial| V
```

1. Orchestrator restates requirements, checks git status, initializes state, records mode.
2. Orchestrator (or Implementer) locates the relevant code and conventions.
3. Implementer makes the minimal change and adds/updates tests.
4. Tests are run by Implementer (or Tester if execution/coverage is non-trivial).
5. Judge is invoked when the change is non-trivial, touches shared code, or the user expects verified work. For truly trivial changes, the Orchestrator verifies the diff and test result directly and states that independent Judge verification was skipped.
6. Orchestrator updates progress/handoff and reports.

## Artifacts

`.agent-ops/task.json`, `progress.md`, `handoff.md`; optional test evidence notes. Research/architecture/security reports are not required.

## Exit criteria

- Acceptance criteria satisfied with actual test evidence.
- Diff is minimal and scoped.
- Handoff and final report updated.
