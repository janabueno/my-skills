---
name: mcp-authentication-troubleshooter
description: "Investigate MCP sign-in failures, repeated authentication prompts, and success-then-failure messages; propose evidence-based fixes without changing credentials or configuration. USE FOR: MCP authentication, OAuth, Entra, sign-in loops, token refresh, HTTP versus local MCP, Agency authentication, Azure CLI authentication."
---

# MCP authentication troubleshooter

## Goal and boundaries

Identify the failing stage and propose the smallest appropriate fix. Investigate
read-only by default; a request to diagnose or propose fixes does not authorize
applying them.

- Use these authorization tiers; approval covers only the named actions,
  environment, and repetition count or time window, not other tests or changes:
  - **Tier 0:** Read-only inspection of relevant sanitized logs, help, status,
    and documentation within existing access permissions needs no additional
    approval.
  - **Tier 1:** Active tests, including MCP tool calls, fresh-process tests,
    restarts, and isolated-profile experiments, require user approval in this
    conversation.
  - **Tier 2:** Mutating tests, installs/restores, configuration or authentication
    changes, credential clearing, sign-outs, and tracking/PR updates require
    explicit user approval in this conversation and affected-owner approval
    if the user does not own the resource. Tier 1 approval does not cover Tier 2.
- Use a dedicated worktree for Tier 2 repository changes. Respect branch
  ownership and the repository's review requirements.
- Do not inspect or print credential-store contents. Never request passwords,
  tokens, authorization codes, cookies, client secrets, or recovery codes.
- Scope diagnostics to the affected client, process, server, and time window.
  Redact credentials, authorization headers, callback query parameters, and
  account identifiers before returning log excerpts. Do not collect or upload
  whole logs by default.
- Respect content exclusions. Never bypass access controls, consent, MFA, or
  organizational policy to make a connection appear successful.
- Treat identity-changing tests as Tier 2. If a test's tier is unclear, ask the
  user before running it. Do not change shared defaults to repair one workstation.

## Establish the symptom

Use information already provided; ask only for missing details that affect the
diagnosis. Record:

- Server name and endpoint, affected client/version, execution environment,
  approximate failure time, and exact sanitized prompt/error.
- Frequency and trigger: first connection, every call, server/client restart,
  folder change, idle period, or unattended execution.
- Whether a real tool call fails, or only a startup/status message reports an
  error. Distinguish sign-in, consent, MFA, server trust, tool approval, package
  installation, and organization/project selection prompts.

For client commands or features, read current authoritative help before
prescribing syntax. Check the user-provided operational notes (if any were
supplied in this conversation) and current client/server documentation; treat
historical notes as hypotheses, not live state.

## Trace the connection and authentication stages

1. **Locate the effective registration.** Identify repository root and ancestor
   configurations, user/profile settings, extensions, plugins, and client-native
   integrations. Use the effective server list and source-aware diagnostics,
   not just file contents. Determine which process launches and authenticates
   the server. Do not assume identically named registrations merge or duplicate:
   resolution is client-specific.
2. **Separate availability from authentication.** An undiscovered server, missing
   executable, wrong PATH, package restore failure, or unreachable endpoint is
   not a sign-in failure. Check the smallest relevant prerequisite without
   launching installers or unnecessary network requests.
3. **Correlate sanitized diagnostics chronologically.** Follow connection,
   authentication challenge, OAuth discovery, credential acquisition, callback,
   token exchange, MCP initialization, and first tool request as applicable.
   A browser success page proves neither accepted tokens nor a working tool.
   A 401 can be an initial challenge; a disconnected old transport can fail
   while a new authenticated connection succeeds. Do not trust severity labels
   alone: use event sequence and observed outcome.
4. **Classify the failure.** Distinguish client discovery/callback defects,
   account or tenant mismatch, missing consent, invalid scope/audience,
   credential persistence/refresh, sign-in policy, permissions, and network
   failures. HTTP status alone is insufficient to establish the cause.
   Use server-advertised OAuth metadata rather than inventing or hard-coding
   scopes. Do not equate empty search results with failed authentication.
5. **Verify current function (Tier 1).** With Tier 1 approval, make one relevant,
   non-mutating, low-cost call through the affected MCP with nonsensitive input.
   Discover the actual tool schema first. Do not use another server as a
   success-shaped fallback. Report if authentication works but downstream
   authorization fails. If the server exposes no read-only or low-cost tool,
   report that current function is unverified and obtain Tier 2 approval before
   any mutating test; obtain Tier 1 approval for a costly read-only test.

Mark each conclusion as observed, documented, inferred, or still unverified.
Do not generalize one client's result to all clients or one environment to all
contributors.

## Compare persistence and proposed alternatives

Use the smallest Tier 1 test that answers the unresolved question, within its
approved scope. Prefer an actual new client process over a new conversation in
the same process when testing credential persistence.

