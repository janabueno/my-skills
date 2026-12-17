---
name: fix-ai-file-diagnostics
description: Fix Chat Customizations Evaluations diagnostics in AI instruction, prompt, skill, and agent files — single-pass, anticipating follow-ups.
disable-model-invocation: true
---
# Fix AI File Diagnostics (Single-Pass)

## Context

You will receive diagnostics from the Chat Customizations Evaluations extension for the active file. Each diagnostic has a line number, code, message, and optionally a suggestion.

## Instructions

1. **Read all diagnostics first.** Understand the full set before making any changes.
2. **Fix every diagnostic.** Use the suggestion if provided; otherwise use your judgment.
3. **Anticipate follow-up diagnostics.** For each fix, check whether your new wording could trigger these common follow-up issues and preemptively address them:
   - **ambiguity-llm:** Define all key terms inline. Avoid "relevant", "appropriate", "as needed", "if necessary", "explicitly required", "substantive", "unconditionally". Use concrete criteria instead. When specifying a boundary (e.g., "up to X"), state explicitly whether the boundary is included or excluded.
   - **cognitive-deep-decision-tree / cognitive-nested-conditions:** Convert multi-step processes into numbered steps (max 3-4). Never embed conditions inside conditions. If you have exclusions + matching + precedence, split into separate labeled steps.
   - **cognitive-constraint-overload:** When listing multiple rules, group them into named categories with an explicit priority statement between groups (e.g., "Group A takes precedence over Group B"). Keep each group to 3-5 rules.
   - **coverage-gap:** Address edge cases for any rule you write — what happens when there's no match, an empty input, an overlap between rules, or an input with unexpected structure (e.g., files with no extension, compound extensions)?
   - **missing-error-handling:** Every conditional path needs an explicit fallback (e.g., "otherwise skip"). Every "if X" needs a corresponding "if not X" or "otherwise".
   - **contradiction:** When fixing one rule, scan the entire file for rules it could conflict with. Pay special attention to rules that use words like "always", "never", or "only".
4. **Preserve structure and intent.** Only change what is necessary. Do not add new sections or remove instructions unless a diagnostic specifically requires it.
5. **If two diagnostics conflict,** prefer the fix that makes the file clearer and more consistent.
6. **Apply fixes directly** to the file using edit tools. Do not just output a code block.

## Quality Checklist (apply before finishing)

- [ ] Every qualifier like "substantive", "relevant", "appropriate" is either removed or defined with concrete criteria.
- [ ] Every conditional rule has an explicit else/fallback.
- [ ] No decision requires evaluating more than one condition at a time (flatten nested logic).
- [ ] Tables use "first match wins (top to bottom)" when row order matters, stated explicitly.
- [ ] Priority levels, severity tiers, or categories are defined with examples, not just named.
- [ ] Boundary conditions (e.g., "up to X", "within Y") state whether endpoints are included or excluded.
- [ ] Grouped rules have an explicit inter-group priority statement.
- [ ] Numbered steps are limited to 4 or fewer per process.
- [ ] No prose paragraph contains more than one conditional rule — split into separate bullets or steps.
