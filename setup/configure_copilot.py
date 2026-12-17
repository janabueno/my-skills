#!/usr/bin/env python3
"""Preview/apply Git-backed personal Copilot files, skills, settings, and plugins.

Application refreshes clean stable clones and links portable MCP configuration
to Git. Recovery metadata and original local files stay local; credentials,
Git updates, and unrelated installation state are not exported.
"""

import sys

sys.dont_write_bytecode = True

if sys.version_info < (3, 12):
    raise SystemExit("Personal Copilot setup requires Python 3.12 or newer.")

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tomllib
import uuid

import configure_copilot_skills as skills
from git_clones import git, refresh_clones
from portable_config import check_portable, check_text, merge_settings, plugin_manifest, portable_settings


ROOT = Path(__file__).resolve().parents[1]
STATE_NAME = "personal-setup-state.json"
WINDOWS = sys.platform == "win32"


def command(arguments):
    result = subprocess.run(arguments, capture_output=True, text=True, check=False)
    if result.returncode:
        native_command = subprocess.list2cmdline(list(map(str, arguments))) if WINDOWS else shlex.join(map(str, arguments))
        raise skills.SetupError(f"{Path(arguments[0]).name} command failed (exit {result.returncode}). "
                                f"Run this command for native diagnostics: {native_command}")
    return result.stdout


def knowledge_root(argument=None):
    if argument:
        return Path(argument).expanduser().resolve()
    for name in ("OneDriveCommercial", "OneDrive"):
        if os.environ.get(name):
            return (Path(os.environ[name]) / "copilot").resolve()
    candidate = Path.home() / "Library" / "CloudStorage" / "OneDrive-Microsoft" / "copilot"
    return candidate if candidate.is_dir() else None


def home_path():
    return Path(os.environ.get("COPILOT_HOME", Path.home() / ".copilot")).expanduser().absolute()


def require_local_home(home, knowledge):
    if is_link(home):
        raise skills.SetupError("COPILOT_HOME must be a local ordinary directory, not a link.")
    resolved = home.resolve()
    excluded = [ROOT]
    if not WINDOWS:
        excluded.append(Path.home() / "Library" / "CloudStorage" / "OneDrive-Microsoft")
    if knowledge:
        excluded.append(knowledge)
    excluded.extend(Path(os.environ[name]) for name in ("OneDriveCommercial", "OneDrive") if os.environ.get(name))
    if any(resolved.is_relative_to(path.resolve()) for path in excluded) or \
            any((parent / ".git").exists() for parent in [resolved, *resolved.parents]):
        raise skills.SetupError("Recovery and runtime state must stay outside Git and OneDrive.")


def same_file(path, target):
    return path.exists() and target.exists() and os.path.samefile(path, target)


def is_link(path):
    return path.is_symlink() or path.is_junction()


def remove_link(path):
    if path.is_junction():
        os.rmdir(path)
    else:
        path.unlink()


def create_link(path, target):
    path.parent.mkdir(parents=True, exist_ok=True)
    if WINDOWS:
        command(["powershell.exe", "-NoProfile", "-File", str(ROOT / "setup" / "link-copilot-path.ps1"),
                 "-Path", str(path), "-Target", str(target)])
    else:
        path.symlink_to(target, target_is_directory=target.is_dir())


def save(state):
    skills.write_json_atomic(Path(state["home"]) / STATE_NAME, state)


def unchanged_managed_file(path, entry):
    original = entry["original"]
    if original and original["type"] == "ordinary" and not Path(original["backup"]).exists():
        return False
    return not is_link(path) and path.is_file() and \
        hashlib.sha256(path.read_bytes()).hexdigest() in (
            entry.get("file_digest"), entry.get("pending_file_digest"),
        )


