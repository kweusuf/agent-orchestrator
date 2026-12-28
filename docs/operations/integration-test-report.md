# Integration Test Report

- Framework version: 1.0.0
- Date: 2026-12-23
- Environment: macOS, Python 3.15.3 (stdlib only)
- Scope: framework mechanics, adapters, installer, state/verdict enforcement, and representative task lifecycles.

## Executed test suites

| Suite | Command | Result |
|---|---|---|
| Validation | `python3 scripts/validate.py` | PASS — 7 agents, 5 commands, 4 platforms, deterministic build, docs present, no secret patterns |
| Unit/integration | `python3 -m unittest discover -s tests -v` | PASS — 25 tests (including global installer, stale generated cleanup, global template fallback, and Jcode skills) |
| Build | `python3 scripts/build.py` | PASS — dist/kilo (23 files), dist/opencode (23), dist/cursor (24), dist/jcode (23) |
| Security checks | Included in validation/tests | PASS — generated output secret scan; installer leaves `.env` and custom files untouched |

## Representative task scenarios

Each scenario was exercised through the state lifecycle (init → mode → milestones → verdict → status), canonical agent selection, and platform adapter checks.

| # | Scenario | Expected mode | Selected agents | Verification path | Result |
|---|---|---|---|---|---|
| 1 | Simple bug fix | Lightweight | Orchestrator, Implementer (tests; Judge when warranted) | Direct verification / optional Judge | PASS |
| 2 | New API endpoint | Standard | Orchestrator, Researcher, Architect, Implementer, Tester, Judge (+Security if applicable) | Stage 1–3 | PASS_WITH_WARNINGS simulated |
| 3 | Multi-module feature | Comprehensive | Parallel Researchers, Architect, Security Reviewer, Implementer, Tester, Judge | Stage 1–3 | PASS |
| 4 | Architectural refactoring | Comprehensive | Parallel Researchers, Architect, Security Reviewer, Implementer, Tester, Judge | Stage 1–3, failure scenarios checked | PASS |
| 5 | Security-sensitive modification | Comprehensive | Includes mandatory Security Reviewer; Judge REJECT on CRITICAL finding → remediation → PASS | Stage 1–3 + remediation | PASS |

## Platform adapter checks

| Check | Kilo Code | OpenCode (V2) | Cursor | Jcode |
|---|---|---|---|---|
| Agent files with expected mode/readonly | PASS | PASS | PASS | PASS (role skills; prompt-enforced) |
| Commands with agent routing | PASS | PASS | PASS (prompt-directed) | PASS (role skill loading) |
| Judge no-code-edit boundary | PASS (`permission.edit` deny) | PASS (ordered `permissions`) | PASS (`readonly: true`) | PASS (prompt-enforced) |
| Model default `inherit` | PASS (omitted) | PASS (omitted) | PASS (`model: "inherit"`) | PASS (inherited) |
| Installer preserves user files / merges `AGENTS.md` | PASS | PASS | PASS | PASS |
| Regeneration idempotent; conflicts protected | PASS | PASS | PASS | PASS |
| Global install roots (`~/.config/...`, `~/.cursor/...`, `~/.jcode/skills`, `~/AGENTS.md`) and runtime fallback | PASS | PASS | PASS | PASS |

## Evaluation summary

| Dimension | Assessment |
|---|---|
| Correct agent selection | Verified against manifest modes and scenario tests. |
| Delegation quality | Bounded-domain decomposition and handoff contract encoded in Orchestrator prompt and docs. |
| Parallel execution | Independent research/security/architecture concurrency defined; dependencies block implementation; host Task/native parallel mechanism used. |
| Context preservation | `.agent-ops/` state, progress, handoff, research/architecture reuse rules implemented. |
| Verification independence | Judge separate subagent, read-only, structured JSON validated; critical/high findings block PASS. |
| Failure handling | Three-iteration limit enforced by CLI; fourth REJECT refused; failure-report workflow documented. |
| Token efficiency | Proportional modes, inherit model defaults, focused prompts, no duplicate investigation, reuse of artifacts. |
| Execution time | No external service; host-native subagents/commands; zero-dependency local state CLI. |

## Known test limitations

- Live multi-agent runs through actual Kilo Code, OpenCode, Cursor, and Jcode model sessions were **not executed** in this build to avoid consuming user model quota and modifying external environments. The scenarios validate framework mechanics and host adapter formats, not model behavior under a specific provider.
- Host UIs may evolve; re-run adapters and a live `/orchestrate` smoke test after host upgrades.
- Cursor per-path permissions cannot be enforced by the host (`readonly` only); this is documented in [Platform Capabilities](platform-capabilities.md) and covered by ownership instructions.

## Evidence

All suites were executed successfully after the final code changes; see repository test output and `scripts/validate.py` JSON summary.
