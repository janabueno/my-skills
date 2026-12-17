"""Verify private route validation and configured-first classification using synthetic identities."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "read_service_config.py"
SPEC = importlib.util.spec_from_file_location("read_service_config", SCRIPT)
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)
SCHEMA = HELPER.read_json(HELPER.SCHEMA_PATH)


def identifier(number):
    return f"aaaaaaaa-bbbb-cccc-dddd-{number:012x}"


def service(number=1):
    return {
        "service_id": identifier(number),
        "service_name": f"Configured display label {number}",
        "route": {
            "organization": "example-org",
            "project": "ExampleProject",
            "work_item_type": "Task",
            "area_path": "ExampleProject\\ExampleService",
        },
    }


def ownership_row(subscription, owner, **changes):
    return {
        "SubscriptionId": identifier(subscription),
        "SubscriptionName": f"Subscription {subscription}",
        "ServiceId": identifier(owner),
        "ServiceTreeServiceId": identifier(owner),
        "ServiceTreeLevel": "Service",
        "ServiceName": f"Verified service {owner}",
        **changes,
    }


class ServiceConfigTests(unittest.TestCase):
    def test_neutral_example_and_empty_scope_have_no_implicit_services(self):
        example = HELPER.read_json(HELPER.SCHEMA_PATH.with_name("service-config.example.json"))
        self.assertEqual(HELPER.validate(example, SCHEMA, SCHEMA, "config"), [])
        self.assertEqual(HELPER.load_config(example, SCHEMA)["status"], "ready")
        config = HELPER.load_config({"version": 1, "services": []}, SCHEMA)
        work = HELPER.partition_ownership({
            "subscription_ids": [identifier(101)], "rows": [ownership_row(101, 1)]
        }, config, SCHEMA)
        self.assertEqual(work["process"], [])
        self.assertEqual(len(work["extras"]), 1)

    def test_invalid_route_is_isolated_while_configured_work_remains_processable(self):
        invalid = service(2)
        invalid["route"]["work_item_type"] = ""
        config = HELPER.load_config({"version": 1, "services": [service(), invalid]}, SCHEMA)
        self.assertEqual(config["status"], "partial")
        self.assertEqual([entry["service_id"] for entry in config["services"]], [identifier(1)])
        self.assertEqual(config["blocked_services"][0]["service_id"], identifier(2))
        work = HELPER.partition_ownership({
            "subscription_ids": [identifier(101), identifier(102)],
            "rows": [ownership_row(101, 1), ownership_row(102, 2)],
        }, config, SCHEMA)
        self.assertEqual(len(work["process"]), 1)
        self.assertEqual(len(work["blocked"]), 1)
        self.assertEqual(work["extras"], [])
        self.assertTrue(work["blocked"][0]["errors"])

    def test_canonical_service_id_not_component_id_or_familiar_name_selects_route(self):
        config = HELPER.load_config({"version": 1, "services": [service()]}, SCHEMA)
        component = ownership_row(
            101, 1, ServiceId=identifier(77), ServiceTreeLevel="Component",
            ComponentId=identifier(77), ComponentName="Example component",
        )
        familiar_name = ownership_row(102, 9, ServiceName=service()["service_name"])
        work = HELPER.partition_ownership({
            "subscription_ids": [identifier(101), identifier(102)],
            "rows": [component, familiar_name],
        }, config, SCHEMA)
        self.assertEqual(work["process"][0]["service_name"], "Verified service 1")
        self.assertEqual(work["process"][0]["subscriptions"][0]["ComponentName"], "Example component")
        self.assertEqual(work["extras"][0]["service_id"], identifier(9))
        self.assertNotIn("route", work["extras"][0])

    def test_mixed_work_keeps_ignored_and_unresolved_out_of_process_and_extra_prompts(self):
        config = HELPER.load_config({
            "version": 1, "services": [service()],
            "ignored_services": [{"service_id": identifier(3), "service_name": "Ignored service"}],
        }, SCHEMA)
        work = HELPER.partition_ownership({
            "subscription_ids": [identifier(n) for n in range(101, 106)],
            "rows": [
                ownership_row(101, 1), ownership_row(101, 1),
                ownership_row(102, 2), ownership_row(103, 3),
                ownership_row(105, 1), ownership_row(105, 2),
            ],
        }, config, SCHEMA)
        self.assertEqual([len(work[key]) for key in ("process", "extras", "ignored", "unresolved")],
                         [1, 1, 1, 2])
        self.assertEqual({item["subscription_id"] for item in work["unresolved"]},
                         {identifier(104), identifier(105)})
        self.assertEqual(len(work["process"][0]["subscriptions"]), 1)

    def test_missing_or_inconsistent_hierarchy_never_uses_name_as_a_fallback(self):
        config = HELPER.load_config({"version": 1, "services": [service()]}, SCHEMA)
        for changes in ({"ServiceTreeServiceId": None}, {"ServiceTreeLevel": None},
                        {"ServiceTreeLevel": "TeamGroup"}, {"ServiceName": ""},
                        {"ServiceId": identifier(9)}):
            with self.subTest(changes=changes):
                work = HELPER.partition_ownership({
                    "subscription_ids": [identifier(101)],
                    "rows": [ownership_row(101, 1, **changes)],
                }, config, SCHEMA)
                self.assertEqual(work["process"], [])
                self.assertEqual(len(work["unresolved"]), 1)

    def test_ownership_input_cannot_widen_subscription_scope_or_accept_malformed_rows(self):
        config = HELPER.load_config({"version": 1, "services": [service()]}, SCHEMA)
        for ownership in (
            {"subscription_ids": [identifier(101)], "rows": [ownership_row(102, 1)]},
            {"subscription_ids": ["invalid"], "rows": []},
            {"subscription_ids": [], "rows": [None]},
            {"subscription_ids": [identifier(101)],
             "rows": [ownership_row(101, 1, ServiceName=3)]},
            {"rows": []},
        ):
            with self.subTest(ownership=ownership), self.assertRaises(ValueError):
                HELPER.partition_ownership(ownership, config, SCHEMA)

    def test_ambiguous_configuration_fails_instead_of_guessing(self):
        for payload in (
            {"version": 2, "services": []},
            {"version": True, "services": []},
            {"version": 1, "services": [], "unexpected": True},
            {"version": 1, "services": [service(), service()]},
            {"version": 1, "services": [{**service(), "service_id": "invalid"}]},
            {"version": 1, "services": [{**service(), "service_id": identifier(1) + "\n"}]},
            {"version": 1, "services": [service()], "ignored_services": [
                {"service_id": identifier(1), "service_name": "Same service"}]},
        ):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                HELPER.load_config(payload, SCHEMA)
        upper = service()
        upper["service_id"] = upper["service_id"].upper()
        self.assertEqual(HELPER.load_config({"version": 1, "services": [upper]}, SCHEMA)
                         ["services"][0]["service_id"], identifier(1))

    def test_invalid_field_rules_and_destination_block_only_the_affected_service(self):
        for changes in (
            {"area_path": "AnotherProject\\Area"},
            {"default_fields": {"System.Title": "Cannot override evidence"}},
            {"service_fields": {"name": "Custom.Identity", "id": "Custom.Identity"}},
            {"service_fields": {"id": "Custom.Identity"},
             "clear_for_ordinary_requests": ["Custom.Identity"]},
            {"tags": ["Not;one;tag"]},
            {"default_fields": {"Custom.Value": float("inf")}},
            {"unsupported_option": True},
        ):
            entry = service()
            entry["route"].update(changes)
            with self.subTest(changes=changes):
                result = HELPER.load_config({"version": 1, "services": [entry]}, SCHEMA)
                self.assertEqual(result["status"], "blocked")
                self.assertEqual(result["services"], [])
                self.assertTrue(result["blocked_services"][0]["errors"])

    def test_native_paths_and_explicit_override_do_not_probe_other_configurations(self):
        with mock.patch.object(HELPER.sys, "platform", "darwin"), \
                mock.patch.object(HELPER.Path, "home", return_value=Path("/example/home")):
            self.assertEqual(HELPER.default_config_path(),
                             Path("/example/home/.config/email-to-ado/config.json"))
        with mock.patch.object(HELPER.sys, "platform", "win32"), \
                mock.patch.dict(os.environ, {"APPDATA": "/example/appdata"}):
            self.assertEqual(HELPER.default_config_path(),
                             Path("/example/appdata/email-to-ado/config.json"))
        with mock.patch.object(HELPER.sys, "platform", "win32"), \
                mock.patch.dict(os.environ, {}, clear=True), self.assertRaises(ValueError):
            HELPER.default_config_path()
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.json"
            with mock.patch.object(HELPER, "default_config_path", side_effect=AssertionError), \
                    contextlib.redirect_stderr(io.StringIO()) as errors, \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(HELPER.main(["--config", str(missing)]), 2)
            self.assertIn("no services are implicitly enabled", errors.getvalue())
            self.assertEqual(output.getvalue(), "")

    def test_cli_classifies_from_stdin_without_mailbox_or_backlog_access(self):
        payload = {"version": 1, "services": [service()]}
        ownership = {
            "subscription_ids": [identifier(101), identifier(102)],
            "rows": [ownership_row(101, 1), ownership_row(102, 2)],
        }
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.json"
            config.write_text(json.dumps(payload), encoding="utf-8-sig")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--config", str(config), "--ownership", "-"],
                input=json.dumps(ownership), capture_output=True, text=True, check=True,
            )
            work = json.loads(result.stdout)["work"]
            self.assertEqual(len(work["process"]), 1)
            self.assertEqual(len(work["extras"]), 1)
            self.assertEqual(list(Path(directory).iterdir()), [config])
            self.assertEqual(result.stderr, "")
            self.assertEqual(json.loads(config.read_text(encoding="utf-8-sig")), payload)

    def test_nonstandard_and_duplicate_key_json_fail_explicitly(self):
        for raw in ('{"version":1,"version":2,"services":[]}',
                    '{"version":NaN,"services":[]}'):
            with mock.patch("sys.stdin", io.StringIO(raw)), self.assertRaises(ValueError):
                HELPER.read_json("-")

    def test_cli_partial_report_survives_overflowed_numbers_without_authorizing_bad_routes(self):
        raw = json.dumps({"version": 1, "services": [service(), service(2)]})
        raw = raw.replace('"Configured display label 2"', "1e999")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(raw, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--config", str(path)],
                capture_output=True, text=True, check=True,
            )
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(len(report["services"]), 1)
        self.assertEqual(report["blocked_services"][0]["service_id"], identifier(2))
        self.assertIsNone(report["blocked_services"][0]["service_name"])
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
