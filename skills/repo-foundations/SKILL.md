---
name: repo-foundations
description: Establish and improve the foundations that help people and agents understand, change, and validate a Microsoft repository safely. Use for new-repo baselines or existing-repo onboarding, README/CONTRIBUTING and agent guidance, approved package sources, EOL/editor conventions, and Markdown validation. Supports assess-only; otherwise applies one focused safe improvement.
---

# Microsoft Repository Foundations

Make the first safe contribution understandable and reproducible for a new person or agent. Improve the actual repository, not its checklist score.

## Choose the Mode and Establish Boundaries

- **New repository:** establish the minimum usable human and agent onboarding. Confirm this is a new repository; sparse files alone do not make an established repository new.
- **Existing repository:** assess the relevant surfaces and implement one highest-value coherent improvement. Several related files can form one slice; do not sweep in every gap.
- **Assess-only:** requests to audit, review, assess, or recommend without implementation are read-only. Do not edit, stage, install, restore, create a worktree, or generate a report file in the target repository.

Assess-only overrides both new- and existing-repository defaults. An explicit narrower request limits the slice. Use this skill only for Microsoft repositories. Establish the target and Microsoft ownership from repository evidence or the user's confirmation, not the directory name. If ownership or the target is unclear, ask before making changes.

Read applicable repository and path-scoped instructions before editing. Inspect the branch, remotes, working tree, index, and existing worktrees. Respect the user's worktree and branch-ownership policies: use a dedicated task worktree for repository edits unless an explicit exception applies; never modify someone else's branch without authorization. An empty repository may have no commit from which to create a worktree; explain that constraint and obtain authorization for an initial checkout edit rather than making an unsolicited bootstrap commit. Preserve unrelated changes and staging.

This is an independent repository workflow, not a fork or invocation of Agency's repo-ai-bootstrapper. Preserve repository-owner rules and bootstrapper `[CURATED]` sections. Do not replace established instructions with personal preferences, automatically install/configure plugins or MCP servers, or add telemetry, dashboards, readiness reports, or a CI framework. Leave changes uncommitted; no push or PR unless separately requested.

## 1. Inspect the Contributor Path

Read [the conditional baseline](references/baseline.md). Follow evidence from the repository root to the relevant nested projects; do not assume one package manager or instruction scope covers a monorepo.

Inspect only what is needed to establish:

- Purpose, intended users, supported platforms, entry points, and maintained documentation links.
- The documented setup-to-first-change path and its actual manifests, scripts, package sources, lockfiles, and local/CI/cloud-agent setup.
- Existing human and agent guidance, Git/editor rules, and native validation.
- Contribution, pull-request, commit-message, and merge conventions, including whether documented conventions would improve the contributor path.

Make a lightweight alignment check between documented contribution guidance and verified hosting policy for the relevant branch. Use the separate `repo-policy-review` skill for a deeper enforcement audit; do not expand this workflow into a policy audit or settings change. If live policy is unavailable, report alignment as unverified rather than inferring enforcement from docs.

Judge accuracy and usability, not file presence. A README with badges but no purpose or working start path is still a gap. Reuse maintained shared guidance and links instead of duplicating policy.

Ask for consequential facts that cannot be established: purpose, intended users, supported platforms, approved feed, supported agent clients, or owner policy. Do not invent commands, architecture, access rules, or generic placeholders. In assess-only mode, identify missing facts as blockers.

## 2. Select and Implement a Coherent Slice

For a **new repository**, supply a repository-specific README, CONTRIBUTING, and agent guidance appropriate to the supported clients. Link to authoritative organization-wide contribution guidance when it already supplies the contract. Keep the minimum small: purpose and first use; first safe contribution and validation; agent scope, commands, and repository cleanliness. If no code or build exists yet, say so rather than fabricate setup instructions. Add editor, Git, package, or lint configuration only when applicable and supported by known file types, platforms, and policy.

For an **existing repository**, prioritize a concrete blocked contributor or agent path, policy violation, or recurring source of churn over cosmetic consistency. State the selected slice and its practical benefit before edits. Examples include repairing onboarding links and commands together, aligning approved restore paths, or adding Markdown validation with its contributor instructions. Defer unrelated gaps. If the slice needs an unresolved owner decision or unavailable authorization, ask or report it as blocked; do not silently pick a riskier fallback.

Keep human setup instructions in contributor documentation; keep agent-specific operating rules in the instruction model defined in the conditional baseline: prefer `AGENTS.md` for the portable contract, without forcing migration or assuming every supported client discovers it. For a detailed document-quality pass, follow the target repository's maintained review guidance or an available document-review skill. Do not require a contributor's personal skill collection.

## 3. Verify the Changed Contract

Inspect the final diff and use the smallest repository-native validation that covers the change. Check changed links, documented commands against their definitions, instruction scopes, and generated/lockfile changes as applicable. For instruction changes, apply the baseline's instruction quality check. Check host instruction-resource diagnostics when available; filesystem existence alone does not prove the agent host loads an instruction.

Before any dependency installation or restore, inspect package-source policy and current CFS guidance. Use only approved Microsoft internal sources. Missing authentication, permissions, ingestion availability, or tooling is a blocker, not permission to use a public registry. Never expose credentials in output or put authentication material in repository files or synced notes.

For EOL changes, verify Git's stored representation, not only working-tree bytes. Follow the baseline's isolated normalization procedure; do not stage a repository-wide rewrite over somebody else's index.

Do not run unrelated suites or fix unrelated failures. Distinguish commands verified in configuration from commands actually executed, and cached restores from fresh contributor setup. If a check cannot run, record its blocker; never report it as passed.

## 4. Report the Outcome

Respond concisely with the selected improvement, what changed (or assess-only findings), the validation actually performed and any blockers, and the highest-value remaining gap. Separate verified facts from recommendations. When instruction files change, summarize the resulting structure, each changed file's purpose, and unresolved conflicts or missing repository knowledge. Keep scratch files and working notes in the session workspace, not the target repository. Do not persist a generic scorecard or create tracking items unless requested.
