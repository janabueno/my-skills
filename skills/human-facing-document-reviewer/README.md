# Human-Facing Document Reviewer

This Copilot skill reviews, revises, and compresses documents before human
review. It focuses on audience clarity, decisions, executable guidance, and
removing content that does not improve reader outcomes.

## Install

Maintain the complete `human-facing-document-reviewer` directory in this
repository's `skills/` collection. See the [collection README](../../README.md)
for the installation boundary. Existing OneDrive installations are unchanged
until a separate cutover; do not maintain edits in both copies.

For a repository-shared installation instead, commit the directory under the
repository's `.github/skills` directory.

## Use

Reference the document and ask Copilot to apply the skill:

```text
Use the human-facing-document-reviewer skill to revise @path/to/document.md
before I request human review.
```

For a review without edits:

```text
Use the human-facing-document-reviewer skill to review @path/to/document.md.
Give me the five highest-impact findings and copy-ready PR comments.
```

The skill defaults to review-only behavior on another contributor's pull
request unless editing that branch is explicitly authorized.
