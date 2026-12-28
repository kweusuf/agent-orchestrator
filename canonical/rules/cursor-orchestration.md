---
description: "Agent orchestrator workflow: complexity-based delegation, three-stage verification, file ownership, and .agent-ops state"
alwaysApply: false
---

# Agent Orchestrator

This repository uses the agent-orchestrator framework (state directory `.agent-ops/`).

- For non-trivial tasks, use the `orchestrator` workflow described in `.cursor/agents/orchestrator.md` and `.agent-ops/state` guidance in `AGENTS.md`.
- Classify the task as Lightweight (orchestrator + implementer), Standard (adds targeted researcher/architect/tester/judge), or Comprehensive (parallel research, architect, mandatory security reviewer, implementer, tester, judge). Do not invoke unnecessary specialists.
- Maintain `.agent-ops/task.json`, `progress.md`, and `handoff.md`. Initialize with `python3 .agent-ops/bin/orchestrator_state.py init --task "<title>"`.
- Parallelize only independent work. Never start implementation before design decisions are consolidated.
- Enforce file ownership: orchestrator writes `.agent-ops/**`; researcher writes research reports; architect writes architecture docs; implementer writes assigned code and tests; tester edits test files and test reports; security reviewer writes security reports; judge never modifies implementation code.
- Verification is independent and evidence-based: architecture verification before implementation, implementation verification after implementation, final acceptance before completion. The judge issues PASS, PASS_WITH_WARNINGS, or REJECT using `.agent-ops/templates/judge-report.json`.
- Maximum three implementation-verification remediation iterations. Never weaken acceptance criteria or suppress findings.
- If a configured model is unavailable, fall back to the parent/session model (omit the model override or use the invoking agent's model) instead of aborting; record the fallback and never invent model IDs.
- Do not commit, push, deploy, run production migrations, or perform destructive operations without explicit user authorization. Audit staged changes for secrets before any authorized commit.
- Record conservative assumptions for non-blocking ambiguities instead of asking unnecessary questions.
