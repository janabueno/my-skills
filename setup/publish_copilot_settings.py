#!/usr/bin/env python3
"""Preview or export approved local settings and marketplace plugin selection to Git.

Excludes runtime state and authentication. Apply writes portable manifests only;
it does not commit, push, install plugins, or change local configuration.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

sys.dont_write_bytecode = True

import configure_copilot_skills as skills
from portable_config import plugin_manifest, portable_settings


def export(settings, inventory):
    portable = portable_settings(settings)
    if "allowedUrls" in portable:
        portable["allowedUrls"] = [
            value for value in portable["allowedUrls"]
            if urlsplit(value).hostname not in {"docs.anthropic.com", "code.claude.com"}
        ]
    if not isinstance(inventory, list):
        raise skills.SetupError("Plugin inventory must be an array.")
    plugins = []
    for entry in inventory:
        if not isinstance(entry, dict):
            raise skills.SetupError("Plugin inventory returned invalid metadata.")
        if entry.get("source") != "installed":
            continue
        if not entry.get("marketplace"):
            print(f"Not exported: {entry.get('name', 'unnamed plugin')} has no reproducible marketplace source.")
            continue
        plugins.append({"source": f"{entry['name']}@{entry['marketplace']}", "enabled": entry["enabled"]})
    document = {"plugins": sorted(plugins, key=lambda entry: entry["source"].casefold())}
    plugin_manifest(document)
    return portable, document


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings-path", type=Path,
                        default=Path(os.environ.get("COPILOT_SETTINGS_PATH", Path.home() / ".copilot" / "settings.json")))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = subprocess.run(["copilot", "plugin", "list", "--json"], capture_output=True, text=True, check=False)
        if result.returncode:
            raise skills.SetupError("Cannot read installed plugin inventory; nothing was exported.")
        settings, plugins = export(skills.read_json(args.settings_path), json.loads(result.stdout))
        root = Path(__file__).resolve().parents[1] / "config"
        print(f"Portable export: {root / 'settings.shared.json'} and {root / 'plugins.shared.json'}")
        print("Exports only approved settings and reproducible plugins; no skill paths, credentials, or caches.")
        print("Settings fields: " + ", ".join(sorted(settings)))
        for entry in plugins["plugins"]:
            print(f"Selected plugin: {entry['source']}; enabled={entry['enabled']}")
        if args.apply:
            skills.write_json_atomic(root / "settings.shared.json", settings)
            skills.write_json_atomic(root / "plugins.shared.json", plugins)
            print("Exported. Review the Git diff and publish explicitly.")
        else:
            print("Preview only; use --apply to export.")
        return 0
    except (skills.SetupError, OSError, ValueError, KeyError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
