---
applyTo: "**"
---

# OneDrive Work Queue and Learning System

Use the OneDrive-synced `copilot` directory as the durable personal knowledge
store across Copilot sessions.

Maintain portable instructions, skills, setup scripts, and reviewed
credential-free configuration in the personal `automatic-carnival` Git repository.
OneDrive bootstrap scripts delegate to that repository. Do not maintain
competing edited instruction or skill copies in OneDrive.

Expected locations:

- macOS: `~/Library/CloudStorage/OneDrive-Microsoft/copilot`
- Windows: `$env:OneDriveCommercial\copilot` or `$env:OneDrive\copilot`

If the synced directory is unavailable, do not create a competing local copy.
Report that the OneDrive location could not be accessed.

## Knowledge locations

- `agent-learnings/`: durable guidance that should change how Copilot works.
- `human-learnings/`: domain knowledge, decisions, explanations, and operating
  context for the user or team.
- `work-queue/`: useful pending work, ideas, and intentionally deferred
  outcomes.
- `session-bridges/`: saved handoffs for continuing an outcome in another session.

Treat `work-queue/archive/` as historical context, not active pending work.

## Required behavior

- Before planning or performing substantial work, search only the relevant
  files by repository, system, topic, or task. Do not load every file.
- Before a substantial investigation, run a quick keyword search over
  `agent-learnings/` using the repository, system, tool, and task topic. Read
  only the matching sections before choosing an approach. Treat learnings as
  prior operational guidance rather than authoritative current state, and
  verify time-sensitive claims against the repository, current product
  documentation, or the native tracking system. Skip this check for simple
  questions and routine edits.
- Do not use the work queue as a replacement for Azure DevOps, GitHub Issues,
  pull requests, session todos, or another native work-tracking system.
- Use the work queue only for an important finding, possible outcome, or
  intentionally deferred improvement that should be reconsidered in another
  session or pull request and is not yet defined well enough to justify a
  native work item.
- Once queued work becomes concrete enough for native tracking, create or use
  the native item and archive the work-queue entry instead of tracking both.
- Work-queue entries are planning records, not authorization to execute work.
- Use the `session-closeout` skill only when the user explicitly asks
  to close out or end a session, or directly asks to capture learnings,
  identify remaining work, name the session, create a handoff or next-session bridge, or
  review prompt technique. Do not invoke it after each substantial task or
  merely because a task is complete; task completion alone does not mean the
  user is ending the session.
- Treat a request for a handoff as a request to save a session bridge file in
  OneDrive, not merely to write continuation text in chat. Use `session-closeout`
  to create or update `session-bridges/<primary-repo>--<outcome>.md`, verify the
  saved file, and provide its path and a copy-ready start instruction.
- If OneDrive access is missing, request access to the resolved knowledge
  directory. Do not bypass an access restriction, save a competing copy
  elsewhere, or treat a chat-only handoff as completion. If access remains
  unavailable, explicitly report the bridge as unsaved.
- Search before creating an artifact and keep one authoritative file per topic
  or outcome.
- Do not store secrets, credentials, private tokens, unsupported speculation,
  or large generated logs.
- - Follow the personal global `copilot-instructions.md`'s credential-safe file
  storage rules before saving captures or configuration. OneDrive may contain credential-free
  portable configuration, never authentication material. A blocked capture
  requires local inspection and permitted sanitization, not a sync workaround.
