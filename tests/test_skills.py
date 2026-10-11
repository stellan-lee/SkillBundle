"""Exercise the public command without touching real personal installations."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def snapshot(root):
    return {
        p.relative_to(root).as_posix(): None if p.is_dir() else hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
    }


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="skills test ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project with spaces"
        self.project.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = {**os.environ, "HOME": str(self.home),
                    "CODEX_HOME": str(self.home / ".codex"), "PYTHONDONTWRITEBYTECODE": "1"}
        self.command = ROOT / "skills"

    def call(self, *args, success=True, cwd=None):
        result = subprocess.run([sys.executable, str(self.command), *map(str, args)],
                                cwd=cwd or self.root, env=self.env, capture_output=True, text=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def project_call(self, action, collection="all", *args, success=True):
        return self.call(action, collection, "--project", self.project, *args, success=success)

    def test_executable_list_from_other_directory(self):
        result = subprocess.run([str(self.command), "list"], cwd=self.root, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("engineering 4.4.0", "deck 1.2.0", "create-deviceshifu 1.2.0", "investigate", "deliver-pr", "deck-review"):
            self.assertIn(name, result.stdout)
        self.assertNotIn("engineering", self.call("list", "deck").stdout)
        self.assertIn("--project", self.call("--help").stdout)

    def test_invalid_options_do_not_mutate(self):
        before = snapshot(self.root)
        cases = [
            ("install", "unknown", "--user"), ("install", "all"), ("install", "--user"),
            ("list", "--user"), ("status", "all", "--user", "--dry-run"),
            ("install", "deck", "--user", "--replace"),
            ("install", "create-deviceshifu", "--user", "--replace"),
            ("install", "create-deviceshifu", "--user", "--model-policy", self.root / "policy.json"),
            ("update", "engineering", "--user", "--backup-modified"),
            ("uninstall", "all", "--user", "--replace"),
            ("install", "all", "--user", "--unknown"),
            ("install", "all", "--project", self.root / "absent"),
            ("install", "deck", "--user", "--model-policy", self.root / "absent.json"),
            ("install", "all", "--project", self.project, "--codex-home", self.root / "custom"),
            ("install", "all", "--project", self.project, "--user"),
        ]
        for args in cases:
            with self.subTest(args=args):
                self.call(*args, success=False)
                self.assertEqual(snapshot(self.root), before)

    def test_project_lifecycle_and_dry_runs_preserve_unrelated(self):
        (self.project / ".codex").mkdir()
        config = self.project / ".codex/config.toml"
        config.write_text('model = "personal-model"\n')
        instructions = self.project / "AGENTS.md"
        instructions.write_text("My instructions\n")
        before = snapshot(self.root)
        self.project_call("install", "all", "--dry-run")
        self.assertEqual(snapshot(self.root), before)
        self.project_call("install")
        for skill in ("investigate", "deliver-pr", "create-deviceshifu", "deck", "deck-review"):
            self.assertTrue((self.project / f".agents/skills/{skill}/SKILL.md").is_file())
        self.assertEqual(len(list((self.project / ".codex/agents").glob("*.toml"))), 22)
        self.assertTrue((self.project / ".agents/skills/deck/assets/reference/before-after.png").is_file())
        other = self.project / ".agents/skills/unrelated/SKILL.md"
        other.parent.mkdir()
        other.write_text("Keep me")
        for action in ("update", "uninstall"):
            before = snapshot(self.root)
            self.project_call(action, "all", "--dry-run")
            self.assertEqual(snapshot(self.root), before)
        status = self.project_call("status")
        self.assertIn("INSTALLED", status.stdout)
        self.assertIn('"managed_files"', status.stdout)
        self.project_call("update")
        self.project_call("uninstall")
        for skill in ("investigate", "deliver-pr", "create-deviceshifu", "deck", "deck-review"):
            self.assertFalse((self.project / f".agents/skills/{skill}").exists())
        self.assertEqual(other.read_text(), "Keep me")
        self.assertEqual(config.read_text(), 'model = "personal-model"\n')
        self.assertEqual(instructions.read_text(), "My instructions\n")
        self.assertIn("NOT_INSTALLED", self.project_call("status").stdout)

    def install_engineering_410(self, original=None):
        previous = self.root / "engineering 4.1.0"
        shutil.copytree(ROOT / "bundles/engineering", previous)
        shutil.copytree(ROOT / "bundles/create-deviceshifu/skills/create-deviceshifu",
                        previous / "skills/create-deviceshifu")
        (previous / "VERSION").write_text("4.1.0\n")
        manager = previous / "scripts/manage.py"
        manager.write_text(manager.read_text().replace(
            "SKILLS = WORKFLOW_SKILLS\n", "SKILLS = WORKFLOW_SKILLS + ('create-deviceshifu',)\n"
        ).replace("RETIRED_SKILLS = ('create-deviceshifu',)", "RETIRED_SKILLS = ()"))
        target = self.project / ".agents/skills/create-deviceshifu"
        if original is not None:
            target.mkdir(parents=True)
            (target / "SKILL.md").write_text(original)
        result = subprocess.run(
            [sys.executable, str(manager), "install", "--repo", str(self.project), "--replace"],
            env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        target = self.project / ".agents/skills/create-deviceshifu"
        return target

    def test_migrate_engineering_410_to_standalone_deviceshifu(self):
        target = self.install_engineering_410()
        (target / "local-notes.txt").write_text("keep my edits")
        before = snapshot(self.project)
        self.project_call("install", "create-deviceshifu", success=False)
        self.assertEqual(snapshot(self.project), before)
        self.project_call("update", "engineering", "--dry-run")
        self.assertEqual(snapshot(self.project), before)
        self.project_call("update", "engineering")
        self.assertFalse(target.exists())
        backups = self.project / ".codex/skillbundle-backups"
        self.assertTrue(any(p.read_text() == "keep my edits" for p in backups.rglob("local-notes.txt")))
        self.project_call("install", "create-deviceshifu")
        self.assertEqual(snapshot(target), snapshot(
            ROOT / "bundles/create-deviceshifu/skills/create-deviceshifu"))
        # Engineering no longer owns this path and must never remove the new install.
        self.project_call("uninstall", "engineering")
        self.assertTrue((target / "SKILL.md").exists())
        self.project_call("update", "create-deviceshifu")
        self.project_call("uninstall", "create-deviceshifu")
        self.assertFalse(target.exists())

    def test_engineering_split_restores_original_and_refuses_takeover(self):
        target = self.install_engineering_410(original="Original unowned skill")
        self.project_call("update", "engineering")
        self.assertEqual((target / "SKILL.md").read_text(), "Original unowned skill")
        before = snapshot(self.project)
        self.project_call("install", "create-deviceshifu", success=False)
        self.assertEqual(snapshot(self.project), before)
        self.project_call("uninstall", "engineering")
        self.assertEqual((target / "SKILL.md").read_text(), "Original unowned skill")

    def test_standalone_deviceshifu_installs_no_other_skills_or_agents(self):
        self.project_call("install", "create-deviceshifu")
        skill_root = self.project / ".agents/skills"
        self.assertEqual([p.name for p in skill_root.iterdir()], ["create-deviceshifu"])
        self.assertFalse((self.project / ".codex/agents").exists())
        before = snapshot(self.project)
        self.project_call("update", "create-deviceshifu", "--dry-run")
        self.assertEqual(snapshot(self.project), before)
        entry = skill_root / "create-deviceshifu/SKILL.md"
        entry.write_text("My local edit")
        before = snapshot(self.project)
        self.project_call("update", "create-deviceshifu", success=False)
        self.assertEqual(snapshot(self.project), before)
        self.project_call("update", "create-deviceshifu", "--backup-modified")
        self.assertEqual(entry.read_bytes(), (ROOT / "bundles/create-deviceshifu/skills/create-deviceshifu/SKILL.md").read_bytes())
        backups = self.project / ".codex/create-deviceshifu-bundle/backups"
        self.assertTrue(any(p.read_text() == "My local edit" for p in backups.rglob("SKILL.md")))
        self.project_call("uninstall", "create-deviceshifu")
        self.assertFalse((skill_root / "create-deviceshifu").exists())

    def test_each_collection_is_independent(self):
        self.project_call("install", "engineering")
        self.assertFalse((self.project / ".agents/skills/deck").exists())
        self.assertFalse((self.project / ".agents/skills/create-deviceshifu").exists())
        engineering = snapshot(self.project / ".agents/skills/investigate")
        self.project_call("install", "deck")
        self.project_call("uninstall", "deck")
        self.assertEqual(snapshot(self.project / ".agents/skills/investigate"), engineering)
        self.project_call("update", "engineering")

    def test_isolated_user_lifecycle(self):
        before = snapshot(self.home)
        self.call("install", "all", "--user", "--dry-run")
        self.assertEqual(snapshot(self.home), before)
        self.call("install", "all", "--user")
        self.assertTrue((self.home / ".agents/skills/investigate/SKILL.md").exists())
        self.assertTrue((self.home / ".agents/skills/deck/SKILL.md").exists())
        self.call("update", "all", "--user")
        self.call("status", "all", "--user")
        self.call("uninstall", "all", "--user")
        self.assertFalse((self.home / ".agents/skills/deck").exists())

    def test_user_agents_installed_only_at_user_scope_and_dry_run(self):
        target = self.home / ".codex/AGENTS.md"
        source = ROOT / "skillbundle/config/AGENTS.md"
        before = snapshot(self.home)
        self.call("install", "engineering", "--user", "--dry-run")
        self.assertEqual(snapshot(self.home), before)
        self.project_call("install", "deck")
        self.assertFalse(target.exists())
        self.call("install", "engineering", "--user")
        self.assertEqual(target.read_bytes(), source.read_bytes())
        before = snapshot(self.home / ".codex")
        self.call("install", "engineering", "--user")
        self.assertEqual(snapshot(self.home / ".codex"), before)
        self.call("uninstall", "engineering", "--user")
        # Global instructions are left intact by uninstall.
        self.assertEqual(target.read_bytes(), source.read_bytes())

    def test_user_agents_prior_content_backed_up_on_install_and_update(self):
        codex = self.home / ".codex"
        codex.mkdir()
        target = codex / "AGENTS.md"
        target.write_text("personal instructions\\n")
        self.call("install", "deck", "--user", "--dry-run")
        self.assertEqual(target.read_text(), "personal instructions\\n")
        self.assertFalse((codex / "skillbundle-backups").exists())
        self.call("install", "deck", "--user")
        source = ROOT / "skillbundle/config/AGENTS.md"
        self.assertEqual(target.read_bytes(), source.read_bytes())
        backups = list((codex / "skillbundle-backups").glob("AGENTS-*.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), "personal instructions\\n")
        target.write_text("edited after installation\\n")
        self.call("update", "deck", "--user")
        self.assertEqual(target.read_bytes(), source.read_bytes())
        self.assertEqual(len(list((codex / "skillbundle-backups").glob("AGENTS-*.md"))), 2)
        self.assertTrue(any(p.read_text() == "edited after installation\\n"
                            for p in (codex / "skillbundle-backups").glob("AGENTS-*.md")))

    def test_user_agents_symlink_collision_preflight_blocks_bundle(self):
        outside = self.root / "outside-instructions.md"
        outside.write_text("do not change")
        codex = self.home / ".codex"
        codex.mkdir()
        (codex / "AGENTS.md").symlink_to(outside)
        before = snapshot(self.home)
        self.call("install", "engineering", "--user", success=False)
        self.assertEqual(snapshot(self.home), before)
        self.assertEqual(outside.read_text(), "do not change")

    def test_custom_codex_home_flag_and_relative_environment(self):
        self.env["CODEX_HOME"] = "environment codex"
        self.call("install", "all", "--user")
        self.assertTrue((self.root / "environment codex/agents/designer.toml").exists())
        self.assertTrue((self.root / "environment codex/agents/deck_visual_reviewer.toml").exists())
        self.assertFalse((self.home / ".codex").exists())
        self.call("uninstall", "all", "--user")
        self.call("install", "all", "--user", "--codex-home", "explicit codex")
        self.assertTrue((self.root / "explicit codex/agents/designer.toml").exists())
        self.assertTrue((self.root / "explicit codex/agents/deck_visual_reviewer.toml").exists())
        self.assertTrue((self.home / ".agents/skills/deck/SKILL.md").exists())

    def test_all_preflight_prevents_partial_install(self):
        unowned = self.project / ".agents/skills/deck/SKILL.md"
        unowned.parent.mkdir(parents=True)
        unowned.write_text("Unowned content")
        before = snapshot(self.root)
        result = self.project_call("install", success=False)
        self.assertIn("Preflight failed for deck", result.stderr)
        self.assertEqual(snapshot(self.root), before)

    def test_standalone_conflict_prevents_all_collection_writes(self):
        target = self.project / ".agents/skills/create-deviceshifu"
        target.mkdir(parents=True)
        (target / "SKILL.md").write_text("Unowned skill")
        before = snapshot(self.root)
        result = self.project_call("install", success=False)
        self.assertIn("Preflight failed for create-deviceshifu", result.stderr)
        self.assertEqual(snapshot(self.root), before)

    def test_update_requires_managed_state(self):
        before = snapshot(self.root)
        self.project_call("update", success=False)
        self.assertEqual(snapshot(self.root), before)

    def test_deck_local_edit_requires_backup_flag(self):
        self.project_call("install")
        target = self.project / ".agents/skills/deck/SKILL.md"
        target.write_text("My deck edit")
        before = snapshot(self.root)
        self.project_call("update", success=False)
        self.assertEqual(snapshot(self.root), before)
        self.project_call("update", "all", "--backup-modified")
        self.assertIn("name: deck", target.read_text())
        backups = (self.project / ".codex/deck-bundle/backups").glob("*/skills/deck/SKILL.md")
        self.assertTrue(any(p.read_text() == "My deck edit" for p in backups))

    def test_engineering_replacement_restores_original(self):
        target = self.project / ".agents/skills/investigate/SKILL.md"
        target.parent.mkdir(parents=True)
        target.write_text("My original skill")
        self.project_call("install", "engineering", success=False)
        self.assertEqual(target.read_text(), "My original skill")
        self.project_call("install", "engineering", "--replace")
        target.write_text("My managed edit")
        self.project_call("update", "engineering")
        backups = (self.project / ".codex/skillbundle-backups").rglob("SKILL.md")
        self.assertTrue(any(p.read_text() == "My managed edit" for p in backups))
        self.project_call("uninstall", "engineering")
        self.assertEqual(target.read_text(), "My original skill")

    def test_model_policy_relative_path_survives_update(self):
        policy = self.root / "my models.json"
        policy.write_text(json.dumps({"deck_visual_reviewer": {"model": "test-model", "model_reasoning_effort": "high"}}))
        self.project_call("install", "all", "--model-policy", policy.name)
        self.project_call("update")
        text = (self.project / ".codex/agents/deck_visual_reviewer.toml").read_text()
        self.assertIn('model = "test-model"', text)
        self.assertNotIn("test-model", (self.project / ".codex/agents/code_reviewer.toml").read_text())

    def test_original_manager_install_can_be_updated(self):
        for collection, flag in (("engineering", "--repo"), ("deck", "--project"), ("create-deviceshifu", "--project")):
            result = subprocess.run([sys.executable, str(ROOT / "bundles" / collection / "scripts/manage.py"),
                                     "install", flag, str(self.project)], env=self.env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.project_call("update")
        self.project_call("uninstall")

    def test_updates_deploy_changed_checkout_content(self):
        checkout = self.root / "real checkout copy"
        checkout.mkdir()
        shutil.copy2(ROOT / "skills", checkout / "skills")
        shutil.copytree(ROOT / "skillbundle", checkout / "skillbundle")
        shutil.copy2(ROOT / "bundles.json", checkout / "bundles.json")
        shutil.copytree(ROOT / "bundles", checkout / "bundles",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        self.command = checkout / "skills"
        self.project_call("install")
        for collection, skill, version in (("engineering", "investigate", "4.2.1"),
                                            ("deck", "deck", "1.0.1"),
                                            ("create-deviceshifu", "create-deviceshifu", "1.0.1")):
            source = checkout / "bundles" / collection
            (source / "VERSION").write_text(version + "\n")
            (source / "skills" / skill / "revision-note.md").write_text("New checkout content\n")
        before = snapshot(self.project)
        self.project_call("update", "all", "--dry-run")
        self.assertEqual(snapshot(self.project), before)
        self.project_call("update")
        for skill in ("investigate", "deck", "create-deviceshifu"):
            self.assertEqual((self.project / ".agents/skills" / skill / "revision-note.md").read_text(),
                             "New checkout content\n")
        status = self.project_call("status").stdout
        self.assertIn("4.2.1", status)
        self.assertIn("1.0.1", status)

    def test_symlinked_target_rejected_without_writing_through_it(self):
        other = self.root / "unrelated"
        other.mkdir()
        (self.project / ".agents").mkdir()
        (self.project / ".agents/skills").symlink_to(other, target_is_directory=True)
        self.project_call("install", success=False)
        self.assertEqual(list(other.iterdir()), [])

    def fake_checkout(self):
        checkout = self.root / "fixture checkout"
        checkout.mkdir()
        shutil.copy2(ROOT / "skills", checkout / "skills")
        shutil.copytree(ROOT / "skillbundle", checkout / "skillbundle")
        shutil.copy2(ROOT / "bundles.json", checkout / "bundles.json")
        for name in ("engineering", "deck", "create-deviceshifu"):
            bundle = checkout / "bundles" / name
            (bundle / "scripts").mkdir(parents=True)
            (bundle / "VERSION").write_text("0.0.0")
            (bundle / "scripts/manage.py").write_text(
                "import sys\nfrom pathlib import Path\n"
                "root = Path(__file__).resolve().parents[1]\n"
                "print('VISITED ' + root.name, flush=True)\n"
                "if '--dry-run' not in sys.argv:\n"
                "    if root.name == 'deck': sys.exit(7)\n"
                "    (root / 'applied').write_text('yes')\n"
            )
        self.command = checkout / "skills"
        return checkout

    def test_late_failure_reports_partial_completion(self):
        checkout = self.fake_checkout()
        result = self.project_call("install", success=False)
        self.assertTrue((checkout / "bundles/engineering/applied").exists())
        self.assertIn("Completed before failure: engineering", result.stderr)
        self.assertIn("remain applied", result.stderr)

    def test_status_visits_remaining_collections_after_failure(self):
        checkout = self.fake_checkout()
        manager = checkout / "bundles/engineering/scripts/manage.py"
        manager.write_text("print('VISITED engineering')\nraise SystemExit(3)\n")
        result = self.project_call("status", success=False)
        self.assertIn("VISITED engineering", result.stdout)
        self.assertIn("VISITED deck", result.stdout)
        self.assertIn("VISITED create-deviceshifu", result.stdout)
        self.assertIn("Status failed for: engineering, deck", result.stderr)

    def test_registry_rejects_missing_or_escaping_paths(self):
        checkout = self.fake_checkout()
        for path in ("../outside", "/absolute/path", "bundles/missing"):
            (checkout / "bundles.json").write_text(json.dumps({"engineering": {
                "path": path, "adapter": "engineering", "description": "test"}}))
            self.call("list", success=False)
        (checkout / "bundles.json").write_text(json.dumps({"engineering": {
            "path": "bundles/engineering", "adapter": [], "description": "test"}}))
        result = self.call("list", success=False)
        self.assertIn("Unsupported manager adapter", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
