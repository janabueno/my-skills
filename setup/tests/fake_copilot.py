#!/usr/bin/env python3
"""Emulates only Copilot skill listing and registration for isolated setup tests."""

import json
import os
from pathlib import Path
import sys


home = Path(os.environ["COPILOT_HOME"])
settings_path = home / "settings.json"
settings = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
arguments = sys.argv[1:]
if arguments[:3] == ["skill", "list", "--json"]:
    skills = []
    roots = []
    legacy = home / "skills"
    if legacy.is_dir():
        roots.append((legacy, "personal-copilot"))
    roots.extend((Path(value), "custom") for value in settings.get("skillDirectories", []))
    disabled_path = home / "disabled-skills.json"
    disabled = set(json.loads(disabled_path.read_text(encoding="utf-8"))) if disabled_path.exists() else set()
    for root, source in roots:
        if not root.is_dir():
            continue
        directories = [root] if (root / "SKILL.md").is_file() else sorted(root.iterdir())
        for directory in directories:
            skill_file = directory / "SKILL.md"
            if not skill_file.is_file():
                continue
            text = skill_file.read_text(encoding="utf-8")
            name_line = next(line for line in text.splitlines() if line.startswith("name:"))
            name = name_line.split(":", 1)[1].strip()
            skills.append(
                {
                    "name": name,
                    "path": str(directory),
                    "source": source,
                    "enabled": name not in disabled,
                }
            )
    print(json.dumps(skills))
elif arguments[:2] == ["skill", "add"]:
    directory = str(Path(arguments[2]).resolve())
    if os.environ.get("FAKE_COPILOT_FAIL_ADD") == directory:
        print("synthetic add failure", file=sys.stderr)
        raise SystemExit(7)
    paths = settings.setdefault("skillDirectories", [])
    if directory not in paths:
        paths.append(directory)
    home.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(settings), encoding="utf-8")
elif arguments[:2] == ["skill", "remove"]:
    directory = str(Path(arguments[2]).resolve())
    if os.environ.get("FAKE_COPILOT_FAIL_REMOVE") == directory:
        print("synthetic remove failure", file=sys.stderr)
        raise SystemExit(7)
    settings["skillDirectories"] = [
        value for value in settings.get("skillDirectories", [])
        if str(Path(value).resolve()) != directory
    ]
    settings_path.write_text(json.dumps(settings), encoding="utf-8")
elif len(arguments) == 3 and arguments[:2] == ["skill", "enable"]:
    disabled_path = home / "disabled-skills.json"
    disabled = set(json.loads(disabled_path.read_text(encoding="utf-8"))) if disabled_path.exists() else set()
    disabled.discard(arguments[2])
    disabled_path.write_text(json.dumps(sorted(disabled)), encoding="utf-8")
elif len(arguments) == 3 and arguments[:2] == ["skill", "disable"]:
    disabled_path = home / "disabled-skills.json"
    disabled = set(json.loads(disabled_path.read_text(encoding="utf-8"))) if disabled_path.exists() else set()
    disabled.add(arguments[2])
    disabled_path.write_text(json.dumps(sorted(disabled)), encoding="utf-8")
else:
    raise SystemExit(f"unsupported fake command: {arguments}")