def install_link(path, target, state):
    key = str(path)
    entry = state["links"].get(key)
    digest = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
    if same_file(path, target):
        if entry and digest:
            entry["file_digest"] = digest
            entry.pop("pending_file_digest", None)
            save(state)
        return
    managed_file = entry is not None and unchanged_managed_file(path, entry)
    if entry is None:
        original = None
        if is_link(path):
            original = {"target": str(path.resolve()), "type": "link"}
        elif path.exists():
            if path.is_file():
                check_text(path.read_text(encoding="utf-8-sig"), "existing local configuration")
            backup = path.with_name(path.name + ".before-personal-setup-" + uuid.uuid4().hex)
            original = {"backup": str(backup), "type": "ordinary"}
        entry = {"original": original, "target": str(target)}
        state["links"][key] = entry
    else:
        if path.exists() and not same_file(path, Path(entry["target"])) and not managed_file:
            raise skills.SetupError(f"Previously managed link was changed locally: {path}")
        entry["target"] = str(target)
    if digest:
        entry["pending_file_digest"] = digest
    save(state)
    if is_link(path):
        remove_link(path)
    elif managed_file:
        path.unlink()
    elif path.exists():
        original = entry["original"]
        if original is None or original["type"] != "ordinary" or Path(original["backup"]).exists():
            raise skills.SetupError(f"Unexpected occupied setup destination: {path}")
        path.rename(original["backup"])
    create_link(path, target)
    if digest:
        entry["file_digest"] = digest
        entry.pop("pending_file_digest", None)
        save(state)


def load_configuration(root):
    config = root / "config"
    settings = portable_settings(skills.read_json(config / "settings.shared.json"))
    plugins = plugin_manifest(skills.read_json(config / "plugins.shared.json"))
    mcp_path = config / "mcp-config.json"
    if mcp_path.exists():
        mcp = skills.read_json(mcp_path)
        check_portable(mcp, "MCP configuration")
        if not isinstance(mcp, dict) or not isinstance(mcp.get("mcpServers"), dict):
            raise skills.SetupError("MCP configuration must have an mcpServers object.")
    agency_path = config / "agency" / "agency.toml"
    if agency_path.exists():
        check_portable(tomllib.loads(agency_path.read_text(encoding="utf-8")), "Agency configuration")
    for path in [root / "copilot-instructions.md", *(root / "instructions").glob("*.instructions.md")]:
        if not path.is_file():
            raise skills.SetupError(f"Instruction source is missing: {path}")
        check_text(path.read_text(encoding="utf-8"), "instruction source")
    if not (root / "instructions").is_dir():
        raise skills.SetupError("The instruction collection is missing.")
    return settings, plugins


def plugin_inventory():
    result = json.loads(command(["copilot", "plugin", "list", "--json"]))
    if not isinstance(result, list):
        raise skills.SetupError("Plugin inventory must be an array.")
    installed = {}
    for entry in result:
        if not isinstance(entry, dict):
            raise skills.SetupError("Plugin inventory returned invalid metadata.")
        if entry.get("source") == "installed" and entry.get("marketplace"):
            if not isinstance(entry.get("name"), str) or not isinstance(entry.get("enabled"), bool):
                raise skills.SetupError("Installed marketplace plugin metadata is incomplete.")
            installed[f"{entry['name']}@{entry['marketplace']}"] = entry["enabled"]
    return installed


def report_sources(entries, repos_root, manifest_plugins=None):
    skills.console("\nSources and local additions", color="36")
    desired = {str((repos_root / entry["repository"] / skills.COLLECTIONS[entry["id"]][1]).resolve()) for entry in entries}
    registered = skills.registered_directories(home_path())
    for collection_id, (repository, relative) in skills.COLLECTIONS.items():
        directory = (repos_root / repository / relative).resolve()
        if directory in registered and str(directory) not in desired:
            skills.console(f"Warning: {collection_id} remains registered but is not selected; additive setup will not remove it.", color="33")
    for entry in entries:
        clone = repos_root / entry["repository"]
        if not clone.is_dir():
            raise skills.SetupError(f"Selected clone is missing: {clone}")
        print(f"Selected clone {entry['repository']}: {git(clone, 'rev-parse', 'HEAD')}")
    for item in skills.list_skills():
        if str(Path(item["path"]).resolve()) not in {str((Path(directory) / item["name"]).resolve()) for directory in desired}:
            print(f"Local skill addition: {item['name']} ({item.get('source', 'unknown')})")
    if manifest_plugins is not None:
        selected = {entry["source"] for entry in manifest_plugins}
        for source in plugin_inventory():
            if source not in selected:
                print(f"Local plugin addition: {source}; preserved.")


