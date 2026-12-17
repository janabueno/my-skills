"""Verify migrated GitHub routing with mocked subprocesses and redacted placeholders."""

import importlib.util
import os
from pathlib import Path
import subprocess
import unittest
from unittest import mock


SPEC = importlib.util.spec_from_file_location("gh_account", Path(__file__).resolve().parents[1] / "gh-account.py")
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


class GithubRoutingTests(unittest.TestCase):
    def test_identity_failure_stops_before_requested_command(self):
        results = [
            subprocess.CompletedProcess([], 0, "[redacted]", ""),
            subprocess.CompletedProcess([], 0, "different-account", ""),
        ]
        with mock.patch.object(HELPER.shutil, "which", return_value="gh"), \
                mock.patch.object(HELPER.subprocess, "run", side_effect=results) as run:
            self.assertEqual(HELPER.main(["emu", "api", "user"]), 1)
        self.assertEqual(run.call_count, 2)

    def test_saved_identity_overrides_inherited_values_only_in_children(self):
        results = [
            subprocess.CompletedProcess([], 0, "[redacted]", ""),
            subprocess.CompletedProcess([], 0, "janainag_microsoft", ""),
            subprocess.CompletedProcess([], 0),
        ]
        with mock.patch.dict(os.environ, {"GH_TOKEN": "[redacted]", "GH_DEBUG": "api", "GH_REPO": "inherited"}), \
                mock.patch.object(HELPER.shutil, "which", return_value="gh"), \
                mock.patch.object(HELPER.subprocess, "run", side_effect=results) as run:
            self.assertEqual(HELPER.main(["emu", "api", "user"]), 0)
            self.assertEqual(os.environ["GH_DEBUG"], "api")
        child_env = run.call_args.kwargs["env"]
        self.assertNotIn("GH_DEBUG", child_env)
        self.assertNotIn("GH_REPO", child_env)
        self.assertEqual(child_env["GH_HOST"], "github.com")

    def test_conflicting_host_and_implicit_repository_are_rejected(self):
        for arguments in (["api", "user", "--hostname", "msft.ghe.com"],
                          ["pr", "list"], ["api", "https://github.com/user"]):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                HELPER.route_arguments("github.com", arguments)


if __name__ == "__main__":
    unittest.main()
