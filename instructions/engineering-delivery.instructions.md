---
applyTo: "**"
description: "PR and PBI rationale, work-item association, and script purpose/output guidance"
---

# PR and PBI rationale

- Lead with the concrete failure: what someone does, what goes wrong, why
  it matters, and the intended outcome. Make the explanation understandable
  without prior session context. Explain what changes and the important
  design decisions, compatibility boundaries, or tradeoffs.
- Distinguish demonstrated failures from possible risks. Identify whether
  the impact affects local development, CI, official artifacts, or
  customers; do not imply broader impact without evidence.
- State important behavior that must remain compatible. When that
  constraint requires additional complexity, explain why the simpler
  approach would violate it.
- Distinguish fixing an existing performance problem from preventing
  overhead introduced by the proposed change. Do not extrapolate isolated
  measurements into whole-build savings.
- Keep producer and consumer responsibilities explicit. Explain what this
  change enables versus what another change actually fixes.
- Use the PBI to define the problem, intended outcome, scope, and acceptance
  criteria. Use the PR to explain how the implementation addresses that
  outcome, its tradeoffs, actual validation, and remaining release
  dependencies.
- Write for reviewers and future maintainers, not as a conversation recap.
  Omit session history, turns, approvals, who suggested an approach, and
  intermediate decisions unless they are necessary to understand the change
  or maintain it over time.
- Keep implementation detail and validation evidence proportional to the
  change. Follow the repository template without substituting a file list or
  test report for the rationale. Do not imply validation that has not run.

# Work-item association

- Default to associating each PR, including a draft, with a relevant work item
  in the repository's authoritative tracker. Determine the tracker from
  repository-specific contribution or work-tracking guidance, or from the
  user's explicit direction. Do not infer Azure DevOps from the organization,
  hosting platform, or metadata such as an Azure DevOps area path.
- A small, self-contained change may omit a work item when repository rules
  allow it and separate tracking adds no useful value. Do not waive an explicit
  repository requirement.
- Use an Azure DevOps Product Backlog Item (PBI) for Azure-Compute-Move. Use a
  GitHub Issue when the repository's documented preference is GitHub Issues.
  Follow any more specific repository rule for the item type. If the
  repository's tracker preference is unclear, ask before proceeding.
- Search for an existing item before creating one. Reuse a genuinely
  matching item; do not attach an unrelated item or a Feature just to satisfy
  the association requirement.
- If no suitable item exists and tracking is needed, create a scoped PBI or
  the repository-required work-item type once the tracker and required metadata
  are verified. No separate authorization is needed. Ask only when the
  destination, item type, or required metadata cannot be established. Do not
  invent ownership, scheduling, priority, or parent relationships.
- Verify the native PR/work-item association. A work-item ID or hyperlink in
  the description alone does not satisfy this requirement. For GitHub Issues,
  use a supported issue-closing keyword or another native PR/issue link.

# Script purpose summaries

- Every new or modified maintained script must have a concise, accurate
  file-level summary explaining its purpose. This includes PowerShell,
  command/batch files, shell scripts, and extensionless Git hooks.
- Use PowerShell comment-based help with a `.SYNOPSIS`; use the language's
  normal header comments for other scripts. Preserve shebangs, `#Requires`,
  parameter binding, encoding, and required line endings.
- Mention significant inputs, outputs, or side effects when they are not
  obvious. Update stale or misleading summaries rather than adding a
  redundant second explanation. Do not narrate each line of code.

# Script output readability

- When creating or modifying human-facing scripts in PowerShell, Bash,
  Python, or other languages, consider short phase headings and blank lines
  to make output easier to scan.
- Use terminal-aware color when it helps distinguish information, success,
  warnings, and errors. Do not rely on color alone to convey status.
- Keep output plain when redirected, when the terminal does not support
  color, or when `NO_COLOR` is set. Preserve JSON and other machine-readable
  output contracts; do not add colors or headings to those streams.
- Reuse existing output helpers. Avoid new formatting frameworks or
  dependencies solely for cosmetic changes, and keep status messages
  accurate for the current preview, apply, verify, or rollback mode.

# Delivery check

Before publishing a PR or pushing an update, check its WHY/WHAT description,
native work-item association, and purpose summaries for changed scripts.
Correct missing requirements or report the blocker explicitly.
