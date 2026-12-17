# Conditional Repository Baseline

Use this as evidence to inspect, not a mandatory file list. Apply only relevant rows; do not add npm, NuGet, linting, or cross-platform policy to a repository that does not use or support them.

## Human and Agent Entry Points

| Surface | Evidence and conditional action |
| --- | --- |
| README | Explain what the repository does, who it is for, its current status, and the first supported use. Link to contribution guidance and deeper maintained docs. Verify entry points; remove stale migration destinations rather than copying old setup. |
| CONTRIBUTING | Provide the supported environment, prerequisites/access, approved restore path, a small change workflow, validation, and the applicable review/work-item process. Prefer a discoverable link to authoritative shared policy over a duplicate. Do not invent a support contact or approval process. |
| Agent guidance | Follow the repository agent instruction model below. Verify supported-client discovery, scope, and authoritative homes; do not create every instruction filename. |
| Agent operating contract | Give evidence-backed commands, important source/generated boundaries, validation and safety constraints. Keep task plans, captures, scratch scripts, notes, and other agent working files outside the repository. Review the final diff and any staged changes deliberately; do not sweep artifacts into a commit. This does not prohibit deliberately maintained product-owned memory or data. |
| Platforms and navigation | Distinguish supported, optional, and unverified paths. Check shell/path/case assumptions, links, renamed projects, and discoverability from the root. Do not claim Windows/macOS/Linux support merely because instructions exist. |

Avoid empty templates. For a new repository, obtain unknown purpose, audience, platform, or agent-client decisions before authoring their contract. In an existing repository, improve inadequate content, not only missing files.

## Contribution Guidance versus Hosting Policy

Check whether documented PR, review, and merge instructions match verified hosting policy for the relevant target branch. Use existing current evidence or a targeted read; documentation and checked-in configuration alone do not establish enforcement. Distinguish a recommended convention from an enforced restriction. If the policy cannot be inspected, report alignment as unverified.

For effective rules, inherited protection, bypass permissions, or a broader policy assessment, use the separate [repo-policy-review skill](../../repo-policy-review/SKILL.md). Do not audit every branch or change hosting settings as part of foundation work. A mismatch is not permission to weaken policy or rewrite contributor guidance to make an unintended configuration look deliberate.

## Commit-Message Conventions

Suggest [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) when a new repository needs a convention or an existing repository has no established equivalent. The benefit is a readable change history and a foundation for optional changelog/release tooling, not an obligation to add automation. Preserve existing owner policy; present adoption as a recommendation, not a mandatory baseline or an automatic migration.

If adoption is agreed, document the convention once in CONTRIBUTING (or the existing authoritative contribution guide) and reference it from agent guidance:

- Use `type(scope): description`, with an optional scope; for example, `docs: clarify contributor setup`. Use `feat` for features and `fix` for bug fixes. Other types such as `docs`, `ci`, or `chore` are allowed, not a specification-mandated list.
- Mark breaking changes with `!` before the colon or a `BREAKING CHANGE:` footer. Preserve required work-item references and commit trailers.
- Match the merge workflow. For squash merges, focus on the final squash commit message; use the PR title as its source only when that behavior is configured. Do not require every intermediate commit to conform needlessly.

Do not rewrite history, add commitlint/hooks or blocking PR checks, change merge settings, or configure automated releases without separate authorization. Changing this guidance does not authorize a commit.

## Optional New-Repository PR Guidance

For a new repository, offer lightweight PR guidance as an optional improvement, not a required foundation file or policy. Use CONTRIBUTING as the authoritative home; add a small PR template only if the owner wants one and it reduces effort. For existing repositories, follow their current template and process; propose changes only when relevant to the authorized slice.

Useful guidance to suggest:

- **Why and intended outcome:** explain the problem, who or what it affects, and why the change is needed. Write for human reviewers and future maintainers, not only for an agent or automated check.
- **What and important decisions:** describe the meaningful behavior change, scope, compatibility boundaries, and tradeoffs. Preserve historical context needed to understand the design or maintain it later, with relevant links; omit session transcripts, approvals, and who suggested the approach. A file list or test report is not a substitute for rationale.
- **Evidence and limitations:** state validation actually performed, its scope, and relevant blockers or risks. Keep detail proportional; do not imply an unrun check passed or bury the explanation under command output.
- **Traceability, if adopted:** associate relevant work in the authoritative tracker, reusing a genuinely matching item. Verify native association when required; a description hyperlink alone may not establish it. Do not create work items or invent owners, scheduling, priority, or parent relationships merely to populate a template.
- **Review and delivery boundaries:** keep PRs focused, distinguish reviewing another contributor's work from authorization to edit it, and do not expand a commit/push/publish request into unrelated cleanup.

