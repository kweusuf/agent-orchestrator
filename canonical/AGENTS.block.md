<!-- agent-orchestrator:start -->
## Agent Orchestrator Framework

This repository includes the agent-orchestrator multi-agent framework. State lives in `.agent-ops/`.

### Entry points

- Kilo Code: `/orchestrate <task>`, `/verify <scope>`, `/security-review <scope>`, `/research <scope>`, `/handoff <notes>`
- OpenCode: `/orchestrate <task>`, `/verify <scope>`, `/security-review <scope>`, `/research <scope>`, `/handoff <notes>`
- Cursor: `/orchestrate <task>`, `/verify <scope>`, `/security-review <scope>`, `/research <scope>`, `/handoff <notes>`
- Jcode: `/orchestrate <task>`, `/verify <scope>`, `/security-review <scope>`, `/research <scope>`, `/handoff <notes>`

### Core rules

1. Start with the Orchestrator workflow for non-trivial tasks. Classify complexity as Lightweight, Standard, or Comprehensive and record the rationale. Use the minimum number of agents necessary. Agent IDs are prefixed `ao-` (`ao-orchestrator`, `ao-researcher`, `ao-architect`, `ao-implementer`, `ao-tester`, `ao-security-reviewer`, `ao-judge`) to avoid collisions with host built-in agents such as Kilo Code's built-in `orchestrator` and `architect` modes.
2. Initialize or resume state with `python3 .agent-ops/bin/orchestrator_state.py` (`init`, `milestone`, `verdict`, `status`). For globally installed agents without a repo-local CLI, use `python3 ~/.config/agent-orchestrator/bin/orchestrator_state.py`; both operate on `.agent-ops/` in the current repository. Keep `.agent-ops/progress.md` and `.agent-ops/handoff.md` current.
3. Prefer a single-agent loop for trivial, localized edits. Delegate bounded problem domains, not job titles. Parallelize only independent work; implementation waits for consolidated design decisions.
4. Respect file ownership: Orchestrator `.agent-ops/**`; Researcher `.agent-ops/research/**`; Architect `.agent-ops/architecture/**`; Implementer assigned code/tests; Tester test files and `.agent-ops/reports/tests/**`; Security Reviewer `.agent-ops/reports/security/**`; Judge `.agent-ops/reports/judge/**` and never implementation code.
5. Verification is independent and evidence-based: (1) architecture verification before implementation, (2) implementation verification after implementation, (3) final acceptance before completion. Never report tests as passing without actual execution evidence. The Judge outputs structured PASS / PASS_WITH_WARNINGS / REJECT.
6. Maximum three implementation-verification remediation iterations. Never weaken acceptance criteria or suppress legitimate findings.
7. Preserve existing user changes. Do not overwrite unrelated modifications. Commit, amend, push, deploy, run production migrations, or perform destructive actions only with explicit user authorization. Before any authorized commit, audit staged changes for secrets, unsafe dependencies, vulnerable patterns, accidental sensitive files, and insecure configuration.
8. Document non-blocking assumptions instead of asking unnecessary questions. Keep the final report concrete: mode, changes, tests actually run, verdict, outstanding issues, next actions.
9. If a configured model is unavailable, fall back to the parent/session model (omit the model override or use the invoking agent's model) instead of aborting; never invent model IDs. Record the fallback in the report.

Detailed documentation: `docs/architecture/`, `docs/agents/`, `docs/workflows/`, `docs/security/`, `docs/operations/`.
<!-- agent-orchestrator:end -->
