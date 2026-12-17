#!/usr/bin/env python3
"""Format fetched WorkIQ email JSON as read-only evidence using only the standard library.

Read stdin or a response file; write JSON (default) or text to stdout. Preserve
source metadata and link targets, group identical readable bodies, and extract
explicitly labeled subscription IDs. No network, authentication, mailbox writes,
or output files. This is a formatter, not a summarizer or secret sanitizer.
"""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys


SUBSCRIPTION_ID = re.compile(
    r"\bsubscription\s+id\s*[:=]\s*"
    r"([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})\b",
    re.IGNORECASE,
)


class EmailHTMLParser(HTMLParser):
    """Keep readable structure and exact link targets, excluding executable/head content."""

    PARAGRAPHS = {"p", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6"}
    BLOCKS = {"div", "section", "article", "table", "ul", "ol", "pre"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.links = []
        self.anchors = []
        self.lists = []
        self.rows = []
        self.ignored = None
        self.preformatted = False

    def line_break(self, count=1):
        if self.parts:
            self.parts[-1] = self.parts[-1].rstrip(" \t")
            tail = "".join(self.parts[-2:])
            existing = len(tail) - len(tail.rstrip("\n"))
            if existing < count:
                self.parts.append("\n" * (count - existing))

    def handle_starttag(self, tag, attrs):
        if self.ignored:
            return
        if tag in {"head", "script", "style"}:
            self.ignored = tag
            return
        attrs = dict(attrs)
        if tag in self.PARAGRAPHS:
            self.line_break(2)
        elif tag in self.BLOCKS or tag in {"tr", "li", "br", "hr"}:
            self.line_break()
        if tag == "pre":
            self.preformatted = True
        elif tag in {"ul", "ol"}:
            start = attrs.get("start", "1") or "1"
            self.lists.append([tag, int(start) if re.fullmatch(r"-?\d+", start) else 1])
        elif tag == "li":
            marker = "- "
            if self.lists and self.lists[-1][0] == "ol":
                value = attrs.get("value", "") or ""
                if re.fullmatch(r"-?\d+", value):
                    self.lists[-1][1] = int(value)
                marker = f"{self.lists[-1][1]}. "
                self.lists[-1][1] += 1
            self.parts.append(marker)
        elif tag == "tr":
            self.rows.append(0)
        elif tag in {"td", "th"} and self.rows:
            if self.rows[-1]:
                self.parts.append("\t")
            self.rows[-1] += 1
        elif tag in {"a", "area"}:
            target = attrs.get("href")
            reference = None
            if target:
                if target not in self.links:
                    self.links.append(target)
                reference = self.links.index(target) + 1
            if tag == "a":
                self.anchors.append(reference)
            elif reference:
                self.parts.append(f" {attrs.get('alt', '')} [{reference}] ")
        elif tag == "img" and attrs.get("alt"):
            self.parts.append(attrs["alt"])

    def handle_endtag(self, tag):
        if self.ignored:
            if tag == self.ignored:
                self.ignored = None
            return
        if tag == "a" and self.anchors:
            reference = self.anchors.pop()
            if reference:
                self.parts.append(f" [{reference}]")
        elif tag in {"ul", "ol"} and self.lists:
            self.lists.pop()
        elif tag == "tr" and self.rows:
            self.rows.pop()
        elif tag == "pre":
            self.preformatted = False
        if tag in self.PARAGRAPHS:
            self.line_break(2)
        elif tag in self.BLOCKS or tag in {"tr", "li"}:
            self.line_break()

    def handle_data(self, data):
        if self.ignored:
            return
        if not self.preformatted:
            data = re.sub(r"\s+", " ", data)
            if not self.parts or self.parts[-1].endswith(("\n", "\t", " ")):
                data = data.lstrip(" ")
        if data:
            self.parts.append(data)


def unpack(payload):
    """Accept WorkIQ fetch envelopes, Graph collections, or individual messages."""
    messages, continuations, notes = [], [], []

    def collect(value):
        if not isinstance(value, dict):
            raise ValueError("Expected a WorkIQ response, Graph collection, or message object")
        if "error" in value:
            raise ValueError("Input contains an API error; fetch the email successfully first")
        if "results" in value:
            if not isinstance(value["results"], list):
                raise ValueError("WorkIQ results must be an array")
            if value.get("note"):
                notes.append(str(value["note"]))
            for result in value["results"]:
                if not isinstance(result, dict):
                    raise ValueError("Each WorkIQ result must be an object")
                status = result.get("statusCode")
                if not isinstance(status, int) or not 200 <= status < 300:
                    raise ValueError("Input contains an unsuccessful WorkIQ result")
                collect(result.get("data"))
        elif "value" in value:
            if not isinstance(value["value"], list):
                raise ValueError("Graph value must be an array")
            messages.extend(value["value"])
            if value.get("@odata.nextLink"):
                continuations.append(value["@odata.nextLink"])
        elif "id" in value:
            messages.append(value)
        else:
            raise ValueError("Unsupported input shape; supply a WorkIQ fetch response or message")

    collect(payload)
    return messages, continuations, notes


def format_evidence(payload, message_id=None, max_body_chars=None):
    messages, continuations, notes = unpack(payload)
    groups = []
    by_content = {}
    if message_id:
        messages = [m for m in messages if isinstance(m, dict) and m.get("id") == message_id]
        if not messages:
            raise ValueError("Requested message ID was not found in the input")
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("Each message must be an object")
        source = {}
        for field in ("id", "subject", "receivedDateTime", "webLink"):
            if not isinstance(message.get(field), str) or not message[field]:
                raise ValueError(f"Each message requires a nonempty {field} field")
            source[field] = message[field]
        body = message.get("body")
        if not isinstance(body, dict) or not isinstance(body.get("content"), str):
            raise ValueError("Full body.content is required; bodyPreview is not sufficient")
        if not isinstance(body.get("contentType"), str):
            raise ValueError("body.contentType must be html or text")
        content_type = body["contentType"].lower()
        content = body["content"].replace("\r\n", "\n").replace("\r", "\n")
        links = []
        if content_type == "html":
            parser = EmailHTMLParser()
            parser.feed(content)
            parser.close()
            content = "".join(parser.parts).strip()
            links = parser.links
        elif content_type != "text":
            raise ValueError("body.contentType must be html or text")
        key = (source["subject"], content_type, content, tuple(links))
        if key in by_content:
            by_content[key]["messages"].append(source)
            continue
        truncated = max_body_chars is not None and len(content) > max_body_chars
        group = {
            "messages": [source],
            "body_content_type": content_type,
            "body": content[:max_body_chars] if truncated else content,
            "body_characters": len(content),
            "body_truncated": truncated,
            "links": [{"reference": i, "target": target} for i, target in enumerate(links, 1)],
            "subscription_ids": list(dict.fromkeys(
                match.lower() for match in SUBSCRIPTION_ID.findall(content)
            )),
        }
        by_content[key] = group
        groups.append(group)
    return {
        "message_count": len(messages),
        "groups": groups,
        "continuations": continuations,
        "input_notes": notes,
    }


def render_text(evidence):
    sections = [f"Email evidence: {evidence['message_count']} messages, "
                f"{len(evidence['groups'])} distinct bodies"]
    for note in evidence["input_notes"]:
        sections.append(f"Input note: {note}")
    for continuation in evidence["continuations"]:
        sections.append(f"More messages are available: {continuation}")
    for index, group in enumerate(evidence["groups"], 1):
        lines = [f"Email group {index}: {group['messages'][0]['subject']}", ""]
        for source in group["messages"]:
            lines.extend([f"Message ID: {source['id']}",
                          f"Received: {source['receivedDateTime']}",
                          f"Source: {source['webLink']}", ""])
        lines.append(group["body"])
        if group["body_truncated"]:
            lines.append(f"\n[PREVIEW: {len(group['body'])} of {group['body_characters']} "
                         "body characters shown. Read the full body before acting.]")
        if group["links"]:
            lines.append("\nLinks:")
            lines.extend(f"[{link['reference']}] {link['target']}" for link in group["links"])
        if group["subscription_ids"]:
            lines.append("\nExplicit subscription IDs: " + ", ".join(group["subscription_ids"]))
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def positive_integer(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-", help="WorkIQ JSON file, or - for stdin")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    parser.add_argument("--message-id", help="Read one exact message ID from the input")
    parser.add_argument("--max-body-chars", type=positive_integer,
                        help="Explicit preview only; omit to preserve full bodies")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8-sig")
        evidence = format_evidence(json.loads(raw), args.message_id, args.max_body_chars)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(evidence, ensure_ascii=True) if args.format == "json" else render_text(evidence))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