These are optional repository-adoption suggestions, not an instruction to weaken applicable personal or organization requirements. Do not copy personal branch names, account-routing helpers, local paths, or repository-specific tracker types into another repository's contributor contract. Document an adopted rule once and reference it from agent guidance rather than duplicating it in several instruction files.

## Repository Agent Instruction Model

### Canonical Guidance and Local Scope

Prefer `AGENTS.md` as the canonical home for agent-neutral repository guidance. Capture useful, repository-specific instructions rather than generic advice: component boundaries, verified build/test/lint commands, coding and documentation conventions, generated-file restrictions, required validation, common failure modes, safety constraints, and prohibited changes.

Link to maintained README, CONTRIBUTING, and architecture documentation for purpose, setup, and system detail; do not copy those documents into the agent contract. Include the operational context an agent needs to work correctly. Do not invent commands, architecture, ownership, or policies.

Keep root guidance repository-wide. Use nested `AGENTS.md` files only for meaningful local differences, adding or refining guidance without repeating the root or silently contradicting repository-wide constraints. Choose the narrowest useful scope that the supported clients actually consume.

For new repositories, create `AGENTS.md` only when there is useful guidance to capture. For existing repositories, preserve owner policy and curated content. An improvement request does not authorize wholesale instruction migration: move or consolidate guidance only within the agreed slice and authorization.

### Copilot-Specific Surfaces and Compatibility

- `.github/copilot-instructions.md`: genuinely Copilot-specific behavior, or a justified compatibility bridge for a supported surface.
- `.github/instructions/**/*.instructions.md`: Copilot path-scoped behavior that cannot be expressed appropriately through supported nested `AGENTS.md` discovery, including scopes spanning multiple directory trees.
- `.github/agents/*.agent.md`: a specialized Copilot agent's distinct role, workflow, tool set, or persona; not a second home for shared repository rules.

