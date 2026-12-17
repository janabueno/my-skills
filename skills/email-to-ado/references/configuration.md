# Private service configuration

The shared skill defines the workflow. Your private JSON defines which services
to process, which to ignore, and each service's verified Azure DevOps route.
Configuration does not authorize mailbox access or work-item creation by itself.

## Set up once

Create your file outside Git and synced storage:

| Platform | Default file |
|---|---|
| macOS / Linux | `~/.config/email-to-ado/config.json` |
| Windows | `%APPDATA%\email-to-ado\config.json` |

These are this helper's paths, not a Copilot configuration feature. There is no
automatic search of repositories, OneDrive, other profiles, or other users.
Missing Windows `APPDATA` requires an explicit path rather than a guessed fallback.

Start with the [neutral example](service-config.example.json), replace its
synthetic service identity and route with verified values, then validate.
Run from the skill directory with Python 3.9 or newer (`python` on Windows):

```text
python3 scripts/read_service_config.py
python3 scripts/read_service_config.py --config /path/to/private/config.json
```

`--config` selects only the supplied file; an absent or invalid override does not
fall back to another configuration. The helper is read-only and writes only JSON
to stdout. It neither creates configuration nor changes authentication. Do not
put credentials, tokens, email captures, subscription inventories, or work-item
results in this file. Keep personal files out of the repository when sharing
the skill with peers; each person configures their own services.

## Configure services and routes

The [schema](service-config.schema.json) is the field reference. Version `1`
requires `services`; an empty list enables no services, never every service.
Optional `ignored_services` contains service IDs and display names that should
be skipped without a follow-up prompt.

Each configured service requires a canonical Service Tree `service_id`,
`service_name` display label, and `route`. Names do not establish ownership.
Component-owned subscriptions match their verified parent service ID, not their
component ID. Retrieve current ownership from Service Tree for each run.

| Route field | Meaning |
|---|---|
| `organization`, `project`, `work_item_type`, `area_path` | Required ADO destination; verify access and metadata before creating |
| `team_id`, `intake_url` | Optional verified team and intake-template references |
| `title_prefix` | Optional literal prefix; include any intended trailing space |
| `tags` | Optional verified tags; omit unknown values rather than inventing them |
| `description_sections` | Optional template headings; otherwise use request, affected scope, outcome, and references |
| `default_fields` | Optional field-reference/value map of verified defaults |
| `service_fields.name`, `service_fields.id` | Optional ADO field references populated from current verified Service Tree identity |
| `clear_for_ordinary_requests` | Field references to clear after creation only for requests not explicitly seeking an exception; re-read to verify blank |

Defaults, service mappings, and clearing rules cannot override managed title,
description, project, type, area, tags, or acceptance-criteria fields. Service
fields cannot also have default/clearing rules. Validate required fields and
defaults through ADO metadata; configuration is not proof of current server
behavior. Do not invent assignments, priority, scheduling, or parent links.

Invalid top-level structure, unsupported versions, unusable service IDs,
duplicate IDs, or conflicting process/ignore entries fail with an explicit error
and exit code `2`. An identifiable service with an invalid route is isolated in
`blocked_services`; other valid routes remain available. JSON `status` is `ready`,
`partial` (valid and blocked routes), or `blocked` (no valid routes and some
invalid routes). Exit `0` means the report was produced, not that every route is
usable; always inspect `status` and `blocked_services`. No writes occur.

## Partition verified ownership

The same helper can separate work before any ADO writes:

```text
python3 scripts/read_service_config.py --ownership /path/to/ownership.json
```

Use `--ownership -` for stdin. Supply this object in memory or an authorized
nonsynced temporary file:

```json
{
  "subscription_ids": ["11111111-2222-3333-4444-555555555555"],
  "rows": []
}
```

`subscription_ids` must be the IDs from the authorized emails. `rows` contains
the projected row objects from [the Service Tree query](subscription-to-service-tree.kql),
not inferred ownership or a bundled subscription cache. The helper performs no
lookup itself. Rows outside the supplied subscription IDs fail explicitly.
Missing, conflicting, or incomplete hierarchy rows become unresolved work,
never a match based on a familiar name.

Output `work` separates `process`, `extras`, `ignored`, `blocked`, and `unresolved`.
Process configured services first. Preserve the other groups for the closing
report; an unconfigured service is not an invitation to select its route now.
The helper classifies evidence, not execution order or authorization; the
skill's workflow controls when work and questions happen.

## Handle extras at the end

Finish all configured work, or record its explicit blockers, before asking
about additional services or unresolved ownership. Report actual results first,
then ask once with exact service names, affected subscriptions, and relevant
component/hierarchy context. Do not ask about explicitly ignored services.
If none of the configured work could proceed, state that rather than claiming
completion.

Approval to process an extra service applies only to that run. Verify its
backlog route before creating anything; changing permanent configuration
requires separate authorization. Declining leaves the email unchanged.
