# Personal Copilot configuration and skills

This repository is the maintained source for my personal Copilot instructions,
reusable skills, setup scripts, and credential-free portable configuration.
The `performance-review-writing` skill is a personal writing aid that uses
supplied material without collecting evidence or making employee assessments.

## Personal skills

| Skill | Purpose |
| --- | --- |
| [build-cicd-investment-analysis](skills/build-cicd-investment-analysis/SKILL.md) | Evaluate CI/CD investments |
| [eli5-first](skills/eli5-first/SKILL.md) | Explain the mental model before technical detail |
| [email-to-ado](skills/email-to-ado/SKILL.md) | Route authorized emails using private service configuration |
| [human-facing-document-reviewer](skills/human-facing-document-reviewer/SKILL.md) | Review standalone drafts, proposals, and decision documents |
| [mcp-authentication-troubleshooter](skills/mcp-authentication-troubleshooter/SKILL.md) | Diagnose MCP sign-in problems without changing configuration |
| [performance-review-writing](skills/performance-review-writing/SKILL.md) | Draft self-reviews or manager feedback from supplied material |
| [repo-foundations](skills/repo-foundations/SKILL.md) | Review baseline repository documentation and contribution guidance |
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

The `skills-opt-in/investigate-recommend-implement` folder is separate from the VS Code analyzer
workflows above. The original OneDrive prompt remains untouched; maintain
future workflow changes in this Git-backed skill.

Normal setup does not register this collection. To opt in on each computer,
register its **directory**, not its `SKILL.md` file. Directory registration
keeps Git as the source; a file source would create a separate copy.

From the root of your stable clone in PowerShell:

```powershell
$optIn = Join-Path $PWD.Path 'skills-opt-in\investigate-recommend-implement'
copilot skill add $optIn
copilot skill list
```

From the root of your stable clone on macOS:

```bash
opt_in="$PWD/skills-opt-in/investigate-recommend-implement"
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

## Copilot setup across apps and repositories

The setup is personal, not a generic installer for peers. It defaults to
**read-only preview**, with explicit apply and verification on both platforms.
Python 3.12 or newer, Git, and Copilot CLI must be available on `PATH`.
Use a clean primary clone of `janabueno/my-skills` on `main`, in a directory
named `my-skills`. The default repositories root is the clone's parent, so
both `C:\repos\my-skills` and `$HOME/repos/my-skills` work without extra flags.
Apply refuses task worktrees,
unexpected origins/branches, and unpushed or divergent commits.

| Where you use Copilot | How to make the skills available |
| --- | --- |
| CLI, GitHub Copilot desktop app, VS Code, and Visual Studio | Run the skills-only setup below once on each computer. It links the default personal skills directory to this clone, across local repos. Check `copilot skill list` and the app's Skills view (for [desktop](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app), **Customize > Skills**). |
| JetBrains | Check your installed version against the [Copilot feature matrix](https://docs.github.com/en/copilot/reference/copilot-feature-matrix) and verify discovery in agent mode; don't assume it reads CLI settings. |
| Your GitHub cloud sandbox sessions | Put selected complete skill folders under `.copilot/skills` in your [dotfiles repository](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/personalize-cloud-sessions) and select it under GitHub **Settings > Copilot > Cloud**. This doesn't apply to Actions-based sessions. |
| GitHub PR review, Actions-based cloud agent, and teammates | Commit selected, shareable skill folders under `.github/skills` in each intended repo. See [project skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills). Don't publish private configuration or personal-only workflows. |

For IDEs, use a version with Agent Skills support in agent mode. Setup verifies
CLI discovery, not IDE discovery or tool access. Use the default `COPILOT_HOME`
for cross-app discovery; a custom one may only be honored by the CLI.

### How Git, Copilot, and OneDrive fit together

**Copilot uses the local Git clone directly, not through OneDrive.** Setup
does not copy repository content into OneDrive or synchronize the two.

Instructions and MCP configuration use links from `$HOME/.copilot` to Git
(`$HOME\.copilot` on Windows). The personal skills directory also links to Git.
Settings remain ordinary local files, with portable values merged from Git.

| Source | Installed behavior |
| --- | --- |
| `copilot-instructions.md`, `instructions/` | Linked directly from user-level Copilot instruction locations to Git |
| `skills/` | Linked from the personal Copilot skills directory; not copied |
| `config/skills.shared.json` | Selects the personal collection and lists any skills to explicitly re-enable |
| `config/settings.shared.json` | Approved fields merged into ordinary local settings |
| `config/plugins.shared.json` | Reproducible marketplace plugins and enablement |
| `config/mcp-config.json` | Linked from user-level Copilot MCP configuration directly to Git |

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

From the root of the stable clone in PowerShell:

```powershell
$setup = Join-Path $PWD.Path 'setup\configure-copilot.ps1'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $setup -SkillsOnly
# After reviewing the preview:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $setup -SkillsOnly -Apply
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $setup -SkillsOnly -Verify
```

The execution policy flag applies only to each child PowerShell process;
it does not change your user or machine policy.

If apply refuses a dirty clone and you intentionally want to use the current
local files, run the skills-only helper directly. It does not fetch, merge,
or change the Git checkout. Run it without an action to preview first:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup\configure-copilot-skills.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup\configure-copilot-skills.ps1 -Apply
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup\configure-copilot-skills.ps1 -Verify
```

