"""Exercise email evidence formatting with synthetic, credential-free messages."""

import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock


SPEC = importlib.util.spec_from_file_location(
    "read_email_evidence", Path(__file__).resolve().parents[1] / "read_email_evidence.py"
)
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)

SUBSCRIPTION = "11111111-2222-3333-4444-555555555555"


def message(identifier="message-one", content=None, content_type="html"):
    return {
        "id": identifier,
        "subject": "Synthetic retirement notice",
        "receivedDateTime": "2026-01-01T00:00:00Z",
        "webLink": f"https://example.invalid/mail/{identifier}",
        "body": {
            "contentType": content_type,
            "content": content if content is not None else f"<p>Subscription ID: {SUBSCRIPTION}</p>",
        },
    }


class EvidenceTests(unittest.TestCase):
    def test_html_structure_entities_links_and_subscription_evidence(self):
        source = message(content=(
            "<html><head><style>hidden</style></head><body>"
            "<p>Retirement &amp; migration</p><p>Due 31 January 2027.</p>"
            "<ol start='2'><li>Identify callers</li>"
            "<li value='4'>Update &lt;configuration&gt;</li></ol>"
            "<table><tr><th>Resource</th><th>Action</th></tr>"
            "<tr><td>Vault</td><td>Upgrade</td></tr></table>"
            f"<p>Subscription <b>ID:</b> {SUBSCRIPTION}</p>"
            "<p><a href='https://example.invalid/guide?a=1&amp;b=2'>Guidance</a>"
            "<img alt='Diagram description' src='https://example.invalid/image'></p>"
            "<pre>first\n  indented</pre><script>do not retain</script></body></html>"
        ))
        group = HELPER.format_evidence(source)["groups"][0]
        body = group["body"]
        for expected in ("Retirement & migration\n\nDue", "2. Identify callers",
                         "4. Update <configuration>", "Resource\tAction",
                         "Vault\tUpgrade", "Guidance [1]", "Diagram description",
                         "first\n  indented"):
            self.assertIn(expected, body)
        self.assertNotIn("hidden", body)
        self.assertNotIn("do not retain", body)
        self.assertEqual(group["links"], [
            {"reference": 1, "target": "https://example.invalid/guide?a=1&b=2"}
        ])
        self.assertEqual(group["subscription_ids"], [SUBSCRIPTION])

    def test_grouping_keeps_every_source_and_does_not_merge_evidence_differences(self):
        first = message()
        second = message("message-two")
        changed_subscription = message("message-three", "<p>Subscription ID: "
                                       "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee</p>")
        changed_deadline = message("message-four", first["body"]["content"] + "<p>Due tomorrow</p>")
        changed_link = message("message-five", first["body"]["content"] +
                               "<a href='https://example.invalid/other'>Guidance</a>")
        evidence = HELPER.format_evidence({"value": [
            first, second, changed_subscription, changed_deadline, changed_link
        ]})
        self.assertEqual(evidence["message_count"], 5)
        self.assertEqual(len(evidence["groups"]), 4)
        self.assertEqual(evidence["groups"][0]["messages"], [
            {key: first[key] for key in ("id", "subject", "receivedDateTime", "webLink")},
            {key: second[key] for key in ("id", "subject", "receivedDateTime", "webLink")},
        ])
        link_one = message(content="<a href='https://example.invalid/one'>Same label</a>")
        link_two = message("message-two", "<a href='https://example.invalid/two'>Same label</a>")
        self.assertEqual(len(HELPER.format_evidence({"value": [link_one, link_two]})["groups"]), 2)

    def test_large_repeated_html_is_grouped_without_truncating_instructions(self):
        body = "<html><head><style>" + " " * 120000 + "</style></head><body>"
        body += "<p>Identify all callers.</p><p>Test and deploy before retirement.</p></body></html>"
        payload = {"results": [{"statusCode": 200, "data": {
            "value": [message(f"message-{i}", body) for i in range(6)]
        }}]}
        evidence = HELPER.format_evidence(payload)
        self.assertGreater(len(json.dumps(payload)), 100000)
        self.assertLess(len(json.dumps(evidence)), 3000)
        self.assertEqual(len(evidence["groups"]), 1)
        self.assertEqual(len(evidence["groups"][0]["messages"]), 6)
        self.assertEqual(evidence["groups"][0]["body"],
                         "Identify all callers.\n\nTest and deploy before retirement.")
        self.assertFalse(evidence["groups"][0]["body_truncated"])

    def test_workiq_envelope_preserves_collection_limit_notes_and_continuations(self):
        payload = {
            "note": "Results limited; refine the search.",
            "results": [{"statusCode": 200, "data": {
                "value": [message()], "@odata.nextLink": "https://example.invalid/next"
            }}],
        }
        evidence = HELPER.format_evidence(payload)
        self.assertEqual(evidence["input_notes"], [payload["note"]])
        self.assertEqual(evidence["continuations"], ["https://example.invalid/next"])
        self.assertIn("More messages are available", HELPER.render_text(evidence))
        self.assertEqual(HELPER.format_evidence({"value": []})["message_count"], 0)

    def test_preview_is_explicit_and_selection_can_read_full_body(self):
        source = message(content=f"Keep complete instructions.\r\nSubscription ID: {SUBSCRIPTION}",
                         content_type="text")
        evidence = HELPER.format_evidence(source, max_body_chars=5)
        group = evidence["groups"][0]
        self.assertEqual(group["body"], "Keep ")
        self.assertTrue(group["body_truncated"])
        self.assertEqual(group["subscription_ids"], [SUBSCRIPTION])
        self.assertIn("[PREVIEW:", HELPER.render_text(evidence))
        full = HELPER.format_evidence({"value": [source, message("other")]}, source["id"])
        self.assertEqual(full["message_count"], 1)
        self.assertFalse(full["groups"][0]["body_truncated"])
        self.assertIn("complete instructions.\nSubscription ID:", full["groups"][0]["body"])
        with self.assertRaisesRegex(ValueError, "not found"):
            HELPER.format_evidence(source, "missing")

    def test_unsupported_incomplete_or_failed_input_is_not_success_shaped(self):
        missing_body = message()
        del missing_body["body"]
        missing_body["bodyPreview"] = "Not the full message"
        invalid_type = message()
        invalid_type["body"]["contentType"] = "unsupported"
        null_type = message()
        null_type["body"]["contentType"] = None
        missing_source = message()
        del missing_source["webLink"]
        for payload in ({}, [], {"results": "invalid"}, {"value": "invalid"},
                        {"results": [{"statusCode": 403, "data": {"value": []}}]},
                        {"error": {"message": "failed"}}, missing_body, invalid_type, null_type,
                        missing_source, {"value": [None]}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                HELPER.format_evidence(payload)
        for field in ("subject", "body", "webLink"):
            source = copy.deepcopy(message())
            source[field] = None
            with self.subTest(field=field), self.assertRaises(ValueError):
                HELPER.format_evidence(source)

    def test_cli_reads_file_or_stdin_and_reports_errors_without_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.json"
            path.write_text(json.dumps(message()), encoding="utf-8-sig")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(HELPER.main([str(path)]), 0)
            self.assertEqual(json.loads(output.getvalue())["message_count"], 1)
        with mock.patch("sys.stdin", io.StringIO(json.dumps(message()))), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(HELPER.main(["--format", "text"]), 0)
        self.assertIn("Email group 1", output.getvalue())
        with mock.patch("sys.stdin", io.StringIO('{"broken":')), \
                contextlib.redirect_stdout(io.StringIO()) as output, \
                contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(HELPER.main([]), 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("Error:", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
