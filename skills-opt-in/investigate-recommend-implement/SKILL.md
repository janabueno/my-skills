---
name: investigate-recommend-implement
description: Manually investigate a known desired outcome when the right change is unclear, recommend an evidence-based approach, then pause for approval before implementing. Use only when the user explicitly requests this workflow.
disable-model-invocation: true
---

# Investigate, Recommend, Then Implement

Use this workflow only when explicitly requested. An investigation request is
not permission to edit code, configuration, or work items.

## Workflow

1. **Frame the decision.** Identify the desired outcome, important constraints,
   and known sources. Ask focused questions when missing context could
   materially change the recommendation. Respect any investigation budget or
   stopping condition the user supplies.

2. **Investigate the existing implementation.** Start with the current code
   and relevant authoritative sources. Separate observations, interpretations,
   and unresolved assumptions. Stop when there is enough evidence to recommend
   the smallest complete change; do not turn the investigation into unrelated
   cleanup or an exhaustive audit.

3. **Recommend, then pause.** Present the recommended change and why it follows
   from the evidence, meaningful alternatives, tradeoffs, uncertainties, and
   how the result should be validated. An independent critique can help when
   it could change a consequential decision; ask before delegating to another
   agent. Always pause after presenting the recommendation. If a question or
   plan-approval tool is available, use it to request approval; otherwise, end
   the response with an explicit approval request and make no edits. Wait for
   the user's agreement before making changes.

4. **Implement the agreed change and validate it.** Follow existing patterns
   and preserve behavior outside the agreed scope. Avoid abstractions,
   configurability, or dependencies without a concrete benefit. Validate the
   requested outcome by running the existing tests, linters, or build commands
   that already cover the changed files, identified from the repository's
   configuration (for example package.json scripts or CI config). If none
   exist, say so in the report and do not add new test tooling. Report what was
   verified and any remaining limitations. If a new constraint changes the
   decision, stop implementation, report only that specific issue with a
   revised recommendation for it, and wait for the user's approval before
   continuing. Do not restart the entire investigation.

## Boundaries

- Do not treat silence or a request for a recommendation as implementation
  approval.
- Do not commit, push, install live configuration, or delete content unless
  separately authorized.
- Keep operational evidence and machine-local investigation notes outside Git.
  Store them in a directory listed in .gitignore, or in a temporary location
  outside the repository if none exists, and tell the user the path.
- The personal OneDrive learning
  `copilot/human-learnings/copilot-investigation-decision-checkpoints.md`
  provides optional background. It is not a required dependency and is not
  copied into the skill.