def skill_command(args, root, action):
    arguments = ["--manifest", str(root / "config" / "skills.shared.json"), "--repos-root", str(args.repos_root)]
    if args.knowledge_root:
        arguments += ["--legacy-skills-target", str(args.knowledge_root / "skills")]
    if action:
        arguments.append("--" + action)
    if WINDOWS:
        ps_arguments = ["powershell.exe", "-NoProfile", "-File", str(root / "setup" / "configure-copilot-skills.ps1"),
                        "-ManifestPath", str(root / "config" / "skills.shared.json"), "-ReposRoot", str(args.repos_root)]
        if args.knowledge_root:
            ps_arguments += ["-LegacySkillsTarget", str(args.knowledge_root / "skills")]
        if action:
            ps_arguments += ["-" + action.capitalize()]
        print("\n" + command(ps_arguments).strip())
    else:
        if skills.main(arguments):
            raise skills.SetupError("Skill setup failed; retain its local recovery record.")


def settings_apply(home, shared, state):
    path = home / "settings.json"
    local = skills.read_json(path) if path.exists() else {}
    merged = merge_settings(local, shared)
    if state["settings"] is None:
        state["settings"] = {"arrays": {}, "values": {}}
    for key, value in shared.items():
        if key in ("allowedUrls", "disabledMcpServers"):
            additions = [item for item in value if item not in local.get(key, [])]
            owned = state["settings"]["arrays"].setdefault(key, [])
            owned.extend(item for item in additions if item not in owned)
        elif key == "extraKnownMarketplaces":
            for name, marketplace in value.items():
                record_value(state["settings"]["values"], f"marketplace:{name}",
                             local.get(key, {}), name, marketplace)
        else:
            record_value(state["settings"]["values"], key, local, key, value)
    save(state)
    skills.write_json_atomic(path, merged)


def record_value(records, record_key, original, key, value):
    if record_key not in records:
        previous = original.get(key)
        check_portable(previous, "previous managed value")
        records[record_key] = {"present": key in original, "previous": previous, "applied": value}
    else:
        records[record_key]["applied"] = value


def check_mcp_link(root, home, state):
    source = root / "config" / "mcp-config.json"
    if not source.is_file():
        return
    path = home / "mcp-config.json"
    if same_file(path, source):
        return
    entry = state.get("links", {}).get(str(path))
    if entry:
        if same_file(path, Path(entry["target"])) or unchanged_managed_file(path, entry):
            return
        raise skills.SetupError(f"Previously managed MCP link was changed locally: {path}")
    desired = skills.read_json(source)["mcpServers"]
    local = skills.read_json(path) if path.exists() else {"mcpServers": {}}
    if not isinstance(local, dict) or set(local) != {"mcpServers"} or \
            not isinstance(local["mcpServers"], dict):
        raise skills.SetupError("Existing MCP configuration needs manual review.")
    previous = state.get("mcp", {})
    for name, value in local["mcpServers"].items():
        if name not in desired or value != desired[name] and \
                not (name in previous and value == previous[name]["applied"]):
            raise skills.SetupError(
                f"Existing MCP definition needs manual review before linking: {name}. "
                "Preserve local definitions in a separate local --additional-mcp-config file, "
                "then remove them from mcp-config.json. No local definitions were overwritten."
            )


