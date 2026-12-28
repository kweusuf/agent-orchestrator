#!/usr/bin/env python3
"""Validate canonical definitions and rendered platform outputs."""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

import common

REQUIRED_AGENTS = {
    "ao-orchestrator",
    "ao-researcher",
    "ao-architect",
    "ao-implementer",
    "ao-tester",
    "ao-security-reviewer",
    "ao-judge",
}
READONLY_AGENTS = {"ao-researcher", "ao-architect", "ao-security-reviewer", "ao-judge"}
REQUIRED_DOCS = [
    "README.md",
    "AGENTS.md",
    "docs/architecture/overview.md",
    "docs/architecture/agent-architecture.md",
    "docs/architecture/orchestration-engine.md",
    "docs/architecture/execution-lifecycle.md",
    "docs/architecture/verification-framework.md",
    "docs/agents/orchestrator.md",
    "docs/agents/researcher.md",
    "docs/agents/architect.md",
    "docs/agents/implementer.md",
    "docs/agents/tester.md",
    "docs/agents/security-reviewer.md",
    "docs/agents/judge.md",
    "docs/workflows/lightweight.md",
    "docs/workflows/standard.md",
    "docs/workflows/comprehensive.md",
    "docs/security/permission-model.md",
    "docs/security/security-review-process.md",
    "docs/operations/setup.md",
    "docs/operations/troubleshooting.md",
    "docs/operations/model-configuration.md",
    "docs/operations/platform-capabilities.md",
    "docs/operations/integration-test-report.md",
    "docs/decisions/architecture-decisions.md",
]
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
]
PLACEHOLDER_PATTERN = re.compile(r"\{\{[A-Z_]+\}\}")


def validate_canonical(errors: list[str]) -> None:
    manifest = common.load_manifest()
    if manifest.get("limits", {}).get("max_remediation_iterations") != 3:
        errors.append("manifest: max_remediation_iterations must be 3")
    agents = common.load_agents()
    names = {a.name for a in agents}
    missing = REQUIRED_AGENTS - names
    extra = names - REQUIRED_AGENTS
    if missing:
        errors.append(f"Missing agents: {sorted(missing)}")
    if extra:
        errors.append(f"Unexpected agents: {sorted(extra)}")
    for agent in agents:
        meta = agent.meta
        if meta.get("mode") not in ("primary", "subagent", "all"):
            errors.append(f"{agent.name}: invalid mode {meta.get('mode')!r}")
        if not meta.get("description"):
            errors.append(f"{agent.name}: missing description")
        if not agent.prompt.strip():
            errors.append(f"{agent.name}: empty prompt")
        if "`ponytail` skill" not in agent.prompt:
            errors.append(f"{agent.name}: prompt must require the ponytail skill")
        if agent.name in READONLY_AGENTS and not meta.get("readonly"):
            errors.append(f"{agent.name}: must be readonly")
        allows_edit_outside_state = False
        for rule in meta.get("permissions", []):
            if rule.get("tool") not in common.KILO_TOOL_MAP:
                errors.append(f"{agent.name}: unknown tool {rule.get('tool')!r}")
            if rule.get("effect") not in ("allow", "ask", "deny"):
                errors.append(f"{agent.name}: invalid effect {rule.get('effect')!r}")
            if (
                agent.name in READONLY_AGENTS
                and rule.get("tool") == "edit"
                and rule.get("effect") == "allow"
                and not rule.get("resource", "").startswith(".agent-ops/")
            ):
                allows_edit_outside_state = True
        if allows_edit_outside_state:
            errors.append(f"{agent.name}: readonly agent cannot allow edits outside .agent-ops/")
    judge = next((a for a in agents if a.name == "ao-judge"), None)
    if judge and judge.meta.get("mode") != "subagent":
        errors.append("ao-judge: must be a subagent (independent of primary execution)")
    orchestrator = next((a for a in agents if a.name == "ao-orchestrator"), None)
    if orchestrator and orchestrator.meta.get("mode") != "primary":
        errors.append("ao-orchestrator: must be primary")
    reserved_builtin = {"code", "architect", "ask", "debug", "orchestrator", "build", "plan", "general", "explore"}
    collisions = sorted(reserved_builtin & names)
    if collisions:
        errors.append(f"Agent IDs collide with host built-in agents: {collisions}")

    for command in common.load_commands():
        if command.meta.get("agent") not in names:
            errors.append(f"command {command.name}: unknown agent {command.meta.get('agent')!r}")
        if "$ARGUMENTS" not in command.prompt:
            errors.append(f"command {command.name}: prompt should include $ARGUMENTS")

    models = common.load_models()
    for platform in manifest["platforms"]:
        for agent_name in names:
            if agent_name not in models.get(platform, {}):
                errors.append(f"models.{platform}: missing entry for {agent_name}")


