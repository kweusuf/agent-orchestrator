# Execution Lifecycle

Every engineering task follows a documented lifecycle with milestones, progress tracking, and a resumable handoff.

## Milestones

| Milestone | Objective | Typical owners | Exit evidence |
|---|---|---|---|
| M0 Requirement Analysis | Restate requirements, acceptance criteria, ambiguities, assumptions | Orchestrator | Recorded requirements and assumptions |
| M1 Repository Research | Understand codebase, conventions, dependencies, constraints | Researcher (or Orchestrator for small tasks) | Research report or context notes |
| M2 Architecture and Planning | Design, dependency graph, ownership, Stage 1 verification | Architect + Orchestrator | Approved plan and architecture decision |
| M3 Implementation | Implement approved scope and tests | Implementer | Diff, implementation report |
| M4 Testing and Security Review | Execute tests, add coverage, security review | Tester, Security Reviewer | Test evidence and security report |
| M5 Independent Verification | Independent inspection and final verdict | Judge | Structured verdict JSON |
| M6 Final Acceptance | Resolve findings, update docs/README, handoff, report | Orchestrator + Judge | Final verdict and handoff |

Milestones may be skipped when the mode does not require them (for example M1/M2 in Lightweight), but the skip and rationale must be recorded.

## State updates

Run state commands from the target repository root:

```bash
python3 .agent-ops/bin/orchestrator_state.py init --task "Add token refresh"
python3 .agent-ops/bin/orchestrator_state.py set-mode --mode standard --reason "Few files, new endpoint, auth-adjacent"
python3 .agent-ops/bin/orchestrator_state.py milestone --id M1 --status done --notes "Research report in .agent-ops/research/auth.md"
python3 .agent-ops/bin/orchestrator_state.py verdict --file .agent-ops/reports/judge/final-1.json
python3 .agent-ops/bin/orchestrator_state.py status
```

`task.json` is the machine-readable source for mode, milestones, iteration count, and verdicts. `progress.md` and `handoff.md` remain the human-readable state; the Orchestrator updates them at each milestone, before compaction/session end, and before reporting.

## Interruption and resumption

The framework must survive context loss, session restarts, and handoffs to another session:

1. Read `.agent-ops/task.json`, `progress.md`, and `handoff.md` first.
2. Reuse research and architecture artifacts instead of re-investigating.
3. Check git status/diff to confirm the actual current implementation state.
4. Resume from the first incomplete milestone and verify existing evidence is still valid.

A handoff document contains: original objective, current implementation state, requirements/acceptance criteria, architectural decisions, completed milestones, outstanding work, known issues, relevant file references, actual test results, verification/security findings, and next recommended actions.

## Git governance

Before starting: inspect git status, identify existing uncommitted changes, and never overwrite unrelated user modifications.

Before any commit (only when explicitly authorized by the user):

1. Implement change and run tests.
2. Complete security review and independent verification.
3. Prepare commit summary.
4. Update documentation and README.
5. Audit the complete staged changeset for secrets/credentials, unsafe dependencies, vulnerable patterns, accidental sensitive files, insecure configuration, and unintended modifications.
6. Commit with a meaningful, descriptive message.

The framework never commits, amends, pushes, deploys, runs production migrations, or executes destructive operations without explicit user authorization.
