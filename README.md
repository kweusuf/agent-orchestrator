# agent-orchestrator

A reusable, hybrid multi-agent software engineering framework for **Kilo Code**, **OpenCode**, **Cursor**, and **Jcode**. One canonical definition set renders native agents, commands, skills, rules, permissions, and state tooling for each host.

It favors native host capabilities, proportional delegation, dependency-aware execution, independent evidence-based verification, and a small zero-dependency runtime over an elaborate agent committee.

## Overview

- **Single source of truth** in `canonical/`; deterministic adapters render `.kilo/`, `.opencode/`, `.cursor/`, and `.jcode/` files.
- **Seven roles**: Orchestrator, Researcher, Architect, Implementer, Tester, Security Reviewer, and independent Judge.
- **Three execution modes**: Lightweight, Standard, Comprehensive—the Orchestrator selects the minimum necessary agents.
- **Three verification stages**: architecture (pre-implementation), implementation (post-implementation), final acceptance (pre-completion).
- **Three-iteration remediation limit**, enforced by `.agent-ops/bin/orchestrator_state.py`, with schema/consistency validation of Judge verdicts.
- **Resumable state** in `.agent-ops/` (`task.json`, `progress.md`, `handoff.md`, `plan.md`, reports).
- **Safe installer** that preserves unrelated files and merges `AGENTS.md` via markers.
- **Zero third-party dependencies** (Python 3 stdlib only).

## Architecture

```mermaid
flowchart LR
    C[canonical/ agents, commands, rules, templates, models] --> G[scripts/common.py adapter renderer]
    G --> K[.kilo/agent + .kilo/command]
    G --> O[.opencode/agents + .opencode/commands]
    G --> U[.cursor/agents + .cursor/commands + rule]
    G --> J[.jcode/skills/*/SKILL.md]
    G --> S[.agent-ops/bin + templates]
    S --> X[Orchestrator: plan, state, delegate, verify]
    X --> R[Researcher] & A[Architect] & I[Implementer] & T[Tester] & SEC[Security Reviewer] & J[Judge]
```

See [Architecture Overview](docs/architecture/overview.md), [Agent Architecture](docs/architecture/agent-architecture.md), [Orchestration Engine](docs/architecture/orchestration-engine.md), [Execution Lifecycle](docs/architecture/execution-lifecycle.md), and [Verification Framework](docs/architecture/verification-framework.md).

## Agent responsibilities