If replacing a OneDrive skills link with this helper, pass
`-LegacySkillsTarget` with the existing link's target.

Omit `-SkillsOnly` to also set up instructions, MCP, settings, plugins, and hooks.
An existing settings file does not need a `skillDirectories` property.
Use `-ReposRoot` to explicitly select the parent of the primary clone and
`-KnowledgeRoot` for a nonstandard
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

### macOS

From the stable clone:

```bash
cd "$HOME/repos/my-skills"
sh setup/configure-copilot.sh --skills-only
# After reviewing the preview:
sh setup/configure-copilot.sh --skills-only --apply
sh setup/configure-copilot.sh --skills-only --verify
```

Run setup with `sh`, not `.` or `source`: sourcing runs a script inside your
current shell, where `exec` can replace that shell. The setup launcher rejects
sourcing in Bash and zsh. Flags are case-sensitive, following the usual Unix
convention: use `--apply`, not `--Apply`.

Omit `--skills-only` for full setup. Use `--repos-root` and `--knowledge-root`
for the corresponding Windows options. The default knowledge location is
`$HOME/Library/CloudStorage/OneDrive-Microsoft/copilot`.

### MCP configuration

The normal setup commands above create the MCP link on both platforms; no
manual link command is needed.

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

On apply, setup fetches and fast-forwards the selected personal clone.
If it changes, setup restarts once to load the revised code
and manifest. Preview/verify do not fetch or update Git. Apply cannot run
from a task worktree; publish and pull reviewed changes into the stable clone
first. Git authentication is separate from Copilot/MCP authentication.

Setup does not clone or register skills from other repositories, and it does
not automatically trust the personal clone. Custom manifests must name
`my-skills` and select only the personal collection.

`re-enable-skills` lists personal skills that setup explicitly turns back on
if disabled. It is not an allowlist: linking the collection makes all its
skills discoverable, and skills outside this list keep their current enablement.

Setup removes a custom registration for the exact Git skills directory it
links, to avoid loading the same collection twice. It preserves other
registrations and reports missing custom directories. If a prior install
still points at `automatic-carnival`, use the exact path from preview or the
CLI diagnostic:

```powershell
copilot skill remove (Join-Path $HOME 'repos\automatic-carnival\skills')
```

If the old clone is still present and causes a name collision, unregister it
before applying. Removing a directory registration does not delete its source.
An existing ordinary personal skills directory or unexpected link stops
setup. Move existing skills to a separate directory and register it if
needed; resolve any duplicate names before retrying. Setup preserves unrelated
settings, marketplaces, plugins, and hooks. Removing a plugin from the
manifest does not uninstall it.
Local-only or conflicting MCP definitions and conflicting session-workspace hooks
stop migration for manual review rather than being overwritten. Built-in/plugin
skills may appear in addition to the selected collections.

### Migrating from OneDrive and recovering

After pulling this version into the stable clone, use the platform commands
above. Skills-only apply replaces a link to the detected or explicitly
specified OneDrive `copilot/skills` location without modifying its target.
Full apply also replaces legacy instruction links with Git-backed links
and generates local hooks. When knowledge storage exists, the session hook requests
access to that specific OneDrive directory; it does not trust Git clones or
the shared worktree root. Missing knowledge storage is reported and does not
prevent core instruction/skill installation.

Use the Git-backed scripts directly. External OneDrive installer/publisher
delegates that still target the old repo are not updated by this setup.

Local recovery records are written before configuration mutations:
`personal-setup-state.json` for bootstrap links/managed settings and
`skills-setup-state.json` for the personal skills link and replaced custom
registration. If a run was interrupted,
roll back before retrying; do not delete recovery metadata to bypass checks.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $setup -Rollback
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $setup -SkillsOnly -Rollback
```

On macOS, use `--rollback`, then `--skills-only --rollback`. Bootstrap rollback
restores tracked instruction/hook/MCP links and managed settings while preserving
unrelated local additions. Settings remain ordinary local files. Legacy merged
MCP values are restored only after the original local MCP file is back in place,
never through a link into Git. Changed managed paths or values stop rollback
for manual review. Existing ordinary instruction and MCP paths
are kept in named local backups; generated local hook data is retained.
Git updates and plugin installations are not rolled back.
Skills rollback removes the link if setup created it, restores any replaced
OneDrive link, and restores a replaced custom registration if it wasn't owned
by the previous installer. A correct link created manually is left in place.

### Publishing portable preferences

Publishing is a separate, explicit operation; any computer can prepare a
reviewable Git change:

```powershell
python .\setup\publish_copilot_settings.py
# After reviewing the preview:
python .\setup\publish_copilot_settings.py --apply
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
in OneDrive. No content under `archive/` or `skills-opt-in/` is installed by
setup. Instructions are installed through supported user-level instruction
paths; the skills-only setup does not install global instructions.

## Provenance and safe maintenance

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
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup\tests\test-configure-copilot-skills.ps1
python -B -m unittest discover -s setup\tests -p test_personal_setup.py
```

On Windows, `python -B -m unittest discover -s setup\tests` runs the Python
suite. On macOS, run `python3 -B -m unittest discover -s setup/tests`.
