---
name: repository-document-reviewer
description: Review, revise, or compress reader-facing documentation intended for publication in a repository. Use applicable repository instructions and audience guidance; for standalone proposals or review drafts, use human-facing-document-reviewer instead.
---

# Repository Document Reviewer

## Goal

Make the document effective for its intended reader in one reading.

Optimize for:

- reader comprehension
- decision quality
- task completion
- confidence
- ease of execution

Remove or relocate information that does not change the reader's understanding,
decision, confidence, or action. Do not optimize for completeness at the expense
of comprehension.

Precedence: (1) explicit user request, (2) path-scoped repository instructions,
(3) repository-wide instructions, (4) this skill's rubrics. When a
higher-precedence source conflicts with a lower one, follow the higher source
and note the conflict in the output.

## Determine the review mode

Use the mode implied by the request:

- **Review:** report the highest-impact findings without changing the document.
- **Revise:** edit the document to address the findings while preserving its
  supported intent, evidence, constraints, and decisions.
- **Compress:** remove repetition and nonessential detail while preserving
  information that materially affects decisions, actions, or confidence.

If the request does not clearly imply a mode, use Review mode. Do not edit
files in Review mode.

For a document on another contributor's pull request, default to review comments.
Do not edit, commit, or push to the contributor's branch unless explicitly
authorized.

Keep an already-effective document unchanged. Do not create findings to fill
a report, meet a reduction target, or demonstrate that a review occurred.

## Start with the reader

Before detailed review or editing, determine:

1. The primary audience and what knowledge may be assumed.
2. The single decision, task, or understanding the document must support.
3. What the reader should know or do after reading.
4. Whether the document is a decision or design proposal, procedure or guide,
   reference, or supporting evidence.

Check applicable repository and path-scoped instructions for audience,
publication requirements, metadata, naming, and validation. Use the audience
default stated in the repository or path-scoped instructions for this file
path unless the page explicitly names a more specific reader. If no such
default exists, infer the reader from the page and its publishing context;
ask only if competing readers would change the result.

Evaluate these reference checks independently:

1. If the repository instructions define Azure Core personas, read
   `references/azure-core-audiences.md`.
2. If the page path matches `initiatives/*/index.md` and the repository has
   initiative instructions, read `references/initiative-contracts.md`.
3. If neither condition applies, read neither reference. Other repositories
   use their own audience and page contracts, not the Azure Core examples.

Do not invent an audience, requirement, decision, or missing context.

If the document mixes readers who need different terminology, workflows,
responsibilities, approvals, or success criteria, identify the primary reader
from the document or repository instructions. Flag the conflicting paths and
recommend separate pages or clearly labeled paths. Pause a rewrite only if the
primary reader cannot be determined and choosing one would materially change
the document.

## Apply the appropriate rubric

### Technical documentation

When revising technical documentation:

- preserve technical intent, commands, examples, anchors, cross-references, and
  YAML front matter
- make the smallest changes that improve clarity and consistency
- identify software-engineering audiences and required prerequisite knowledge
- follow the repository's established writing guidance and terminology
- use existing Vale, markdownlint, or documentation validation commands when
  they are already configured
- do not assume a machine-specific cleanup script or install new linting tools
  unless the task requires it
- do not treat generated lint summary sections as document content, and do
  not edit or preserve their text. Use their listed diagnostics as input for
  fixes only when the user explicitly asks for lint-driven changes

Use `references/technical-documentation-clarity.md` for the focused clarity
pass after technical preservation requirements have been established.

If the target folder or document is not specified, locate it from the current
request or available context; request clarification only when no safe target
can be determined.

### Decision and design documents

For a decision request, confirm the reader can find the proposed decision
early, why it is needed, supported alternatives and tradeoffs, consequences
of no action, and unresolved questions. Prefer one approval decision per
document. Do not invent alternatives or insist on a decision when the page
instead explains an agreed direction or documents technical alignment.
For alignment documents, distinguish agreed decisions from proposals and
open questions.

Keep research, inventories, implementation detail, and generated evidence in
supporting artifacts unless they materially affect understanding or approval.

