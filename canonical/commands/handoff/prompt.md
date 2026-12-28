Update the task progress and handoff state in `.agent-ops/`.

Notes or focus: $ARGUMENTS

1. Sync `.agent-ops/task.json` with `python3 .agent-ops/bin/orchestrator_state.py status` (or `python3 ~/.config/agent-orchestrator/bin/orchestrator_state.py` if the repo-local CLI is absent) and milestone updates.
2. Update `.agent-ops/progress.md` with completed, in-progress, pending, blockers, verification status, and outstanding security findings.
3. Update `.agent-ops/handoff.md` using `.agent-ops/templates/handoff.md`: original objective, current implementation state, architectural decisions, completed milestones, outstanding work, known issues, file references, test results, and next recommended actions.
4. Confirm the handoff is sufficient for another session to resume without losing essential context. Do not change implementation code.