def mcp_apply(root, home, state):
    source = root / "config" / "mcp-config.json"
    if source.is_file():
        check_mcp_link(root, home, state)
        install_link(home / "mcp-config.json", source, state)
        print(f"MCP configuration: {home / 'mcp-config.json'} -> {source}")


def prepare_hooks(home, knowledge, state):
    target = home / "personal-hooks"
    existing = home / "hooks"
    if is_link(target):
        raise skills.SetupError("Generated hooks must be local, not a linked directory.")
    target.mkdir(parents=True, exist_ok=True)
    desired = {
        "version": 1,
        "hooks": {"sessionStart": [{"type": "prompt", "prompt": f"/add-dir {knowledge}"}]},
    } if knowledge and knowledge.is_dir() else None
    if existing.is_dir() and not same_file(existing, target):
        for path in existing.iterdir():
            if path.name == "session-workspace.json" and desired is not None and skills.read_json(path) == desired:
                continue
            if not path.is_file():
                raise skills.SetupError("Non-file hooks need manual migration; existing hooks were not removed.")
            check_text(path.read_text(encoding="utf-8-sig"), "existing hook")
            destination = target / path.name
            if destination.exists() and destination.read_bytes() != path.read_bytes():
                raise skills.SetupError(f"Conflicting local hook: {path.name}")
            if not destination.exists():
                shutil.copyfile(path, destination)
    if desired is not None:
        path = target / "session-workspace.json"
        if path.exists():
            current = skills.read_json(path)
            if current != desired and current != state.get("hook_document"):
                raise skills.SetupError("An unrelated session-workspace hook exists; review it before migration.")
        state["hook_document"] = desired
        save(state)
        skills.write_json_atomic(path, desired)
    else:
        skills.console("OneDrive knowledge is unavailable; no OneDrive access hook was generated.", color="33")
    return target


def agency_apply(root, home, state):
    directory = root / "config" / "agency"
    if not (directory / "agency.toml").is_file():
        return
    if WINDOWS:
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            if "agency_previous" not in state:
                try:
                    previous, _ = winreg.QueryValueEx(key, "AGENCY_GLOBAL_CONFIG_PATH")
                except FileNotFoundError:
                    previous = None
                state["agency_previous"] = previous
                save(state)
            winreg.SetValueEx(key, "AGENCY_GLOBAL_CONFIG_PATH", 0, winreg.REG_SZ, str(directory))
        os.environ["AGENCY_GLOBAL_CONFIG_PATH"] = str(directory)
    else:
        path = home / "agency-env.sh"
        if path.exists() and "agency_env_created" not in state:
            raise skills.SetupError(f"Existing Agency activation file needs manual review: {path}")
        if path.exists() and path.read_text() != agency_activation(directory):
            raise skills.SetupError(f"Agency activation file was changed locally: {path}")
        state["agency_env_created"] = True
        save(state)
        path.write_text(agency_activation(directory), encoding="utf-8")
        path.chmod(0o600)


def agency_activation(directory):
    return ("# Generated local Agency environment; source before launching Agency.\n"
            f"export AGENCY_GLOBAL_CONFIG_PATH={shlex.quote(str(directory))}\n")


