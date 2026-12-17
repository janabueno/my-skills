# Personal Copilot configuration and skills

This repository is the maintained source for my personal Copilot instructions,
reusable skills, setup scripts, and credential-free portable configuration.
People-management workflows belong in `people-workflow`; workflows maintained
with peers belong in `azure-developer-experience`. Historical originals of
those workflows are preserved here, not maintained as competing active copies.

## Personal skills

| Skill | Purpose |
| --- | --- |
| [eli5-first](skills/eli5-first/SKILL.md) | Explain the mental model before technical detail |
| [email-to-ado](skills/email-to-ado/SKILL.md) | Route authorized emails using private service configuration |
| [human-facing-document-reviewer](skills/human-facing-document-reviewer/SKILL.md) | Review standalone drafts, proposals, and decision documents |
| [mcp-authentication-troubleshooter](skills/mcp-authentication-troubleshooter/SKILL.md) | Diagnose MCP sign-in problems without changing configuration |
| [repository-document-reviewer](skills/repository-document-reviewer/SKILL.md) | Review documentation intended for repository publication |
| [session-closeout](skills/session-closeout/SKILL.md) | Close sessions with pending work, learnings, naming, conditional handoffs, and useful takeaways |
| [session-finder](skills/session-finder/SKILL.md) | Locate previous sessions from evidence and partial memories |

`email-to-ado` keeps service selections and ADO routes in
[private configuration](skills/email-to-ado/references/configuration.md), outside
Git. The shared skill includes a schema, neutral example, read-only helpers, and
a query that takes explicitly supplied subscription IDs, not saved inventories.
The document-review skills remain distinct: standalone drafts versus
repository-published documentation. They share a baseline for evidence,
accessibility, safe guidance, technical verification, and useful findings.
Keep that baseline aligned with the team reviewer while preserving each
workflow's scope and repository-owned contracts. Each skill remains
self-contained; changes do not automatically propagate between copies.

## Opt-in skills

The following two skills are manual VS Code workflows, not general-purpose
automatic review rules. They depend on the Chat Customizations Evaluations
extension and its diagnostics. Their original checklists are not repository
writing policy; review proposed edits for usefulness rather than optimizing
blindly for an analyzer.

| Skill | Purpose |
| --- | --- |
| [analyze-and-fix-ai-file](skills-opt-in/analyze-and-fix-ai-file/SKILL.md) | Bounded analyze/fix/recheck loop |
| [fix-ai-file-diagnostics](skills-opt-in/fix-ai-file-diagnostics/SKILL.md) | Single-pass fixes for supplied diagnostics |

The source `skills-opt-in` folder had no `archive` or `archieve` subfolder
when inspected on 2026-10-26.

### Portable Copilot workflow

[investigate-recommend-implement](skills-opt-in/investigate-recommend-implement/SKILL.md)
is a personal, manually invoked workflow for a known desired outcome whose
implementation is unclear. It investigates the existing system, recommends
the smallest complete change, pauses for agreement, then implements and
validates the approved change. Independent critique requires permission.

The `skills-opt-in/copilot` collection is separate from the VS Code analyzer
workflows above. The original OneDrive prompt remains untouched; maintain
future workflow changes in this Git-backed skill.

Normal setup does not register this collection. To opt in on each computer,
register its **directory**, not its `SKILL.md` file. Directory registration
keeps Git as the source; a file source would create a separate copy.

From PowerShell, using the stable clone:

```powershell
$optIn = Join-Path $HOME 'repos\my-skills\skills-opt-in\copilot'
copilot skill add $optIn
copilot skill list
```

On macOS:

```bash
opt_in="$HOME/repos/my-skills/skills-opt-in/copilot"
copilot skill add "$opt_in"
copilot skill list
```

Check that `investigate-recommend-implement` appears with its Git-backed path.
Start a new Copilot session and explicitly request:

> Use investigate-recommend-implement to investigate [desired outcome].
> Recommend an approach and wait for my approval before editing.

The skill declares `disable-model-invocation: true` and requires explicit
invocation in its instructions. CLI inventory does not expose that metadata;
listing the skill proves discovery, not host enforcement of manual-only
invocation. Registration makes the skill available; it does not prove that the
client will refrain from selecting it automatically.

To stop making it available, run
`copilot skill disable investigate-recommend-implement`. To remove the
collection registration, use `copilot skill remove $optIn` on Windows or
`copilot skill remove "$opt_in"` on macOS. These changes apply to future
sessions and do not delete Git content. Normal setup neither registers nor
removes this collection; once registered, Git pulls update its source directly.

