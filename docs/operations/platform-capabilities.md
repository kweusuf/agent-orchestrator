# Platform Capabilities and Limitations

Verified against current documentation for Kilo Code, OpenCode (V2 agent/command format), Cursor subagents/commands/rules, and Jcode skills. Capabilities change; re-check host docs when upgrading.

## Capability matrix

| Capability | Kilo Code | OpenCode (V2) | Cursor | Jcode |
|---|---|---|---|---|
| Custom agent files | `.kilo/agent/*.md` | `.opencode/agents/*.md` | `.cursor/agents/*.md` | Not supported; roles are skills |
| Primary custom agent | `mode: primary` | `mode: primary` | Not supported for custom agents; main agent follows rule/command | Not supported; `/orchestrate` activates the orchestrator skill |
| Subagents | `mode: subagent`, Task tool | `mode: subagent`, subagent tool | Task tool, `/name` invocation | `swarm` tool spawns workers from prompt/lane |
| Slash commands | `.kilo/command/*.md`, `$ARGUMENTS` | `.opencode/commands/*.md`, `$ARGUMENTS` | `.cursor/commands/*.md` | `.jcode/skills/<name>/SKILL.md`; trailing prompt is the argument |
| Command routes to agent | `agent:` field | `agent:` field | No; command prompt instructs agent use | No; command skill instructs loading the `ao-*` role skill |
| Rules / persistent instructions | `AGENTS.md` (loaded by Kilo) | `AGENTS.md` (loaded by OpenCode) | `.cursor/rules/*.mdc` + `AGENTS.md` | `AGENTS.md` (project `./AGENTS.md` + global `~/AGENTS.md`) |
| Per-agent model | `model:` | `model:` (with `#variant`) | `model:` (`inherit` or ID) | Not supported; inherits session model |
| Per-path edit permissions | Yes (`permission.edit` map) | Yes (`permissions` list) | No; `readonly` boolean only | No |
| Read-only agent | `permission.edit: deny` | `edit` deny rules | `readonly: true` | Prompt-level only |
| Parallel subagents | Yes (Task calls in one message) | Background child sessions | Yes (multiple Task calls; optional isolated copies) | Yes via `swarm` workers |
| Background subagent | Task tool behavior | Yes | `is_background: true` (we leave false so orchestrator waits) | Swarm workers report back to the root |
| Skill loading | `{skill,skills}/<name>/SKILL.md` | Skills supported | `.cursor/skills/` | `~/.jcode/skills/<name>/SKILL.md` and `.jcode/skills/<name>/SKILL.md` |
| Nested subagents | Depends on host/tool policy | General subagent cannot spawn; custom permissions control | Yes within nesting limit (direct children cannot spawn further) | Root-only spawning (workers cannot spawn) |

## Workarounds and documented limitations

### Cursor

- Custom agents are subagents; there is no `mode: primary`. The Orchestrator flow is exposed through `.cursor/commands/orchestrate.md` and `.cursor/rules/agent-orchestrator.mdc`, with the main agent adopting orchestrator behavior and/or delegating to the `ao-orchestrator` subagent. Nested spawning has a depth limit; keep deep delegation shallow (main → specialist).
- `readonly: true` is the only write restriction and is all-or-nothing. Researcher, Architect, Security Reviewer, and Judge are readonly; their reports are returned to the Orchestrator/main agent, which writes the artifact under `.agent-ops/`. This preserves separation of duties without weakening evidence requirements.
- Cursor commands are markdown prompts without structured frontmatter routing; the generated command text explicitly tells the agent which subagent/role to use.
- Cursor may override a configured `model` due to plan/admin restrictions. The default `inherit` avoids relying on a specific model being available.

### Jcode

- Jcode supports skills (`SKILL.md` with `name`/`description` frontmatter) and `AGENTS.md`, but not custom agent definitions, custom slash-command files, per-agent models, or path-scoped permissions. Each canonical agent is installed as an `ao-*` skill and each command as a skill named after the command.
- Slash invocation `/orchestrate <task>` activates the skill (its instructions are injected as the active skill) and sends the trailing text as the user prompt; `$ARGUMENTS` is replaced in generated skills with a reference to that trailing message.
- Command skills instruct the agent to load the matching `ao-*` role skill with `skill_manage` (`action=load`). Delegation uses Jcode's `swarm` tool; workers load their role skill themselves. Role write boundaries are prompt-enforced only, and all roles inherit the session model.
- Jcode loads project skills from `.jcode/skills/` and global skills from `~/.jcode/skills/`; project skills override global skills. Global instructions merge into `~/AGENTS.md`.

### OpenCode

- V2 uses `.opencode/agents/` (plural) and ordered `permissions` rules where the **last** matching rule wins. The generator reverses canonical first-match-wins rules; do not hand-edit generated files.
- V2 deprecates legacy `permission`, `tools`, `prompt`, `maxSteps` fields. Generated files target V2 and were checked against OpenCode v2 docs. Older OpenCode versions may need the legacy layout; upgrade OpenCode.
- Subagents run in background child sessions by default; the parent receives results when the child goes idle.

### Kilo Code

- Permission objects use last-match-wins ordering; the generator reverses canonical first-match-wins rules so specific path allows come after the catch-all deny.
- Commands route via frontmatter `agent:`; subagent commands set `subtask: true`.
- Workflows are legacy in current Kilo; the framework uses commands (`.kilo/command/*.md`) and agents (`.kilo/agent/*.md`) instead.
- Model IDs depend on configured providers; no default model ID is emitted.
- A configured per-agent `model` that is unavailable can fail the task instead of inheriting. The Orchestrator falls back to the parent/session model and records the fallback.

## Verification of capabilities

Research was based on current documentation for Cursor subagents/rules/skills, OpenCode agents/commands (V2), the local Kilo configuration reference, and Jcode's skill loader/slash-invocation source. Re-validate after host upgrades with `python3 scripts/validate.py` and a smoke-test `/orchestrate` run.
