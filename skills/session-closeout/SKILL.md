---
name: session-closeout
description: Use only for an explicit session closeout or a direct request to capture learnings, identify remaining work, name the session, recommend a next-session model, save a handoff or next-session bridge, explain a session takeaway, or review prompt technique. Do not invoke automatically after individual task completion.
---

# Session Closeout

Close the session without losing meaningful pending work or reusable knowledge.
Preserve the decisions and state needed to continue, not a chronological recap.

## 1. Select outcomes before using tools

Activate only on an explicit closeout, a pause with a requested handoff, or a
direct request for the outcomes above. Task completion alone is not activation.
For a partial request, perform only the requested outcomes and their necessary
supporting steps; do not expand it into a full closeout.

For a full closeout, review the conversation once for:
- meaningful pending work, its tracking status, and next action;
- evidence-backed learnings that could prevent repeated mistakes or
  investigation, preserve a decision, or improve future work;
- whether a bridge is needed under section 4;
- a name describing the work actually performed;
- one useful takeaway to explain, and prompt coaching only if warranted.

Discard completed, obvious, temporary, unsupported, or low-value candidates.
Use session evidence already available. Verify only missing or potentially
stale facts needed for an output; do not reopen the investigation, reread all
changed files, or search unrelated session history.

## 2. Resolve destinations and search in batches

Use applicable repository and global knowledge instructions already available
to resolve the authoritative OneDrive `copilot` directory and taxonomy.
Do not require a particular instruction filename or invent a new category.
Follow instruction precedence; if a destination remains unresolved or
unavailable, defer affected writes and report it. Do not create a replacement
knowledge directory or use cross-session memory instead of durable files.

| Candidate | Destination |
| --- | --- |
| Reusable guidance for future agents | `agent-learnings/` |
| Durable knowledge or decisions for people | `human-learnings/` |
| Concrete repository or delivery work | Verified native issue/work-item tracker |
| Useful deferred outcome not yet concrete enough for native tracking | `work-queue/` |
| Continuation state meeting section 4 | `session-bridges/` |

Group selected candidates by topic and intended destination. Batch independent
searches by repository, system, and topic; reuse results across candidates.
Read likely authoritative matches only. Search other destinations when routing
is uncertain or an existing record may need migration. Consult archives only
to resolve relevant history or avoid reviving a rejected approach.

Update the authoritative record rather than making a parallel one. Before
creating a tracking record, search the applicable native tracker and active
queue for duplicates. Verify tracker choice from repository guidance or user
direction; do not infer Azure DevOps from organization or hosting alone.
If ownership, tracker, or required metadata is unknown, report what needs
resolution rather than guessing.

## 3. Capture only warranted artifacts

Read [artifact formats](./references/artifact-formats.md) only when creating or
updating an artifact. Load it once and use only the applicable formats.

Preserve enough context, rationale, evidence, and next actions to act without
reconstructing this conversation. Link sources instead of copying large blocks.
Merge overlapping guidance and revise obsolete guidance when evidence warrants.

Use one authoritative tracker for pending work:
- Distinguish **already tracked**, **authorized to file**, and **needs filing**.
  Closeout alone does not authorize creating or changing external issues or
  work items. Make those writes only when authorized.
- When authorized to move queue work into native tracking, verify the native
  record before archiving the queue entry. Never use a queue entry as a
  substitute for a concrete issue or work item.
- Archive a relevant queue entry established as completed, rejected, or
  superseded. Do not audit unrelated queue entries.
- If a required destination cannot be searched or written, report the item
  as unfiled with its intended destination; do not create a duplicate elsewhere.
  Include it in a bridge only if a bridge is independently warranted.

Tracking and handoffs are not authorization to implement, commit, push, publish,
or modify another person's branch.

## 4. Handle continuation only when needed

Continue in the current session by default while its context remains useful.
Open work, a human approval, a routine check, or waiting for publication does
not by itself justify a new session.

Create or update an active bridge only when:
- the user explicitly requests a handoff or bridge; or
- a new session is useful and the user is pausing to resume in a new chat.