Check current documentation and the repository's supported clients, versions, and settings before relying on automatic discovery. Support for `AGENTS.md`, nested scope, and linked resources is not uniform across Copilot surfaces or other agents. GitHub's [instruction support matrix](https://docs.github.com/en/copilot/reference/custom-instructions-support) is a starting point, not proof of loading in the actual host.

Do not create a Copilot-specific file merely to repeat, summarize, or point to `AGENTS.md` when direct discovery works. Where a supported surface needs a bridge, keep it minimal and reference the authoritative guidance only if that surface supports consuming the reference. Do not assume a Markdown link loads instructions. If no reliable non-duplicative bridge exists, report the compatibility gap and obtain an owner decision rather than silently dropping guidance or maintaining synchronized copies.

### Anti-Duplication and Instruction Quality Check

Before changing instructions, inventory all existing root/nested `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md`, and `.github/agents/*.agent.md` files, plus other instruction surfaces used by the repository's supported clients. Classify each affected instruction as agent-neutral, client-specific, path-specific, or role-specific. Update its existing authoritative home or make an authorized move to the appropriate scope; remove obsolete copies only when safe and within scope.

Each instruction has one authoritative home. Do not maintain synchronized copies. Report conflicting instructions requiring an owner decision rather than choosing a policy silently.

Before completing instruction work, verify that:

- An agent can find how to build, test, validate, and safely change the repository, or can identify which steps are unavailable or unknown.
- Root and nested guidance have the narrowest useful scope and do not conflict.
- `AGENTS.md` is agent-neutral; Copilot-specific files contain only client-specific behavior or justified minimal compatibility bridges.
- Guidance is not unnecessarily duplicated, including human documentation.
- Documented commands and paths exist or are supported by repository evidence; configured commands are not described as successfully executed without a run.
- Discovery and reference consumption are verified where possible; unavailable host checks, missing knowledge, and unresolved conflicts are reported.

## Approved and Reproducible Dependency Paths

Inspect manifests, package/tool versions, source configuration, workspaces, lockfiles, CI, and cloud-agent setup as one contract. Also check other package ecosystems actually present; npm and NuGet are not universal prerequisites. Do not print complete environment variables, user credential files, or authentication-bearing effective configuration.

- **Policy first:** consult repository feed policy and current Microsoft CFS guidance before changing or using sources. Preserve a required Azure Artifacts feed, including private-package access. Never fall back to NuGet.org, registry.npmjs.org, PyPI, or another public registry.
- **npm:** for entirely public dependencies, use `https://packagefeedproxy.microsoft.io/npm/` unless explicit repository/CFS policy requires an approved Azure Artifacts feed. Inspect scoped registries and competing runner overrides too. In npm workspaces, root configuration governs workspace commands; do not rely on ignored workspace `.npmrc` files. Keep credentials user-local or in the approved hosted identity mechanism, not the checked-in `.npmrc`. Do not add deprecated `always-auth` to modern npm configurations.
- **NuGet:** use one approved Azure Artifacts source with `<clear />` and its upstreams for public packages. Obtain the actual feed from evidence or the owner; do not guess a team feed. Before relying on interactive .NET/tool restore, verify the Azure Artifacts Credential Provider is installed.
- **Lockfiles:** preserve the established manager/version and lockfile strategy. Inspect registry URLs and local-path bindings for portability. Consider npm's `omit-lockfile-registry-resolved=true` only when appropriate to the installed npm and repository policy. Regenerate affected lockfiles with the package manager and approved source; do not hand-edit resolutions or silently downgrade packages to bypass ingestion or availability failures.
- **All execution surfaces:** align local development, CI, and cloud-agent restore with the same approved source contract and lockfile semantics. Authenticate before restore where required, using an existing approved mechanism. A successful local sign-in does not authenticate a hosted runner. Do not introduce an authenticated feed without an authorized hosted path. Do not add cloud-agent configuration if that surface is not in use.
- **Evidence:** distinguish missing tools, authentication/authorization errors, unavailable package versions, and policy failures. A cached install proves neither fresh setup nor working authentication. Do not change credentials, machine configuration, security-fixed versions, or ingestion controls to make an unrelated check green.

## File Conventions and Normalization

Inspect existing attributes (including nested files), editor settings, supported platforms, file types, encodings, generated/vendor content, and current Git EOL state before changing conventions.

- `.gitattributes` controls Git's text/binary and normalization behavior; `.editorconfig` guides compatible editors. Neither substitutes for the other, and neither is mandatory without a concrete convention to enforce.
- Preserve required CRLF, shebangs, encodings, binary handling, and file-type exceptions. Do not impose LF on every file or blanket whitespace cleanup.
- Inspect `git ls-files --eol` (use `-z --full-name` for machine parsing). `i/...` describes indexed content; `w/...` describes working-tree bytes. For an LF-only rule, relevant `i/crlf` or `i/mixed` entries fail that rule; binary `i/-text` entries are not text failures.
- An attributes-only diff does not prove tracked files are normalized. If normalization is part of the authorized slice, use an isolated task worktree with no unrelated staged changes. Stage the changed attributes explicitly and run `git add --renormalize -- <explicit-paths>` for the intended tracked scope. Inspect `git diff --cached` and EOL state. New files require explicit inclusion; `--renormalize` does not add them. This is verification staging, not commit authorization. Preserve a pre-existing index; use a disposable index for a dry run when needed.
- Check content preservation as well as EOL conversion. If the diff expands beyond the agreed slice, stop and narrow it or obtain authorization for a separate normalization change. Report pending normalization honestly. Staged/index checks do not establish the final committed blobs until that content is committed; do not commit merely to claim validation.
- When platform evidence warrants a case-collision check, consider directory prefixes as well as full filenames.

## Maintained Validation, Not One-Off Cleanup

Use existing repository-native validation and ignore/generated-file boundaries. When Markdown validation is the chosen missing capability, inspect the package manager, approved sources, supported Markdown dialect, existing errors, and repository rules before adding it.

Prefer a pinned local markdownlint tool integrated into the established command path, with appropriate configuration and ignores. Do not use an unpinned download, a global installation, or a plugin's private generated-file lint as a substitute for repository-wide validation. Preserve frontmatter, links, code fences, client directives, and intentional dialect features. Avoid unrelated mass-formatting; make any limited adoption scope explicit. Connect the documented command to an existing CI surface when appropriate, not a new CI framework. Do not claim checks cover files they ignore.

For new or modified maintained scripts, include an accurate purpose summary using the language's header conventions (PowerShell `.SYNOPSIS`); preserve shebangs, binding directives, encoding, and required line endings.

## Evidence Vocabulary

For relevant checks, distinguish **verified**, **gap**, **blocked** (including unknown consequential inputs), and **not applicable**. Keep this distinction in the concise result; do not generate a score or persistent report. Link-checking is not command execution, static scenario walkthroughs are not live agent evaluations, and filesystem discovery is not host loading.