## Workflows maintained elsewhere

| Original skill | Maintained destination |
| --- | --- |
| `connect-goals-review` | `people-workflow`: shared Connect goal-review guidance used by self-writing and manager-review skills |
| `connect-performance-review` | `people-workflow`: self-writing, manager review, people evidence, and talent-card workflows according to the requested output |
| `promotion-feedback-drafting` | `people-workflow`: `promotion-support` |
| `build-cicd-investment-analysis` | `azure-developer-experience`: same skill name |
| `okr-review` | `azure-developer-experience`: same skill name |
| `repo-foundations` | `azure-developer-experience`: same skill name |
| `repo-policy-review` | `azure-developer-experience`: same skill name |
| `work-tracking-governance` | `azure-developer-experience`: same skill name |

See [archive](archive/README.md) for untouched originals, exact destination
paths, and consolidation boundaries. Do not install those snapshots.

## Copilot CLI setup

The setup is personal, not a generic installer for peers. It defaults to
**read-only preview**, with explicit apply and verification on both platforms.
Python 3.12 or newer, Git, and Copilot CLI must be available on `PATH`.
Each selected repository must be a clean primary clone on `main` beneath the
repositories root (default: `$HOME/repos`). Apply refuses task worktrees,
unexpected origins/branches, and unpushed or divergent commits.

### How Git, Copilot, and OneDrive fit together

**Copilot uses the local Git clone directly, not through OneDrive.** Setup
does not copy repository content into OneDrive or synchronize the two.

Instructions and MCP configuration use links from `$HOME/.copilot` to Git
(`$HOME\.copilot` on Windows). Skills use registered Git directory paths.
Settings remain ordinary local files, with portable values merged from Git.

| Source | Installed behavior |
| --- | --- |
| `copilot-instructions.md`, `instructions/` | Linked directly from user-level Copilot instruction locations to Git |
| `skills/` and selected peer collections | Git paths registered through native `skillDirectories`; not copied |
| `config/skills.shared.json` | Repository names and relative paths; personal selected, peer/people optional |
| `config/settings.shared.json` | Approved fields merged into ordinary local settings |
| `config/plugins.shared.json` | Reproducible marketplace plugins and enablement |
| `config/mcp-config.json` | Linked from user-level Copilot MCP configuration directly to Git |
| `config/agency/agency.toml` | Reserved for Agency-only settings; setup selects its Git directory without duplicating personal MCP registrations |
| [setup/gh-account.py](setup/gh-account.py) | Named saved-account routing; credentials remain in the OS store. Read the [usage guide](instructions/gh-account.md) before GitHub operations. |

Keep extracted instruction guides in `instructions/` so they travel with this
sidecar's linked instruction directory. On-demand references use ordinary `.md`
files linked from the global instructions, rather than broadly scoped
`*.instructions.md` files.

Hooks are generated locally: the Copilot `hooks` directory links to
`$HOME/.copilot/personal-hooks`, not to Git or OneDrive. The knowledge-access
hook requests access to the OneDrive knowledge folder.

OneDrive retains learnings, work queue, and other personal working material.
Legacy originals and links can remain there for migration and recovery;
they are not a Git-to-OneDrive synchronization step. Opt-in instructions
left in OneDrive are not automatically installed.

Local paths, hooks, recovery records, credentials, permissions, plugin payloads,
and caches stay on each computer. No setup path provisions another AI client.

### Windows

Use the stable clone at `$HOME\repos\my-skills`. From PowerShell:

```powershell
$setup = Join-Path $HOME 'repos\my-skills\setup\configure-copilot.ps1'
& $setup
# After reviewing the preview:
& $setup -Apply
& $setup -Verify
```

Use `-SkillsOnly` to restrict preview/apply/verification to skills. An existing
settings file does not need a `skillDirectories` property. Use `-ReposRoot`
for a different primary-clone location and `-KnowledgeRoot` for a nonstandard
OneDrive `copilot` path. Otherwise the knowledge path is detected from
`OneDriveCommercial` or `OneDrive`.

Directory links use junctions. File links use symbolic links, with a
same-volume hard-link fallback when Windows denies privilege. Correct hard
links are recognized by file identity; tracked stale hard links are refreshed
after Git replaces a source file, with local content changes rejected.
Rerun with `-Apply` after pulling file changes to refresh stale hard links;
directory junctions follow updated files automatically.
Cross-volume file links require
Developer Mode or elevation; no silent file-copy fallback is used.
Open a new terminal after application for the Agency user environment.

