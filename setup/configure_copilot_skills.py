#!/usr/bin/env python3
"""Link Git-backed personal Copilot skills with durable pre-change rollback state."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PERSONAL_REPOSITORY = "my-skills"
COLLECTIONS = {"personal": (PERSONAL_REPOSITORY, Path("skills"))}
PERSONAL_SKILLS = {
    "eli5-first",
    "email-to-ado",
    "human-facing-document-reviewer",
    "mcp-authentication-troubleshooter",
    "repository-document-reviewer",
    "session-closeout",
    "session-finder",
}
STATE_NAME = "skills-setup-state.json"


class SetupError(Exception):
    """An expected preflight, CLI, or recovery failure."""


def console(message: str = "", *, color: str | None = None, file=None) -> None:
    stream = file if file is not None else sys.stdout
    if color and stream.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb":
        message = f"\033[{color}m{message}\033[0m"
    print(message, file=stream)


def canonical(path: Path) -> Path:
    return path.expanduser().resolve(strict=False)


def is_junction(path: Path) -> bool:
    checker = getattr(path, "is_junction", None)
    return bool(checker and checker())


def link_kind(value: str | None) -> str:
    normalized = (value or "symlink").strip().lower()
    if normalized in {"junction", "symlink"}:
        return normalized
    if normalized == "symboliclink":
        return "symlink"
    return "symlink"


def remove_directory_link(path: Path) -> None:
    if path.is_symlink():
        path.unlink()
        return
    if is_junction(path):
        os.rmdir(path)
        return
    raise SetupError(f"Refusing to alter non-link Copilot skills path: {path}")


def create_directory_link(path: Path, target: Path, kind: str) -> None:
    kind = link_kind(kind)
    if os.name == "nt" and kind == "junction":
        escaped_path = str(path).replace("'", "''")
        escaped_target = str(target).replace("'", "''")
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                f"New-Item -ItemType Junction -Path '{escaped_path}' -Target '{escaped_target}' -ErrorAction Stop | Out-Null",
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode:
            detail = (result.stderr or result.stdout).strip()
            raise SetupError(f"Cannot create junction at {path}: {detail or 'unknown error'}")
        return
    os.symlink(target, path, target_is_directory=True)


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as error:
        raise SetupError(f"Unable to read valid JSON from {path}: {error}") from error


def write_json_atomic(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2)
            stream.write("\n")
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def invoke_copilot(arguments: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["copilot", *arguments],
        cwd=Path.home(),
        text=True,
        capture_output=True,
        check=False,
    )
    if check and result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise SetupError(
            f"copilot {' '.join(arguments)} failed with exit code {result.returncode}"
            + (f": {detail}" if detail else "")
        )
    return result


def list_skills() -> list[dict[str, Any]]:
    result = invoke_copilot(["skill", "list", "--json"])
    try:
        skills = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise SetupError("Copilot returned invalid JSON for its skill inventory.") from error
    if not isinstance(skills, list):
        raise SetupError("Copilot's skill inventory must be a JSON array.")
    for skill in skills:
        if not isinstance(skill, dict) or not all(
            isinstance(skill.get(key), str) for key in ("name", "path")
        ) or not isinstance(skill.get("enabled"), bool):
            raise SetupError("Copilot returned incomplete skill metadata.")
    return skills


def load_manifest(path: Path) -> list[dict[str, Any]]:
    document = read_json(path)
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise SetupError("The selection manifest must be an object with schema_version 1.")
    entries = document.get("collections")
    if not isinstance(entries, list):
        raise SetupError("The selection manifest must contain a collections array.")
    by_id: dict[str, dict[str, Any]] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise SetupError("Each collection entry must be an object.")
        collection_id = entry.get("id")
        if collection_id not in COLLECTIONS or collection_id in by_id:
            raise SetupError(f"Unknown or duplicate collection id: {collection_id!r}")
        repository, expected_path = COLLECTIONS[collection_id]
        if entry.get("repository") != repository or entry.get("path") != expected_path.as_posix():
            raise SetupError(f"Collection {collection_id!r} has an unexpected repository path.")
        if not isinstance(entry.get("enabled"), bool):
            raise SetupError(f"Collection {collection_id!r} must have a boolean enabled value.")
        names = entry.get("re-enable-skills")
        if not isinstance(names, list) or not all(
            isinstance(name, str) and name for name in names
        ) or len(set(names)) != len(names):
            raise SetupError(f"Collection {collection_id!r} has invalid re-enable-skills.")
        by_id[collection_id] = entry
    if set(by_id) != set(COLLECTIONS):
        raise SetupError("The manifest must declare the personal collection.")
    return [by_id[key] for key in COLLECTIONS if by_id[key]["enabled"]]


def skill_names(root: Path) -> dict[str, Path]:
    if not root.is_dir():
        raise SetupError(f"Selected skill directory does not exist: {root}")
    result: dict[str, Path] = {}
    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        skill_file = child / "SKILL.md"
        if not skill_file.is_file():
            continue
        try:
            content = skill_file.read_text(encoding="utf-8")
        except OSError as error:
            raise SetupError(f"Cannot read skill metadata: {skill_file}") from error
        if not content.startswith("---\n"):
            raise SetupError(f"Skill metadata must start with YAML frontmatter: {skill_file}")
        end = content.find("\n---", 4)
        if end < 0:
            raise SetupError(f"Skill metadata frontmatter is not closed: {skill_file}")
        fields = {}
        for line in content[4:end].splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip().strip("\"'")
        if fields.get("name") != child.name or not fields.get("description"):
            raise SetupError(f"Skill name/description does not match its directory: {skill_file}")
        if child.name in result:
            raise SetupError(f"Duplicate skill name {child.name!r} in {root}")
        result[child.name] = canonical(child)
    if not result:
        raise SetupError(f"No valid skills were found in {root}")
    return result


def registered_directories(copilot_home: Path) -> set[Path]:
    settings_path = copilot_home / "settings.json"
    if not settings_path.is_file():
        return set()
    settings = read_json(settings_path)
    if not isinstance(settings, dict):
        raise SetupError("Copilot settings must contain a JSON object.")
    values = settings.get("skillDirectories", [])
    if not isinstance(values, list) or not all(isinstance(item, str) for item in values):
        raise SetupError("Copilot skillDirectories must be an array of paths.")
    return {canonical(Path(item)) for item in values}


def is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def inspect_legacy_link(link: Path, target: Path | None) -> dict[str, str] | None:
    if not os.path.lexists(link):
        return None
    if not (link.is_symlink() or is_junction(link)):
        raise SetupError(f"Refusing to alter non-link Copilot skills path: {link}")
    actual = canonical(link)
    if target is None or actual != canonical(target):
        raise SetupError(f"Copilot skills link does not match the declared legacy target: {link}")
    return {"path": str(link), "target": str(actual), "type": "junction" if is_junction(link) else "symlink"}


def preflight(args: argparse.Namespace) -> dict[str, Any]:
    if not shutil.which("copilot"):
        raise SetupError("The copilot CLI was not found on PATH.")
    manifest_path = canonical(args.manifest)
    selected = load_manifest(manifest_path)
    repos_root = canonical(args.repos_root)
    resolved: dict[str, dict[str, Any]] = {}
    all_names: dict[str, Path] = {}
    for entry in selected:
        repository, relative = COLLECTIONS[entry["id"]]
        repository_root = canonical(repos_root / repository)
        root = canonical(repository_root / relative)
        if not is_within(root, repository_root):
            raise SetupError(f"Selected collection escapes its repository: {root}")
        names = skill_names(root)
        for name, path in names.items():
            if name in all_names:
                raise SetupError(f"Duplicate selected skill name {name!r}.")
            all_names[name] = path
        resolved[entry["id"]] = {
            "directory": str(root),
            "repository": repository,
            "names": names,
            "requested": entry["re-enable-skills"],
        }
    if "personal" not in resolved or not PERSONAL_SKILLS.issubset(resolved["personal"]["names"]):
        raise SetupError("The selected personal collection is missing one or more expected skills.")
    for name in resolved["personal"]["requested"]:
        if name not in resolved["personal"]["names"]:
            raise SetupError(f"Requested personal skill is missing: {name}")

    copilot_home = canonical(Path(os.environ.get("COPILOT_HOME", Path.home() / ".copilot")))
    link = copilot_home / "skills"
    legacy_target = canonical(args.legacy_skills_target) if args.legacy_skills_target else None
    personal_root = Path(resolved["personal"]["directory"])
    linked = (link.is_symlink() or is_junction(link)) and canonical(link) == personal_root
    legacy = None if linked else inspect_legacy_link(link, legacy_target)
    existing = registered_directories(copilot_home)
    skills = list_skills()
    for skill in skills:
        skill_path = canonical(Path(skill["path"]))
        if legacy and is_within(skill_path, Path(legacy["target"])):
            continue
        if skill["name"] in all_names and skill_path != all_names[skill["name"]]:
            raise SetupError(
                f"Skill name collision for {skill['name']!r} at {skill_path}; "
                "resolve it before changing the global skill source."
            )
    for directory in sorted(existing - {personal_root}):
        if not directory.is_dir():
            print(f'Missing custom skill directory; remove it explicitly: copilot skill remove "{directory}"')
    requested_enabled = {}
    for name in resolved["personal"]["requested"]:
        requested_enabled[name] = next(
            (skill["enabled"] for skill in skills
             if skill["name"] == name),
            None,
        )
    return {
        "manifest": str(manifest_path),
        "repos_root": str(repos_root),
        "copilot_home": str(copilot_home),
        "legacy": legacy,
        "selected": resolved,
        "link": link,
        "target": personal_root,
        "linked": linked,
        "registered": existing,
        "requested_enabled": requested_enabled,
    }


def print_plan(plan: dict[str, Any]) -> None:
    console("\nSkills", color="36")
    print(f"Manifest: {plan['manifest']}")
    action = "Keep" if plan["linked"] else "Create"
    print(f"{action} personal skills link: {plan['link']} -> {plan['target']}")
    if plan["target"] in plan["registered"]:
        print(f"Replace duplicate custom registration: {plan['target']}")
    if plan["legacy"]:
        print(
            "Detach Copilot skills link "
            f"{plan['legacy']['path']} -> {plan['legacy']['target']} (target is preserved)"
        )
    else:
        print("No legacy Copilot skills link needs detaching.")
    for name, enabled in plan["requested_enabled"].items():
        status = "already enabled" if enabled is True else (
            "currently disabled" if enabled is False else "not yet registered"
        )
        print(f"Enable {name}: {status}")


def restore_link(legacy: dict[str, str] | None) -> None:
    if not legacy:
        return
    link = Path(legacy["path"])
    target = Path(legacy["target"])
    kind = link_kind(legacy.get("type"))
    if os.path.lexists(link):
        if (link.is_symlink() or is_junction(link)) and canonical(link) == target:
            return
        raise SetupError(f"Cannot restore legacy link; path is occupied: {link}")
    if not target.is_dir():
        raise SetupError(f"Cannot restore legacy link; target is missing: {target}")
    link.parent.mkdir(parents=True, exist_ok=True)
    create_directory_link(link, target, kind)


def set_enabled(name: str, enabled: bool) -> None:
    invoke_copilot(["skill", "enable" if enabled else "disable", name])


def rollback_state(state: dict[str, Any]) -> None:
    home = canonical(Path(state.get("copilot_home") or state.get("copilotHome")))
    current = registered_directories(home)
    if installed := state.get("installed_target"):
        link = home / "skills"
        if os.path.lexists(link):
            if (link.is_symlink() or is_junction(link)) and canonical(link) == Path(installed):
                remove_directory_link(link)
            elif not (
                state.get("legacy") and (link.is_symlink() or is_junction(link))
                and canonical(link) == Path(state["legacy"]["target"])
            ):
                raise SetupError(f"Previously managed skills link was changed locally: {link}")
    for directory in state.get("added_directories", []):
        path = canonical(Path(directory))
        if path not in current:
            continue
        invoke_copilot(["skill", "remove", str(path)])
    restore_link(state.get("legacy"))
    if (removed := state.get("removed_registration")) and Path(removed) not in current:
        invoke_copilot(["skill", "add", removed])
    for name, enabled in state.get("previous_enablement", {}).items():
        if enabled is None:
            continue
        set_enabled(name, bool(enabled))


def apply(plan: dict[str, Any]) -> None:
    home = Path(plan["copilot_home"])
    state_path = home / STATE_NAME
    prior_state = read_json(state_path) if state_path.is_file() else None
    if isinstance(prior_state, dict) and prior_state.get("copilotHome") and not prior_state.get("copilot_home"):
        prior_state = dict(prior_state)
        prior_state["copilot_home"] = prior_state["copilotHome"]
    if prior_state and prior_state.get("status") in ("applying", "rollback_incomplete"):
        raise SetupError(
            "A previous setup did not finish cleanly. Run --rollback before retrying --apply. "
            f"Recovery metadata: {state_path}"
        )
    target = plan["target"]
    state = prior_state if prior_state and prior_state.get("status") == "applied" else {
        "schema_version": 1,
        "copilot_home": str(home),
        "legacy": None,
        "previous_enablement": {},
    }
    if state.get("installed_target") and Path(state["installed_target"]) != target:
        raise SetupError("The managed skills link changed sources. Run --rollback before moving the clone.")
    for name, enabled in plan["requested_enabled"].items():
        state.setdefault("previous_enablement", {}).setdefault(name, enabled)
    if not plan["linked"]:
        state["installed_target"] = str(target)
        if state.get("legacy") is None:
            state["legacy"] = plan["legacy"]
    if target in plan["registered"] and str(target) not in state.get("added_directories", []):
        state["removed_registration"] = str(target)
    state["status"] = "applying"
    write_json_atomic(state_path, state)
    try:
        if plan["legacy"]:
            remove_directory_link(Path(plan["legacy"]["path"]))
            print(f"Detached legacy Copilot skills link; source content remains at {plan['legacy']['target']}.")
        if not plan["linked"]:
            plan["link"].parent.mkdir(parents=True, exist_ok=True)
            create_directory_link(plan["link"], target, "junction" if os.name == "nt" else "symlink")
        if target in plan["registered"]:
            invoke_copilot(["skill", "remove", str(target)])
        for name, previous in plan["requested_enabled"].items():
            if previous is not True:
                set_enabled(name, True)
                print(f"Enabled {name}.")
        verify(plan)
        state["status"] = "applied"
        write_json_atomic(state_path, state)
    except Exception as error:
        try:
            rollback_state(state)
            state["status"] = "rolled_back_after_failure"
            write_json_atomic(state_path, state)
        except Exception as rollback_error:
            state["status"] = "rollback_incomplete"
            write_json_atomic(state_path, state)
            raise SetupError(
                f"Setup failed ({error}); automatic rollback also failed ({rollback_error}). "
                f"Recovery metadata: {state_path}"
            ) from error
        raise SetupError(
            f"Setup failed and the changed skill registration/link state was rolled back: {error}. "
            f"Recovery metadata: {state_path}"
        ) from error
    console(f"\nSkill setup complete. Recovery metadata: {state_path}", color="32")


def verify(plan: dict[str, Any]) -> None:
    link, target = plan["link"], plan["target"]
    if not (link.is_symlink() or is_junction(link)) or canonical(link) != target:
        raise SetupError(f"Expected personal skills link: {link} -> {target}")
    if target in registered_directories(Path(plan["copilot_home"])):
        raise SetupError(f"Duplicate custom skill registration remains: {target}")
    skills = list_skills()
    expected: dict[str, Path] = {}
    for data in plan["selected"].values():
        expected.update(data["names"])
    found: dict[str, dict[str, Any]] = {}
    legacy = plan["legacy"]
    legacy_root = Path(legacy["target"]) if legacy else None
    for skill in skills:
        skill_path = canonical(Path(skill["path"]))
        if legacy_root and is_within(skill_path, legacy_root):
            raise SetupError(f"Legacy OneDrive skill is still globally discoverable: {skill_path}")
        if skill["name"] in expected:
            if skill_path != expected[skill["name"]]:
                raise SetupError(
                    f"Skill {skill['name']!r} resolved from unexpected path {skill_path}."
                )
            if skill["name"] in found:
                raise SetupError(f"Skill {skill['name']!r} is available more than once.")
            found[skill["name"]] = skill
    missing = set(expected) - set(found)
    if missing:
        raise SetupError(f"Copilot did not discover selected skills: {', '.join(sorted(missing))}")
    disabled = [
        name for name in plan["requested_enabled"]
        if not found[name]["enabled"]
    ]
    if disabled:
        raise SetupError(f"Requested personal skills are unexpectedly disabled: {', '.join(sorted(disabled))}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Link the selected Git-backed personal Copilot skill collection."
    )
    parser.add_argument("--manifest", type=Path,
                        default=Path(__file__).resolve().parents[1] / "config" / "skills.shared.json")
    parser.add_argument("--repos-root", type=Path, default=ROOT.parent)
    parser.add_argument("--legacy-skills-target", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--apply", action="store_true", help="Apply changes; otherwise only preview.")
    action.add_argument("--verify", action="store_true", help="Verify the personal link and CLI discovery.")
    action.add_argument("--rollback", action="store_true", help="Undo the last successful setup.")
    args = parser.parse_args(argv)
    try:
        if args.rollback:
            home = canonical(Path(os.environ.get("COPILOT_HOME", Path.home() / ".copilot")))
            state_path = home / STATE_NAME
            if not state_path.is_file():
                raise SetupError(f"No recovery state exists at {state_path}")
            state = read_json(state_path)
            if state.get("status") in {"rolled_back", "rolled_back_after_failure"}:
                console("\nSkills setup was already rolled back.", color="32")
                return 0
            rollback_state(state)
            state["status"] = "rolled_back"
            write_json_atomic(state_path, state)
            console(f"\nRollback complete. Recovery metadata retained at {state_path}", color="32")
            return 0
        plan = preflight(args)
        if args.verify:
            verify(plan)
            console("\nPersonal skills link and CLI discovery verified.", color="32")
        elif args.apply:
            print_plan(plan)
            apply(plan)
        else:
            print_plan(plan)
            console("\nDefault is preview only; pass --apply (-Apply in PowerShell) to make these changes.", color="33")
        return 0
    except (SetupError, OSError, ValueError) as error:
        console(f"\nERROR: {error}", color="31", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
