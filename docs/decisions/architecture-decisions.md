# Architecture Decisions

## ADR-001: Canonical source with deterministic platform adapters

**Status:** accepted

**Decision:** Keep all agent prompts, metadata, commands, rules, templates, and model configuration in `canonical/` as a single source of truth. Generate platform-native files with `scripts/common.py`, and commit only canonical sources (plus docs/scripts/tests) rather than hand-maintaining three copies.

**Rationale:** Duplicated prompts drift across Kilo, OpenCode, Cursor, and Jcode. Rendering keeps semantics identical and makes model/permission changes one edit.

**Consequences:** Generated files must not be hand-edited in target repositories; update canonical and reinstall. Adapter logic is limited to format translation.

## ADR-002: Canonical metadata in JSON, prompts in Markdown

**Status:** accepted

**Decision:** Store agent/command metadata as `agent.json`/`command.json` with the prompt body in `prompt.md`, rather than parsing YAML frontmatter with third-party dependencies.

**Rationale:** Zero runtime dependencies, unambiguous parsing, clean templates. Generated files still use native YAML frontmatter for hosts.

## ADR-003: Zero-dependency Python stdlib tooling

**Status:** accepted

**Decision:** Implement generation, installation, validation, and state management in Python 3 stdlib only.

**Rationale:** Runs on macOS/Linux without installs, keeps the framework portable and auditable, and avoids supply-chain surface. No external orchestration service is needed because host-native agents/subagents suffice.

## ADR-004: State in `.agent-ops/` with a small state CLI

**Status:** accepted

**Decision:** Store task state in the target repository `.agent-ops/` and enforce verdict schema, consistency rules, and the three-iteration limit in `orchestrator_state.py`.

**Rationale:** Host tools do not share a task database. Markdown/JSON files are portable across all hosts, support interruption/resumption, and make retry limits and evidence rules mechanically enforceable.

**Consequences:** The CLI validates structure and rules but cannot force an LLM to obey prompts; independent Judge instructions and the Orchestrator's enforcement remain part of the control.

## ADR-005: Default models to inherit; DeepSeek V4.1 Flash configurable

**Status:** accepted

**Decision:** Emit no model for Kilo/OpenCode and `model: inherit` for Cursor by default; allow per-agent overrides in `canonical/models.json`.

**Rationale:** Model IDs and provider routing differ per host and account. Hardcoding an unverified ID would break agents or silently fall back. The framework documentation covers configuring DeepSeek V4.1 Flash explicitly without inventing IDs.

## ADR-006: Cursor read-only strategy

**Status:** accepted

**Decision:** Mark Researcher, Architect, Security Reviewer, and Judge `readonly: true` on Cursor. Their artifacts are returned to the Orchestrator/main agent for persistence.

**Rationale:** Cursor supports only an all-or-nothing `readonly` flag, not per-path write permissions. Read-only gatekeeping is more important than direct artifact writes by these roles; the Orchestrator's custody preserves ownership.

**Consequences:** Documented as a platform limitation; Kilo and OpenCode retain per-path permissions.

## ADR-007: Orchestrator as primary on Kilo/OpenCode, subagent + rule/command on Cursor

**Status:** accepted

**Decision:** Use `mode: primary` for the Orchestrator on Kilo and OpenCode; on Cursor install it as a subagent and expose orchestration through `/orchestrate` and `.cursor/rules/agent-orchestrator.mdc`.

**Rationale:** Only Kilo/OpenCode support custom primary agents. Cursor's main agent must be the entrypoint, so the rule and command make it adopt the Orchestrator contract while keeping the same prompts available for delegation.

## ADR-008: Verification enforcement and three-iteration limit

**Status:** accepted

**Decision:** Validate Judge JSON and reject inconsistent verdicts (for example CRITICAL finding with PASS), enforce at most three `REJECT` iterations, and require a failure report when exhausted.

**Rationale:** The prompt's integrity rules must be functional, not advisory text. Structural validation is cheap and prevents score-based bypasses or unbounded remediation loops.

## ADR-009: Safe, idempotent installation

**Status:** accepted

**Decision:** Generated platform files carry a marker; installer refuses to overwrite non-generated files without `--force`; `AGENTS.md` merges a marked block; existing `.agent-ops` state/templates are preserved.

**Rationale:** Protect unrelated user modifications and make updates safe and repeatable.