### macOS

From the stable clone:

```bash
cd "$HOME/repos/my-skills"
sh setup/configure-copilot.sh
# After reviewing the preview:
sh setup/configure-copilot.sh --apply
sh setup/configure-copilot.sh --verify
```

Run setup with `sh`, not `.` or `source`: sourcing runs a script inside your
current shell, where `exec` can replace that shell. The setup launcher rejects
sourcing in Bash and zsh. Flags are case-sensitive, following the usual Unix
convention: use `--apply`, not `--Apply`.

Use `--skills-only`, `--repos-root`, and `--knowledge-root` for the corresponding
Windows options. The default knowledge location is
`$HOME/Library/CloudStorage/OneDrive-Microsoft/copilot`.
To select the repository's Agency-only settings, source the generated local
environment file before launching `agency copilot`:

```bash
. "$HOME/.copilot/agency-env.sh"
```

Setup does not edit shell startup files or claim to change an already-running
desktop application's environment. Launch Agency from the activated shell,
or explicitly arrange that environment in your own launcher.
MCP inheritance from Copilot's user configuration does not require this
environment activation.

### Use Agency MCP servers in direct Copilot launches

The portable MCP file enables EngHub, ES Chat, Microsoft Learn, WorkIQ, ADO,
and Kusto using `agency mcp <name>`. ADO is restricted to the `msazure`
organization and exposes only `wit_query`, `wit_work_item`, and
`wit_work_item_write`; Kusto exposes only `kusto_query`, with charts disabled.
The tool lists control availability, not automatic approval of writes or
service-level authorization. Agency must be on `PATH`; its proxies handle
authentication without putting credentials in Git. `watch` is not included
in this file; Agency may still contribute its own defaults and plugins.

Both `copilot` and normal `agency copilot` launches read the linked user MCP
configuration. `config/agency/agency.toml` is reserved for Agency-only settings
and deliberately does not redeclare these servers. Agency configuration, agent
definitions, and command-line overrides can replace same-name registrations;
`agency copilot --profile-only` intentionally ignores the user MCP file.

The normal setup commands above create the MCP link on both platforms; no manual
link command or shell environment activation is needed for direct Copilot.
Windows uses the same symbolic-link/hard-link behavior as instruction files.
Verification checks file identity, not merely matching configuration values.
An ordinary copy with identical JSON is not a working link. If an editor or
client replaces the link, verification reports it; review local differences
before rerunning apply from the clean stable clone. A manually created link
to a task worktree must be repointed to the stable clone before that worktree
is removed; publishing the setup scripts does not repoint an existing link.

Existing empty or matching MCP files are backed up locally before replacement.
Previously merged managed definitions can also migrate; rollback retains their
original recovery information. Local-only or conflicting definitions stop
preview/apply before configuration changes, rather than disappearing from the
active setup. Preserve those definitions in a separate local file outside Git
and OneDrive, remove them from the user MCP file, and pass the separate file
with `--additional-mcp-config @<local-file>` when launching Copilot.

Start a new direct Copilot session after applying and use `copilot mcp list` to
check registration. This does not establish authenticated access to every tool.

**Treat linked MCP configuration as Git content.** `/mcp` edits may change the
repository or replace the link. Do not save authentication material or
machine-local additions there; use a session-only `--additional-mcp-config`
file outside Git for private additions. Setup rollback removes links it created
and restores the original MCP file or link; a correct link installed manually
before setup is left untouched.

### Updates, optional collections, and local additions

On apply, setup fetches and fast-forwards each selected clean stable clone.
If the personal clone changes, setup restarts once to load the revised code
and manifest. Preview/verify do not fetch or update Git. Apply cannot run
from a task worktree; publish and pull reviewed changes into the stable clone
first. Git authentication is separate from Copilot/MCP authentication.

To enable a peer or people collection, clone its designated repository and
change `enabled` in `config/skills.shared.json`. Only selected clones are
required. Setup neither clones repositories nor automatically trusts them.
It registers skills, not the peer repository's instructions.

`re-enable-skills` lists personal skills that setup explicitly turns back on
if disabled. It is not an allowlist: registering a collection makes all its
skills discoverable, and skills outside this list keep their current enablement.

