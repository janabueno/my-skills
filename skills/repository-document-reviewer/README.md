# Repository Document Reviewer

This personal skill reviews, revises, and compresses documentation intended for
publication in a repository. It uses the repository's own audience, metadata,
and validation instructions when present. Use `human-facing-document-reviewer`
for standalone proposals, technical alignment drafts, and other documents
circulated for review rather than published as repository documentation.

The bundled Azure Core audience and initiative rubrics apply only where the
repository's instructions define those contracts. They are not defaults for
other repositories. This personal copy does not change the separately maintained
`azure-core-document-reviewer` skill in the Azure Core documentation repository.
That repository's instructions request its team skill by name; explicitly
request `repository-document-reviewer` there when you want this personal copy.

## Use

Reference the document and ask Copilot to apply the skill:

```text
Use the repository-document-reviewer skill to revise @path/to/document.md
before I request human review.
```

For a review without edits:

```text
Use the repository-document-reviewer skill to review @path/to/document.md
before publication. Give me the highest-impact findings and copy-ready PR comments.
```

The skill defaults to review-only behavior on another contributor's pull
request unless editing that branch is explicitly authorized.
