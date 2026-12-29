"""Exercise personal setup, MCP link migration/recovery, and portable exports in isolated fixtures."""

import argparse
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import configure_copilot as setup
import configure_copilot_skills as skills
import git_clones
from portable_config import check_portable, merge_settings
import publish_copilot_settings as publisher


@unittest.skipIf(os.name == "nt", "POSIX shell launcher")
class SetupLauncherTests(unittest.TestCase):
    directory = Path(setup.__file__).parent

    def test_execution_preserves_help_and_argument_error_status(self):
        for shell in ("sh", "bash", "zsh"):
            executable = shutil.which(shell)
            if not executable:
                continue
            for argument, status in (("--help", 0), ("--Apply", 2)):
                with self.subTest(shell=shell, argument=argument):
                    result = subprocess.run(
                        [executable, "./configure-copilot.sh", argument],
                        cwd=self.directory, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, status, result.stderr)
                    if status:
                        self.assertIn("unrecognized arguments: --Apply", result.stderr)
                    else:
                        self.assertIn("--apply", result.stdout)

    def test_sourcing_rejects_setup_without_replacing_shell_or_changing_options(self):
        for shell in ("bash", "zsh"):
            executable = shutil.which(shell)
            if not executable:
                continue
            for source in (".", "source"):
                for argument in ("--help", "--Apply"):
                    with self.subTest(shell=shell, source=source, argument=argument):
                        result = subprocess.run(
                            [executable, "-f", "-c",
                             f'before=$-; {source} ./configure-copilot.sh {argument}; '
                             'source_status=$?; printf "alive:%s:%s:%s\\n" "$source_status" "$before" "$-"'],
                            cwd=self.directory, capture_output=True, text=True,
                        )
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertIn("Run this script with sh", result.stderr)
                        self.assertNotIn("usage:", result.stdout + result.stderr)
                        marker, status, before, after = result.stdout.strip().split(":")
                        self.assertEqual((marker, status), ("alive", "1"))
                        self.assertEqual(before, after)


class PersonalSetupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="personal setup ")
        self.base = Path(self.temporary.name).resolve()
        self.repos = self.base / "repos"
        self.root = self.repos / "my-skills"
        self.home = self.base / "copilot home"
        self.home.mkdir()
        (self.root / "config").mkdir(parents=True)
        (self.root / "instructions").mkdir()
        (self.root / "copilot-instructions.md").write_text("# Personal instructions\n")
        (self.root / "instructions" / "sample.instructions.md").write_text("---\napplyTo: '**'\n---\nSample.\n")
        shutil.copyfile(Path(skills.__file__).parents[1] / "config" / "skills.shared.json",
                        self.root / "config" / "skills.shared.json")
        for name in skills.PERSONAL_SKILLS:
            directory = self.root / "skills" / name
            directory.mkdir(parents=True)
            (directory / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Synthetic skill.\n---\n")
        self.shared = {"allowedUrls": ["https://example.org"], "logLevel": "default"}
        for name, value in (("settings.shared.json", self.shared), ("plugins.shared.json", {"plugins": []}),
                            ("mcp-config.json", {"mcpServers": {}})):
            skills.write_json_atomic(self.root / "config" / name, value)
        self.args = argparse.Namespace(repos_root=self.repos, knowledge_root=None)
        self.skill_bridge = setup.skill_command
        self.patches = [
            mock.patch.object(setup, "ROOT", self.root),
            mock.patch.dict(os.environ, {"COPILOT_HOME": str(self.home)}),
            mock.patch.object(setup, "plugin_inventory", return_value={}),
            mock.patch.object(setup, "skill_command"),
            mock.patch.object(skills, "list_skills", side_effect=self.inventory),
        ]
        self.started = [patch.start() for patch in self.patches]
        self.addCleanup(lambda: [patch.stop() for patch in reversed(self.patches)])
        self.addCleanup(self.temporary.cleanup)
        # Keep the actual Windows link helper available to native fixture tests.
        (self.root / "setup").mkdir()
        shutil.copyfile(Path(setup.__file__).parent / "link-copilot-path.ps1",
                        self.root / "setup" / "link-copilot-path.ps1")

    def inventory(self):
        return [{"name": name, "path": str(self.root / "skills" / name),
                 "source": "custom", "enabled": True} for name in skills.PERSONAL_SKILLS]

    def test_preview_and_verify_do_not_refresh_or_apply(self):
        before = sorted(str(path.relative_to(self.base)) for path in self.base.rglob("*"))
        with mock.patch.object(setup, "report_sources"), mock.patch.object(setup, "refresh_clones") as refresh, \
                mock.patch.object(setup, "apply") as apply:
            self.assertEqual(setup.main(["--repos-root", str(self.repos)]), 0)
            self.assertEqual(setup.main(["--repos-root", str(self.repos), "--verify"]), 1)
        refresh.assert_not_called()
        apply.assert_not_called()
        self.assertEqual(before, sorted(str(path.relative_to(self.base)) for path in self.base.rglob("*")))

    def test_macos_runtime_stays_outside_onedrive_without_knowledge_folder(self):
        home = self.base / "Library" / "CloudStorage" / "OneDrive-Microsoft" / "runtime"
        with mock.patch.object(setup, "WINDOWS", False), mock.patch.object(Path, "home", return_value=self.base):
            with self.assertRaisesRegex(skills.SetupError, "outside Git and OneDrive"):
                setup.require_local_home(home, None)

    def test_apply_installs_instructions_locally_and_preserves_additions(self):
        skills.write_json_atomic(self.home / "settings.json", {
            "allowedUrls": ["https://local.example"], "localPreference": True,
        })
        legacy = self.base / "legacy instructions"
        legacy.mkdir()
        setup.create_link(self.home / "instructions", legacy)
        setup.apply(self.root, self.args, self.shared, [])
        self.assertEqual(self.started[3].call_args_list, [
            mock.call(self.args, self.root, "apply"), mock.call(self.args, self.root, "verify"),
        ])
        self.assertTrue(setup.same_file(self.home / "instructions", self.root / "instructions"))
        self.assertTrue(legacy.exists())
        self.assertFalse((self.base / ".claude").exists())
        settings = skills.read_json(self.home / "settings.json")
        self.assertTrue(settings["localPreference"])
        self.assertIn("https://local.example", settings["allowedUrls"])
        self.assertTrue(setup.same_file(self.home / "mcp-config.json", self.root / "config" / "mcp-config.json"))
        state = skills.read_json(self.home / setup.STATE_NAME)
        setup.apply(self.root, self.args, self.shared, [])
        self.assertEqual(state["links"], skills.read_json(self.home / setup.STATE_NAME)["links"])
        setup.rollback(self.home)
        self.assertTrue(setup.same_file(self.home / "instructions", legacy))
        self.assertTrue(skills.read_json(self.home / "settings.json")["localPreference"])
        self.assertEqual(skills.read_json(self.home / "settings.json")["allowedUrls"], ["https://local.example"])
        self.assertFalse((self.home / "mcp-config.json").exists())
        self.assertTrue((self.root / "config" / "mcp-config.json").exists())
        setup.rollback(self.home)

    def test_failure_keeps_recovery_and_rejects_retry(self):
        with mock.patch.object(setup, "create_link", side_effect=skills.SetupError("Synthetic link failure")):
            with self.assertRaises(skills.SetupError):
                setup.apply(self.root, self.args, self.shared, [])
        original = (self.home / setup.STATE_NAME).read_bytes()
        with self.assertRaisesRegex(skills.SetupError, "unfinished"):
            setup.apply(self.root, self.args, self.shared, [])
        self.assertEqual((self.home / setup.STATE_NAME).read_bytes(), original)
        setup.rollback(self.home)

    def test_settings_rollback_preserves_new_local_additions(self):
        self.shared["extraKnownMarketplaces"] = {"managed": {"source": "github"}}
        skills.write_json_atomic(self.home / "settings.json", {
            "extraKnownMarketplaces": {"local": {"source": "local"}}, "logLevel": "debug",
        })
        setup.apply(self.root, self.args, self.shared, [])
        settings = skills.read_json(self.home / "settings.json")
        settings["allowedUrls"].append("https://new-local.example")
        settings["newLocalPreference"] = True
        skills.write_json_atomic(self.home / "settings.json", settings)
        setup.rollback(self.home)
        restored = skills.read_json(self.home / "settings.json")
        self.assertTrue(restored["newLocalPreference"])
        self.assertEqual(restored["logLevel"], "debug")
        self.assertEqual(restored["allowedUrls"], ["https://new-local.example"])
        self.assertNotIn("managed", restored["extraKnownMarketplaces"])
        self.assertIn("local", restored["extraKnownMarketplaces"])

    def test_mcp_link_backs_up_matching_local_file_and_restores_original_bytes(self):
        source = self.root / "config" / "mcp-config.json"
        desired = {"mcpServers": {"managed": {"type": "http", "url": "https://managed.example"}}}
        skills.write_json_atomic(source, desired)
        destination = self.home / "mcp-config.json"
        destination.write_text(json.dumps(desired), encoding="utf-8-sig")
        original = destination.read_bytes()
        setup.apply(self.root, self.args, self.shared, [])
        self.assertTrue(setup.same_file(destination, source))
        setup.rollback(self.home)
        self.assertFalse(setup.is_link(destination))
        self.assertEqual(destination.read_bytes(), original)
        self.assertEqual(skills.read_json(source), desired)

    def test_mcp_conflicts_stop_before_configuration_mutations(self):
        managed = {"type": "http", "url": "https://managed.example"}
        skills.write_json_atomic(self.root / "config" / "mcp-config.json", {
            "mcpServers": {"managed": managed},
        })
        for local in (
            {"mcpServers": {"local": managed}},
            {"mcpServers": {"managed": {"type": "http", "url": "https://different.example"}}},
            {"mcpServers": {"managed": None}},
            {"mcpServers": {}, "unknown": True},
        ):
            with self.subTest(local=local):
                skills.write_json_atomic(self.home / "mcp-config.json", local)
                before = {path.name: path.read_bytes() for path in self.home.iterdir()}
                with self.assertRaisesRegex(skills.SetupError, "manual review"):
                    setup.apply(self.root, self.args, self.shared, [])
                self.assertEqual(before, {path.name: path.read_bytes() for path in self.home.iterdir()})

    def test_mcp_preview_reports_link_and_blocks_local_only_definitions(self):
        with mock.patch.object(setup, "report_sources"), redirect_stdout(io.StringIO()) as output:
            self.assertEqual(setup.main(["--repos-root", str(self.repos)]), 0)
        self.assertIn(f"MCP link: {self.home / 'mcp-config.json'}", output.getvalue())
        destination = self.home / "mcp-config.json"
        skills.write_json_atomic(destination, {
            "mcpServers": {"local": {"type": "http", "url": "https://local.example"}},
        })
        original = destination.read_bytes()
        with mock.patch.object(setup, "report_sources"):
            self.assertEqual(setup.main(["--repos-root", str(self.repos)]), 1)
        self.assertEqual(destination.read_bytes(), original)
        self.assertFalse((self.home / setup.STATE_NAME).exists())

    def test_mcp_local_replacement_blocks_apply_and_rollback_without_losing_edits(self):
        source = self.root / "config" / "mcp-config.json"
        original = source.read_bytes()
        setup.apply(self.root, self.args, self.shared, [])
        destination = self.home / "mcp-config.json"
        local = {"mcpServers": {"local": {"type": "http", "url": "https://local.example"}}}
        skills.write_json_atomic(destination, local)
        with self.assertRaisesRegex(skills.SetupError, "MCP link was changed locally"):
            setup.apply(self.root, self.args, self.shared, [])
        with self.assertRaisesRegex(skills.SetupError, "Refusing to replace a changed path"):
            setup.rollback(self.home)
        self.assertEqual(skills.read_json(destination), local)
        self.assertEqual(source.read_bytes(), original)

    def test_mcp_migrates_legacy_managed_values_and_preserves_rollback(self):
        source = self.root / "config" / "mcp-config.json"
        desired = {"type": "http", "url": "https://managed.example"}
        applied = {"type": "http", "url": "https://old-managed.example"}
        previous = {"type": "http", "url": "https://previous.example"}
        skills.write_json_atomic(source, {"mcpServers": {"managed": desired}})
        destination = self.home / "mcp-config.json"
        skills.write_json_atomic(destination, {"mcpServers": {"managed": applied}})
        skills.write_json_atomic(self.home / setup.STATE_NAME, {
            "home": str(self.home), "status": "applied", "links": {}, "settings": None,
            "mcp": {"managed": {"present": True, "previous": previous, "applied": applied}},
        })
        setup.apply(self.root, self.args, self.shared, [])
        self.assertTrue(setup.same_file(destination, source))
        setup.apply(self.root, self.args, self.shared, [])
        setup.rollback(self.home)
        self.assertEqual(skills.read_json(destination), {"mcpServers": {"managed": previous}})
        self.assertEqual(skills.read_json(source), {"mcpServers": {"managed": desired}})

    def test_mcp_link_failure_restores_backed_up_file_on_rollback(self):
        destination = self.home / "mcp-config.json"
        original = '{"mcpServers": {}}\n'
        destination.write_text(original)
        create = setup.create_link

        def fail_mcp_link(path, target):
            if path == destination:
                raise skills.SetupError("Synthetic MCP link failure")
            return create(path, target)

        with mock.patch.object(setup, "create_link", side_effect=fail_mcp_link):
            with self.assertRaisesRegex(skills.SetupError, "Synthetic MCP link failure"):
                setup.apply(self.root, self.args, self.shared, [])
        setup.rollback(self.home)
        self.assertEqual(destination.read_text(), original)

    def test_mcp_verification_rejects_an_ordinary_copy(self):
        setup.apply(self.root, self.args, self.shared, [])
        destination = self.home / "mcp-config.json"
        destination.unlink()
        shutil.copyfile(self.root / "config" / "mcp-config.json", destination)
        with self.assertRaisesRegex(skills.SetupError, "not linked to the Git source"):
            setup.verify(self.root, self.args, self.shared, [])

    def test_mcp_hard_link_refreshes_after_git_replaces_source(self):
        source = self.root / "config" / "mcp-config.json"
        destination = self.home / "mcp-config.json"
        state = {"home": str(self.home), "status": "applied", "links": {}, "settings": None}
        with mock.patch.object(setup, "create_link", side_effect=lambda path, target: os.link(target, path)):
            setup.mcp_apply(self.root, self.home, state)
            replacement = self.base / "replacement.json"
            replacement.write_text('{"mcpServers": {"new": {"type": "http", "url": "https://new.example"}}}')
            replacement.replace(source)
            self.assertFalse(setup.same_file(destination, source))
            setup.mcp_apply(self.root, self.home, state)
        self.assertTrue(setup.same_file(destination, source))
        setup.rollback(self.home)
        self.assertFalse(destination.exists())
        self.assertTrue(source.exists())

    def test_apply_preserves_explicit_repository_mcp_link(self):
        source = self.root / "config" / "mcp-config.json"
        skills.write_json_atomic(source, {
            "mcpServers": {"managed": {"type": "stdio", "command": "example-mcp", "args": ["serve"]}},
        })
        destination = self.home / "mcp-config.json"
        setup.create_link(destination, source)
        original = source.read_bytes()
        setup.apply(self.root, self.args, self.shared, [])
        setup.apply(self.root, self.args, self.shared, [])
        self.assertTrue(setup.same_file(destination, source))
        self.assertEqual(source.read_bytes(), original)
        setup.rollback(self.home)
        self.assertTrue(setup.same_file(destination, source))
        self.assertEqual(source.read_bytes(), original)

    def test_mcp_rollback_refuses_to_write_through_repository_link(self):
        source = self.root / "config" / "mcp-config.json"
        skills.write_json_atomic(source, {
            "mcpServers": {"managed": {"type": "http", "url": "https://managed.example"}},
        })
        destination = self.home / "mcp-config.json"
        setup.create_link(destination, source)
        applied = skills.read_json(source)["mcpServers"]["managed"]
        skills.write_json_atomic(self.home / setup.STATE_NAME, {
            "home": str(self.home), "status": "applied", "links": {}, "settings": None,
            "mcp": {"managed": {"present": False, "previous": None, "applied": applied}},
        })
        original = source.read_bytes()
        with self.assertRaisesRegex(skills.SetupError, "MCP configuration is linked"):
            setup.rollback(self.home)
        self.assertEqual(source.read_bytes(), original)
        self.assertTrue(setup.same_file(destination, source))

    def test_changed_managed_value_stops_and_allows_rollback_retry(self):
        setup.apply(self.root, self.args, self.shared, [])
        settings = skills.read_json(self.home / "settings.json")
        settings["logLevel"] = "trace"
        skills.write_json_atomic(self.home / "settings.json", settings)
        with self.assertRaisesRegex(skills.SetupError, "changed locally"):
            setup.rollback(self.home)
        settings["logLevel"] = "default"
        skills.write_json_atomic(self.home / "settings.json", settings)
        setup.rollback(self.home)
        self.assertEqual(skills.read_json(self.home / setup.STATE_NAME)["status"], "rolled_back")

    def test_unrelated_hook_is_not_overwritten(self):
        (self.home / "hooks").mkdir()
        hook = {"version": 1, "hooks": {"sessionStart": [{"type": "prompt", "prompt": "Keep this custom hook."}]}}
        skills.write_json_atomic(self.home / "hooks" / "session-workspace.json", hook)
        knowledge = self.base / "knowledge"
        knowledge.mkdir()
        self.args.knowledge_root = knowledge
        with self.assertRaisesRegex(skills.SetupError, "unrelated"):
            setup.apply(self.root, self.args, self.shared, [])
        self.assertEqual(skills.read_json(self.home / "hooks" / "session-workspace.json"), hook)
        setup.rollback(self.home)

    def test_bom_legacy_hook_migrates_without_changing_source(self):
        legacy = self.base / "legacy hooks"
        legacy.mkdir()
        knowledge = self.base / "knowledge"
        knowledge.mkdir()
        self.args.knowledge_root = knowledge
        hook = {"version": 1, "hooks": {"sessionStart": [{"type": "prompt", "prompt": f"/add-dir {knowledge}"}]}}
        source = legacy / "session-workspace.json"
        source.write_text(json.dumps(hook), encoding="utf-8-sig")
        original = source.read_bytes()
        setup.create_link(self.home / "hooks", legacy)
        setup.apply(self.root, self.args, self.shared, [])
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(skills.read_json(self.home / "hooks" / source.name), hook)
        setup.rollback(self.home)
        self.assertTrue(setup.same_file(self.home / "hooks", legacy))

    def test_synchronized_runtime_root_is_rejected_before_mutation(self):
        with self.assertRaisesRegex(skills.SetupError, "outside Git and OneDrive"):
            setup.require_local_home(self.root / "runtime", None)
        with self.assertRaisesRegex(skills.SetupError, "outside Git and OneDrive"):
            setup.require_local_home(self.base / "knowledge" / "runtime", self.base / "knowledge")

    def test_apply_blocks_unfinished_state_before_git_update(self):
        skills.write_json_atomic(self.home / setup.STATE_NAME, {"status": "failed"})
        with mock.patch.object(setup, "refresh_clones") as refresh:
            self.assertEqual(setup.main(["--repos-root", str(self.repos), "--apply"]), 1)
        refresh.assert_not_called()

    def test_apply_restarts_after_updating_personal_code(self):
        with mock.patch.object(setup, "refresh_clones", return_value=True), \
                mock.patch.object(setup.subprocess, "call", return_value=0) as restart, \
                mock.patch.object(setup, "apply") as apply:
            self.assertEqual(setup.main(["--repos-root", str(self.repos), "--apply"]), 0)
        self.assertIn("--restarted", restart.call_args.args[0])
        apply.assert_not_called()

    def test_dirty_clone_explains_no_changes_and_suggests_local_skills_install(self):
        for windows, flag, command in (
            (True, ["--skills-only"], r"setup\configure-copilot-skills.ps1 -Apply"),
            (False, ["--skills-only"], "sh setup/configure-copilot-skills.sh --apply"),
            (True, [], None),
        ):
            with self.subTest(windows=windows, flags=flag), \
                    mock.patch.object(setup, "WINDOWS", windows), \
                    mock.patch.object(setup, "refresh_clones", side_effect=git_clones.DirtyCloneError(
                        f"Uncommitted changes in {self.root}"
                    )), mock.patch.object(setup, "apply") as apply, \
                    mock.patch("sys.stderr", new_callable=io.StringIO) as error:
                self.assertEqual(setup.main(["--apply", *flag]), 1)
                apply.assert_not_called()
                self.started[3].assert_not_called()
                message = error.getvalue()
                self.assertIn(str(self.root), message)
                self.assertIn("before updating Git or changing Copilot settings", message)
                self.assertIn("git status", message)
                if command:
                    self.assertIn(command, message)
                else:
                    self.assertNotIn("configure-copilot-skills", message)

    def test_windows_skill_bridge_uses_apply_not_wrapper_alias(self):
        with mock.patch.object(setup, "WINDOWS", True), \
                mock.patch.object(setup, "command", return_value="") as command:
            self.skill_bridge(self.args, self.root, "apply")
        self.assertIn("-Apply", command.call_args.args[0])
        self.assertNotIn("-ApplySkills", command.call_args.args[0])

    def test_correct_hard_link_is_not_recreated(self):
        source = self.base / "source.md"
        source.write_text("Synthetic instructions.")
        path = self.home / "copilot-instructions.md"
        os.link(source, path)
        state = {"home": str(self.home), "links": {}}
        with mock.patch.object(setup, "create_link") as create:
            setup.install_link(path, source, state)
        create.assert_not_called()
        self.assertFalse(state["links"])

    def test_tracked_hard_link_refresh_preserves_local_edits(self):
        source = self.root / "copilot-instructions.md"
        path = self.home / source.name
        state = {"home": str(self.home), "links": {}}
        with mock.patch.object(setup, "create_link", side_effect=lambda path, target: os.link(target, path)):
            setup.install_link(path, source, state)
            replacement = self.base / "replacement.md"
            replacement.write_text("Updated Git instructions.")
            replacement.replace(source)
            setup.install_link(path, source, state)
            self.assertTrue(setup.same_file(path, source))
            replacement.write_text("Local instruction edits.")
            replacement.replace(path)
            with self.assertRaisesRegex(skills.SetupError, "changed locally"):
                setup.install_link(path, source, state)
            self.assertEqual(path.read_text(), "Local instruction edits.")

    def test_rollback_accepts_unchanged_hard_link_after_source_replacement(self):
        source = self.root / "copilot-instructions.md"
        path = self.home / source.name
        state = {"home": str(self.home), "links": {}, "settings": None, "status": "applied"}
        with mock.patch.object(setup, "create_link", side_effect=lambda path, target: os.link(target, path)):
            setup.install_link(path, source, state)
        replacement = self.base / "replacement.md"
        replacement.write_text("Updated Git instructions.")
        replacement.replace(source)
        setup.rollback(self.home)
        self.assertFalse(path.exists())
        self.assertTrue(source.exists())

    def test_interrupted_hard_link_refresh_keeps_previous_recovery_digest(self):
        source = self.root / "copilot-instructions.md"
        path = self.home / source.name
        state = {"home": str(self.home), "links": {}, "settings": None, "status": "applied"}
        with mock.patch.object(setup, "create_link", side_effect=lambda path, target: os.link(target, path)):
            setup.install_link(path, source, state)
        replacement = self.base / "replacement.md"
        replacement.write_text("Updated Git instructions.")
        replacement.replace(source)
        with mock.patch.object(Path, "unlink", side_effect=OSError("Synthetic unlink failure")):
            with self.assertRaises(OSError):
                setup.install_link(path, source, state)
        setup.rollback(self.home)
        self.assertFalse(path.exists())
        self.assertTrue(source.exists())

    def test_worktree_application_is_rejected(self):
        with mock.patch.object(setup, "ROOT", self.base / "worktree"), \
                mock.patch.object(skills, "load_manifest", return_value=[]), \
                mock.patch.object(setup, "refresh_clones") as refresh:
            self.assertEqual(setup.main(["--repos-root", str(self.repos), "--apply"]), 1)
        refresh.assert_not_called()

    def test_default_manifest_reports_only_the_personal_clone(self):
        with mock.patch.object(setup, "git", return_value="revision") as git, redirect_stdout(io.StringIO()):
            setup.report_sources(skills.load_manifest(self.root / "config" / "skills.shared.json"), self.repos)
        git.assert_called_once_with(self.root, "rev-parse", "HEAD")

    def test_stale_collection_warning_is_read_only(self):
        personal = (self.root / "skills").resolve()
        skills.write_json_atomic(self.home / "settings.json", {"skillDirectories": [str(personal)]})
        original = (self.home / "settings.json").read_bytes()
        manifest = self.root / "config" / "skills.shared.json"
        document = skills.read_json(manifest)
        document["collections"][0]["enabled"] = False
        skills.write_json_atomic(manifest, document)
        with redirect_stdout(io.StringIO()) as output:
            setup.report_sources(skills.load_manifest(manifest), self.repos)
        self.assertIn("personal remains registered", output.getvalue())
        self.assertEqual((self.home / "settings.json").read_bytes(), original)

    def test_skills_only_verification_uses_shared_verifier_without_refreshing(self):
        with mock.patch.object(setup, "report_sources"), mock.patch.object(setup, "refresh_clones") as refresh:
            self.assertEqual(setup.main(["--skills-only", "--verify"]), 0)
        refresh.assert_not_called()
        args, root, action = self.started[3].call_args.args
        self.assertEqual(args.repos_root, self.root.parent)
        self.assertEqual(root, self.root)
        self.assertEqual(action, "verify")

class ConsoleOutputTests(unittest.TestCase):
    def test_color_is_only_used_for_supported_interactive_output(self):
        for tty, no_color, term in ((True, False, "xterm"), (False, False, "xterm"),
                                    (True, True, "xterm"), (True, False, "dumb")):
            with self.subTest(tty=tty, no_color=no_color, term=term):
                output = io.StringIO()
                environment = {"TERM": term}
                if no_color:
                    environment["NO_COLOR"] = ""
                with mock.patch.object(output, "isatty", return_value=tty), \
                        mock.patch.dict(os.environ, environment, clear=True), redirect_stdout(output):
                    skills.console("Ready", color="32")
                expected = "\033[32mReady\033[0m\n" if tty and not no_color and term != "dumb" else "Ready\n"
                self.assertEqual(output.getvalue(), expected)


class PortableExportTests(unittest.TestCase):
    def test_export_preview_does_not_write_manifests(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            skills.write_json_atomic(path, {"logLevel": "default"})
            result = subprocess.CompletedProcess([], 0, "[]", "")
            with mock.patch.object(publisher.subprocess, "run", return_value=result), \
                    mock.patch.object(skills, "write_json_atomic") as write:
                self.assertEqual(publisher.main(["--settings-path", str(path)]), 0)
            write.assert_not_called()

    def test_export_keeps_only_approved_fields_and_marketplace_sources(self):
        settings, plugins = publisher.export({
            "logLevel": "default", "skillDirectories": ["machine-only"],
            "announcement": "local", "allowedUrls": ["https://example.org"],
        }, [{"name": "sample", "source": "installed", "marketplace": "examples", "enabled": False},
            {"name": "direct", "source": "installed", "enabled": True}])
        self.assertNotIn("skillDirectories", settings)
        self.assertNotIn("announcement", settings)
        self.assertEqual(plugins, {"plugins": [{"source": "sample@examples", "enabled": False}]})

    def test_authentication_fields_and_absolute_paths_are_rejected(self):
        for document in ({"Authorization": "[redacted]"}, {"source": "C:\\machine-only"},
                         {"url": "https://example.org?value=unreviewed"}):
            with self.subTest(document=document), self.assertRaises(skills.SetupError):
                check_portable(document)

    def test_merge_preserves_unrelated_settings_and_marketplaces(self):
        result = merge_settings({"unknown": True, "extraKnownMarketplaces": {"local": {"source": "local"}}},
                                {"extraKnownMarketplaces": {"managed": {"source": "github"}}})
        self.assertTrue(result["unknown"])
        self.assertIn("local", result["extraKnownMarketplaces"])


class CloneRefreshTests(unittest.TestCase):
    def test_personal_clone_requires_this_github_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".git").mkdir()
            for origin in (
                "https://github.com/janabueno/my-skills.git",
                "git@github.com:janabueno/my-skills.git",
            ):
                with self.subTest(origin=origin):
                    responses = [str(root), "", "main", origin, "commit"]
                    with mock.patch.object(git_clones, "git", side_effect=responses):
                        self.assertEqual(
                            git_clones.inspect_clone(root, "my-skills"),
                            "commit",
                        )

            responses = [
                str(root), "", "main",
                "https://github.com/someone-else/my-skills.git",
            ]
            with mock.patch.object(git_clones, "git", side_effect=responses):
                with self.assertRaisesRegex(git_clones.SetupError, "Unexpected personal repository identity"):
                    git_clones.inspect_clone(root, "my-skills")

    def test_dirty_worktree_and_unexpected_origins_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(skills.SetupError, "primary clone"):
                git_clones.inspect_clone(root, "my-skills")
            (root / ".git").mkdir()
            responses = [str(root), " M changed"]
            with mock.patch.object(git_clones, "git", side_effect=responses):
                with self.assertRaisesRegex(git_clones.DirtyCloneError, "Uncommitted changes"):
                    git_clones.inspect_clone(root, "my-skills")
            responses = [str(root), "", "feature"]
            with mock.patch.object(git_clones, "git", side_effect=responses):
                with self.assertRaisesRegex(skills.SetupError, "unexpected branch"):
                    git_clones.inspect_clone(root, "my-skills")
            for origin in ("https://github.com/other/wrong.git", "git@git.example.org:janabueno/my-skills.git"):
                with self.subTest(origin=origin):
                    responses = [str(root), "", "main", origin]
                    with mock.patch.object(git_clones, "git", side_effect=responses):
                        with self.assertRaisesRegex(skills.SetupError, "does not match"):
                            git_clones.inspect_clone(root, "my-skills")

    def test_divergence_is_rejected_without_merge(self):
        with mock.patch.object(git_clones, "inspect_clone", return_value="before"), \
                mock.patch.object(git_clones, "git", side_effect=["", "1 1"]) as git:
            with self.assertRaisesRegex(skills.SetupError, "divergent"):
                git_clones.refresh_clones([{"repository": "my-skills"}], Path("repos"))
        self.assertFalse(any("merge" in call.args for call in git.call_args_list))

    def test_real_clean_fast_forward_with_local_remote(self):
        with tempfile.TemporaryDirectory(prefix="clone refresh ") as directory:
            root = Path(directory)
            remote = root / "remote.git"
            seed = root / "seed"
            clone = root / "repos" / "my-skills"
            def run(*args):
                subprocess.run(["git", "-c", f"core.hooksPath={root / 'no-hooks'}",
                                "-c", "commit.gpgsign=false", *map(str, args)], check=True, capture_output=True)
            run("init", "--bare", remote)
            run("init", "-b", "main", seed)
            run("-C", seed, "config", "user.name", "Fixture")
            run("-C", seed, "config", "user.email", "fixture@example.invalid")
            (seed / "sample").write_text("first")
            run("-C", seed, "add", "sample")
            run("-C", seed, "commit", "-m", "First fixture")
            run("-C", seed, "remote", "add", "origin", remote)
            run("-C", seed, "push", "origin", "main")
            run("clone", "--branch", "main", remote, clone)
            before = git_clones.git(clone, "rev-parse", "HEAD")
            (seed / "sample").write_text("second")
            run("-C", seed, "commit", "-am", "Second fixture")
            run("-C", seed, "push", "origin", "main")
            with mock.patch.object(git_clones, "inspect_clone", return_value=before):
                self.assertTrue(git_clones.refresh_clones([{"repository": "my-skills"}], root / "repos"))
            self.assertEqual((clone / "sample").read_text(), "second")


if __name__ == "__main__":
    unittest.main()
