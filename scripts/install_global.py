#!/usr/bin/env python3
"""Install agent-orchestrator globally for Kilo Code, OpenCode, Cursor, and Jcode.

Writes user-level agents/commands/rules, a global runtime CLI under
~/.config/agent-orchestrator/, and merges a marked block into global
AGENTS.md files where the host supports them.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import common

GLOBAL_PREFIX_MAP = {
    ".kilo/agent/": Path(".config/kilo/agent"),
    ".kilo/command/": Path(".config/kilo/command"),
    ".opencode/agents/": Path(".config/opencode/agents"),
    ".opencode/commands/": Path(".config/opencode/commands"),
    ".cursor/agents/": Path(".cursor/agents"),
    ".cursor/commands/": Path(".cursor/commands"),
    ".cursor/rules/": Path(".cursor/rules"),
    ".jcode/skills/": Path(".jcode/skills"),
}

GLOBAL_AGENTS_FILES = {
    "kilo": Path(".config/kilo/AGENTS.md"),
    "opencode": Path(".config/opencode/AGENTS.md"),
    "jcode": Path("AGENTS.md"),
}


def parse_platforms(value: str) -> list[str]:
    known = common.load_manifest()["platforms"]
    if value.strip().lower() == "all":
        return list(known)
    selected = [p.strip().lower() for p in value.split(",") if p.strip()]
    unknown = [p for p in selected if p not in known]
    if unknown:
        raise ValueError(f"Unknown platform(s): {', '.join(unknown)}. Known: {', '.join(known)}")
    return selected


def map_global_destination(home: Path, rel: str) -> Path:
    for prefix, target in GLOBAL_PREFIX_MAP.items():
        if rel.startswith(prefix):
            return home / target / rel[len(prefix) :]
    raise ValueError(f"Unexpected rendered path: {rel}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install agent-orchestrator globally for the current user."
    )
    parser.add_argument(
        "--platforms",
        default="all",
        help="Comma-separated supported platforms, e.g. kilo,opencode,cursor,jcode (or all, default)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without writing")
    parser.add_argument("--force", action="store_true", help="Overwrite non-generated platform files")
    parser.add_argument(
        "--home",
        default=None,
        help="Override home directory (testing only; defaults to $HOME)",
    )
    args = parser.parse_args()

    home = Path(args.home).expanduser().resolve() if args.home else Path.home()
    try:
        platforms = parse_platforms(args.platforms)
    except ValueError as exc:
        raise SystemExit(str(exc))

    plan: dict[str, dict[str, list[str]]] = {}
    conflicts: list[str] = []

    for platform in platforms:
        created: list[str] = []
        updated: list[str] = []
        rendered = common.render_platform(platform)
        dests = {rel: map_global_destination(home, rel) for rel in rendered}
        keep_abs = {dest.resolve() for dest in dests.values()}
        search_dirs = (
            [home / ".jcode" / "skills"]
            if platform == "jcode"
            else sorted({dest.parent for dest in dests.values()})
        )
        for rel, content in rendered.items():
            dest = dests[rel]
            display = str(dest)
            if dest.exists():
                current = dest.read_text(encoding="utf-8", errors="replace")
                if not common.is_generated(current) and not args.force:
                    conflicts.append(display)
                    continue
                updated.append(display)
            else:
                created.append(display)
            if not args.dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
        removed: list[str] = []
        if not args.dry_run:
            removed = common.prune_stale_generated(home, keep_abs, search_dirs)
        plan[platform] = {"create": created, "update": updated, "removed_stale": removed}

    # Global AGENTS.md blocks where supported.
    agents_report: dict[str, str] = {}
    block = common.agents_block()
    for platform in platforms:
        rel = GLOBAL_AGENTS_FILES.get(platform)
        if not rel:
            continue
        dest = home / rel
        existing = dest.read_text(encoding="utf-8") if dest.exists() else None
        merged = common.merge_agents_file(existing, block)
        if existing is None:
            state = "created"
        elif merged != existing:
            state = "updated"
        else:
            state = "unchanged"
        agents_report[str(dest)] = state
        if merged != existing and not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(merged, encoding="utf-8")

    # Global runtime CLI and templates.
    runtime_root = home / ".config" / "agent-orchestrator"
    runtime_report: dict[str, list[str]] = {"create": [], "update": [], "skipped_existing": []}
    for rel, content in common.runtime_files().items():
        if rel == ".agent-ops/bin/orchestrator_state.py":
            dest = runtime_root / "bin" / "orchestrator_state.py"
        elif rel.startswith(".agent-ops/templates/"):
            dest = runtime_root / "templates" / rel[len(".agent-ops/templates/") :]
            if dest.exists():
                runtime_report["skipped_existing"].append(str(dest))
                continue
        else:
            continue
        if dest.exists():
            runtime_report["update"].append(str(dest))
        else:
            runtime_report["create"].append(str(dest))
        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

    summary = {
        "scope": "global",
        "home": str(home),
        "platforms": plan,
        "agents_md": agents_report,
        "runtime": runtime_report,
        "dry_run": args.dry_run,
        "conflicts": conflicts,
    }
    print(json.dumps(summary, indent=2))
    if conflicts:
        print(
            "Conflicts detected: existing non-generated platform files were left untouched. "
            "Review them or rerun with --force.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
