#!/usr/bin/env python3
"""Task state, milestone tracking, and Judge verdict enforcement for agent-orchestrator.

Standalone (stdlib only). Installed into <repo>/.agent-ops/bin/orchestrator_state.py.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

FRAMEWORK_VERSION = "1.0.0"
MAX_REMEDIATION_ITERATIONS = 3
MILESTONES = [
    ("M0", "Requirement Analysis"),
    ("M1", "Repository Research"),
    ("M2", "Architecture and Planning"),
    ("M3", "Implementation"),
    ("M4", "Testing and Security Review"),
    ("M5", "Independent Verification"),
    ("M6", "Final Acceptance"),
]
MODES = ("lightweight", "standard", "comprehensive")
MILESTONE_STATUSES = ("pending", "in_progress", "done", "blocked")
VERDICTS = ("PASS", "PASS_WITH_WARNINGS", "REJECT")
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO")
DIMENSIONS = (
    "correctness",
    "architecture",
    "security",
    "reliability",
    "testing",
    "maintainability",
    "regression",
    "documentation",
    "scope",
)

FALLBACK_TEMPLATES = {
    "progress.md": "# Progress Checklist\n\n- Task: {{TASK}}\n- Mode: {{MODE}}\n- Updated: {{DATE}}\n\n## Milestones\n\n- [ ] M0 Requirement Analysis\n- [ ] M1 Repository Research\n- [ ] M2 Architecture and Planning\n- [ ] M3 Implementation\n- [ ] M4 Testing and Security Review\n- [ ] M5 Independent Verification\n- [ ] M6 Final Acceptance\n",
    "handoff.md": "# Handoff\n\n- Task: {{TASK}}\n- Mode: {{MODE}}\n- Updated: {{DATE}}\n\n## Original objective\n\n## Current implementation state\n\n## Architectural decisions\n\n## Completed milestones\n\n## Outstanding work\n\n## Known issues and limitations\n\n## Relevant file references\n\n## Test results (actual execution evidence)\n\n## Next recommended actions\n",
    "plan.md": "# Task Plan\n\n- Task: {{TASK}}\n- Mode: {{MODE}}\n- Created: {{DATE}}\n\n## Requirements and acceptance criteria\n\n## Assumptions\n\n## Dependency graph\n\n## Verification plan\n",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def state_dir_from(args: argparse.Namespace) -> Path:
    return Path(args.state_dir).resolve()


def load_task(state_dir: Path) -> dict[str, Any]:
    task_path = state_dir / "task.json"
    if not task_path.exists():
        raise FileNotFoundError(
            f"No task state found at {task_path}. Run `init --task \"<title>\"` first."
        )
    return json.loads(task_path.read_text(encoding="utf-8"))


def save_task(state_dir: Path, task: dict[str, Any]) -> None:
    task["updated_at"] = now_iso()
    (state_dir / "task.json").write_text(
        json.dumps(task, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def render_template(state_dir: Path, name: str, task_title: str, mode: str) -> str:
    candidates = [
        state_dir / "templates" / name,
        Path.home() / ".config" / "agent-orchestrator" / "templates" / name,
    ]
    text: str | None = None
    for path in candidates:
        if path.exists():
            text = path.read_text(encoding="utf-8")
            break
    if text is None:
        text = FALLBACK_TEMPLATES.get(name, f"# {name}\n")
    return (
        text.replace("{{TASK}}", task_title)
        .replace("{{MODE}}", mode)
        .replace("{{DATE}}", now_iso())
    )


def cmd_init(args: argparse.Namespace) -> int:
    state_dir = state_dir_from(args)
    for sub in (
        "research",
        "architecture",
        "reports/tests",
        "reports/security",
        "reports/judge",
        "bin",
        "templates",
    ):
        (state_dir / sub).mkdir(parents=True, exist_ok=True)
    task_path = state_dir / "task.json"
    if task_path.exists():
        print(json.dumps({"status": "exists", "state_dir": str(state_dir)}, indent=2))
        return 0
    mode = args.mode
    if mode not in ("auto", *MODES):
        print(f"Invalid mode: {mode}", file=sys.stderr)
        return 1
    task: dict[str, Any] = {
        "framework": "agent-orchestrator",
        "framework_version": FRAMEWORK_VERSION,
        "task": args.task,
        "mode": mode,
        "mode_decision": None,
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "milestones": {
            mid: {"name": name, "status": "pending", "notes": "", "updated_at": None}
            for mid, name in MILESTONES
        },
        "verification": {
            "stage1_architecture": "pending",
            "stage2_implementation": "pending",
            "stage3_final_acceptance": "pending",
            "iterations": 0,
            "max_iterations": MAX_REMEDIATION_ITERATIONS,
            "remediation_exhausted": False,
            "verdict_history": [],
        },
    }
    save_task(state_dir, task)
    mode_label = mode if mode != "auto" else "auto (unclassified)"
    for name in ("progress.md", "handoff.md", "plan.md"):
        target = state_dir / name
        if not target.exists():
            target.write_text(
                render_template(state_dir, name, args.task, mode_label), encoding="utf-8"
            )
    print(
        json.dumps(
            {"status": "initialized", "state_dir": str(state_dir), "task": args.task, "mode": mode},
            indent=2,
        )
    )
    return 0


def update_progress_milestone(state_dir: Path, milestone_id: str, status: str) -> None:
    progress = state_dir / "progress.md"
    if not progress.exists():
        return
    symbol = {"pending": " ", "in_progress": "~", "done": "x", "blocked": "!"}[status]
    text = progress.read_text(encoding="utf-8")
    text = re.sub(
        rf"- \[[ x~!]\] {milestone_id}\b",
        f"- [{symbol}] {milestone_id}",
        text,
    )
    progress.write_text(text, encoding="utf-8")


def update_progress_mode(state_dir: Path, mode: str) -> None:
    progress = state_dir / "progress.md"
    if not progress.exists():
        return
    text = progress.read_text(encoding="utf-8")
    text = re.sub(r"^- Mode:.*$", f"- Mode: {mode}", text, flags=re.MULTILINE)
    if not re.search(r"^- Mode:", text, flags=re.MULTILINE):
        text = f"- Mode: {mode}\n" + text
    progress.write_text(text, encoding="utf-8")


def cmd_set_mode(args: argparse.Namespace) -> int:
    state_dir = state_dir_from(args)
    if args.mode not in MODES:
        print(f"Invalid mode: {args.mode}", file=sys.stderr)
        return 1
    task = load_task(state_dir)
    task["mode"] = args.mode
    task["mode_decision"] = {"mode": args.mode, "reason": args.reason or "", "at": now_iso()}
    save_task(state_dir, task)
    update_progress_mode(state_dir, args.mode)
    print(json.dumps({"status": "mode_set", **task["mode_decision"]}, indent=2))
    return 0


def cmd_milestone(args: argparse.Namespace) -> int:
    state_dir = state_dir_from(args)
    ids = {mid for mid, _ in MILESTONES}
    if args.id not in ids:
        print(f"Unknown milestone: {args.id}", file=sys.stderr)
        return 1
    if args.status not in MILESTONE_STATUSES:
        print(f"Invalid status: {args.status}", file=sys.stderr)
        return 1
    task = load_task(state_dir)
    milestone = task["milestones"][args.id]
    milestone["status"] = args.status
    milestone["updated_at"] = now_iso()
    if args.notes is not None:
        milestone["notes"] = args.notes
    save_task(state_dir, task)
    update_progress_milestone(state_dir, args.id, args.status)
    print(json.dumps({"status": "milestone_updated", "id": args.id, **milestone}, indent=2))
    return 0


def _require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_verdict(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Verdict must be a JSON object."]
    verdict = data.get("verdict")
    _require(verdict in VERDICTS, f"verdict must be one of {VERDICTS}; got {verdict!r}", errors)
    score = data.get("score")
    _require(
        isinstance(score, (int, float)) and not isinstance(score, bool) and 0 <= score <= 100,
        "score must be a number between 0 and 100.",
        errors,
    )
    _require(
        isinstance(data.get("summary"), str) and bool(data.get("summary", "").strip()),
        "summary must be a non-empty string.",
        errors,
    )
    stage = data.get("stage", "implementation")
    _require(
        stage in ("implementation", "final_acceptance"),
        "stage must be 'implementation' or 'final_acceptance'.",
        errors,
    )
    findings = data.get("findings")
    _require(isinstance(findings, list), "findings must be a list.", errors)
    findings = findings if isinstance(findings, list) else []
    severities: list[str] = []
    for idx, finding in enumerate(findings):
        if not isinstance(finding, dict):
            errors.append(f"findings[{idx}] must be an object.")
            continue
        severity = finding.get("severity")
        _require(
            severity in SEVERITIES,
            f"findings[{idx}].severity must be one of {SEVERITIES}.",
            errors,
        )
        if severity in SEVERITIES:
            severities.append(severity)
        for key in ("category", "description", "evidence", "recommendation"):
            value = finding.get(key)
            _require(
                isinstance(value, str) and bool(value.strip()),
                f"findings[{idx}].{key} must be a non-empty string (evidence is mandatory).",
                errors,
            )
    required_actions = data.get("required_actions")
    _require(
        isinstance(required_actions, list)
        and all(isinstance(a, str) and a.strip() for a in required_actions),
        "required_actions must be a list of non-empty strings.",
        errors,
    )
    required_actions = required_actions if isinstance(required_actions, list) else []
    optional = data.get("optional_improvements", [])
    _require(
        isinstance(optional, list) and all(isinstance(a, str) for a in optional),
        "optional_improvements must be a list of strings.",
        errors,
    )
    dimensions = data.get("dimensions")
    if dimensions is not None:
        _require(isinstance(dimensions, dict), "dimensions must be an object.", errors)
        if isinstance(dimensions, dict):
            for dim in DIMENSIONS:
                if dim in dimensions:
                    _require(
                        dimensions[dim] in ("pass", "warn", "fail"),
                        f"dimensions.{dim} must be pass, warn, or fail.",
                        errors,
                    )
    if errors:
        return errors
    if any(s == "CRITICAL" for s in severities) and verdict != "REJECT":
        errors.append("A CRITICAL finding requires verdict REJECT; score cannot override it.")
    if verdict in ("PASS", "PASS_WITH_WARNINGS") and required_actions:
        errors.append(f"{verdict} cannot include required_actions; use REJECT for blocking actions.")
    if verdict == "REJECT" and not required_actions:
        errors.append("REJECT requires at least one required_action.")
    if verdict == "PASS" and any(s in ("CRITICAL", "HIGH", "MEDIUM") for s in severities):
        errors.append("PASS cannot include CRITICAL, HIGH, or MEDIUM findings.")
    if verdict == "PASS_WITH_WARNINGS" and any(s in ("CRITICAL", "HIGH") for s in severities):
        errors.append("PASS_WITH_WARNINGS cannot include CRITICAL or HIGH findings.")
    return errors


def cmd_verdict(args: argparse.Namespace) -> int:
    state_dir = state_dir_from(args)
    verdict_path = Path(args.file)
    try:
        data = json.loads(verdict_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read verdict JSON: {exc}", file=sys.stderr)
        return 1
    errors = validate_verdict(data)
    if errors:
        print("Invalid verdict JSON:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    task = load_task(state_dir)
    verification = task["verification"]
    stage = data.get("stage", "implementation")
    verdict = data["verdict"]
    max_iterations = int(verification.get("max_iterations", MAX_REMEDIATION_ITERATIONS))
    if verdict == "REJECT" and int(verification.get("iterations", 0)) >= max_iterations:
        print(
            "Remediation limit already exhausted (3/3). Automatic remediation must stay stopped; "
            "resolve via a new user-authorized task or scope decision.",
            file=sys.stderr,
        )
        return 1
    entry = {
        "recorded_at": now_iso(),
        "stage": stage,
        "verdict": verdict,
        "score": data["score"],
        "summary": data["summary"],
        "findings": len(data.get("findings", [])),
        "required_actions": len(data.get("required_actions", [])),
        "source_file": str(verdict_path),
    }
    if verdict == "REJECT":
        verification["iterations"] = int(verification.get("iterations", 0)) + 1
    entry["iteration"] = verification["iterations"]
    verification.setdefault("verdict_history", []).append(entry)
    if stage == "final_acceptance":
        verification["stage3_final_acceptance"] = verdict
    else:
        verification["stage2_implementation"] = verdict
    if verdict == "REJECT":
        verification["stage2_implementation"] = "REJECT"
    exhausted = verification["iterations"] >= max_iterations and verdict == "REJECT"
    if exhausted:
        verification["remediation_exhausted"] = True
    if verdict in ("PASS", "PASS_WITH_WARNINGS") and stage == "final_acceptance":
        task["milestones"]["M5"]["status"] = "done"
        task["milestones"]["M5"]["updated_at"] = now_iso()
        update_progress_milestone(state_dir, "M5", "done")
    save_task(state_dir, task)
    result: dict[str, Any] = {
        "status": "recorded",
        "verdict": verdict,
        "stage": stage,
        "iterations": verification["iterations"],
        "max_iterations": max_iterations,
        "remediation_exhausted": verification["remediation_exhausted"],
    }
    if verdict == "REJECT":
        if exhausted:
            result["next_action"] = (
                "Stop automatic remediation. Produce .agent-ops/reports/failure.md "
                "explaining unresolved issues and next recommended actions."
            )
            print(json.dumps(result, indent=2))
            return 2
        result["next_action"] = (
            "Classify findings, delegate remediation to the responsible specialist, "
            "re-run tests, then invoke the independent Judge again."
        )
    elif verdict == "PASS_WITH_WARNINGS":
        result["next_action"] = "Proceed; document non-blocking concerns in the handoff and final report."
    else:
        result["next_action"] = "Acceptance criteria satisfied; finalize documentation and handoff."
    print(json.dumps(result, indent=2))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    state_dir = state_dir_from(args)
    task = load_task(state_dir)
    verification = task["verification"]
    summary = {
        "task": task.get("task"),
        "mode": task.get("mode"),
        "mode_decision": task.get("mode_decision"),
        "milestones": {k: v["status"] for k, v in task["milestones"].items()},
        "verification": {
            "stage1_architecture": verification.get("stage1_architecture"),
            "stage2_implementation": verification.get("stage2_implementation"),
            "stage3_final_acceptance": verification.get("stage3_final_acceptance"),
            "iterations": verification.get("iterations"),
            "max_iterations": verification.get("max_iterations"),
            "remediation_exhausted": verification.get("remediation_exhausted"),
            "last_verdict": (verification.get("verdict_history") or [None])[-1],
        },
        "updated_at": task.get("updated_at"),
    }
    print(json.dumps(summary, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Agent orchestrator task state manager")
    parser.add_argument(
        "--state-dir",
        default=os.environ.get("AGENT_OPS_DIR", ".agent-ops"),
        help="State directory (default: .agent-ops or $AGENT_OPS_DIR)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    init_p = sub.add_parser("init", help="Initialize task state")
    init_p.add_argument("--task", required=True, help="Short task title")
    init_p.add_argument(
        "--mode", default="auto", choices=("auto", *MODES), help="Execution mode"
    )
    init_p.set_defaults(func=cmd_init)

    mode_p = sub.add_parser("set-mode", help="Record the selected execution mode")
    mode_p.add_argument("--mode", required=True, choices=MODES)
    mode_p.add_argument("--reason", default="")
    mode_p.set_defaults(func=cmd_set_mode)

    milestone_p = sub.add_parser("milestone", help="Update a milestone status")
    milestone_p.add_argument("--id", required=True, help="M0..M6")
    milestone_p.add_argument("--status", required=True, choices=MILESTONE_STATUSES)
    milestone_p.add_argument("--notes")
    milestone_p.set_defaults(func=cmd_milestone)

    verdict_p = sub.add_parser("verdict", help="Validate and record a Judge verdict JSON")
    verdict_p.add_argument("--file", required=True, help="Path to verdict JSON")
    verdict_p.set_defaults(func=cmd_verdict)

    status_p = sub.add_parser("status", help="Print current task status")
    status_p.set_defaults(func=cmd_status)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
