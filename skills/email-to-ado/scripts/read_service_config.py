#!/usr/bin/env python3
"""Validate private email-to-ADO routes and optionally partition verified ownership rows.

Read the native user config, or --config PATH, without creating or changing files.
Optional --ownership PATH (or - for stdin) accepts authorized subscription IDs and
Service Tree query rows. Emit JSON separating processable work from extras,
ignored services, invalid routes, and unresolved ownership. No network, credentials,
mailbox changes, ADO writes, or implicit authorization.
"""

import argparse
import json
import math
import os
from pathlib import Path
import re
import sys


SCHEMA_PATH = Path(__file__).resolve().parents[1] / "references" / "service-config.schema.json"
MANAGED_FIELDS = {
    "System.Title", "System.Description", "System.TeamProject", "System.WorkItemType",
    "System.AreaPath", "System.Tags", "Microsoft.VSTS.Common.AcceptanceCriteria",
}
OWNERSHIP_FIELDS = (
    "SubscriptionId", "SubscriptionName", "ServiceId", "SubscriptionServiceName", "ServiceTreeLevel",
    "ServiceTreeNodeName", "ServiceName", "ServiceTreeServiceId", "ComponentName",
    "ComponentId", "MicroServiceName", "MicroServiceId", "DivisionName",
    "OrganizationName", "ServiceGroupName", "TeamGroupName", "ServiceTreeUrl",
)


def default_config_path():
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if not appdata:
            raise ValueError("APPDATA is unavailable; supply --config PATH")
        return Path(appdata) / "email-to-ado" / "config.json"
    return Path.home() / ".config" / "email-to-ado" / "config.json"


def reject_constant(value):
    raise ValueError(f"Nonstandard JSON constant is not supported: {value}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object keys are not supported")
        result[key] = value
    return result


def read_json(path):
    raw = sys.stdin.read() if str(path) == "-" else Path(path).read_text(encoding="utf-8-sig")
    return json.loads(raw, parse_constant=reject_constant, object_pairs_hook=unique_object)


def validate(value, rule, schema, location):
    """Validate the keywords used by the bundled schema, without third-party packages."""
    if "$ref" in rule:
        rule = schema["$defs"][rule["$ref"].removeprefix("#/$defs/")]
    types = {
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
        "string": lambda v: isinstance(v, str),
        "integer": lambda v: not isinstance(v, bool) and (
            isinstance(v, int) or isinstance(v, float) and v.is_integer()),
        "number": lambda v: not isinstance(v, bool) and (
            isinstance(v, int) or isinstance(v, float) and math.isfinite(v)),
        "boolean": lambda v: isinstance(v, bool),
    }
    expected = rule.get("type", [])
    expected = [expected] if isinstance(expected, str) else expected
    if expected and not any(types[kind](value) for kind in expected):
        return [f"{location}: expected {' or '.join(expected)}"]
    errors = []
    if "const" in rule and value != rule["const"]:
        errors.append(f"{location}: unsupported version")
    if isinstance(value, str) and "pattern" in rule:
        pattern = rule["pattern"]
        match = re.fullmatch if pattern.startswith("^") and pattern.endswith("$") else re.search
        if not match(pattern, value):
            errors.append(f"{location}: does not match the required format")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            errors.append(f"{location}: must not be empty")
        if rule.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            errors.append(f"{location}: duplicate values")
        for index, item in enumerate(value):
            errors.extend(validate(item, rule.get("items", {}), schema, f"{location}[{index}]"))
    if isinstance(value, dict):
        for key in rule.get("required", []):
            if key not in value:
                errors.append(f"{location}.{key}: required")
        properties = rule.get("properties", {})
        additional = rule.get("additionalProperties", True)
        for key, item in value.items():
            if "propertyNames" in rule:
                errors.extend(validate(key, rule["propertyNames"], schema, f"{location} field name"))
            if key in properties:
                errors.extend(validate(item, properties[key], schema, f"{location}.{key}"))
            elif additional is False:
                errors.append(f"{location}: unknown property {key}")
            elif isinstance(additional, dict):
                errors.extend(validate(item, additional, schema, f"{location}.{key}"))
    return errors


def load_config(payload, schema):
    # Validate the envelope separately so one identifiable bad route cannot block others.
    envelope = dict(schema)
    envelope["properties"] = dict(schema["properties"])
    envelope["properties"]["services"] = {"type": "array"}
    errors = validate(payload, envelope, schema, "config")
    if errors:
        raise ValueError("; ".join(errors))
    seen = {service["service_id"].lower() for service in payload.get("ignored_services", [])}
    if len(seen) != len(payload.get("ignored_services", [])):
        raise ValueError("Duplicate ignored service IDs")
    valid, blocked = [], []
    for index, service in enumerate(payload["services"]):
        location = f"config.services[{index}]"
        if not isinstance(service, dict):
            raise ValueError(f"{location}: expected an object with a service_id")
        identity_errors = validate(service.get("service_id"), schema["$defs"]["id"], schema,
                                   f"{location}.service_id")
        if identity_errors:
            raise ValueError("; ".join(identity_errors))
        service_id = service["service_id"].lower()
        if service_id in seen:
            raise ValueError("Duplicate service ID or conflicting process/ignore configuration")
        seen.add(service_id)
        errors = validate(service, schema["$defs"]["service"], schema, location)
        if not errors:
            route = service["route"]
            if route["area_path"].split("\\", 1)[0] != route["project"]:
                errors.append(f"{location}.route.area_path: must belong to the configured project")
            service_fields = list(route.get("service_fields", {}).values())
            default_fields = set(route.get("default_fields", {}))
            clear_fields = set(route.get("clear_for_ordinary_requests", []))
            if len(set(service_fields)) != len(service_fields):
                errors.append(f"{location}.route.service_fields: name and ID fields must differ")
            if (default_fields | clear_fields | set(service_fields)) & MANAGED_FIELDS:
                errors.append(f"{location}.route: field rules must not override managed item fields")
            if (default_fields | clear_fields) & set(service_fields):
                errors.append(f"{location}.route: field rules conflict with verified service fields")
        if errors:
            blocked.append({"service_id": service_id,
                            "service_name": service.get("service_name")
                            if isinstance(service.get("service_name"), str) else None,
                            "errors": errors})
        else:
            valid.append({**service, "service_id": service_id})
    return {
        "status": "partial" if blocked and valid else "blocked" if blocked else "ready",
        "services": valid,
        "blocked_services": blocked,
        "ignored_services": [
            {**service, "service_id": service["service_id"].lower()}
            for service in payload.get("ignored_services", [])
        ],
    }