def verify(root, args, shared, plugins):
    skills.console("\nVerification", color="36")
    home = home_path()
    for name, relative in (("copilot-instructions.md", "copilot-instructions.md"), ("instructions", "instructions")):
        if not same_file(home / name, root / relative):
            raise skills.SetupError(f"Instruction source is not installed: {home / name}")
        print(f"Instruction source: {home / name} -> {root / relative}")
    for name, relative in (("agents", "agents"),):
        source = root.joinpath(*relative.split("/"))
        if source.exists() and not same_file(home / name, source):
            raise skills.SetupError(f"Portable source is not installed: {home / name}")
    if (root / "config" / "mcp-config.json").exists():
        source = root / "config" / "mcp-config.json"
        if not same_file(home / "mcp-config.json", source):
            raise skills.SetupError("MCP configuration is not linked to the Git source; rerun setup with apply.")
        print(f"MCP source: {home / 'mcp-config.json'} -> {source}")
    local = skills.read_json(home / "settings.json")
    if merge_settings(local, shared) != local:
        raise skills.SetupError("Managed portable settings do not match the installed settings.")
    inventory = plugin_inventory()
    for entry in plugins:
        if inventory.get(entry["source"]) is not entry["enabled"]:
            raise skills.SetupError(f"Plugin selection is not installed: {entry['source']}")
    selected = skills.load_manifest(root / "config" / "skills.shared.json")
    verify_skill_sources(selected, args.repos_root)
    if not same_file(home / "hooks", home / "personal-hooks"):
        raise skills.SetupError("Generated local hook directory is not installed.")
    if args.knowledge_root and args.knowledge_root.is_dir():
        expected_hook = {
            "version": 1,
            "hooks": {"sessionStart": [{"type": "prompt", "prompt": f"/add-dir {args.knowledge_root}"}]},
        }
        if skills.read_json(home / "personal-hooks" / "session-workspace.json") != expected_hook:
            raise skills.SetupError("Generated OneDrive access hook does not match this computer's knowledge path.")
    if (root / "config" / "agency" / "agency.toml").exists():
        if WINDOWS:
            import winreg
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                    value, _ = winreg.QueryValueEx(key, "AGENCY_GLOBAL_CONFIG_PATH")
            except FileNotFoundError as error:
                raise skills.SetupError("Agency user environment is missing.") from error
            if Path(value).resolve() != (root / "config" / "agency").resolve():
                raise skills.SetupError("Agency user environment does not point to the Git configuration.")
        elif not (home / "agency-env.sh").exists():
            raise skills.SetupError("Agency activation file is missing.")
        else:
            if (home / "agency-env.sh").read_text() != agency_activation(root / "config" / "agency"):
                raise skills.SetupError("Agency activation file does not match the Git configuration.")
            print(f"\nAgency requires shell activation: . {shlex.quote(str(home / 'agency-env.sh'))}")
    skills.console("\nVerification passed.", color="32")
    print("Managed files, settings, plugin selection, and skill sources verified.")
    print("Not checked: Git trust and live tool authentication.")


def verify_skill_sources(selected, repos_root):
    found = skills.list_skills()
    for entry in selected:
        directory = repos_root / entry["repository"] / skills.COLLECTIONS[entry["id"]][1]
        for name, path in skills.skill_names(directory).items():
            matches = [item for item in found if item["name"] == name]
            if len(matches) != 1 or Path(matches[0]["path"]).resolve() != path or \
                    name in entry["re-enable-skills"] and not matches[0]["enabled"]:
                raise skills.SetupError(f"Selected skill is not uniquely available at its source or requested enablement is missing: {name}")


