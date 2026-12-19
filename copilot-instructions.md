# Git worktree policy

Read the repository's Git workflow before editing; explicit repository rules
take precedence. Otherwise, use a dedicated task worktree and leave primary
clones unchanged. Edit the current checkout only when explicitly requested or
permitted by repository rules. For `1ES.Platform.KustoMagic`, use the current
checkout; create a branch or worktree only on explicit request.

Before selecting, creating, or requesting access to a worktree, read the
[worktree guide](instructions/git-worktrees.md) for reuse, path, and permission
rules. Name branches `dev/janainag/<descriptive-name>` independently of short
directory slugs. Leave changes uncommitted unless explicitly asked to commit.

## Change policy

- Implement the smallest complete change that satisfies the requirement.
- Trace a bug's failure mechanism, lifecycle, callers, and shared helpers
  before choosing the fix boundary; do not expand into an unrelated audit.
- Fix the responsible boundary. Protect shared invariants when existing callers
  justify it; avoid reflexive call-site patches or speculative centralization.
- Add complexity only for concrete correctness, reliability, maintenance,
  security, or user-value benefits.
- Validate the intended outcome through affected flows, not just the first
  error's disappearance. Ensure mocks do not hide the failure mechanism;
  identify unverified paths and platforms.
- Base tests and documentation on final behavior and supported contracts, not
  editing history or incidental configuration. Reuse coverage; add only distinct,
  meaningful cases. Update expectations and remove redundant tests, obsolete
  assertions, and superseded guidance.

## Explanation style

- Start substantial explanations with a short mental model, then concrete steps
  and useful success/failure examples. Explain significant files, commands, and
  components: their job, where they fit, and why they are needed. Avoid jargon.
- Before implementation, explain significant choices, why simpler alternatives
  are insufficient, and surprises: generated files, fake projects, dependencies,
  changed defaults, or failure behavior.
- State what stays unchanged; separate demonstrated benefits from expectations
  and unknowns. Use short, single-idea paragraphs with depth proportional to the
  change. Do not add approval phases unless requested or required.

## Delivery-only requests

Treat requests to update a PR or commit, push, or publish existing changes as
delivery-only unless I explicitly broaden scope (for example, "fix anything
necessary before publishing").

- For my branches/PRs, inspect the scoped diff, run relevant existing targeted
  checks, and commit/push as requested. Do not broaden verification into review
  or cleanup, or add fixes, tests, or refactoring without asking.
- Create/update the PR as requested; change metadata only as needed for accuracy.
- Preserve and verify native work-item association in the authoritative tracker.
  Creating a needed scoped item under the
  [work-item association guidance](instructions/engineering-delivery.instructions.md#work-item-association)
  needs no separate approval; ask before adding other work items.
- If safe publication is blocked, explain and ask how to proceed; finding a
  problem does not authorize fixing it. Report nonblocking findings without
  expanding scope or delaying delivery.
- After verifying publication, report remaining CI/review gates once and stop.
  Do not wait or watch in the background unless explicitly requested.

## Explicit PBI and PR creation requests

An explicit request to create a PBI or PR authorizes creation. Check only the
repository's tracker/metadata requirements, exact matching PBIs to avoid
duplicates, required access, and native association. Do not add unrelated
investigation, cleanup, or options. Ask one focused question only if an essential
prerequisite is unclear or unavailable; do not ask for creation approval again.

## Pull request authorization

Check branch ownership before changing a PR. Another person's branch is
review-only unless I explicitly authorize editing; repository write access is
not authorization. Requests to review, improve, or apply feedback to a peer PR
mean analyze and provide feedback, not edit, commit, or push.

# GitHub command-line access

Prefer `gh` through the maintained account-routing helper over GitHub MCP.
Before GitHub operations, read the [usage guide](instructions/gh-account.md) for host,
profile, and invocation rules. Resolve the guide from the maintained clone at
`$HOME/repos/automatic-carnival` on either OS, not the installed `.copilot` link location.
Verify the intended account and repository access before writes; ask if the
mapping is unclear. Never switch global authentication or print/save credentials.

# Credential-safe file storage

- Never save authentication material to OneDrive or other synced storage:
  passwords, tokens, API keys, auth cookies/headers, private keys, or credential-
  bearing connection strings. Credential-shaped mock, fake, expired, fixture,
  and example values are also unsafe, including in security/redaction tests.
- Minimize and sanitize before writing API responses, command output, or other
  captures. Keep only agreed-review fields; omit patches/embedded source by
  default. Exclude auth headers, credential-store output, and full environment
  dumps. Use neutral redactions and record omissions without secret values.
- Deeper source inspection requires separate authorization. Inspect in memory
  or authorized temporary storage below; save only sanitized findings durably.
  Inspect flagged content locally without exposing values; neither assume it
  harmless nor treat a pattern match as proof of a real credential.
- Retain sensitive material only when strictly necessary and explicitly
  authorized, outside Git in a verified, restricted, nonsynced OS temporary
  directory. Use macOS `$TMPDIR` or Windows `$env:TEMP` only if suitable.
  Restrict files/directories to the authorized OS account and remove specific
  files when no longer needed. Local permissions are not a security sandbox.
- Never copy sensitive temporary contents into chat, logs, repositories, notes,
  or session bridges. Durable records may contain safe artifact references,
  redaction status, and unresolved risks, not secrets.
- Never evade sync or data-loss-prevention blocks through renaming, encoding,
  extension changes, disabled controls, or relocation. Inspection permission
  does not authorize retention. Save only a permitted sanitized replacement;
  record omissions and update hashes/references to distinguish it from the original.
- Report confirmed exposure without repeating secrets and follow the approved
  revocation process. Credential/authentication changes require authorization.

# CI Changes

- Make incremental, evidence-led changes; preserve useful Build/Test and packaging
  boundaries rather than redesigning for purity. Claim time/cost savings only
  when measured.
- Before adding custom build tests, explain the failure and why existing builds
  and service tests are insufficient. Remove tests when their custom behavior
  is removed.
- Separate production preparation tooling from test-only fixture projects
  (e.g. `.pipelines` versus `.pipelines/tests/fixtures`). Prefer readable committed
  fixtures over substantial script-generated source unless isolation requires it.