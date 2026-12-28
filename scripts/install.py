#!/usr/bin/env python3
"""Install agent-orchestrator adapters into a target repository."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import common


def parse_platforms(value: str) -> list[str]:
    known = common.load_manifest()["platforms"]
    if value.strip().lower() == "all":
        return list(known)
    selected = [p.strip().lower() for p in value.split(",") if p.strip()]
    unknown = [p for p in selected if p not in known]
    if unknown:
        raise ValueError(f"Unknown platform(s): {', '.join(unknown)}. Known: {', '.join(known)}")
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install agent-orchestrator into a target repository. Preserves unrelated files."
    )
    parser.add_argument("--target", required=True, help="Target repository directory")
    parser.add_argument(
        "--platforms",
        default="all",
        help="Comma-separated supported platforms, e.g. kilo,opencode,cursor,jcode (or all, default)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without writing")
    parser.add_argument("--skip-runtime", action="store_true", help="Do not install .agent-ops runtime files")
    parser.add_argument("--force", action="store_true", help="Overwrite non-generated platform files")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists() or not target.is_dir():
        raise SystemExit(f"Target directory does not exist: {target}")
    try:
        platforms = parse_platforms(args.platforms)
    except ValueError as exc:
        raise SystemExit(str(exc))

    plan: dict[str, dict[str, list[str]]] = {}
    conflicts: list[str] = []

    for platform in platforms:
        writes: list[str] = []
        skips: list[str] = []
        rendered = common.render_platform(platform)
        keep_abs = {(target / rel).resolve() for rel in rendered}
        search_dirs = common.platform_search_dirs(platform, target, list(rendered))
        for rel, content in rendered.items():
            dest = target / rel
            if dest.exists():
                current = dest.read_text(encoding="utf-8", errors="replace")
                if not common.is_generated(current) and not args.force:
                    conflicts.append(str(dest))
                    continue
                skips.append(rel + " (regenerate)")
            else:
                writes.append(rel)
            if not args.dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
        removed: list[str] = []
        if not args.dry_run:
            removed = common.prune_stale_generated(target, keep_abs, search_dirs)
        plan[platform] = {"create": writes, "update": skips, "removed_stale": removed}

    runtime_report: dict[str, list[str]] = {"create": [], "update": [], "skipped_existing": []}
    if not args.skip_runtime:
        for rel, content in common.runtime_files().items():
            dest = target / rel
            if rel.startswith(".agent-ops/templates/") and dest.exists():
                runtime_report["skipped_existing"].append(rel)
                continue
            if dest.exists():
                runtime_report["update"].append(rel)
            else:
                runtime_report["create"].append(rel)
            if not args.dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")

    agents_path = target / "AGENTS.md"
    existing_agents = agents_path.read_text(encoding="utf-8") if agents_path.exists() else None
    merged_agents = common.merge_agents_file(existing_agents, common.agents_block())
    agents_changed = merged_agents != existing_agents
    if agents_changed and not args.dry_run:
        agents_path.write_text(merged_agents, encoding="utf-8")

    summary = {
        "target": str(target),
        "platforms": plan,
        "runtime": runtime_report,
        "agents_md": "created" if existing_agents is None else ("updated" if agents_changed else "unchanged"),
        "dry_run": args.dry_run,
        "conflicts": conflicts,
    }
    print(json.dumps(summary, indent=2))
    if conflicts:
        print(
            "Conflicts detected: existing non-generated files were left untouched. "
            "Review them or rerun with --force.",
            file=__import__("sys").stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