A new session is useful when requested or justified by a necessary context
reset, repeated loss of decisions or incorrect repository-state answers, or
an independent workstream. Substantial work alone is not a reason to switch.

Treat "handoff" as a request to save a session bridge file in OneDrive, not
merely to produce continuation text in chat. A handoff is complete only after
the file is saved and verified. If directory access is missing, request access
to the resolved knowledge directory; do not bypass restrictions or create a
competing copy elsewhere. If access remains unavailable, report the bridge as
unsaved rather than treating chat text as completion.

Use `session-bridges/<primary-repo>--<outcome>.md` under the resolved knowledge
directory. Choose stable lowercase nouns, not dates, PR numbers, or branches.
The primary repository is where the next task's main change belongs; list
others as related. If the primary repository is unclear or the next task changes
several repositories equally, ask the user to name the primary repository before
creating the bridge filename; do not guess.
Update only a bridge matching both repository and outcome.
If a known matching bridge no longer needs continuation, mark it complete or
historical and remove its next-session recommendation. Report its disposition
without generating a new handoff.

Select the continuation model in this order:
1. Honor an explicit next-task model preference.
2. If the user requests a recommendation or a concrete task requirement
   justifies a different available model, recommend a suitable OpenAI model.
   Recommend another family only for a verified required capability unavailable
   in suitable OpenAI models.
3. Otherwise, state to keep the current model. If its ID is unknown, say so
   without inventing a name.

Use availability and capability evidence already present; do not research
models during routine closeout or invent model IDs, pricing, or comparisons.
If an explicit comparison needs current evidence, research only that request.
A recommendation does not switch model configuration.

## 5. Name the session and teach

For a full closeout or naming request, choose `<repo or topic>: <work performed>`.
Use an available rename tool to apply it; otherwise provide `/rename <name>`.
Always report **Current session name** and whether it was applied or remains
user-side. Do not claim a rename succeeded without tool confirmation.
Name future work separately as **Next session name**:
`<repo or topic>: <intended outcome>`.

For a full closeout, explain one useful concept, decision, tradeoff, or failure
mechanism from the session when warranted. Keep the **Session takeaway** to no more than 3 sentences:
what it means, why it matters, and how to use it next time. Distinguish facts,
interpretation, and recommendations; do not repeat the entire saved learning.
Omit it if there is nothing substantive to teach.

Give at most two **Prompt coaching** items, only when a different prompt would
have prevented material rework, avoidable clarification, or a source, scope,
authorization, or completion-condition error. For each, identify the friction,
give a reusable principle and minimally revised example prompt, and preserve
what worked. Do not critique spelling, harmless shorthand, brevity, facts the
user could not know, or decisions the agent should have made independently.
Do not manufacture coaching; omit the section when none is warranted. Consult
matching human learnings only when a recurring pattern needs context.

## 6. Verify and report

Before saving, exclude credentials, authentication material, sensitive personal
or employee evidence, raw logs, unsupported claims, and unnecessary copyrighted
source material. Follow credential-safe storage and source-access constraints;
read-only sources remain unchanged. Preserve generalized knowledge, not private
source evidence.

Confirm intended writes succeeded and required fields are present. For an
active bridge, verify potentially stale repository state with targeted checks
and preserve every bridge field; trim narrative rather than continuation facts.
Report unavailable checks, failed writes, and unresolved destinations explicitly.
Do not claim an artifact was saved or a record filed without confirmation.

Keep the final response proportional to the requested outcomes. A full
closeout includes:
1. **Pending work:** next actions and tracking status, or none.
2. **Learnings:** links to saved or updated artifacts, or none worth saving.
3. **Current session name:** applied status or the exact rename command.
4. **Continuation**, only for an active handoff: **Next session name**,
   **Recommended model** with a one-sentence rationale, bridge link, and a
   copy-ready instruction:
   `Using <model hint>, read the bridge at <resolved path> and tell me the intended outcome and immediate next steps.`
   A model hint is not evidence that the next session has selected that model.
5. **Session takeaway** and **Prompt coaching**, only when warranted.

Surface an active handoff in chat, not just inside its file. For a retired
bridge, report only its disposition. Honor partial requests without adding
unrequested naming, coaching, or handoff outputs.
