# Model Configuration

The current configuration assigns **`deepseek-v4.1-flash`** to the Orchestrator and Judge (planning and independent verification) and **`hy4-flash`** to all worker agents (Researcher, Architect, Implementer, Tester, Security Reviewer). The exact IDs are configurable in `canonical/models.json`.

## Current assignments (`canonical/models.json`)

| Agent | Kilo Code | OpenCode | Cursor | Jcode |
|---|---|---|---|---|
| Orchestrator | `opencode-go/deepseek-v4.1-flash` | `opencode-go/deepseek-v4.1-flash` | `deepseek/deepseek-v4.1-flash` | inherit |
| Judge | `opencode-go/deepseek-v4.1-flash` | `opencode-go/deepseek-v4.1-flash` | `deepseek/deepseek-v4.1-flash` | inherit |
| Researcher | `opencode-go/hy4-flash` | `opencode-go/hy4-flash` | `tencent/hy4-flash` | inherit |
| Architect | `opencode-go/hy4-flash` | `opencode-go/hy4-flash` | `tencent/hy4-flash` | inherit |
| Implementer | `opencode-go/hy4-flash` | `opencode-go/hy4-flash` | `tencent/hy4-flash` | inherit |
| Tester | `opencode-go/hy4-flash` | `opencode-go/hy4-flash` | `tencent/hy4-flash` | inherit |
| Security Reviewer | `opencode-go/hy4-flash` | `opencode-go/hy4-flash` | `tencent/hy4-flash` | inherit |

The Kilo/OpenCode IDs use the `opencode-go` provider (verified available in OpenCode's model list and used in this machine's Kilo sessions). Cursor uses CommandCode-style IDs; if your Cursor setup does not expose them, replace the `cursor` values (for example with `inherit` or the IDs shown in Cursor's model picker) and reinstall.

## Semantics

```json
{
  "default": "inherit",
  "kilo":     { "orchestrator": "opencode-go/deepseek-v4.1-flash", "judge": "opencode-go/deepseek-v4.1-flash" },
  "opencode": { "orchestrator": "opencode-go/deepseek-v4.1-flash", "judge": "opencode-go/deepseek-v4.1-flash" },
  "cursor":   { "orchestrator": "deepseek/deepseek-v4.1-flash", "judge": "deepseek/deepseek-v4.1-flash" }
}
```

- `null` or `"inherit"`: do not emit a model for Kilo/OpenCode (session default applies); Cursor receives `model: inherit`.
- A string value: emitted as the agent's `model` field for that platform.
  - Kilo / OpenCode: `provider/model` (OpenCode also accepts `provider/model#variant`).
  - Cursor: a model ID with optional options such as `model[effort=high]`, or `inherit`.
  - Jcode: skills have no model field; the `jcode` entries remain `inherit` and Jcode's own session/swarm model configuration applies.
- `default` is used when an agent key is absent.

## Unavailable models

If a configured model is unavailable in the host, the agent must fall back to the parent/session model instead of aborting the task:

- Kilo Code and OpenCode: retry the delegation with the current session model (omit the model override or use the invoking agent's model).
- Cursor: use `inherit` or retry with the parent session model; Cursor may already override unavailable models under plan/admin restrictions.
- Jcode: skills already inherit the session model.

The Orchestrator records any such fallback in `.agent-ops/` progress/handoff and the final report. Never invent a model or provider ID to work around an unavailable model.

## Changing assignments

Edit `canonical/models.json`, then regenerate/install:

```bash
python3 scripts/validate.py
python3 scripts/build.py
python3 scripts/install_global.py --platforms all
python3 scripts/install.py --target /path/to/repo --platforms all   # if per-repo installed
```

Set the session/default model in each host as well if desired:

- **Kilo**: `model` in `kilo.json` / `kilo.jsonc`, or `/models`.
- **OpenCode**: model picker or `model` in `opencode.json` / `opencode.jsonc`.
- **Cursor**: model picker; subagents support `model: inherit` or an explicit model ID.
- **Jcode**: model picker, `/model`, or `[agents]` swarm model settings in `~/.jcode/config.toml`.

## Reapplying overrides

After editing `canonical/models.json` in this framework repository:

```bash
python3 scripts/validate.py
python3 scripts/install.py --target /path/to/repo --platforms all
```

Existing generated agents are refreshed; task state is untouched.

## Guidance

- Keep `inherit` unless a task or cost/latency reason justifies a different model.
- Do not claim an agent runs a different model unless the host actually supports and applies that assignment. Cursor may fall back from a configured model when plan/admin restrictions block it; Kilo preserves explicit per-agent model failures, and the Orchestrator retries with the parent/session model.
- Verify supported model IDs against the host's current model list; the framework does not invent provider or model names.
- Structured handoffs and focused prompts reduce token use more reliably than model switching alone.