def rollback(home):
    path = home / STATE_NAME
    state = skills.read_json(path)
    if Path(state["home"]).absolute() != home.absolute() or \
            any(Path(destination).parent != home for destination in state["links"]):
        raise skills.SetupError("Recovery metadata does not belong to this local Copilot directory.")
    if state["status"] == "rolled_back":
        skills.console("\nBootstrap was already rolled back.", color="32")
        return
    state["status"] = "rolling_back"
    save(state)
    for destination, entry in reversed(list(state["links"].items())):
        if entry.get("restored"):
            continue
        link = Path(destination)
        original = entry["original"]
        if same_file(link, Path(entry["target"])) or unchanged_managed_file(link, entry):
            remove_link(link)
        elif link.exists() or is_link(link):
            raise skills.SetupError(f"Refusing to replace a changed path during rollback: {link}")
        if original and original["type"] == "link":
            create_link(link, Path(original["target"]))
        elif original and Path(original["backup"]).exists():
            Path(original["backup"]).rename(link)
        entry["restored"] = True
        save(state)
    if state["settings"] and not state.get("settings_restored"):
        settings_path = home / "settings.json"
        current = skills.read_json(settings_path)
        for key, additions in state["settings"]["arrays"].items():
            current[key] = [item for item in current.get(key, []) if item not in additions]
        for key, entry in state["settings"]["values"].items():
            if key.startswith("marketplace:"):
                container, name = current.setdefault("extraKnownMarketplaces", {}), key.split(":", 1)[1]
            else:
                container, name = current, key
            restore_value(container, name, entry)
        skills.write_json_atomic(settings_path, current)
        state["settings_restored"] = True
        save(state)
    if state.get("mcp") and not state.get("mcp_restored"):
        mcp_path = home / "mcp-config.json"
        if is_link(mcp_path) or same_file(mcp_path, ROOT / "config" / "mcp-config.json"):
            raise skills.SetupError("MCP configuration is linked; restore the ordinary local MCP file before rollback.")
        current = skills.read_json(mcp_path)
        for name, entry in state["mcp"].items():
            restore_value(current["mcpServers"], name, entry)
        skills.write_json_atomic(mcp_path, current)
        state["mcp_restored"] = True
        save(state)
    if WINDOWS and "agency_previous" in state:
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            if state["agency_previous"] is None:
                try:
                    winreg.DeleteValue(key, "AGENCY_GLOBAL_CONFIG_PATH")
                except FileNotFoundError:
                    pass
            else:
                winreg.SetValueEx(key, "AGENCY_GLOBAL_CONFIG_PATH", 0, winreg.REG_SZ, state["agency_previous"])
    elif state.get("agency_env_created"):
        (home / "agency-env.sh").unlink(missing_ok=True)
    state["status"] = "rolled_back"
    save(state)
    skills.console("\nBootstrap files and managed settings rolled back.", color="32")
    print("Use --skills-only --rollback for skill registration. Git and plugin installations were not rolled back.")


def restore_value(container, name, entry):
    if entry["present"] and container.get(name) == entry["previous"] or \
            not entry["present"] and name not in container:
        return
    if container.get(name) != entry["applied"]:
        raise skills.SetupError(f"Managed value changed locally; review before rollback: {name}")
    if entry["present"]:
        container[name] = entry["previous"]
    else:
        container.pop(name, None)


