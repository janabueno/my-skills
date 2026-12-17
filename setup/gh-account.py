#!/usr/bin/env python3
"""Run gh with a saved OS credential-store account, overriding app tokens locally.

Verifies the account before executing API, PR, issue, run, workflow, or release
commands. Credentials are retrieved in memory and never printed or saved.
"""

import os
import re
import shutil
import subprocess
import sys


PROFILES = {
    "oss": ("github.com", "janabueno"),
    "emu": ("github.com", "janainag_microsoft"),
    "proxima": ("msft.ghe.com", "janainag"),
}


def route_arguments(host, args):
    if not args or args[0] not in {
        "api", "pr", "issue", "run", "workflow", "release"
    }:
        raise ValueError(
            "Supported commands: api, pr, issue, run, workflow, release. "
            "Use api for other GitHub operations."
        )
    if "--verbose" in args:
        raise ValueError("Verbose HTTP logging is not supported.")

    repositories = []
    for index, arg in enumerate(args):
        if arg in {"--hostname", "--repo", "-R"}:
            if index + 1 == len(args):
                raise ValueError(f"{arg} requires a value.")
            value = args[index + 1]
        elif arg.startswith(("--hostname=", "--repo=")):
            value = arg.split("=", 1)[1]
        elif arg.startswith("-R") and len(arg) > 2:
            value = arg[2:]
        else:
            continue
        if arg.startswith("--hostname"):
            if value != host:
                raise ValueError("The hostname conflicts with the selected profile.")
        else:
            if not re.fullmatch(re.escape(host) + r"/[\w.-]+/[\w.-]+", value):
                raise ValueError(
                    f"Specify the repository as --repo {host}/OWNER/REPO."
                )
            repositories.append(value)

    if args[0] == "api":
        if len(args) < 2 or args[1].startswith("-") or "://" in args[1]:
            raise ValueError(
                "Put a relative API endpoint immediately after api, "
                "for example: api user --jq .login."
            )
        return [*args, "--hostname", host]
    if not repositories:
        raise ValueError(f"An explicit --repo {host}/OWNER/REPO is required.")
    return args


def main(argv):
    if len(argv) < 2 or argv[0] not in PROFILES:
        print(
            "Usage: python3 gh-account.py {oss|emu|proxima} COMMAND ...",
            file=sys.stderr,
        )
        return 2
    host, user = PROFILES[argv[0]]
    try:
        args = route_arguments(host, argv[1:])
    except ValueError as error:
        print(f"gh-account: {error}", file=sys.stderr)
        return 2

    gh = shutil.which("gh")
    if gh is None:
        print("gh-account: gh is not on PATH.", file=sys.stderr)
        return 1
    env = os.environ.copy()
    for name in (
        "GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN",
        "GITHUB_ENTERPRISE_TOKEN", "GH_DEBUG", "DEBUG", "GH_REPO",
    ):
        env.pop(name, None)
    env["GH_HOST"] = host
    env["GH_PROMPT_DISABLED"] = "1"
    try:
        credential = subprocess.run(
            [gh, "auth", "token", "--hostname", host, "--user", user],
            env=env, capture_output=True, text=True,
        )
        if credential.returncode or not credential.stdout.strip():
            print(
                f"gh-account: Cannot retrieve the saved credential for "
                f"{user} on {host}. No account was switched.",
                file=sys.stderr,
            )
            return 1
        env["GH_TOKEN"] = credential.stdout.strip()
        identity = subprocess.run(
            [gh, "api", "user", "--hostname", host, "--jq", ".login"],
            env=env, capture_output=True, text=True,
        )
        if identity.returncode or identity.stdout.strip().casefold() != user.casefold():
            print(
                f"gh-account: Could not verify {user} on {host}; "
                "the requested command was not run.",
                file=sys.stderr,
            )
            return 1
        return subprocess.run([gh, *args], env=env).returncode
    except OSError:
        print("gh-account: Could not execute gh.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
