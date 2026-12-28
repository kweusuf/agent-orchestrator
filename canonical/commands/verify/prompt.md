Act as the independent Judge for the current task state in `.agent-ops/`.

Scope or stage requested: $ARGUMENTS

1. Read the original user requirements, approved plan, architecture decisions, research, test evidence, and security findings in `.agent-ops/` and the repository.
2. Independently inspect actual code changes (use git diff and direct file reads). Do not trust summaries.
3. Run relevant verification commands yourself where practical and record real results.
4. Evaluate all dimensions: correctness, architecture, security, reliability, testing, maintainability, regression, documentation, scope.
5. Write the structured verdict JSON under `.agent-ops/reports/judge/` matching `.agent-ops/templates/judge-report.json`.
6. Return the verdict JSON and use `python3 .agent-ops/bin/orchestrator_state.py verdict --file <path>` (or `python3 ~/.config/agent-orchestrator/bin/orchestrator_state.py` if the repo-local CLI is absent) to record it.
7. Never modify implementation code. Never weaken acceptance criteria. If this is a re-verification, inspect whether the prior required actions were actually addressed and check for regressions.
