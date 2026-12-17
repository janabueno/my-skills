# Closeout Artifact Formats

Read only when writing a closeout artifact. Use the applicable format, not all
formats. These files belong in the resolved knowledge directory, not this skill
or a Git repository.

## Naming and shared requirements

Use lowercase kebab-case names with stable, searchable system, repository,
tool, or domain terms followed by the problem, decision, or outcome.
Examples: `copilot-session-rollover.md` and `microsoft-internal-package-feeds.md`.
Name the durable topic, not the source session, author, branch, or generic
activity. Avoid names such as `notes.md`, `misc.md`, or date-only names.
Use dates in filenames only when time is part of the subject.

Search filename and content terms before creating a file; update an existing
authoritative file even if its name differs. Split independently reusable
topics only when each meets the capture threshold. Use short paragraphs,
lists, and source links; preserve necessary facts rather than meeting a word
limit.

## Agent learning: `agent-learnings/`

Include:
- Classification and date.
- Context and evidence from the session.
- Actionable behavior for future agents, with scope, conditions, and exceptions.
- Why it matters, including relevant failure modes or a concise example.

The guidance must be reusable beyond the immediate command.

## Human learning: `human-learnings/`

Include:
- Classification and date.
- Context and sources.
- Key takeaway and important facts or decisions.
- Practical implications.
- Evidence, uncertainty, or open questions where relevant.

Separate established facts from interpretation and recommendations. Synthesize
sensitive source context without copying personal or employee-specific evidence.

## Deferred outcome: `work-queue/`

One file represents one useful outcome not yet concrete enough for native
tracking. Include:
- Status, Created, and Last reviewed.
- Repository or system.
- Desired outcome and current gap.
- Next action and reason for deferral.
- Dependencies or unresolved decisions.
- Completion criteria and relevant links.

When disposition changes, update the status and rationale. Move completed,
rejected, or superseded entries to `work-queue/archive/`. For migration to
native tracking, include the verified authoritative record link before
archiving. Neither a queue entry nor a native record authorizes implementation.

## Active bridge: `session-bridges/<primary-repo>--<outcome>.md`

Include every field below. State `none`, `not applicable`, or `unverified`
explicitly where appropriate; do not invent facts to fill fields.

- **Next session name:** `<repo or topic>: <intended outcome>`.
- **Recommended model:** model name or keep-current hint and one-sentence,
  task-specific rationale. Identify uncertainty about availability or ID.
- **Status and last updated:** active status and current date.
- **Outcome and completion criteria:** what remains to achieve and how to
  recognize completion.
- **Repositories:** primary and related repositories, with locations.
- **Working state:** exact worktree paths, branches, and relevant PR links.
- **Latest changes:** last relevant committed change and uncommitted changes,
  including the exact files or configuration being modified.
- **Decisions and constraints:** essential rationale, verified authorization
  boundaries, non-goals, and source-access restrictions.
- **Immediate next two steps:** concrete actions in order.
- **Blockers and validation:** failing checks, dependencies, and what remains
  unverified.
- **Tracking and sources:** authoritative work-item and learning links, plus
  unfiled work with intended destinations when applicable.

Do not let generic brevity remove these fields. Keep machine-local state only
in the bridge, not in reusable learnings. Preserve an unrelated active bridge.
For retirement, record disposition and date and remove the active next-session
name, model recommendation, and start instruction; retain useful historical
context.
