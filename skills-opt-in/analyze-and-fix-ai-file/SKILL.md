---
name: analyze-and-fix-ai-file
description: Iteratively analyze and fix Chat Customizations Evaluations diagnostics until the file is clean. Runs analyze-fix-recheck cycles with a cap of 5 rounds.
disable-model-invocation: true
---
# Analyze and Fix AI File (Iterative)

Iteratively fix diagnostics in the active AI file (`.instructions.md`, `.prompt.md`, `.agent.md`, or `SKILL.md`) until the analyzer reports zero issues, up to a maximum of 5 rounds.

## Procedure

Repeat these steps. Stop when any of these conditions is met:
- (a) Zero diagnostics remain.
- (b) You have completed 5 rounds.
- (c) A round contains only diagnostics that were already skipped in a previous round (no new diagnostics and nothing left to fix). Report these as persistent false positives and stop.

### Each round

1. **Trigger analysis.** Run the VS Code command `chatCustomizationsEvaluations.analyzePrompt` to invoke the Chat Customizations Evaluations analyzer on the active file. This sends the document to an LLM-based analyzer that produces diagnostics at four severity levels (Error, Warning, Information, Hint). **Note:** editing the file clears all diagnostics automatically — always re-trigger analysis after edits.
2. **Collect diagnostics.** Read diagnostics for the active file using `get_errors`. **Important:** `get_errors` only returns Error and Warning severity diagnostics. Two sources produce diagnostics that `get_errors` may not return:
   - **LLM analyzer** (`chat-customizations-evaluations`): Information and Hint diagnostics (codes like `ambiguity-llm`, `coverage-gap`, `missing-error-handling`, `cognitive-constraint-overload`).
   - **Built-in prompt validator** (`prompts-diagnostics-provider`): Hint diagnostics for deprecated tool names, invalid frontmatter keys, etc. These are not from the LLM analyzer — always fix them.
   After collecting, ask the user: "Do you see additional Information/Hint diagnostics in the Problems panel? If so, paste them and I'll triage them." If the user pastes Problems window output, parse those as additional diagnostics for this round.
3. **If zero diagnostics (including any user-provided ones):** report "Clean after N rounds" and stop.
4. **Triage informational diagnostics.** Maintain a running list of previously-skipped diagnostics across rounds. For each informational or hint diagnostic:
   - **If it was skipped in a previous round with the same code and line range:** auto-skip it without re-triaging. Report: "Auto-skipped (same as round N)."
   - **If it is from `prompts-diagnostics-provider`:** always fix it (these are structural issues, not LLM opinions).
   - **Otherwise**, assess whether the surrounding context already addresses the concern. Skip diagnostics where:
     - The next line or adjacent section already clarifies the flagged term.
     - The file structure (e.g., an enumerated Checks section) already defines scope.
     - The edge case cannot actually occur given how the input is provided (e.g., PR Assistant controls the input format).
     - Fixing would add redundant text that restates what is already present.
   Report skipped diagnostics with a one-line reason (e.g., "Skipped `ambiguity-llm` on line 13 — next line already constrains the term").
5. **Plan fixes.** For every remaining diagnostic, determine the minimal edit. Use the suggestion if provided. Before writing any fix, check whether the new wording could trigger a follow-up diagnostic (see Anticipation Rules below).
6. **Apply all fixes at once.** Use batch edits where possible. Do not fix one diagnostic, re-check, then fix the next — fix all diagnostics found in this round in a single batch.
7. **Log the round.** After applying fixes, state: "Round N: fixed K diagnostics (list codes). Skipped M (list codes + reasons)."
8. **Re-trigger analysis** by running `chatCustomizationsEvaluations.analyzePrompt` again to start the next round.

### After 5 rounds with remaining diagnostics

Report the remaining diagnostics and explain why they persist (e.g., the analyzer keeps cycling between two conflicting suggestions). Do not keep iterating.

## Anticipation Rules

For each fix, preemptively guard against these common follow-up diagnostic codes:

- **ambiguity-llm:** Avoid vague qualifiers ("relevant", "appropriate", "as needed", "substantive", "unconditionally"). Use concrete criteria. State whether boundaries ("up to X", "within Y") include or exclude the endpoint.
- **cognitive-deep-decision-tree / cognitive-nested-conditions:** Flatten multi-step logic into 3-4 numbered steps max. Never nest conditions inside conditions. Split exclusions and matching into separate labeled steps.
- **cognitive-constraint-overload:** Group rules into named categories (3-5 rules each) with an explicit inter-group priority statement.
- **coverage-gap:** Address edge cases: no match, empty input, overlapping rules, unexpected structure (no extension, compound extensions, partial matches).
- **missing-error-handling:** Every "if X" needs an explicit "otherwise" or fallback.
- **contradiction:** Scan the entire file for conflicts with words like "always", "never", "only" before committing a fix.

## Quality Checklist (verify before declaring clean)

- Every qualifier is either removed or defined with concrete criteria.
- Every conditional rule has an explicit else/fallback.
- No decision requires evaluating more than one condition at a time.
- Tables with ordered rows state "first match wins (top to bottom)" explicitly.
- Priority levels and severity tiers are defined with examples, not just named.
- Boundary conditions state inclusion/exclusion explicitly.
- Grouped rules have inter-group priority statements.
- Numbered steps are capped at 4 per process.
- No single paragraph contains multiple conditional rules.

## Constraints

- Do not add new sections or instructions that were not in the original file.
- Do not remove instructions unless a diagnostic specifically requires it (e.g., contradictions).
- Preserve the file's overall structure, tone, and intent.
- If two diagnostics conflict, prefer the fix that makes the file clearer.