Use `references/business-documentation-clarity.md` for the focused readability and impact pass when reviewing or revising executive, funding, proposal, or status artifacts.

### Procedures and user guides

Confirm the reader can:

- identify the starting action and important safety boundaries
- follow one recommended workflow without interpreting policy
- execute every decision point using an explicit check
- verify success
- distinguish the recommended path from fallbacks or temporary alternatives
- distinguish consumer actions from owner responsibilities

Use audience-facing terminology rather than broader internal implementation or
governance terminology.

### Reference and supporting material

Confirm the material:

- has a clear reason to exist and a defined audience
- is organized around likely reader questions or retrieval tasks
- distinguishes authoritative requirements from examples and explanation
- links directly to primary evidence
- does not duplicate the primary document

## Check readability and scanability

- Break up paragraphs when they bury an action, decision, or important
  qualification. Use steps for procedures and tables for comparisons when
  those formats help the reader.
- Make risks and constraints easy to find. Use callouts only when they make
  a consequential warning or requirement clearer.
- Prefer direct, active phrasing where it clarifies responsibility; preserve
  passive phrasing when the actor is unknown or unimportant.
- Do not impose fixed paragraph lengths, visual quotas, or formatting
  requirements that distract from the document's purpose.

## Review clarity, accessibility, and safe guidance

For substantive changes, complete these focused passes without requiring a
plugin or another personal skill:

- Check task order, explicit prerequisites, useful link text, meaningful image
  descriptions, readable tables, and information conveyed without color alone.
- Check for credentials, sensitive data, unsafe authentication instructions,
  excessive privileges, and restricted details. For a PR or commit review,
  include its description and commit messages; report unavailable evidence.
- Follow applicable publication and metadata requirements. Do not substitute
  generic plugin rules for the repository's actual requirements.

An editorial pass does not establish technical accuracy. Identify consequential
claims, compare them with accountable sources, and label what remains
unverified. Complete the technical-accuracy review in a fresh session against
those sources, separate from authoring. Report verified claims, inaccuracies,
and unavailable evidence; a successful build or prior AI verdict is not proof.

Run applicable existing deterministic checks after authorized edits. Keep AI
judgments advisory, separate from CI, human approval, and publication.

## Apply the decision-impact and compression tests

For every major section, ask:

1. Would removing it change the reader's decision?
2. Would removing it change the reader's action?
3. Would removing it materially change confidence?

If all answers are no, remove, consolidate, or relocate it.

Perform a compression pass:

1. Remove repeated arguments, concepts, and workflows.
2. Remove history and background the intended reader does not need.
3. Use one representation of an idea unless a diagram, table, and prose each
   add distinct information.
4. Replace long comparisons with compact tables when that improves scanning.
5. Move supporting evidence out of the primary flow.
6. Use inline links or real footnotes rather than detached citation numbers.
7. Confirm that every paragraph changes understanding, a decision, an action,
   or justified confidence.

## Prioritize findings

Classify findings as:

- **Critical:** prevents identification of the audience or purpose, a correct
  decision, or successful task completion.
- **Important:** creates ambiguity, unnecessary effort, reduced confidence, or
  a meaningful risk of incorrect interpretation.
- **Minor:** improves readability, structure, maintainability, or consistency
  without materially changing the outcome.

Report the highest-impact findings, ordered by effect on comprehension,
decision quality, and task completion. Keep the report concise; include more
than five only if additional issues prevent correct decisions or task
completion. Do not spend review attention on stylistic preferences that do
not improve reader outcomes.

## Deliver the result

Lead with a scoped verdict: **Ready - no change**, **Ready with minor
revisions**, **Needs revision**, or **Major restructuring required**. State
the audience and whether the purpose and next action are clear in one reading.
Distinguish editorial readiness from unverified technical or publication claims.

Report only useful findings, with severity, exact location, reader impact,
and recommended fix. Make PR findings copy-ready. Note strengths that a
proposed edit must preserve and any evidence or human decision still needed.

For revise or compress mode, make only authorized changes and summarize the
meaningful improvements and remaining gaps. Include compression estimates
only when useful; no fixed report template or reduction target is required.
