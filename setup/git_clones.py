"""Fast-forward selected clean primary clones without switching branches or trusting paths."""

from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

from configure_copilot_skills import PERSONAL_REPOSITORY, SetupError, console


class DirtyCloneError(SetupError):
    """A clone has local changes that prevent automatic updates."""


def git(root, *arguments):
    result = subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, text=True, check=False,
    )
    if result.returncode:
        raise SetupError(f"Git {arguments[0]} failed for {root} (exit {result.returncode}). Check repository access and Git authentication.")
    return result.stdout.strip()


def inspect_clone(root, repository):
    root = Path(root).resolve()
    if not (root / ".git").is_dir():
        raise SetupError(f"Expected a primary clone, not a task worktree: {root}")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise SetupError(f"Selected path is not a repository root: {root}")
    if git(root, "status", "--porcelain"):
        raise DirtyCloneError(f"Uncommitted changes in {root}")
    if git(root, "symbolic-ref", "--short", "HEAD") != "main":
        raise SetupError(f"Refusing to switch or update an unexpected branch: {root}. Expected main.")
    origin = git(root, "remote", "get-url", "origin")
    parsed = urlsplit(origin)
    if parsed.scheme == "https":
        host, path = parsed.hostname, parsed.path
        if parsed.username or parsed.password or parsed.query:
            raise SetupError(f"Credential-bearing Git URLs are not supported: {root}")
    else:
        match = re.fullmatch(r"git@([^:]+):(.+)", origin)
        if not match:
            raise SetupError(f"Expected a GitHub HTTPS or SSH origin: {root}")
        host, path = match.groups()
    if host != "github.com" or path.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git").casefold() != repository.casefold():
        raise SetupError(f"Origin does not match the selected repository: {root}")
    if repository == PERSONAL_REPOSITORY and path.strip("/").removesuffix(".git").casefold() != f"janabueno/{PERSONAL_REPOSITORY}":
        raise SetupError(f"Unexpected personal repository identity: {root}")
    return git(root, "rev-parse", "HEAD")


def refresh_clones(entries, repos_root):
    roots = [(Path(repos_root) / entry["repository"], entry["repository"]) for entry in entries]
    before = {repository: inspect_clone(root, repository) for root, repository in roots}
    for root, _ in roots:
        git(root, "fetch", "origin", "main")
        ahead, _ = git(root, "rev-list", "--left-right", "--count", "HEAD...FETCH_HEAD").split()
        if int(ahead):
            raise SetupError(f"Local main has unpushed or divergent commits: {root}. Resolve it before applying setup.")
    after = {}
    for root, repository in roots:
        git(root, "merge", "--ff-only", "FETCH_HEAD")
        after[repository] = git(root, "rev-parse", "HEAD")
        console(f"Clone {repository}: {after[repository]}", color="32")
    return before.get(PERSONAL_REPOSITORY) != after.get(PERSONAL_REPOSITORY)