Installation is **additive**: deselecting a collection or removing a plugin
from the manifest does not uninstall it. Setup reports stale registrations
and unmanaged additions. Remove an unwanted registration explicitly with
`copilot skill remove <collection-directory>` or the plugin's native uninstall
command. Unknown local settings, marketplaces, and unrelated hooks are preserved.
Local-only or conflicting MCP definitions and conflicting session-workspace hooks
stop migration for manual review rather than being overwritten. Built-in/plugin
skills may appear in addition to the selected collections.

### Migrating from OneDrive and recovering

After publishing and pulling this version into the stable clone, use the
platform commands above. Apply replaces legacy instruction links with
Git-backed links, leaves the OneDrive targets intact, and generates local
hooks. When knowledge storage exists, the generated session hook requests
access to that specific OneDrive directory; it does not trust Git clones or
the shared worktree root. Missing knowledge storage is reported and does not
prevent core instruction/skill installation.

OneDrive's installer/publisher are compatibility delegates, not maintained
copies. The old `-SkillsOnly -ApplySkills` spelling remains supported by the
Windows delegate. **Calling that delegate without switches now previews**;
use `-Apply` for the broader application.

Local recovery records are written before configuration mutations:
`personal-setup-state.json` for bootstrap links/managed settings and
`skills-setup-state.json` for skill registration. If a run was interrupted,
roll back before retrying; do not delete recovery metadata to bypass checks.

```powershell
& $setup -Rollback
& $setup -SkillsOnly -Rollback
```

On macOS, use `--rollback`, then `--skills-only --rollback`. Bootstrap rollback
restores tracked instruction/hook/MCP links and managed settings while preserving
unrelated local additions. Settings remain ordinary local files. Legacy merged
MCP values are restored only after the original local MCP file is back in place,
never through a link into Git. Changed managed paths or values stop rollback
for manual review. Existing ordinary instruction and MCP paths
are kept in named local backups; generated local hook data is retained.
Git updates and plugin installations are not rolled back.
Existing legacy client links/directories are untouched.

### Publishing portable preferences

Publishing is a separate, explicit operation; any computer can prepare a
reviewable Git change:

```powershell
python "$HOME\repos\my-skills\setup\publish_copilot_settings.py"
# After reviewing the preview:
python "$HOME\repos\my-skills\setup\publish_copilot_settings.py" --apply
```

On macOS use `sh setup/publish-copilot-settings.sh`, then add `--apply`.
Only approved settings fields and marketplace-qualified plugin IDs are
exported. Unsupported direct plugins are reported; paths, query-bearing URLs,
authentication fields, and credential-shaped material require manual review.
No credentials, skill-directory paths, announcements, caches, or unknown
local properties are exported. Review the resulting diff and commit/push
explicitly; dirty clones will be refused by the next setup apply.

## Reuse and installation boundary

Keep each complete skill directory together with its references. The `skills/`
and `skills-opt-in/` folders are source collections, not a claim that the
current host automatically discovers them. Install only selected complete
directories through the target client's supported mechanism; do not install
the repository root or `archive/`.

Existing installations continue using their sources until setup is explicitly
applied. Maintain edits in the designated Git repositories, not independently
in OneDrive. No content under `archive/` or `skills-opt-in/` is registered by
setup. Instructions are installed through supported user-level instruction
paths; registering a skill collection alone does not make instructions global.

## Provenance and safe maintenance

[catalog.json](catalog.json) records the source-relative paths and original
SHA-256 hashes captured on 2026-10-26. Hashes describe original source bytes,
not subsequently adapted active skills. Archived bundles must match those
hashes; active skills may evolve.

Finder metadata, an unrelated operational report inside `session-closeout`,
and the operational subscription snapshot were excluded. Sources were not
deleted or modified. Keep employee/customer evidence, generated reports,
credentials, machine state, and session logs out of this repository.

No build or lint toolchain is configured. For a skill change, check
frontmatter, referenced resources, dependencies, and the intended invocation
boundary. Do not present structural checks as proof of host discovery or live
tool access.

The setup helpers have isolated regression tests with temporary files/clones,
mocked CLI commands, and native fixture links. From the repository root:

```powershell
powershell.exe -NoProfile -File .\setup\tests\test-configure-copilot-skills.ps1
python -B -m unittest discover -s setup\tests -p test_personal_setup.py
python -B -m unittest discover -s setup\tests -p test_gh_account.py
```

On macOS, run `python3 -B -m unittest discover -s setup/tests`. The original
skill integration tests need a POSIX shell and executable-file symlinks;
running Windows-only targeted checks is not proof of native macOS discovery
or Agency desktop environment propagation.
