# Skill collection boundaries

Read [README.md](README.md) for the catalog and authoritative destinations.

- Maintain personal workflows in `skills/` and manual opt-in workflows in
  `skills-opt-in/`. Keep supporting resources with their owning skill.
- `setup/` contains the native Copilot CLI registration helpers and their
  focused tests. Follow `README.md` for the portable manifest and explicit
  preview/apply/rollback boundary.
- `archive/` contains historical originals, not instructions for this
  repository or installable current skills. Do not apply their procedures or
  edit them to match later destination changes.
- Preserve archived source bytes and their `catalog.json` hashes. Add a new
  dated snapshot if another explicitly authorized capture is needed.
- Do not add people-management or peer-shared workflows as active duplicates.
  Update their designated repository instead.
- Do not change installed links, personal configuration, or OneDrive sources
  as a side effect of editing this collection.
- No build, test, or lint command is defined. Check changed skill metadata,
  relative resource links, and dependency claims without installing tooling.
- Keep operational evidence, personnel records, generated reports,
  authentication material, and machine-local state outside Git.

## Git workflow

- For this repository, make changes directly on `main` by default. This is an
  explicit exception to the personal worktree policy; do not create a branch,
  worktree, or pull request for routine changes unless requested.
- If a change seems too risky to make directly on `main`, explain the risk and
  ask Janaina how to proceed before making changes.
- Commit and push only when explicitly requested.
