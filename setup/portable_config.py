"""Validate credential-free portable configuration and merge approved local settings."""

import copy
import re
from urllib.parse import urlsplit

from configure_copilot_skills import SetupError


SETTING_KEYS = {"allowedUrls", "disabledMcpServers", "extraKnownMarketplaces", "experimental", "logLevel"}
SENSITIVE_KEY = re.compile(
    r"password|secret|token|cookie|authorization|credential|private.?key|connection.?string",
    re.IGNORECASE,
)


def check_portable(value, field="configuration"):
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                raise SetupError(f"Invalid property name in {field}.")
            if SENSITIVE_KEY.search(key):
                raise SetupError(f"Authentication fields are not portable: {field}.")
            check_portable(child, f"{field}.{key}")
    elif isinstance(value, list):
        for child in value:
            check_portable(child, field)
    elif isinstance(value, str):
        check_text(value, field)
        if re.search(r"(^|\s)([A-Za-z]:[\\/]|/Users/|/home/|~[/\\])", value):
            raise SetupError(f"Machine-specific paths are not portable: {field}.")
        parsed = urlsplit(value)
        if parsed.scheme in {"http", "https"} and (parsed.username or parsed.password or parsed.query):
            raise SetupError(f"URLs with credentials or query values require manual review: {field}.")
    elif value is not None and not isinstance(value, (bool, int, float)):
        raise SetupError(f"Unsupported value in {field}.")


def check_text(content, field="file"):
    patterns = (
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"\b(?:gh[pousr]|github_pat)_[A-Za-z0-9_]{16,}",
        r"\bBearer\s+\S+",
        r"(?im)^\s*[\"']?(?:password|secret|token|authorization|cookie)[\"']?\s*[:=]\s*\S+",
    )
    if any(re.search(pattern, content) for pattern in patterns):
        raise SetupError(f"Potential authentication material requires manual review: {field}.")


def portable_settings(source):
    if not isinstance(source, dict):
        raise SetupError("Settings must be a JSON object.")
    result = {key: copy.deepcopy(source[key]) for key in SETTING_KEYS if key in source}
    check_portable(result, "settings")
    for key in ("allowedUrls", "disabledMcpServers"):
        if key in result:
            value = result[key]
            if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
                raise SetupError(f"{key} must be an array of strings.")
            result[key] = list(dict.fromkeys(value))
    if "extraKnownMarketplaces" in result and not isinstance(result["extraKnownMarketplaces"], dict):
        raise SetupError("extraKnownMarketplaces must be an object.")
    if "experimental" in result and not isinstance(result["experimental"], bool):
        raise SetupError("experimental must be a boolean.")
    if "logLevel" in result and not isinstance(result["logLevel"], str):
        raise SetupError("logLevel must be a string.")
    return result


def merge_settings(local, shared):
    if not isinstance(local, dict):
        raise SetupError("Local settings must be a JSON object.")
    shared = portable_settings(shared)
    result = copy.deepcopy(local)
    for key, value in shared.items():
        if key in ("allowedUrls", "disabledMcpServers"):
            current = local.get(key, [])
            if not isinstance(current, list) or not all(isinstance(item, str) for item in current):
                raise SetupError(f"Local {key} must be an array of strings.")
            result[key] = list(dict.fromkeys([*value, *current]))
        elif key == "extraKnownMarketplaces":
            current = local.get(key, {})
            if not isinstance(current, dict):
                raise SetupError("Local extraKnownMarketplaces must be an object.")
            result[key] = {**current, **value}
        else:
            result[key] = value
    return result


def plugin_manifest(document):
    if not isinstance(document, dict) or not isinstance(document.get("plugins"), list):
        raise SetupError("Plugin manifest must have a plugins array.")
    check_portable(document, "plugins")
    seen = set()
    for entry in document["plugins"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("source"), str) or \
                not re.fullmatch(r"[\w.-]+@[\w.-]+", entry["source"]) or \
                not isinstance(entry.get("enabled"), bool) or entry["source"] in seen:
            raise SetupError("Invalid or duplicate marketplace plugin entry.")
        seen.add(entry["source"])
    return document["plugins"]
