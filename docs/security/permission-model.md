# Permission Model

The framework enforces least privilege through file ownership, prompt boundaries, and platform-specific permission configuration where supported.

## Role permissions

| Agent | Read | Write | Approve |
|---|---|---|---|
| Orchestrator | All relevant files | Planning, state, and coordination artifacts (`.agent-ops/**`) | Execution decisions |
| Researcher | Repository | Research artifacts (`.agent-ops/research/**`) | No |
| Architect | Repository | Architecture documents (`.agent-ops/architecture/**`) | Architecture recommendation |
| Implementer | Repository | Assigned implementation and test files | No |
| Tester | Repository | Test files and `.agent-ops/reports/tests/**` | No |
| Security Reviewer | Repository | Security reports (`.agent-ops/reports/security/**`) | No |
| Judge | Repository and evidence | Verification reports (`.agent-ops/reports/judge/**`) | Final acceptance |

## Non-negotiable restrictions

1. The Judge never modifies implementation code.
2. The Security Reviewer never silently expands implementation scope.
3. The Implementer never approves its own work.
4. Specialists respect assigned file ownership.
5. No agent silently overwrites another agent's work.
6. Destructive operations require explicit user authorization.
7. Deployment, production migration, and externally impactful operations require explicit authorization.

## Enforcement per platform

Canonical permissions are ordered rules with `tool`, `resource`, and `effect` (`allow`, `ask`, `deny`), evaluated first-match-wins. Host platforms evaluate last-match-wins, so the generator reverses the order when rendering Kilo and OpenCode.

| Canonical tool | Kilo Code key(s) | OpenCode action(s) | Cursor | Jcode |
|---|---|---|---|---|
| `read` | `read` | `read` | inherited | inherited |
| `search` | `glob`, `grep`, `list` | `glob`, `grep` | inherited | inherited |
| `edit` | `edit` | `edit` | `readonly` boolean | prompt-level only |
| `shell` | `bash` | `shell` | restricted by `readonly` | prompt-level only |
| `subagent` | `task` | `subagent` | nesting rules only | swarm root-only spawning |
| `web` | `webfetch`, `websearch` | `webfetch`, `websearch` | inherited | inherited |
| `skill` | `skill` | `skill` | inherited | inherited |

- **Kilo Code**: agent frontmatter `permission` map supports path globs; last matching rule wins, so the generator reverses canonical order. Generated agents deny edits outside owned paths for read-only roles.
- **OpenCode**: agent frontmatter `permissions` is an ordered list; the last matching rule wins, so the generator reverses canonical order. Tested against OpenCode V2 agent format.
- **Cursor**: custom subagents support `readonly: true` (no file edits, no state-changing shell) but not per-path write scoping. Researcher, Architect, Security Reviewer, and Judge are marked `readonly: true`. Their artifacts are returned to the Orchestrator, which persists them under `.agent-ops/`; this is a documented platform limitation, not a weakening of the ownership policy. Tester, Implementer, and Orchestrator remain writable with prompt-level ownership constraints.
- **Jcode**: roles are skills and support no permission configuration. File ownership and role boundaries are prompt-enforced; the Orchestrator must include write scope in worker prompts and review whether restricted roles wrote outside their paths.

## Concurrency and ownership

- Parallel implementation on overlapping files is forbidden unless coordinated through one owner.
- The Tester does not edit implementation source; failures caused by implementation are reported.
- The Judge may run verification commands but never edits code.
- The Orchestrator is the sole writer of `task.json` and status artifacts.

## Secrets and sensitive data

- Never commit secrets, credentials, tokens, or sensitive files.
- Never hardcode credentials in generated configuration or prompts.
- Redact sensitive values encountered during research or review.
- Before any authorized commit, audit the complete staged changeset (see [Security Review Process](security-review-process.md#commit-security-audit)).
