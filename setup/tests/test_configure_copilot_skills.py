"""Test skill setup and recovery with isolated files, mocks, and a fake CLI."""

import importlib.util
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock


SETUP = Path(__file__).resolve().parents[1]
SHELL_SCRIPT = SETUP / "configure-copilot-skills.sh"
POWERSHELL_SCRIPT = SETUP / "configure-copilot-skills.ps1"
FAKE_COPILOT = Path(__file__).with_name("fake_copilot.py")
PERSONAL = [
    "eli5-first",
    "email-to-ado",
    "human-facing-document-reviewer",
    "mcp-authentication-troubleshooter",
    "repository-document-reviewer",
    "session-closeout",
    "session-finder",
]

SPEC = importlib.util.spec_from_file_location("configure_copilot_skills", SETUP / "configure_copilot_skills.py")
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


class CopilotRecoveryTests(unittest.TestCase):
    def test_apply_hint_is_only_shown_in_preview(self):
        plan = {"manifest": "synthetic manifest", "desired": {}, "legacy": None, "requested_enabled": {}}
        for arguments in ([], ["--apply"]):
            with self.subTest(arguments=arguments):
                output = io.StringIO()
                with mock.patch.object(HELPER, "preflight", return_value=plan), \
                        mock.patch.object(HELPER, "apply"), redirect_stdout(output):
                    self.assertEqual(HELPER.main(arguments), 0)
                self.assertEqual("pass --apply" in output.getvalue(), not arguments)
                self.assertIn("\nSkills\n", output.getvalue())

    def test_apply_preserves_unfinished_recovery_state(self):
        for status in ("applying", "rollback_incomplete"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                home = Path(directory)
                state_path = home / HELPER.STATE_NAME
                HELPER.write_json_atomic(state_path, {
                    "status": status,
                    "legacy": {"path": "original link", "target": "original target"},
                    "added_directories": ["original collection"],
                    "previous_enablement": {"existing-skill": False},
                })
                original = state_path.read_bytes()
                with mock.patch.object(HELPER, "invoke_copilot") as invoke:
                    with self.assertRaisesRegex(HELPER.SetupError, "Run --rollback"):
                        HELPER.apply({"copilot_home": str(home)})
                invoke.assert_not_called()
                self.assertEqual(state_path.read_bytes(), original)

    def test_rerun_persists_merged_recovery_before_registration(self):
        with tempfile.TemporaryDirectory(prefix="skill recovery test ") as directory:
            home = Path(directory).resolve()
            old = home / "original skills"
            new = home / "additional skills"
            state_path = home / HELPER.STATE_NAME
            HELPER.write_json_atomic(state_path, {
                "schema_version": 1,
                "status": "applied",
                "copilot_home": str(home),
                "legacy": None,
                "added_directories": [str(old)],
                "previous_enablement": {"existing-skill": False},
            })
            plan = {
                "copilot_home": str(home),
                "desired": {"additional": new},
                "registered": {old},
                "legacy": None,
                "requested_enabled": {},
            }

            saved_states = []

            def interrupt_registration(arguments):
                saved_states.append(HELPER.read_json(state_path))
                raise KeyboardInterrupt

            with mock.patch.object(HELPER, "invoke_copilot", side_effect=interrupt_registration) as invoke:
                with self.assertRaises(KeyboardInterrupt):
                    HELPER.apply(plan)
            invoke.assert_called_once_with(["skill", "add", str(new)])
            state = saved_states[0]
            self.assertEqual(state["status"], "applying")
            self.assertEqual(set(state["added_directories"]), {str(old), str(new)})
            self.assertEqual(state["previous_enablement"], {"existing-skill": False})

            with mock.patch.object(HELPER, "registered_directories", return_value={old, new}), \
                    mock.patch.object(HELPER, "invoke_copilot") as invoke:
                HELPER.rollback_state(HELPER.read_json(state_path))
            invoke.assert_has_calls([
                mock.call(["skill", "remove", str(path)])
                for path in sorted([old, new], key=str)
            ])
            self.assertIn(mock.call(["skill", "disable", "existing-skill"]), invoke.call_args_list)

    def test_rollback_accepts_legacy_windows_state_key(self):
        with tempfile.TemporaryDirectory(prefix="skill recovery test ") as directory:
            home = Path(directory).resolve()
            state = {
                "copilotHome": str(home),
                "added_directories": [str(home / "managed")],
                "previous_enablement": {"existing-skill": False},
                "legacy": None,
            }
            with mock.patch.object(HELPER, "registered_directories", return_value={home / "managed"}), \
                    mock.patch.object(HELPER, "invoke_copilot") as invoke:
                HELPER.rollback_state(state)
            invoke.assert_has_calls([
                mock.call(["skill", "remove", str(home / "managed")]),
                mock.call(["skill", "disable", "existing-skill"]),
            ])

    def test_inspect_legacy_link_accepts_windows_junction(self):
        link = Path(r"C:\fixture\skills")
        target = Path(r"C:\fixture\onedrive-skills")
        with mock.patch.object(HELPER.os.path, "lexists", return_value=True), \
                mock.patch.object(Path, "is_symlink", return_value=False), \
                mock.patch.object(HELPER, "is_junction", return_value=True), \
                mock.patch.object(HELPER, "canonical", side_effect=[target, target]):
            legacy = HELPER.inspect_legacy_link(link, target)
        self.assertEqual(legacy, {"path": str(link), "target": str(target), "type": "junction"})


class CopilotSkillSetupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="skill setup test ")
        self.root = Path(self.temporary.name)
        self.repos = self.root / "repo roots with spaces"
        self.home = self.root / "copilot home"
        self.bin = self.root / "bin"
        self.bin.mkdir()
        if os.name == "nt":
            (self.bin / "copilot.cmd").write_text(
                f'@echo off\r\npython "{FAKE_COPILOT}" %*\r\n',
                encoding="ascii",
            )
        else:
            (self.bin / "copilot").symlink_to(FAKE_COPILOT)
        self.manifest = self.root / "skills.shared.json"
        self.legacy = self.root / "onedrive skills"
        self.personal_root = self.repos / "automatic-carnival" / "skills"
        self._create_skills(self.personal_root, PERSONAL)
        self._create_skills(self.legacy, PERSONAL + [
            "connect-goals-review",
            "repo-foundations",
        ])
        self.home.mkdir()
        (self.home / "skills").symlink_to(self.legacy, target_is_directory=True)
        self._write_manifest()
        self.env = os.environ.copy()
        self.env["COPILOT_HOME"] = str(self.home)
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env.get("PATH", "")

    def tearDown(self):
        self.temporary.cleanup()

    def _create_skills(self, root, names):
        for name in names:
            directory = root / name
            directory.mkdir(parents=True)
            (directory / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Synthetic setup test skill.\n---\nFixture.\n",
                encoding="utf-8",
            )

    def _write_manifest(self, enabled=None):
        enabled = enabled or {"personal": True, "people": False, "shared": False}
        document = {
            "schema_version": 1,
            "collections": [
                {"id": "personal", "repository": "automatic-carnival", "path": "skills",
                 "enabled": enabled["personal"],
                 "re-enable-skills": ["human-facing-document-reviewer", "repository-document-reviewer"]},
                {"id": "people", "repository": "people-workflow", "path": ".github/skills",
                 "enabled": enabled["people"], "re-enable-skills": []},
                {"id": "shared", "repository": "azure-developer-experience", "path": ".github/skills",
                 "enabled": enabled["shared"], "re-enable-skills": []},
            ],
        }
        self.manifest.write_text(json.dumps(document, indent=2), encoding="utf-8")

    def _run(self, *args, extra_env=None):
        env = self.env.copy()
        if extra_env:
            env.update(extra_env)
        if os.name == "nt":
            mapped = []
            for argument in args:
                if argument == "--apply":
                    mapped.append("-Apply")
                elif argument == "--rollback":
                    mapped.append("-Rollback")
                else:
                    mapped.append(argument)
            command = [
                "powershell",
                "-NoProfile",
                "-File",
                str(POWERSHELL_SCRIPT),
                "-ManifestPath",
                str(self.manifest),
                "-ReposRoot",
                str(self.repos),
                "-LegacySkillsTarget",
                str(self.legacy),
                *mapped,
            ]
        else:
            command = [
                "sh",
                str(SHELL_SCRIPT),
                "--manifest",
                str(self.manifest),
                "--repos-root",
                str(self.repos),
                "--legacy-skills-target",
                str(self.legacy),
                *args,
            ]
        return subprocess.run(
            command,
            cwd=self.root,
            env=env,
            text=True,
            capture_output=True,
        )

    def _settings(self):
        path = self.home / "settings.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def test_preview_does_not_change_links_settings_or_enablement(self):
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Default is preview only", result.stdout)
        self.assertTrue((self.home / "skills").is_symlink())
        self.assertEqual(self._settings(), {})
        self.assertFalse((self.home / "skills-setup-state.json").exists())

    def test_apply_detaches_legacy_and_registers_only_personal_skills(self):
        (self.home / "disabled-skills.json").write_text(
            json.dumps(["human-facing-document-reviewer", "repository-document-reviewer"]),
            encoding="utf-8",
        )
        result = self._run("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.home / "skills").exists())
        self.assertTrue((self.legacy / "connect-goals-review" / "SKILL.md").exists())
        settings = self._settings()
        self.assertEqual(settings["skillDirectories"], [str(self.personal_root.resolve())])
        listing = subprocess.run(
            ["copilot", "skill", "list", "--json"],
            env=self.env, text=True, capture_output=True, check=True,
        )
        skills = json.loads(listing.stdout)
        self.assertEqual({skill["name"] for skill in skills}, set(PERSONAL))
        self.assertTrue(all(skill["enabled"] for skill in skills))

    def test_apply_without_reenablement_preserves_disabled_skills(self):
        manifest = HELPER.read_json(self.manifest)
        manifest["collections"][0]["re-enable-skills"] = []
        HELPER.write_json_atomic(self.manifest, manifest)
        disabled = PERSONAL[:2]
        disabled_path = self.home / "disabled-skills.json"
        disabled_path.write_text(json.dumps(disabled), encoding="utf-8")

        result = self._run("--apply")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self._settings()["skillDirectories"], [str(self.personal_root.resolve())])
        self.assertEqual(HELPER.read_json(disabled_path), disabled)

    def test_apply_is_idempotent_and_rollback_restores_only_owned_changes(self):
        unrelated = self.root / "unrelated skills"
        self._create_skills(unrelated, ["unrelated-skill"])
        self.env["FAKE_COPILOT_UNRELATED"] = str(unrelated)
        settings = {"skillDirectories": [str(unrelated)]}
        (self.home / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
        (self.home / "disabled-skills.json").write_text(
            json.dumps(["human-facing-document-reviewer", "repository-document-reviewer"]),
            encoding="utf-8",
        )
        first = self._run("--apply")
        self.assertEqual(first.returncode, 0, first.stderr)
        state_path = self.home / "skills-setup-state.json"
        original_recovery = json.loads(state_path.read_text(encoding="utf-8"))
        second = self._run("--apply")
        self.assertEqual(second.returncode, 0, second.stderr)
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state["added_directories"], original_recovery["added_directories"])
        self.assertEqual(len(self._settings()["skillDirectories"]), 2)

        rollback = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-File",
                str(POWERSHELL_SCRIPT),
                "-ManifestPath",
                str(self.manifest),
                "-ReposRoot",
                str(self.repos),
                "-LegacySkillsTarget",
                str(self.legacy),
                "-Rollback",
            ] if os.name == "nt" else [
                "sh",
                str(SHELL_SCRIPT),
                "--manifest",
                str(self.manifest),
                "--repos-root",
                str(self.repos),
                "--legacy-skills-target",
                str(self.legacy),
                "--rollback",
            ],
            cwd=self.root, env=self.env, text=True, capture_output=True,
        )
        self.assertEqual(rollback.returncode, 0, rollback.stderr)
        self.assertTrue((self.home / "skills").is_symlink())
        registered = {Path(value).resolve() for value in self._settings()["skillDirectories"]}
        self.assertEqual(registered, {unrelated.resolve()})
        disabled = json.loads((self.home / "disabled-skills.json").read_text(encoding="utf-8"))
        self.assertEqual(set(disabled), {
            "human-facing-document-reviewer",
            "repository-document-reviewer",
        })

    def test_optional_collection_is_registered_only_when_selected(self):
        people_root = self.repos / "people-workflow" / ".github" / "skills"
        self._create_skills(people_root, ["people-example"])
        self._write_manifest({"personal": True, "people": True, "shared": False})
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Register collection people", result.stdout)
        self.assertNotIn("Register collection shared", result.stdout)

    def test_malformed_manifest_and_ordinary_legacy_path_fail_without_mutation(self):
        self.manifest.write_text("{", encoding="utf-8")
        result = self._run("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.home / "skills").is_symlink())
        self.assertEqual(self._settings(), {})

        self.manifest.write_text("{}", encoding="utf-8")
        (self.home / "skills").unlink()
        (self.home / "skills").mkdir()
        result = self._run("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.home / "skills").is_dir())
        self.assertEqual(self._settings(), {})

    def test_wrong_legacy_target_and_external_name_collision_are_rejected(self):
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-File",
                str(POWERSHELL_SCRIPT),
                "-ManifestPath",
                str(self.manifest),
                "-ReposRoot",
                str(self.repos),
                "-LegacySkillsTarget",
                str(self.root / "wrong"),
            ] if os.name == "nt" else [
                "sh",
                str(SHELL_SCRIPT),
                "--manifest",
                str(self.manifest),
                "--repos-root",
                str(self.repos),
                "--legacy-skills-target",
                str(self.root / "wrong"),
            ],
            cwd=self.root, env=self.env, text=True, capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.home / "skills").is_symlink())

        collision = self.root / "unrelated"
        self._create_skills(collision, ["eli5-first"])
        (self.home / "settings.json").write_text(
            json.dumps({"skillDirectories": [str(collision)]}), encoding="utf-8",
        )
        result = self._run("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.home / "skills").is_symlink())
        self.assertEqual(json.loads((self.home / "settings.json").read_text())["skillDirectories"], [str(collision)])

    def test_cli_failure_restores_link_and_removes_partial_registration(self):
        result = self._run(
            "--apply",
            extra_env={"FAKE_COPILOT_FAIL_ADD": str(self.personal_root.resolve())},
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("rolled back", result.stderr)
        self.assertTrue((self.home / "skills").is_symlink())
        self.assertEqual(self._settings().get("skillDirectories", []), [])


if __name__ == "__main__":
    unittest.main()