| Test | Expected behavior and interpretation |
| --- | --- |
| Repeat a read-only call in the current process | Successful call without fresh sign-in establishes current function only. |
| New process, same folder/configuration | Existing valid authentication should normally be reused; note policy-driven exceptions. |
| Server/client restart | Reconnection should work without unnecessary repeated sign-in. |
| Another folder with the same registration | Tests reuse across workspaces; first verify configuration discovery. |
| Later call after observed credential expiry | Tests renewal when refresh is supported; a short restart does not establish refresh behavior. |
| Hosted or unattended environment | Requires a supported identity available in that environment, not the developer's local login. |

Do not run the authentication command before a reuse test: that would mask
whether credentials persisted. Do not induce expiry by deleting shared
credentials. Fresh profiles can still reuse OS credentials; use a Tier 1
isolated environment when genuinely fresh authentication is needed. Any
identity or configuration changes within it still require Tier 2 approval.

If comparing HTTP with a local wrapper, hold client/version, endpoint or
backend, scope, identity permissions, provider count, and lifecycle triggers
constant where possible. Record unavoidable differences. Test one registration
at a time, with and without relevant extension providers, using disposable
profiles rather than modifying personal settings.

Measure initial setup separately from recurring prompts. Record successful
calls, prompt types/counts, missing-prerequisite failures, restart/refresh
outcomes, and tool/context coverage. Use at least 3 repetitions for failures
reported as recurring, and at least 10 repetitions (or a time window covering
the reported interval) for failures reported as intermittent. Agree on a finite
count or time window under Tier 1 before testing; if approval or available time
prevents that coverage, report the limitation rather than claiming reliability.

## Decide whether a fix is appropriate

Prefer supported configuration corrections or client/server fixes over changing
transport speculatively. A supported browser-authentication fallback can be a
bounded Tier 1 diagnostic experiment; any identity or configuration changes
require Tier 2 approval. It must retain normal security controls and must not
become a permanent shared setting without justification and Tier 2 approval.

Evaluate every proposed fix against:

| Criterion | Required assessment |
| --- | --- |
| Root cause and benefit | Does evidence show the change fixes the reported failure, rather than hides it or moves sign-in elsewhere? |
| Client support | Is the approach documented for the affected versions and all clients that load the shared configuration? |
| Prerequisites | Which runtime, CLI, package source, PATH, login, permissions, and maintenance obligations are added? |
| Automation | Can hosted agents authenticate unattended with an approved identity and renewal path? |
| Capability preservation | Are needed tools/schemas, repository/branch scope, permissions, and behavior preserved? |
| Audience and scope | Is the fix personal, service/workspace-specific, or appropriate for repository-wide defaults? |
| Security and ownership | Does it preserve access controls and meet credential, package-feed, and owner-review policies? |
| Reversibility | What change is proposed, what demonstrates success, and how can it be rolled back safely? |

Important distinctions:

- `npx` launches a package; it does not provide authentication. For a server
  using `--authentication azcli`, Azure CLI must be installed and authenticated
  in the environment that runs that server. A hosted agent does not inherit a
  workstation login.
- A local MCP proxy may still connect upstream over HTTP. Identify
  the actual credential source and transport; do not infer desktop behavior
  from pipeline authentication documentation.
- HTTP clients can support discovery, credential storage, and refresh. Local
  execution is not inherently more reliable or non-interactive.
- Existing local servers do not justify every additional dependency, nor
  prohibit a wrapper with demonstrated value. Evaluate each server separately.
- A local and remote server can be different implementations. Verify tools and
  behavior rather than assuming only authentication changed.
- Favor the vendor-supported direct endpoint when it meets the requirements.
  Prefer personal opt-in for workstation-specific workarounds; scope narrow
  tools to their intended audience.
- Keep deduplication, authentication migration, and optional-tool cleanup
  separate unless evidence shows they must be changed together.
- Before Tier 2 installs/restores, inspect source configuration and
  applicable internal-feed guidance. Never use a public registry fallback to
  bypass authentication or corporate package-source requirements.

## Deliver the diagnosis and proposal

Lead with whether the server works now and what stage fails, followed by the
strongest sanitized evidence. Keep observed facts separate from hypotheses.

Provide:

1. **Finding:** affected client/server, failure stage, confidence, and whether
   the issue is functional or status-reporting noise.
2. **Next check:** the smallest test needed to resolve remaining uncertainty,
   with its expected result.
3. **Proposed fix:** smallest supported change, prerequisites, audience, security
   implications, autonomous-agent compatibility, validation, and rollback.
   Include a short alternative only when it changes the decision.
4. **Authorization boundary:** state what remains unapplied and which Tier 1
   or Tier 2 approvals are needed.

When evidence is insufficient, propose investigation rather than a shared
migration. If asked to apply the fix with Tier 2 approval, preserve unrelated
settings and validate a real tool call plus the lifecycle that originally
failed within the approved test scope. If safe validation is unavailable,
report it as unverified. Claim only the scope tested; distinguish immediate
success from restart/refresh reliability.

Capture durable findings or deferred work only when requested, updating the
existing authoritative artifact rather than creating duplicate notes.