Agent IDs are prefixed `ao-` to avoid collisions with host built-in agents (notably Kilo Code's built-in `orchestrator` and `architect` modes).

| Agent (ID) | Mode | Purpose | Write scope |
|---|---|---|---|
| [Orchestrator](docs/agents/orchestrator.md) (`ao-orchestrator`) | primary | Plan, classify, delegate, verify, report | `.agent-ops/**` state |
| [Researcher](docs/agents/researcher.md) (`ao-researcher`) | subagent | Evidence-backed repository research | `.agent-ops/research/**` |
| [Architect](docs/agents/architect.md) (`ao-architect`) | subagent | Design, trade-offs, Stage 1 verification | `.agent-ops/architecture/**` |
| [Implementer](docs/agents/implementer.md) (`ao-implementer`) | subagent | Implement approved scope and tests | assigned code/tests |
| [Tester](docs/agents/tester.md) (`ao-tester`) | subagent | Execute tests, add coverage, report evidence | test files, `.agent-ops/reports/tests/**` |
| [Security Reviewer](docs/agents/security-reviewer.md) (`ao-security-reviewer`) | subagent | Severity-classified security review | `.agent-ops/reports/security/**` |
| [Judge](docs/agents/judge.md) (`ao-judge`) | subagent | Independent PASS/PASS_WITH_WARNINGS/REJECT | `.agent-ops/reports/judge/**` only |

Per-agent detail: [`docs/agents/`](docs/agents/).

## Setup

### Global install (all projects)

```bash
# Preview user-level install
python3 scripts/install_global.py --dry-run

# Install agents, commands, rules, and runtime globally for all hosts
python3 scripts/install_global.py --platforms all
```

Global destinations: `~/.config/kilo/{agent,command}` + `AGENTS.md`, `~/.config/opencode/{agents,commands}` + `AGENTS.md`, `~/.cursor/{agents,commands,rules}`, `~/.jcode/skills/` + `~/AGENTS.md`, and shared runtime `~/.config/agent-orchestrator/`. Existing non-generated files and `AGENTS.md` content are preserved; use `--force` only after review.

### Per-repository install

```bash
# Preview install into any repository
python3 scripts/install.py --target /path/to/repo --dry-run

# Install all four platform adapters
python3 scripts/install.py --target /path/to/repo --platforms all

# Or only selected platforms
python3 scripts/install.py --target /path/to/repo --platforms kilo,opencode,jcode
```

The installer writes generated agent/command/rule files, installs `.agent-ops/bin/orchestrator_state.py` and templates, and merges a marked block into `AGENTS.md`. It refuses to overwrite existing non-generated files unless `--force` is used, and never overwrites existing `.agent-ops` task state or templates.

Full instructions: [docs/operations/setup.md](docs/operations/setup.md).

## Configuration

- **Canonical definitions**: `canonical/agents/<name>/{agent.json,prompt.md}`, `canonical/commands/<name>/{command.json,prompt.md}`, `canonical/rules/cursor-orchestration.md`, `canonical/AGENTS.block.md`, `canonical/templates/`.
- **Model mapping**: `canonical/models.json` (default `inherit`; override per platform/agent).
- **Limits/modes**: `canonical/manifest.json`.
- **After edits**: `python3 scripts/validate.py && python3 scripts/install.py --target <repo> --platforms all`.
- **State directory**: `.agent-ops/` (override with `--state-dir` or `$AGENT_OPS_DIR`).

Details: [Model Configuration](docs/operations/model-configuration.md) and [Platform Capabilities](docs/operations/platform-capabilities.md).

## Execution workflows

| Workflow | When | Agents | Documentation |
|---|---|---|---|
| Lightweight | Localized, straightforward changes | Orchestrator + Implementer; tests; Judge when warranted | [lightweight.md](docs/workflows/lightweight.md) |
| Standard | Moderate feature/bug work, design questions | + Researcher, Architect (if design), Tester, Judge; Security when applicable | [standard.md](docs/workflows/standard.md) |
| Comprehensive | Multi-module, architectural, security-sensitive, reliability-heavy | Parallel Researchers, Architect, mandatory Security, Implementer, Tester, Judge | [comprehensive.md](docs/workflows/comprehensive.md) |

Entry commands installed for all hosts:

- `/orchestrate <task>` — classify, plan, delegate, verify, report.
- `/verify <scope>` — independent Judge verification.
- `/security-review <scope>` — severity-classified security review.
- `/research <scope>` — bounded research report.
- `/handoff <notes>` — update progress and resumable handoff.

State CLI:

```bash
python3 .agent-ops/bin/orchestrator_state.py init --task "Add token refresh"
python3 .agent-ops/bin/orchestrator_state.py set-mode --mode standard --reason "Few files, auth-adjacent"
python3 .agent-ops/bin/orchestrator_state.py milestone --id M3 --status done
python3 .agent-ops/bin/orchestrator_state.py verdict --file .agent-ops/reports/judge/final-1.json
python3 .agent-ops/bin/orchestrator_state.py status
```

## Model configuration

Current defaults in `canonical/models.json`: **Orchestrator and Judge** use `deepseek-v4.1-flash` (`opencode-go/deepseek-v4.1-flash` on Kilo/OpenCode, `deepseek/deepseek-v4.1-flash` on Cursor); **Researcher, Architect, Implementer, Tester, and Security Reviewer** use `hy4-flash` (`opencode-go/hy4-flash` on Kilo/OpenCode, `tencent/hy4-flash` on Cursor). Jcode skills always inherit the session model. The base `default` remains `inherit`. If a configured model is unavailable, the agent falls back to the parent/session model and records the fallback. Edit `canonical/models.json`, then rerun `scripts/build.py` and the installer. See [docs/operations/model-configuration.md](docs/operations/model-configuration.md).

## Security controls

- File ownership and least-privilege writes per role; Judge never edits implementation code.
- Platform enforcement: Kilo `permission` maps, OpenCode V2 ordered `permissions`, Cursor `readonly`; Jcode relies on prompt-level ownership rules because skills have no permission scoping.
- Three-stage independent verification with schema-enforced structured verdicts; CRITICAL/HIGH findings block PASS; score cannot override failures.
- Maximum three remediation iterations enforced by the state CLI; exhaustion produces a failure report instead of weakening criteria.
- Commit governance: no commit/push/deploy/destructive action without explicit user authorization; mandatory staged-changeset security audit before any authorized commit.
- Installer preserves unrelated user modifications and flags non-generated conflicts.

Details: [Permission Model](docs/security/permission-model.md), [Security Review Process](docs/security/security-review-process.md).

## Troubleshooting

See [docs/operations/troubleshooting.md](docs/operations/troubleshooting.md) for installer conflicts, missing commands, permission/agent routing issues, verdict validation failures, remediation exhaustion, and resuming interrupted work.

## Known limitations

- **Cursor**: custom agents are subagents (no custom primary); orchestration is exposed via `/orchestrate` + requestable rule. Only all-or-nothing `readonly` is available, so readonly agents return artifacts to the Orchestrator for persistence. Parallel subagents can overwrite each other unless isolated (use Cursor isolated copies/worktrees for concurrent edits).
- **Jcode**: roles and commands are installed as skills (`~/.jcode/skills/<name>/SKILL.md` or `.jcode/skills/`), invoked as `/orchestrate`, `/verify`, and so on. Jcode does not support custom agent definitions, per-agent models, or path-scoped permissions; delegation uses the `swarm` tool and workers load their `ao-*` role skill. Role boundaries are prompt-enforced.
- **OpenCode**: generated agent config targets the V2 `agents`/`permissions` format (verified against V2 docs). Older versions may require upgrading.
- **Kilo Code**: model IDs depend on configured providers; no model is emitted by default.
- **Runtime enforcement**: the state CLI enforces verdict schema, iteration limits, and state structure, but prompt-level governance still depends on the host agents obeying instructions (especially Cursor's lack of per-path permissions).
- **No external orchestration service**: dependency graphs, parallelism, and delegation are executed by the Orchestrator through host-native subagents/tools, not a separate scheduler.
- **No automatic commits**: intentionally omitted by design; requires explicit user authorization.

## Repository layout

```text
agent-orchestrator/
├── README.md
├── AGENTS.md
├── canonical/
│   ├── manifest.json
│   ├── models.json
│   ├── AGENTS.block.md
│   ├── agents/<name>/{agent.json,prompt.md}
│   ├── commands/<name>/{command.json,prompt.md}
│   ├── rules/cursor-orchestration.md
│   └── templates/
├── scripts/
│   ├── common.py
│   ├── build.py
│   ├── install.py
│   ├── validate.py
│   └── orchestrator_state.py
├── docs/
│   ├── architecture/
│   ├── agents/
│   ├── workflows/
│   ├── security/
│   ├── operations/
│   └── decisions/
├── tests/
└── data/PROMPT.md   # original design prompt
```

## Development

```bash
python3 scripts/build.py                  # render dist/<platform>
python3 scripts/validate.py               # canonical, docs, rendered output, determinism
python3 -m unittest discover -s tests -v  # integration tests
```

`dist/` and `__pycache__/` are git-ignored.

## Decisions

See [docs/decisions/architecture-decisions.md](docs/decisions/architecture-decisions.md).
