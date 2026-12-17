---
name: session-finder
description: Locate prior Copilot or Agency sessions from partial memories, repositories, PRs, work items, artifacts, dates, or topics. Use when a user cannot find a session, needs related sessions, or suspects a transcript is missing or corrupted.
---

# Session Finder

## Goal

Find the most likely prior session without relying on its generated title.
Search conversation content, metadata, changed files, references, and neighboring
sessions, then report evidence and uncertainty clearly.

Do not use cross-session search as a substitute for durable knowledge files.
This skill locates source sessions and artifacts; it does not automatically
rename, delete, merge, or reconstruct them.

## Gather search anchors

Extract all anchors already present in the request:

- approximate date or date range
- repository, organization, project, or working directory
- PR, issue, work-item, commit, or task ID
- artifact name or path
- plugin, agent, skill, product, or feature name
- distinctive phrases, decisions, or requested outcomes
- likely neighboring work before or after the missing session

Do not ask for information when the available anchors support a reasonable
search. Ask only when the result set remains ambiguous after searching.

## Search workflow

Use the cross-session history query tool. Optimize for the smallest search that
can produce a high-confidence result.

If a history query fails or a store is unavailable, retry the same query once.
If it still fails, continue with the other store and list the unsearched store
and error in the Output section.

- When the user provides an approximate date, search that date window first.
  When the user's date estimate is imprecise, search the window from 7 days
  before to 7 days after the stated date. Use exactly 7 days unless the user
  gives a narrower range.
- When no date is available, start with seven days and widen to 30, 90, 180,
  then 365 days only as needed.
- Search local history first when the request identifies a local repository or
  working directory. Search cloud history first for task IDs, cloud-agent
  sessions, or references that may not exist locally.
- Default to no more than five history queries. Exceed this only when the user
  explicitly suspects corruption or the initial results remain genuinely
  ambiguous.
- Limit discovery queries to 20 rows and excerpts to approximately 300
  characters. Retrieve only the columns needed for the current search phase.

Stop searching as soon as one candidate reaches **High** confidence and a
targeted metadata query confirms its repository, date, and matching turn or
reference. Do not continue widening the date range, searching artifacts, or
checking neighboring sessions merely to make an already conclusive result more
exhaustive.

### 1. Search structured references first

When a PR, issue, commit, or work-item ID is known, search `session_refs` for an
exact match before scanning transcript text.

### 2. Search user turns

Search `turns.user_message` first using the most specific anchor in this order:
exact PR, issue, work-item, or commit ID; then artifact name or path; then plugin,
agent, skill, or feature name; then repository name; then distinctive phrases.
Prefer combinations such as:

- repository plus feature
- work-item or PR ID plus requested outcome
- plugin or artifact plus action

Exclude injected reminders and instructions when they create false positives,
for example user messages containing `<system_reminder>`.

Do not require every remembered term to appear in one message. When work may
have evolved across a session, find candidate sessions using one anchor and use
`EXISTS` checks to confirm other anchors anywhere in the same session.

Search `assistant_response` only when user-message searches fail or the user
remembers wording likely produced by the assistant. Never retrieve both full
user and assistant text during initial discovery.

### 3. Search artifacts

Search `session_files` only when the request includes an artifact or path, or
when turn searches did not produce a high-confidence match. Artifact evidence
can identify a session even when its title and transcript wording differ from
the user's memory.

### 4. Inspect candidate sessions

For each strong candidate, retrieve only the relevant turns and metadata:

- session ID and generated title
- creation and update time
- working directory, repository, and branch
- matching user turns
- changed files
- PR, issue, commit, or work-item references

Do not dump an entire transcript. Return short excerpts that explain the match.
Inspect no more than three candidates unless the evidence remains tied.

### 5. Search neighboring sessions

Only when a session appears missing or damaged, inspect sessions immediately
before and after the expected time. Neighboring titles, repositories, branches,
and topics often identify the missing work. Skip this step when a
high-confidence candidate has already been confirmed.

## Detect incomplete or corrupted sessions

Check both cloud and local history only when corruption is suspected by the
user or suggested by the initial results. Do not perform a corruption audit as
part of every routine lookup. Treat these as corruption signals rather than
proof:

- a local-only session with no corresponding cloud row
- session metadata with zero turns
- a created-to-updated span longer than 24 hours with zero user or assistant turns
- missing summary, repository, files, and references despite remembered work
- local and cloud metadata that disagree materially
- an abrupt gap between two strongly related neighboring sessions

Do not infer lost transcript contents as fact. Report what survives, what is
missing, and why a candidate fits the time and context.

An empty or corrupted session is a `Keep pending recovery` candidate, not a
deletion candidate.

## Rank results

Use these confidence labels:

- **High:** exact reference or distinctive phrase plus matching repository,
  artifacts, or multiple independent anchors
- **Medium:** matching date and topic with supporting neighboring-session or
  artifact evidence, but no exact transcript match
- **Low:** plausible timing or title only

Prefer a short ranked list over selecting one candidate without evidence. Note
when the remembered work may be split across multiple sessions.

## Retention guidance

Finding sessions and deleting sessions are separate operations.

- Recommend **Keep** for sessions containing unique decisions, artifacts,
  evidence, or ongoing context.
- Recommend **Possible duplicate** only when another session demonstrably
  contains the same work and the candidate adds no unique information.
- Recommend **Deletion candidate** only for non-empty, uncorrupted probes,
  abandoned starts, generated test sessions, or proven duplicates. Empty or
  corrupted sessions always take **Keep pending recovery** precedence.
- Never delete, rename, or merge sessions without explicit user authorization.

If the title is not distinctive, suggest an outcome-oriented replacement using
the strongest identifiers, for example:

`Octane: Design ADO Plugin Intake Template`

## Output

Lead with the best match and include:

| Confidence | Session | Date | Current title | Why it matches |
|---|---|---|---|---|

Then provide, when relevant:

- **Suggested title**
- **Search anchors**
- **Unsearched stores and query errors**
- **Corruption evidence**
- **Related sessions**
- **Retention**

Distinguish verified facts from inference. If no session can be located, state
which stores, ranges, and anchors were searched and identify the smallest next
step likely to recover it.
