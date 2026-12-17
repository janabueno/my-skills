---
name: email-to-ado
description: Create service-scoped Azure DevOps work items from actionable emails using private service configuration. Process configured services first and discuss extra services afterward. Use when asked to track email work in ADO, especially when the email includes an Azure subscription.
---

# Email to Azure DevOps

Turn actionable emails into service-scoped Azure DevOps work items, using the
emails as source evidence and each service's established backlog conventions.

## Workflow

1. Load private service configuration with
   [`scripts/read_service_config.py`](scripts/read_service_config.py).
   See [configuration](references/configuration.md) for native paths, setup,
   overrides, and field rules. Use the user's explicit config path when supplied;
   otherwise use the native default. Do not search Git or OneDrive for personal
   routes or fall back to built-in services.
   Configuration selects scope and routing, not authorization to scan mail or
   create work without a request. Missing or structurally invalid configuration
   is an explicit setup blocker. Retain valid routes and defer individual
   `blocked_services`; do not interrupt to repair them. `status: blocked` means
   no valid routes remain, not permission to process extras.
2. Find the requested email by sender and subject within the authorized folder
   scope. List metadata first (`id`, `subject`, `receivedDateTime`, `webLink`),
   then fetch full bodies for matching IDs in small batches, selecting those
   fields plus `body`. Do not include subfolders when only Inbox is authorized.
   Follow collection continuation links or refine the search when the tool
   limits results; a limited response does not prove that all matches were read.
   If no message matches, stop for that request and report the search criteria
   and folders searched. If multiple messages differ in body, subject, or links,
   process each as a separate source and list all contributing message IDs in
   each resulting work item.
   For large HTML responses, use the [email evidence formatter](#read-email-evidence)
   instead of generating an ad hoc parser. Read each distinct full body and
   extract the requested outcome, deadline, affected resources, subscription
   name and ID, and source URL. Do not infer additional requirements from the
   subject alone.
3. If the email includes an Azure subscription, resolve its owner through
   Service Tree before choosing the ADO route. Use
   `servicetreepublic.westus` / `Shared`, joining
   `DataStudio_ServiceTree_AzureSubscription_Snapshot` to
   `DataStudio_ServiceTree_Hierarchy_Snapshot` by matching the subscription
   row's `ServiceId` value to the hierarchy row's `Id` (the matched node may be
   a Service or a Component). Retrieve the service hierarchy and component
   associated with the subscription. Use the reusable query in
   `references/subscription-to-service-tree.kql`, supplying only the
   subscription IDs from the authorized request as `TargetSubscriptionIds`.
   Query Kusto only through the session's `kusto-kusto_query` MCP tool,
   authenticated with the signed-in SSO identity. If that tool is unavailable,
   do not use another Kusto client; use the cached-mapping fallback below.
   No operational subscription snapshot is bundled with this skill. If the
   user supplies an authorized cached mapping when Kusto is unavailable,
   require an exact subscription-ID match and disclose its source date and
   limitations. If ownership remains unknown or ambiguous, set that subscription
   aside for the closing report rather than interrupting other services or
   inferring ownership from a subscription name.
   Never ask for, print, or store credentials.
4. Partition the resolved work using the helper's `--ownership` input, or the
   same exact-ID rules for a small result. Match the hierarchy's canonical
   `ServiceTreeServiceId` to configured `service_id`, not the subscription's
   `ServiceId` when that points to a component. Names are display labels, not
   routing keys. Keep work in five separate groups: configured/processable,
   extra services, explicitly ignored services, blocked routes, and unresolved
   ownership. Only configured/processable work proceeds now. Do not ask about
   extras, blocked routes, or unresolved ownership until configured work is
   finished or has an explicit blocker. Ignored services need no follow-up.
   For emails without subscriptions, require a verified service identity from
   the request or source evidence; otherwise defer them as unresolved.
5. For each processable service, verify the configured ADO route's access,
   work-item metadata, and service scope. Use saved configuration conventions
   and any configured intake URL as references, not as browser submission paths.
   Never use another service's route because it is available. If route metadata
   or permissions are unusable, record the blocker and continue other services.
   Check for an existing item for the same subscription,
   service, and requested outcome. Similar titles are common when one
   notification applies to many subscriptions. Compare subscription ID or name,
   Service Tree service and
   component, project/area, state, and parent before treating a result as a
   duplicate. Never reuse, modify, or report another team's item as the user's
   work.
6. Create the smallest useful work item in this order:
   1. Read the selected work-item metadata and configured and ADO-provided
      defaults before applying any configured values.
   2. Classify the request as ordinary unless the source explicitly requests
      an exception. Do not let an implicit exception default misrepresent an
      ordinary request.
   3. If a configured or ADO-provided default sets priority, a security or
      exception tag, a service field, or any field listed in
      `clear_for_ordinary_requests`, and the configuration lacks an explicit
      handling rule for that field, block that route and report the field name
      and default value.
   4. Create the item with only permitted fields. Preserve the intake
      template's structure and wording style, include the source email link,
      and state the deadline accurately. If the email states no deadline, write
      "No deadline stated in source email" in the description. If the deadline
      is relative or lacks a time zone, quote the source wording exactly and
      do not convert it to a date. Use only supported acceptance criteria. Do
      not invent an owner, priority, estimate, target date, service relationship,
      or tags. Apply configured title prefixes, description sections, tags,
      and field defaults only after the metadata check. Set configured service
      fields only with current verified Service Tree values, not the
      configuration's display name.
   5. For ordinary requests, clear each configured
      `clear_for_ordinary_requests` field after creation, using a revision
      test, then confirm via revision history and a re-read that the fields
      remain blank. Do not clear an explicitly requested exception.
7. Re-read the created item and verify its title, description, type, project,
   area path, tags, service fields, and source link. Report the item ID and URL,
   the resolved service, and any unresolved details. Keep completion accurate:
   distinguish created items, verified existing coverage, ignored services,
   failures, and work left pending.
   If creation returns an error or the re-read fails, times out, or returns a
   partial item, do not retry creation. Search for an item with the same
   subscription, service, and source link, and report any candidates with their
   IDs (or that none were found) before taking any further action.
8. After all configured work is complete or explicitly blocked, give the result
   summary first. Then make one consolidated follow-up request about extra
   services and outstanding decisions. List each exact verified service name,
   component/parent hierarchy when available, affected subscriptions, and
   requested outcome; do not ask generically about "other services."
   Ask which extras, if any, to process and which blockers need a decision.
   No follow-up is needed when there are no extras or pending decisions.
   Approval to process an extra service is one-run authorization only: verify
   its route before proceeding, and never add it to private configuration
   unless the user separately authorizes that change. If declined, leave the
   deferred work and its emails unchanged. If all configured work is blocked,
   report that plainly before asking; never claim everything is done.

## Read email evidence

Use [`scripts/read_email_evidence.py`](scripts/read_email_evidence.py) when raw
HTML is too large or repeated bodies make the response difficult to read.
Small, readable responses need no script. This read-only formatter uses Python
3's standard library; it does not fetch mail, authenticate, modify the mailbox,
summarize the request, or resolve ownership.

Run from this skill's directory, using `python3` on macOS or `python` on Windows:

```text
python3 scripts/read_email_evidence.py /path/to/tool-response.json
python3 scripts/read_email_evidence.py /path/to/tool-response.json --format text
python3 scripts/read_email_evidence.py /path/to/tool-response.json --message-id MESSAGE_ID --format text
```

The input can also be piped through stdin. Supported inputs are a WorkIQ fetch
response (`results[].data`), a Graph message collection (`value`), or one message.
Every message must contain `id`, `subject`, `receivedDateTime`, `webLink`, and
the full `body` (`contentType` and `content`); metadata or `bodyPreview` alone
fails explicitly. API errors also fail rather than producing empty evidence.

JSON output is the default. Each group contains full readable body text,
message IDs/dates/source links, exact HTML link targets, and explicitly labeled
subscription IDs. Paragraphs, lists, table rows/cells, and image alternative
text are retained as readable text, not as the original visual layout.
Only identical subjects, body types, readable bodies, and link-target sequences
are grouped; all source messages remain listed. Different link targets,
including tracking parameters, prevent grouping. Grouping is a reading aid,
not proof that work items are duplicates.

There is no automatic truncation. For navigation only, `--max-body-chars N`
produces an explicitly marked preview with `body_truncated` and the full
character count; links and extracted subscription IDs still come from the full
input. Read each distinct full body before routing or creating work. Inspect
`continuations` and `input_notes` for incomplete collection retrieval.

Output goes only to stdout; the script creates no files and does not sanitize
secrets. Prefer stdin or an existing tool-generated response file. Do not copy
raw email or formatter output into Git or synced storage; apply the personal
credential-safe storage policy to any separately authorized capture.

## Safety and routing

- A request to create an item authorizes that specific work-item creation, not
  unrelated backlog edits, assignment changes, or commits.
- No services or personal ADO routes are built into this shared skill. Keep
  personal configuration outside Git and synced storage; share only the skill,
  schema, neutral example, and helpers.
- Use the signed-in SSO path; do not request or expose credentials, tokens,
  cookies, or authentication headers.
- Create through ADO MCP, not Playwright or browser form submission. An intake
  reference is not authorization to broaden the selected service scope.
- Treat a same-subject item as a candidate only. Different subscriptions and
  teams can receive the same vendor notice.
- If the responsible area or intake route is ambiguous, do not guess or create
  the item in another team's queue. Defer that work and ask for the routing
  decision after processing other valid routes.
- Never delete, move, or mark email as read without separate explicit
  authorization, including emails belonging to ignored or extra services.
- If the email's deadline has passed, say so in the item and focus on verifying
  and completing the transition rather than presenting the date as upcoming.