def partition_ownership(ownership, config, schema):
    if not isinstance(ownership, dict) or set(ownership) != {"subscription_ids", "rows"}:
        raise ValueError("Ownership input requires exactly subscription_ids and rows")
    requested = ownership["subscription_ids"]
    if not isinstance(requested, list) or not isinstance(ownership["rows"], list):
        raise ValueError("Ownership subscription_ids and rows must be arrays")
    for identifier in requested:
        if validate(identifier, schema["$defs"]["id"], schema, "subscription_id"):
            raise ValueError("Ownership subscription_ids must contain subscription GUIDs")
    requested = list(dict.fromkeys(identifier.lower() for identifier in requested))
    by_subscription = {identifier: [] for identifier in requested}
    for row in ownership["rows"]:
        if not isinstance(row, dict):
            raise ValueError("Each ownership row must be an object")
        identifier = row.get("SubscriptionId")
        if not isinstance(identifier, str) or identifier.lower() not in by_subscription:
            raise ValueError("Ownership row is outside the authorized subscription IDs")
        if any(value is not None and not isinstance(value, str)
               for key, value in row.items() if key in OWNERSHIP_FIELDS):
            raise ValueError("Ownership query fields must be strings or null")
        safe_row = {key: row.get(key) for key in OWNERSHIP_FIELDS}
        if safe_row not in by_subscription[identifier.lower()]:
            by_subscription[identifier.lower()].append(safe_row)
    routes = {entry["service_id"]: entry for entry in config["services"]}
    blocked = {entry["service_id"]: entry for entry in config["blocked_services"]}
    ignored = {entry["service_id"] for entry in config["ignored_services"]}
    work = {key: [] for key in ("process", "extras", "ignored", "blocked", "unresolved")}
    grouped = {}
    for identifier, rows in by_subscription.items():
        if len(rows) != 1:
            reason = "No ownership mapping returned" if not rows else "Conflicting ownership rows"
            work["unresolved"].append({"subscription_id": identifier, "reason": reason, "rows": rows})
            continue
        row = rows[0]
        canonical_id = row.get("ServiceTreeServiceId")
        if (validate(canonical_id, schema["$defs"]["id"], schema, "ServiceTreeServiceId")
                or not (row.get("ServiceName") or "").strip()
                or row.get("ServiceTreeLevel") not in {"Service", "Component", "MicroService"}
                or validate(row.get("ServiceId"), schema["$defs"]["id"], schema, "ServiceId")):
            work["unresolved"].append({
                "subscription_id": identifier, "reason": "Incomplete Service Tree hierarchy",
                "rows": rows,
            })
            continue
        service_id = canonical_id.lower()
        if row["ServiceTreeLevel"] == "Service" and row["ServiceId"].lower() != service_id:
            work["unresolved"].append({
                "subscription_id": identifier, "reason": "Inconsistent Service Tree service IDs",
                "rows": rows,
            })
            continue
        category = ("ignored" if service_id in ignored else "blocked" if service_id in blocked
                    else "process" if service_id in routes else "extras")
        key = (category, service_id)
        if key not in grouped:
            group = {"service_id": service_id, "service_name": row["ServiceName"], "subscriptions": []}
            if category == "process":
                group["route"] = routes[service_id]["route"]
            elif category == "blocked":
                group["errors"] = blocked[service_id]["errors"]
            work[category].append(group)
            grouped[key] = group
        grouped[key]["subscriptions"].append(row)
    return work


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Override the native private configuration path")
    parser.add_argument("--ownership", help="Ownership JSON file, or - for stdin; no lookup is performed")
    args = parser.parse_args(argv)
    try:
        path = (args.config.expanduser() if args.config else default_config_path()).resolve()
        schema = read_json(SCHEMA_PATH)
        if not path.is_file():
            raise ValueError(f"Private configuration not found: {path}. "
                             "Create it from the documented example; no services are implicitly enabled.")
        config = load_config(read_json(path), schema)
        result = {"config_path": str(path), **config}
        if args.ownership:
            result["work"] = partition_ownership(read_json(args.ownership), config, schema)
        output = json.dumps(result, ensure_ascii=True, allow_nan=False)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
