# Orchestration Engine

The Orchestrator dynamically selects an execution strategy; it does not run an agent committee for every task.

## Complexity classification

| Signal | Lightweight | Standard | Comprehensive |
|---|---|---|---|
| Scope | Single file or localized change | Few files, new feature, endpoint, investigation | Multiple modules/services, cross-cutting change |
| Design decisions | None | Possible | Significant |
| Security impact | Unlikely | Possible | Sensitive, auth, secrets, dependencies, concurrency, migration |
| Reliability/concurrency | Local only | Some | Significant |
| Research | Obvious from context | Targeted | Multiple independent domains in parallel |
| Agents | Orchestrator + Implementer | + Researcher, Architect (if design), Tester, Judge; Security if applicable | + parallel Researchers, Architect, mandatory Security, Implementer, Tester, Judge |

Default to the lower mode when uncertain and escalate if research or architecture reveals complexity. Record the chosen mode and rationale with `orchestrator_state.py set-mode` and in `plan.md`.

## Decomposition rules

Delegation is by bounded problem domain, for example:

- Investigate authentication and authorization.
- Investigate database consistency.
- Investigate API compatibility.
- Investigate concurrency and race conditions.
- Investigate dependency vulnerabilities.

Avoid assigning the same broad investigation to multiple agents. Avoid spawning an agent for trivial work the Orchestrator can resolve by reading one file. Reuse existing `.agent-ops/research/` findings and the handoff instead of re-investigating.

## Dependency graph

The Orchestrator maintains a task table in `.agent-ops/plan.md`:

```text
T1 research A ─┐
T2 research B ─┼─> T3 design ─> T4 implement ─> T5 tests ─> T6 security ─> T7 judge
T3 design ─────┘
```

Rules:

- Independent research, architecture, and security investigations may run concurrently.
- Parallel test-suite execution is allowed only when suites do not mutate shared state.
- Implementation starts only after relevant design decisions are consolidated and Stage 1 architecture verification has no unresolved blocking findings.
- Tasks with unresolved dependencies must not be parallelized.
- Verification runs after implementation and cannot run concurrently with implementation edits to the same files.

## File ownership and conflict avoidance

| Owner | Paths |
|---|---|
| Orchestrator | `.agent-ops/**` (state, plan, handoff, templates; not specialist report subdirectories) |
| Researcher | `.agent-ops/research/**` |
| Architect | `.agent-ops/architecture/**` |
| Implementer | Assigned implementation and test files |
| Tester | Test files and `.agent-ops/reports/tests/**` |
| Security Reviewer | `.agent-ops/reports/security/**` |
| Judge | `.agent-ops/reports/judge/**` |

When parallel implementation is unavoidable, split by non-overlapping files with explicit ownership. For worktree isolation, use the host platform's worktree feature (for example Kilo Agent Manager worktrees) and integrate deliberately.

## Escalation and early exit

- Escalate mode when new information reveals cross-cutting design, security, or reliability risk.
- Skip architecture when no design decision exists; skip security review when no security-relevant surface is touched.
- Stop when acceptance criteria and mandatory verification are satisfied. Do not add specialists or refactors for completeness alone.
- If a blocker requires user input or authorization, record it in `progress.md` and stop that branch rather than guessing.

## Cost and latency controls

- Choose the lowest justified mode.
- Give specialists precise context and artifact paths instead of dumping repository content.
- Keep prompts focused and artifacts concise.
- Do not repeat investigation already captured in `.agent-ops/`.
- Enforce the three-iteration remediation limit to prevent unbounded loops.
- Use model overrides only where justified by task risk; default to the session model.
