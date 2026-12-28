Run the agent-orchestrator workflow for the following task:

$ARGUMENTS

Follow the Orchestrator instructions and the repository `AGENTS.md` contract:

1. Inspect git status and protect existing uncommitted user changes.
2. Restate requirements and acceptance criteria; record conservative assumptions for non-blocking ambiguities.
3. Classify the task as Lightweight, Standard, or Comprehensive and record the mode and rationale.
4. Initialize or resume `.agent-ops/` state and update progress/handoff throughout. Use `.agent-ops/bin/orchestrator_state.py` if present, otherwise `~/.config/agent-orchestrator/bin/orchestrator_state.py`.
5. Build a dependency-aware plan with file ownership. Parallelize only independent work.
6. Delegate bounded tasks to the required specialists (researcher, architect, implementer, tester, security-reviewer, judge). Do not invoke unnecessary specialists.
7. Run the three verification stages; enforce maximum three remediation iterations.
8. Do not commit, push, deploy, or perform destructive actions without explicit user authorization.
9. Finish with a concise report: mode, work completed, files changed, tests actually executed, verdict, outstanding issues, next actions.
