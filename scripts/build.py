#!/usr/bin/env python3
"""Render all platform adapters into dist/ for inspection and packaging."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import common


def build(out_dir: Path) -> dict[str, int]:
    common.clean_dir(out_dir)
    counts: dict[str, int] = {}
    platforms = common.load_manifest()["platforms"]
    block = common.agents_block()
    runtime = common.runtime_files()
    for platform in platforms:
        platform_dir = out_dir / platform
        files = common.render_platform(platform)
        for rel, content in files.items():
            dest = platform_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
        (platform_dir / "AGENTS.md").write_text(block, encoding="utf-8")
        for rel, content in runtime.items():
            dest = platform_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
        counts[platform] = len(files) + 1 + len(runtime)
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Build platform adapters into dist/")
    parser.add_argument("--out", default=str(common.REPO_ROOT / "dist"), help="Output directory")
    args = parser.parse_args()
    out_dir = Path(args.out).resolve()
    counts = build(out_dir)
    print(json.dumps({"built": counts, "out": str(out_dir)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
