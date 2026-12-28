# Agent Architecture

Seven logical agents cover the workflow. The Orchestrator selects the minimum set required for the task's complexity. On Kilo Code and OpenCode the Orchestrator is a primary agent and all specialists are subagents. On Cursor all definitions are custom subagents; the main agent follows the requestable orchestration rule and/or delegates to the `ao-orchestrator` subagent. On Jcode, roles are installed as skills and commands load them; delegation uses the `swarm` tool with role boundaries enforced by prompt (see [Platform Capabilities](../operations/platform-capabilities.md)).

Every agent prompt requires loading and following the `ponytail` skill before starting work, asking the user to install it from https://github.com/dietrichgebert/ponytail when unavailable and skipping it only on explicit decline, and applying its smallest-complete-change standard to coding, design, review, and verification decisions.

## Responsibility matrix

| Agent (ID) | Mode | Read | Write | Approve | Invoked when |
|---|---|---|---|---|---|
| Orchestrator (`ao-orchestrator`) | primary | All relevant files | `.agent-ops/**` | Execution decisions | Any non-trivial task |
| Researcher (`ao-researcher`) | subagent | Repository | `.agent-ops/research/**` | No | Discovery or compatibility questions |
| Architect (`ao-architect`) | subagent | Repository | `.agent-ops/architecture/**` | Architecture recommendation | Design decisions, trade-offs, Stage 1 verification |
| Implementer (`ao-implementer`) | subagent | Repository | Assigned code and tests | No | Approved implementation scope |
| Tester (`ao-tester`) | subagent | Repository | Test files, `.agent-ops/reports/tests/**` | No | Test execution and coverage |
| Security Reviewer (`ao-security-reviewer`) | subagent | Repository | `.agent-ops/reports/security/**` | No | Risk-based or mandatory security review |
| Judge (`ao-judge`) | subagent | Repository and evidence | `.agent-ops/reports/judge/**` only | Final acceptance | Stage 2 and Stage 3 verification |

IDs are prefixed `ao-` because Kilo Code ships built-in agents named `orchestrator` and `architect`; unprefixed custom agents with those IDs are resolved/merged with the built-ins instead of loading as independent custom agents.

## Handoff contract

Every delegation from the Orchestrator includes:

1. Objective and acceptance criteria.
2. Current mode and stage.
3. Established context and paths to existing `.agent-ops/` artifacts (avoid re-investigation).
4. Scope and file ownership boundaries.
5. Constraints and known platform limitations.
6. Expected deliverable path and required format.

Every specialist returns a concise report with evidence (`path:line`, exact commands and results) and writes its artifact to its owned directory. Reports are data for the next stage, not approvals.

## Separation of duties

- The Implementer never approves its own work; the Tester produces evidence; the Judge issues the verdict.
- The Judge never modifies implementation code, tests, or configuration.
- The Security Reviewer never fixes code or expands scope; out-of-scope observations are documented separately.
- The Researcher and Architect do not edit implementation code; they produce research and design artifacts.
- The Orchestrator does not implement code; it coordinates and records state.
- Concurrent implementation on overlapping files is forbidden unless coordinated through a single owner.

## Model assignment

Each agent may use the platform default model or an explicit override from `canonical/models.json`. Default is `inherit` for all agents, which keeps model choice configurable and avoids hardcoding assumptions about available model IDs. If a configured model is unavailable, the agent falls back to the parent/session model and records the fallback. See [Model Configuration](../operations/model-configuration.md).

## Permissions mapping

Canonical permissions use platform-neutral tools (`read`, `search`, `edit`, `shell`, `subagent`, `web`, `skill`) with ordered resource rules (first match wins). Adapters map them to:

- Kilo: `permission` map (last matching rule wins; the generator reverses the canonical order).
- OpenCode: ordered `permissions` list (last matching rule wins; the generator reverses the canonical order).
- Cursor: `readonly: true|false` only; per-path write scoping is not available.
- Jcode: not enforceable; skills carry prompt-level file-ownership and tool-use boundaries only.

See [Permission Model](../security/permission-model.md) for the full mapping and limitations.
