#!/usr/bin/env python3
"""Integration tests for agent-orchestrator framework."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))

import common  # noqa: E402


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        check=False,
    )


def valid_verdict(verdict: str = "PASS", stage: str = "implementation") -> dict:
    if verdict == "REJECT":
        return {
            "verdict": "REJECT",
            "score": 60,
            "stage": stage,
            "summary": "Reliability issue remains.",
            "findings": [
                {
                    "severity": "HIGH",
                    "category": "RELIABILITY",
                    "file": "src/app.ts:10",
                    "description": "Retry is not idempotent.",
                    "evidence": "Same request id is reused across retries.",
                    "recommendation": "Generate a new idempotency key per logical action.",
                }
            ],
            "required_actions": ["Fix retry idempotency", "Add retry tests"],
            "optional_improvements": ["Improve logging"],
        }
    if verdict == "PASS_WITH_WARNINGS":
        return {
            "verdict": "PASS_WITH_WARNINGS",
            "score": 90,
            "stage": stage,
            "summary": "Acceptable with non-blocking concerns.",
            "findings": [
                {
                    "severity": "LOW",
                    "category": "MAINTAINABILITY",
                    "file": "src/app.ts:20",
                    "description": "Helper name is unclear.",
                    "evidence": "Function name does not describe its side effect.",
                    "recommendation": "Rename in a follow-up.",
                }
            ],
            "required_actions": [],
            "optional_improvements": ["Rename helper"],
        }
    return {
        "verdict": "PASS",
        "score": 100,
        "stage": stage,
        "summary": "All acceptance criteria satisfied with evidence.",
        "dimensions": {dim: "pass" for dim in (
            "correctness", "architecture", "security", "reliability", "testing",
            "maintainability", "regression", "documentation", "scope",
        )},
        "findings": [],
        "required_actions": [],
        "optional_improvements": [],
        "evidence_reviewed": ["git diff", "npm test"],
    }


class TestCanonicalAndRendering(unittest.TestCase):
    def test_validate_script_passes(self) -> None:
        result = run([sys.executable, str(SCRIPTS / "validate.py")])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_agents_have_expected_platform_layouts(self) -> None:
        rendered = common.render_all()
        self.assertIn(".kilo/agent/ao-orchestrator.md", rendered["kilo"])
        self.assertIn(".kilo/command/orchestrate.md", rendered["kilo"])
        self.assertIn(".opencode/agents/ao-orchestrator.md", rendered["opencode"])
        self.assertIn(".opencode/commands/orchestrate.md", rendered["opencode"])
        self.assertIn(".cursor/agents/ao-orchestrator.md", rendered["cursor"])
        self.assertIn(".cursor/commands/orchestrate.md", rendered["cursor"])
        self.assertIn(".cursor/rules/agent-orchestrator.mdc", rendered["cursor"])
        self.assertIn(".jcode/skills/ao-orchestrator/SKILL.md", rendered["jcode"])
        self.assertIn(".jcode/skills/orchestrate/SKILL.md", rendered["jcode"])

    def test_jcode_skills_render_as_slash_commands(self) -> None:
        rendered = common.render_platform("jcode")
        judge = rendered[".jcode/skills/ao-judge/SKILL.md"]
        self.assertTrue(judge.startswith("---\n"))
        self.assertIn('name: "ao-judge"', judge)
        self.assertIn('description: "', judge)
        self.assertIn("Jcode adapter", judge)
        self.assertNotIn("$ARGUMENTS", judge)
        orchestrate = rendered[".jcode/skills/orchestrate/SKILL.md"]
        self.assertIn("load the `ao-orchestrator` skill", orchestrate)
        self.assertNotIn("$ARGUMENTS", orchestrate)
        self.assertIn("following this slash command", orchestrate)
        self.assertNotIn("model:", judge.split("---", 2)[1])

    def test_kilo_permissions_reversed_for_last_match_wins(self) -> None:
        content = common.render_platform("kilo")[".kilo/agent/ao-judge.md"]
        front = content.split("---", 2)[1]
        self.assertIn("mode: subagent", front)
        edit_block = front.split("  edit:", 1)[1]
        allow_idx = edit_block.index('".agent-ops/reports/judge/**": allow')
        deny_idx = edit_block.index('"*": deny')
        self.assertGreater(allow_idx, deny_idx)
        orchestrator = common.render_platform("kilo")[".kilo/agent/ao-orchestrator.md"]
        self.assertLess(
            orchestrator.index('"*": deny'),
            orchestrator.index('".agent-ops/**": allow'),
        )
        implementer = common.render_platform("kilo")[".kilo/agent/ao-implementer.md"]
        self.assertLess(
            implementer.index('edit:\n    "*": allow'),
            implementer.index('".agent-ops/**": deny'),
        )

    def test_opencode_permissions_reversed_for_last_match_wins(self) -> None:
        content = common.render_platform("opencode")[".opencode/agents/ao-judge.md"]
        self.assertIn("mode: subagent", content)
        self.assertIn("- action: edit\n    resource: \"*\"\n    effect: deny", content)
        deny_edit = content.index('- action: edit\n    resource: "*"\n    effect: deny')
        allow_specific = content.index(
            '- action: edit\n    resource: ".agent-ops/reports/judge/**"\n    effect: allow'
        )
        self.assertLess(deny_edit, allow_specific)
        self.assertIn("model:" if common.model_for(common.load_models(), "opencode", "ao-judge") else "permissions:", content)

    def test_cursor_readonly_flags(self) -> None:
        rendered = common.render_platform("cursor")
        for name in ("ao-researcher", "ao-architect", "ao-security-reviewer", "ao-judge"):
            self.assertIn("readonly: true", rendered[f".cursor/agents/{name}.md"])
        for name in ("ao-orchestrator", "ao-implementer", "ao-tester"):
            self.assertIn("readonly: false", rendered[f".cursor/agents/{name}.md"])
        self.assertIn('model: "deepseek/deepseek-v4.1-flash"', rendered[".cursor/agents/ao-judge.md"])

    def test_model_overrides(self) -> None:
        models = common.load_models()
        self.assertEqual(common.model_for(models, "kilo", "ao-orchestrator"), "opencode-go/deepseek-v4.1-flash")
        self.assertEqual(common.model_for(models, "kilo", "ao-judge"), "opencode-go/deepseek-v4.1-flash")
        self.assertEqual(common.model_for(models, "kilo", "ao-implementer"), "opencode-go/hy4-flash")
        self.assertEqual(common.model_for(models, "opencode", "ao-orchestrator"), "opencode-go/deepseek-v4.1-flash")
        self.assertEqual(common.model_for(models, "opencode", "ao-researcher"), "opencode-go/hy4-flash")
        self.assertEqual(common.model_for(models, "cursor", "ao-judge"), "deepseek/deepseek-v4.1-flash")
        self.assertEqual(common.model_for(models, "cursor", "ao-implementer"), "tencent/hy4-flash")
        overridden = json.loads(json.dumps(models))
        overridden["opencode"]["ao-judge"] = "provider/model#high"
        agent = next(a for a in common.load_agents() if a.name == "ao-judge")
        content = common.render_opencode_agent(agent, overridden)
        self.assertIn('model: "provider/model#high"', content)
        kilo_judge = common.render_kilo_agent(agent, models)
        self.assertIn('model: "opencode-go/deepseek-v4.1-flash"', kilo_judge)
        cursor_judge = common.render_cursor_agent(agent, models)
        self.assertIn('model: "deepseek/deepseek-v4.1-flash"', cursor_judge)

    def test_unavailable_model_falls_back_to_parent(self) -> None:
        rendered = common.render_all()
        for platform, path in (
            ("kilo", ".kilo/agent/ao-orchestrator.md"),
            ("opencode", ".opencode/agents/ao-orchestrator.md"),
            ("cursor", ".cursor/agents/ao-orchestrator.md"),
            ("jcode", ".jcode/skills/ao-orchestrator/SKILL.md"),
        ):
            self.assertIn("parent/session model", rendered[platform][path])
            self.assertIn("unavailable", rendered[platform][path])
        self.assertIn("parent/session model", common.agents_block())
        self.assertIn(
            "parent/session model",
            rendered["cursor"][".cursor/rules/agent-orchestrator.mdc"],
        )
        self.assertIn("parent/session model", common.load_json(common.CANONICAL / "models.json")["$comment"])

    def test_agents_md_merge_preserves_and_updates(self) -> None:
        existing = "# Project notes\n\nKeep me.\n"
        block = common.agents_block()
        merged = common.merge_agents_file(existing, block)
        self.assertTrue(merged.startswith(existing.rstrip()))
        self.assertEqual(merged.count(common.START_MARKER), 1)
        merged2 = common.merge_agents_file(merged, block + "\nextra\n")
        self.assertEqual(merged2.count(common.START_MARKER), 1)
        self.assertIn("Keep me.", merged2)
        self.assertIn("extra", merged2)


class TestInstaller(unittest.TestCase):
    def test_install_all_platforms_preserves_user_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "AGENTS.md").write_text("# Existing project instructions\n", encoding="utf-8")
            custom_agent = target / ".kilo/agent/custom.md"
            custom_agent.parent.mkdir(parents=True)
            custom_agent.write_text("custom agent", encoding="utf-8")
            result = run(
                [sys.executable, str(SCRIPTS / "install.py"), "--target", str(target), "--platforms", "all"]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue((target / ".kilo/agent/ao-orchestrator.md").exists())
            self.assertTrue((target / ".kilo/command/orchestrate.md").exists())
            self.assertTrue((target / ".opencode/agents/ao-judge.md").exists())
            self.assertTrue((target / ".opencode/commands/verify.md").exists())
            self.assertTrue((target / ".cursor/agents/ao-judge.md").exists())
            self.assertTrue((target / ".cursor/rules/agent-orchestrator.mdc").exists())
            self.assertTrue((target / ".jcode/skills/ao-judge/SKILL.md").exists())
            self.assertTrue((target / ".jcode/skills/orchestrate/SKILL.md").exists())
            self.assertTrue((target / ".agent-ops/bin/orchestrator_state.py").exists())
            self.assertTrue((target / ".agent-ops/templates/judge-report.json").exists())
            self.assertEqual(custom_agent.read_text(encoding="utf-8"), "custom agent")
            agents_md = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("# Existing project instructions", agents_md)
            self.assertEqual(agents_md.count(common.START_MARKER), 1)
            self.assertIn(common.END_MARKER, agents_md)

            # Existing templates preserved; generated agents refreshed; AGENTS block stable.
            template = target / ".agent-ops/templates/handoff.md"
            template.write_text("custom handoff template\n", encoding="utf-8")
            result2 = run(
                [sys.executable, str(SCRIPTS / "install.py"), "--target", str(target)]
            )
            self.assertEqual(result2.returncode, 0, result2.stderr + result2.stdout)
            self.assertEqual(template.read_text(encoding="utf-8"), "custom handoff template\n")
            agents_md2 = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(agents_md2, agents_md)

    def test_refuses_to_overwrite_non_generated_platform_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            conflict = target / ".kilo/agent/ao-judge.md"
            conflict.parent.mkdir(parents=True)
            conflict.write_text("user-owned judge agent\n", encoding="utf-8")
            result = run(
                [sys.executable, str(SCRIPTS / "install.py"), "--target", str(target), "--platforms", "kilo"]
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(conflict.read_text(encoding="utf-8"), "user-owned judge agent\n")
            self.assertIn("Conflicts detected", result.stderr)

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            result = run(
                [
                    sys.executable,
                    str(SCRIPTS / "install.py"),
                    "--target",
                    str(target),
                    "--platforms",
                    "cursor",
                    "--dry-run",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertFalse((target / ".cursor").exists())
            self.assertFalse((target / "AGENTS.md").exists())

    def test_selected_platform_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            result = run(
                [
                    sys.executable,
                    str(SCRIPTS / "install.py"),
                    "--target",
                    str(target),
                    "--platforms",
                    "opencode",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue((target / ".opencode/agents/ao-orchestrator.md").exists())
            self.assertFalse((target / ".kilo").exists())
            self.assertFalse((target / ".cursor").exists())
            self.assertFalse((target / ".jcode").exists())


class TestGlobalInstaller(unittest.TestCase):
    def test_global_install_writes_host_roots_and_preserves_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            existing_agents = home / ".config/opencode/AGENTS.md"
            existing_agents.parent.mkdir(parents=True)
            existing_agents.write_text("# Existing global instructions\n", encoding="utf-8")
            caveman = home / ".config/opencode/commands/caveman.md"
            caveman.parent.mkdir(parents=True)
            caveman.write_text("caveman command", encoding="utf-8")
            existing_cursor = home / ".cursor/agents/cto.md"
            existing_cursor.parent.mkdir(parents=True)
            existing_cursor.write_text("existing cto", encoding="utf-8")

            result = run(
                [sys.executable, str(SCRIPTS / "install_global.py"), "--home", str(home)]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue((home / ".config/kilo/agent/ao-orchestrator.md").exists())
            self.assertTrue((home / ".config/kilo/command/orchestrate.md").exists())
            self.assertTrue((home / ".config/opencode/agents/ao-judge.md").exists())
            self.assertTrue((home / ".config/opencode/commands/verify.md").exists())
            self.assertTrue((home / ".cursor/agents/ao-judge.md").exists())
            self.assertTrue((home / ".cursor/commands/orchestrate.md").exists())
            self.assertTrue((home / ".cursor/rules/agent-orchestrator.mdc").exists())
            self.assertTrue((home / ".jcode/skills/ao-judge/SKILL.md").exists())
            self.assertTrue((home / ".jcode/skills/orchestrate/SKILL.md").exists())
            self.assertTrue((home / ".config/agent-orchestrator/bin/orchestrator_state.py").exists())
            self.assertTrue(
                (home / ".config/agent-orchestrator/templates/judge-report.json").exists()
            )
            self.assertEqual(caveman.read_text(encoding="utf-8"), "caveman command")
            self.assertEqual(existing_cursor.read_text(encoding="utf-8"), "existing cto")
            merged = existing_agents.read_text(encoding="utf-8")
            self.assertIn("# Existing global instructions", merged)
            self.assertEqual(merged.count(common.START_MARKER), 1)
            kilo_agents = home / ".config/kilo/AGENTS.md"
            self.assertTrue(kilo_agents.exists())
            self.assertIn(common.START_MARKER, kilo_agents.read_text(encoding="utf-8"))
            jcode_agents = home / "AGENTS.md"
            self.assertTrue(jcode_agents.exists())
            self.assertIn(common.START_MARKER, jcode_agents.read_text(encoding="utf-8"))

    def test_jcode_global_install_prunes_stale_skills(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            stale = home / ".jcode/skills/old-skill/SKILL.md"
            stale.parent.mkdir(parents=True)
            stale.write_text(
                "---\nname: old-skill\ndescription: old\n---\n<!-- generated by agent-orchestrator; source: old -->\n",
                encoding="utf-8",
            )
            user_skill = home / ".jcode/skills/my-skill/SKILL.md"
            user_skill.parent.mkdir(parents=True)
            user_skill.write_text("user owned skill", encoding="utf-8")
            result = run(
                [
                    sys.executable,
                    str(SCRIPTS / "install_global.py"),
                    "--home",
                    str(home),
                    "--platforms",
                    "jcode",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertFalse(stale.exists())
            self.assertTrue(user_skill.exists())
            self.assertTrue((home / ".jcode/skills/orchestrate/SKILL.md").exists())
            self.assertIn(common.START_MARKER, (home / "AGENTS.md").read_text(encoding="utf-8"))

    def test_global_install_prunes_stale_generated_agents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            old_agent = home / ".config/kilo/agent/orchestrator.md"
            old_agent.parent.mkdir(parents=True)
            old_agent.write_text(
                "---\ndescription: old\n---\n<!-- generated by agent-orchestrator; source: old -->\n",
                encoding="utf-8",
            )
            user_agent = home / ".config/kilo/agent/custom.md"
            user_agent.write_text("user owned", encoding="utf-8")
            result = run(
                [
                    sys.executable,
                    str(SCRIPTS / "install_global.py"),
                    "--home",
                    str(home),
                    "--platforms",
                    "kilo",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertFalse(old_agent.exists())
            self.assertTrue(user_agent.exists())
            self.assertTrue((home / ".config/kilo/agent/ao-orchestrator.md").exists())
            self.assertIn("removed_stale", result.stdout)

    def test_global_install_conflict_and_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            conflict = home / ".cursor/agents/ao-judge.md"
            conflict.parent.mkdir(parents=True)
            conflict.write_text("user judge", encoding="utf-8")
            result = run(
                [
                    sys.executable,
                    str(SCRIPTS / "install_global.py"),
                    "--home",
                    str(home),
                    "--platforms",
                    "cursor",
                ]
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(conflict.read_text(encoding="utf-8"), "user judge")

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            result = run(
                [
                    sys.executable,
                    str(SCRIPTS / "install_global.py"),
                    "--home",
                    str(home),
                    "--dry-run",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertFalse((home / ".config").exists())
            self.assertFalse((home / ".cursor").exists())

    def test_global_template_used_by_state_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            target = Path(tmp) / "repo"
            target.mkdir()
            result = run(
                [sys.executable, str(SCRIPTS / "install_global.py"), "--home", str(home)]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            template = home / ".config/agent-orchestrator/templates/progress.md"
            template.write_text("# Global Progress Template for {{TASK}}\n", encoding="utf-8")
            cli = home / ".config/agent-orchestrator/bin/orchestrator_state.py"
            env = os.environ.copy()
            env["HOME"] = str(home)
            res = subprocess.run(
                [sys.executable, str(cli), "init", "--task", "Global Task"],
                cwd=str(target),
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            progress = (target / ".agent-ops/progress.md").read_text(encoding="utf-8")
            self.assertEqual(progress, "# Global Progress Template for Global Task\n")


class TestStateCli(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.target = Path(self._tmp.name)
        result = run(
            [
                sys.executable,
                str(SCRIPTS / "install.py"),
                "--target",
                str(self.target),
                "--platforms",
                "kilo",
                "--skip-runtime",
            ]
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        state = self.target / ".agent-ops"
        (state / "bin").mkdir(parents=True, exist_ok=True)
        (state / "templates").mkdir(parents=True, exist_ok=True)
        self.cli = state / "bin" / "orchestrator_state.py"
        self.cli.write_text(
            (SCRIPTS / "orchestrator_state.py").read_text(encoding="utf-8"), encoding="utf-8"
        )
        for template in (REPO / "canonical/templates").glob("*"):
            (state / "templates" / template.name).write_text(
                template.read_text(encoding="utf-8"), encoding="utf-8"
            )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def state_cmd(self, *args: str) -> subprocess.CompletedProcess[str]:
        return run([sys.executable, str(self.cli), *args], cwd=self.target)

    def test_init_mode_and_milestones(self) -> None:
        res = self.state_cmd("init", "--task", "Add feature")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue((self.target / ".agent-ops/task.json").exists())
        self.assertTrue((self.target / ".agent-ops/progress.md").exists())
        self.assertTrue((self.target / ".agent-ops/handoff.md").exists())
        self.assertTrue((self.target / ".agent-ops/plan.md").exists())
        res = self.state_cmd("set-mode", "--mode", "standard", "--reason", "bounded feature")
        self.assertEqual(res.returncode, 0, res.stderr)
        res = self.state_cmd("milestone", "--id", "M1", "--status", "done", "--notes", "ok")
        self.assertEqual(res.returncode, 0, res.stderr)
        status = json.loads(self.state_cmd("status").stdout)
        self.assertEqual(status["mode"], "standard")
        self.assertEqual(status["milestones"]["M1"], "done")
        progress = (self.target / ".agent-ops/progress.md").read_text(encoding="utf-8")
        self.assertIn("- [x] M1 Repository Research", progress)
        self.assertIn("- Mode: standard", progress)

    def test_verdict_validation_and_lifecycle(self) -> None:
        self.assertEqual(self.state_cmd("init", "--task", "T").returncode, 0)
        verdict_dir = self.target / ".agent-ops/reports/judge"

        path = verdict_dir / "impl-1.json"
        path.write_text(json.dumps(valid_verdict("PASS", "implementation")), encoding="utf-8")
        res = self.state_cmd("verdict", "--file", str(path))
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('"verdict": "PASS"', res.stdout)

        # Invalid consistency: CRITICAL finding with PASS.
        invalid = valid_verdict("PASS")
        invalid["findings"] = [
            {
                "severity": "CRITICAL",
                "category": "SECURITY",
                "file": "a:1",
                "description": "bad",
                "evidence": "seen",
                "recommendation": "fix",
            }
        ]
        bad_path = verdict_dir / "bad.json"
        bad_path.write_text(json.dumps(invalid), encoding="utf-8")
        res = self.state_cmd("verdict", "--file", str(bad_path))
        self.assertEqual(res.returncode, 1)
        self.assertIn("CRITICAL", res.stderr)

        # Missing evidence.
        no_evidence = valid_verdict("REJECT")
        no_evidence["findings"][0]["evidence"] = ""
        bad_path.write_text(json.dumps(no_evidence), encoding="utf-8")
        res = self.state_cmd("verdict", "--file", str(bad_path))
        self.assertEqual(res.returncode, 1)
        self.assertIn("evidence", res.stderr)

        # Three REJECT iterations then exhaustion; fourth refused.
        for i in range(1, 4):
            p = verdict_dir / f"reject-{i}.json"
            p.write_text(json.dumps(valid_verdict("REJECT")), encoding="utf-8")
            res = self.state_cmd("verdict", "--file", str(p))
            if i < 3:
                self.assertEqual(res.returncode, 0, res.stderr)
            else:
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn("remediation_exhausted", res.stdout)
                self.assertTrue(json.loads(res.stdout)["remediation_exhausted"])
        status = json.loads(self.state_cmd("status").stdout)
        self.assertEqual(status["verification"]["iterations"], 3)
        self.assertTrue(status["verification"]["remediation_exhausted"])
        p = verdict_dir / "reject-4.json"
        p.write_text(json.dumps(valid_verdict("REJECT")), encoding="utf-8")
        res = self.state_cmd("verdict", "--file", str(p))
        self.assertEqual(res.returncode, 1)
        self.assertIn("exhausted", res.stderr)

    def test_pass_with_warnings_and_final_acceptance(self) -> None:
        self.assertEqual(self.state_cmd("init", "--task", "T").returncode, 0)
        path = self.target / ".agent-ops/reports/judge/final-1.json"
        path.write_text(
            json.dumps(valid_verdict("PASS_WITH_WARNINGS", "final_acceptance")), encoding="utf-8"
        )
        res = self.state_cmd("verdict", "--file", str(path))
        self.assertEqual(res.returncode, 0, res.stderr)
        status = json.loads(self.state_cmd("status").stdout)
        self.assertEqual(status["verification"]["stage3_final_acceptance"], "PASS_WITH_WARNINGS")
        self.assertEqual(status["milestones"]["M5"], "done")

    def test_required_actions_invalid_for_pass(self) -> None:
        self.assertEqual(self.state_cmd("init", "--task", "T").returncode, 0)
        data = valid_verdict("PASS")
        data["required_actions"] = ["Do more work"]
        path = self.target / ".agent-ops/reports/judge/pass-req.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        res = self.state_cmd("verdict", "--file", str(path))
        self.assertEqual(res.returncode, 1)
        self.assertIn("required_actions", res.stderr)


class TestRepresentativeScenarios(unittest.TestCase):
    """Framework-level integration scenarios (no live model calls)."""

    SCENARIOS = [
        ("simple-bug-fix", "lightweight", ["ao-orchestrator", "ao-implementer"], "PASS"),
        ("new-api-endpoint", "standard", ["ao-orchestrator", "ao-researcher", "ao-architect", "ao-implementer", "ao-tester", "ao-judge"], "PASS_WITH_WARNINGS"),
        ("multi-module-feature", "comprehensive", ["ao-orchestrator", "ao-researcher", "ao-architect", "ao-security-reviewer", "ao-implementer", "ao-tester", "ao-judge"], "PASS"),
        ("architectural-refactoring", "comprehensive", ["ao-orchestrator", "ao-researcher", "ao-architect", "ao-security-reviewer", "ao-implementer", "ao-tester", "ao-judge"], "PASS"),
        ("security-sensitive-change", "comprehensive", ["ao-orchestrator", "ao-researcher", "ao-architect", "ao-security-reviewer", "ao-implementer", "ao-tester", "ao-judge"], "PASS"),
    ]

    def test_scenario_modes_and_lifecycles(self) -> None:
        manifest = common.load_manifest()
        for name, mode, expected_agents, final_verdict in self.SCENARIOS:
            with self.subTest(scenario=name):
                declared = set(manifest["modes"][mode]["agents"])
                self.assertTrue(set(expected_agents).issubset(declared), name)
                if mode == "comprehensive":
                    self.assertIn("ao-security-reviewer", manifest["modes"][mode]["agents"])
                with tempfile.TemporaryDirectory() as tmp:
                    target = Path(tmp)
                    state = target / ".agent-ops"
                    (state / "bin").mkdir(parents=True)
                    (state / "templates").mkdir()
                    for template in (REPO / "canonical/templates").glob("*"):
                        (state / "templates" / template.name).write_text(
                            template.read_text(encoding="utf-8"), encoding="utf-8"
                        )
                    cli = state / "bin" / "orchestrator_state.py"
                    cli.write_text(
                        (SCRIPTS / "orchestrator_state.py").read_text(encoding="utf-8"),
                        encoding="utf-8",
                    )
                    self.assertEqual(
                        run([sys.executable, str(cli), "init", "--task", name], cwd=target).returncode,
                        0,
                    )
                    res = run(
                        [sys.executable, str(cli), "set-mode", "--mode", mode, "--reason", name],
                        cwd=target,
                    )
                    self.assertEqual(res.returncode, 0, res.stderr)
                    for mid in ("M0", "M1", "M2", "M3", "M4"):
                        res = run(
                            [sys.executable, str(cli), "milestone", "--id", mid, "--status", "done"],
                            cwd=target,
                        )
                        self.assertEqual(res.returncode, 0, res.stderr)
                    verdict = valid_verdict(final_verdict, "final_acceptance")
                    vpath = state / "reports/judge/final.json"
                    vpath.write_text(json.dumps(verdict), encoding="utf-8")
                    res = run([sys.executable, str(cli), "verdict", "--file", str(vpath)], cwd=target)
                    self.assertEqual(res.returncode, 0, res.stderr)
                    status = json.loads(
                        run([sys.executable, str(cli), "status"], cwd=target).stdout
                    )
                    self.assertEqual(status["mode"], mode)
                    self.assertEqual(status["verification"]["stage3_final_acceptance"], final_verdict)

    def test_security_reject_then_remediation_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            state = target / ".agent-ops"
            (state / "bin").mkdir(parents=True)
            (state / "templates").mkdir()
            cli = state / "bin" / "orchestrator_state.py"
            cli.write_text(
                (SCRIPTS / "orchestrator_state.py").read_text(encoding="utf-8"), encoding="utf-8"
            )
            run([sys.executable, str(cli), "init", "--task", "security-change"], cwd=target)
            reject = valid_verdict("REJECT", "implementation")
            reject["findings"][0]["category"] = "SECURITY"
            reject["findings"][0]["severity"] = "CRITICAL"
            p1 = state / "reports/judge/impl-1.json"
            p1.write_text(json.dumps(reject), encoding="utf-8")
            res = run([sys.executable, str(cli), "verdict", "--file", str(p1)], cwd=target)
            self.assertEqual(res.returncode, 0, res.stderr)
            pass_path = state / "reports/judge/final-1.json"
            pass_path.write_text(
                json.dumps(valid_verdict("PASS", "final_acceptance")), encoding="utf-8"
            )
            res = run([sys.executable, str(cli), "verdict", "--file", str(pass_path)], cwd=target)
            self.assertEqual(res.returncode, 0, res.stderr)
            status = json.loads(run([sys.executable, str(cli), "status"], cwd=target).stdout)
            self.assertEqual(status["verification"]["iterations"], 1)
            self.assertEqual(status["verification"]["stage3_final_acceptance"], "PASS")


class TestSecurityAudit(unittest.TestCase):
    def test_generated_outputs_contain_no_secret_like_values(self) -> None:
        rendered = common.render_all()
        patterns = ["AKIA", "BEGIN PRIVATE KEY", "sk-", "ghp_", "xoxb-"]
        for platform, files in rendered.items():
            for rel, content in files.items():
                for pattern in patterns:
                    if pattern in content:
                        # short patterns like sk- may appear in prose; enforce strong patterns via validate.py
                        if pattern in ("AKIA", "BEGIN PRIVATE KEY", "ghp_", "xoxb-"):
                            self.fail(f"Secret-like pattern {pattern!r} in {platform}:{rel}")

    def test_installer_does_not_touch_dotfiles_or_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / ".env").write_text("SECRET=keep\n", encoding="utf-8")
            res = run(
                [sys.executable, str(SCRIPTS / "install.py"), "--target", str(target), "--platforms", "kilo"]
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual((target / ".env").read_text(encoding="utf-8"), "SECRET=keep\n")


if __name__ == "__main__":
    unittest.main()