def apply(root, args, shared, plugins):
    skills.console("\nApplying personal configuration", color="36")
    home = home_path()
    require_local_home(home, args.knowledge_root)
    if is_link(home / "installed-plugins"):
        raise skills.SetupError("Plugin payloads must be local, not a linked/synchronized directory. Review installed-plugins before applying.")
    state_path = home / STATE_NAME
    prior = skills.read_json(state_path) if state_path.exists() else None
    if prior and prior["status"] in {"applying", "failed", "rolling_back"}:
        raise skills.SetupError("Previous bootstrap is unfinished. Run --rollback before retrying.")
    state = prior if prior and prior["status"] == "applied" else {
        "home": str(home), "status": "applying", "links": {}, "settings": None,
    }
    check_mcp_link(root, home, state)
    state["status"] = "applying"
    home.mkdir(parents=True, exist_ok=True)
    save(state)
    finished = False
    try:
        install_link(home / "copilot-instructions.md", root / "copilot-instructions.md", state)
        install_link(home / "instructions", root / "instructions", state)
        if (root / "agents").is_dir():
            install_link(home / "agents", root / "agents", state)
        mcp_apply(root, home, state)
        install_link(home / "hooks", prepare_hooks(home, args.knowledge_root, state), state)
        settings_apply(home, shared, state)
        installed = plugin_inventory()
        for entry in plugins:
            if entry["source"] not in installed:
                command(["copilot", "plugin", "install", entry["source"]])
            if installed.get(entry["source"]) is not entry["enabled"]:
                command(["copilot", "plugin", "enable" if entry["enabled"] else "disable", entry["source"]])
        agency_apply(root, home, state)
        skill_command(args, root, "apply")
        verify(root, args, shared, plugins)
        state["status"] = "applied"
        save(state)
        finished = True
    finally:
        if not finished:
            state["status"] = "failed"
            save(state)
            skills.console(f"\nBootstrap stopped; local recovery metadata: {state_path}. Run --rollback; skill recovery is separate.", color="31", file=sys.stderr)
    skills.console(f"\nSetup applied. Recovery metadata: {state_path}", color="32")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos-root", type=Path, default=Path.home() / "repos")
    parser.add_argument("--knowledge-root", type=Path)
    parser.add_argument("--skills-only", action="store_true")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--apply", action="store_true")
    actions.add_argument("--verify", action="store_true")
    actions.add_argument("--rollback", action="store_true")
    parser.add_argument("--restarted", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    args.repos_root = args.repos_root.expanduser().resolve()
    args.knowledge_root = knowledge_root(args.knowledge_root)
    try:
        mode = "Apply" if args.apply else "Verify" if args.verify else "Rollback" if args.rollback else "Preview"
        skills.console(f"\nCopilot setup | {mode}", color="36")
        require_local_home(home_path(), args.knowledge_root)
        if args.rollback:
            if args.skills_only:
                skill_command(args, ROOT, "rollback")
            else:
                rollback(home_path())
            return 0
        entries = skills.load_manifest(ROOT / "config" / "skills.shared.json")
        if args.apply:
            for name, bad_statuses in ((STATE_NAME, {"applying", "failed", "rolling_back"}),
                                      (skills.STATE_NAME, {"applying", "rollback_incomplete"})):
                path = home_path() / name
                if path.exists() and skills.read_json(path)["status"] in bad_statuses:
                    raise skills.SetupError(f"Unfinished recovery record: {path}. Roll back before updating or applying.")
            if ROOT != (args.repos_root / "my-skills").resolve():
                raise skills.SetupError("Apply must run from the selected stable personal clone, not a task worktree.")
            skills.console("\nUpdating selected repositories", color="36")
            if refresh_clones(entries, args.repos_root):
                if args.restarted:
                    raise skills.SetupError("Personal clone changed again during restart; rerun setup.")
                arguments = list(sys.argv[1:] if argv is None else argv)
                return subprocess.call([sys.executable, "-B", str(ROOT / "setup" / "configure_copilot.py"), *arguments, "--restarted"])
        shared, plugins = (None, None) if args.skills_only else load_configuration(ROOT)
        report_sources(entries, args.repos_root, plugins)
        if args.skills_only:
            if args.verify:
                verify_skill_sources(entries, args.repos_root)
                skills.console("\nSelected skill sources and personal enablement verified.", color="32")
            else:
                skill_command(args, ROOT, "apply" if args.apply else None)
        elif args.verify:
            verify(ROOT, args, shared, plugins)
        elif args.apply:
            apply(ROOT, args, shared, plugins)
        else:
            skills.console("\nPreview", color="36")
            skills.console(f"Preview only. Apply will fast-forward clean stable clones in {args.repos_root}.", color="33")
            print(f"Global instructions: {ROOT / 'copilot-instructions.md'} and {ROOT / 'instructions'}")
            print("Portable settings, selected plugins, optional MCP/Agency files, and local hooks will be configured.")
            if (ROOT / "config" / "mcp-config.json").is_file():
                state_path = home_path() / STATE_NAME
                check_mcp_link(ROOT, home_path(), skills.read_json(state_path) if state_path.exists() else {})
                print(f"MCP link: {home_path() / 'mcp-config.json'} -> {ROOT / 'config' / 'mcp-config.json'}")
            for entry in plugins:
                print(f"Selected plugin: {entry['source']}; enabled={entry['enabled']}")
            print("Existing local additions and legacy client links are preserved. No Git paths are automatically trusted.")
            skill_command(args, ROOT, None)
        return 0
    except (skills.SetupError, OSError, ValueError) as error:
        skills.console(f"\nERROR: {error}", color="31", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