def validate_docs(errors: list[str]) -> None:
    for rel in REQUIRED_DOCS:
        if not (common.REPO_ROOT / rel).exists():
            errors.append(f"Missing required document: {rel}")


def validate_rendered(errors: list[str]) -> None:
    manifest = common.load_manifest()
    rendered = common.render_all(manifest["platforms"])
    for platform, files in rendered.items():
        if not files:
            errors.append(f"{platform}: no files rendered")
        for rel, content in files.items():
            if not content.strip():
                errors.append(f"{platform}: empty output {rel}")
            if PLACEHOLDER_PATTERN.search(content):
                errors.append(f"{platform}: unresolved placeholder in {rel}")
            for pattern in SECRET_PATTERNS:
                if pattern.search(content):
                    errors.append(f"{platform}: possible secret pattern in {rel}")
    kilo_judge = rendered["kilo"].get(".kilo/agent/ao-judge.md", "")
    if "edit: deny" not in kilo_judge and "permission:" not in kilo_judge:
        errors.append("kilo ao-judge: missing edit deny permission")
    opencode_judge = rendered["opencode"].get(".opencode/agents/ao-judge.md", "")
    if "effect: deny" not in opencode_judge:
        errors.append("opencode ao-judge: missing deny permission")
    cursor_judge = rendered["cursor"].get(".cursor/agents/ao-judge.md", "")
    if "readonly: true" not in cursor_judge:
        errors.append("cursor ao-judge: must be readonly: true")
    cursor_rule = rendered["cursor"].get(".cursor/rules/agent-orchestrator.mdc", "")
    if "alwaysApply: false" not in cursor_rule:
        errors.append("cursor rule: must set alwaysApply: false")
    for rel, content in rendered["jcode"].items():
        if not rel.endswith("/SKILL.md"):
            errors.append(f"jcode: unexpected layout {rel}")
        front = content.split("---", 2)[1] if content.startswith("---") else ""
        if "name:" not in front or "description:" not in front:
            errors.append(f"jcode: missing skill frontmatter in {rel}")
        if "$ARGUMENTS" in content:
            errors.append(f"jcode: unresolved $ARGUMENTS in {rel}")
        if common.GENERATED_MARKER not in content:
            errors.append(f"jcode: missing generated marker in {rel}")
    jcode_judge = rendered["jcode"].get(".jcode/skills/ao-judge/SKILL.md", "")
    if "Jcode adapter" not in jcode_judge:
        errors.append("jcode ao-judge: missing adapter note")
    jcode_command = rendered["jcode"].get(".jcode/skills/orchestrate/SKILL.md", "")
    if "load the `ao-orchestrator` skill" not in jcode_command:
        errors.append("jcode orchestrate command: must route to ao-orchestrator skill")


def check_deterministic_build(errors: list[str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        sys.path.insert(0, str(common.REPO_ROOT / "scripts"))
        import build  # noqa: PLC0415

        first = tmp_root / "a"
        second = tmp_root / "b"
        build.build(first)
        build.build(second)
        files_a = sorted(p.relative_to(first) for p in first.rglob("*") if p.is_file())
        files_b = sorted(p.relative_to(second) for p in second.rglob("*") if p.is_file())
        if files_a != files_b:
            errors.append("Build output is not deterministic (file list differs).")
            return
        for rel in files_a:
            if (first / rel).read_bytes() != (second / rel).read_bytes():
                errors.append(f"Build output is not deterministic: {rel}")


def main() -> int:
    errors: list[str] = []
    validate_canonical(errors)
    validate_docs(errors)
    validate_rendered(errors)
    check_deterministic_build(errors)
    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "status": "ok",
                "agents": len(common.load_agents()),
                "commands": len(common.load_commands()),
                "platforms": common.load_manifest()["platforms"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
