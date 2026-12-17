---
name: build-cicd-investment-analysis
description: Assess a repository's build, test, GitHub Actions/Checks/Workflows, or Azure DevOps pipeline architecture and decide whether changes are a worthwhile engineering investment. Use for evidence-based CI/CD architecture reviews, not routine pipeline fixes.
---

# Build and CI/CD Architecture Investment Analysis

## Objective

Determine where build and test orchestration lives, how it behaves in practice, what it costs, whether meaningful problems or future risks exist, and whether improvement is worth the effort.

Optimize for engineering economics, not architectural purity. A deviation from the principles below is not automatically a problem. **Leave it as-is** when the evidence supports that outcome.

## Principles

Use these as a reference model, not compliance requirements:

- CI/CD owns execution concerns: triggers, schedules, agents, OS/architecture, credentials, environments, gates, artifact publishing, and deployment.
- Repository-owned orchestration owns product knowledge: build dependencies and ordering, language/framework operations, tests, packaging, and producing repository artifacts.
- Technology-specific tools perform the underlying work.
- Do not assume a new build framework is needed. Trace existing workflows, scripts, build files, and tools to identify where orchestration actually lives.
- CI/CD YAML may legitimately contain commands. Determine what they invoke before classifying responsibility or platform coupling.
- Every pipeline boundary should provide a reason, such as a different platform, pool, security context, credential, artifact or promotion boundary, meaningful parallelism, failure isolation, ownership, frequency, or retry behavior. A boundary should pay for itself; fewer jobs are not inherently better.
- Treat Build and Test as logical activities, not automatically separate jobs. Compare reusing build outputs with rebuilding in a new job, including the costs of uploading, transferring, and restoring artifacts. Preserve valuable parallelism, isolation, and platform coverage.
- Evaluate both developer latency and total compute. A parallel 10-minute job pair may cost 10 minutes of wall-clock time and 20 agent-minutes.
- Prefer the smallest change with meaningful value. Do not optimize insignificant cost or add abstraction without a concrete benefit.

## Workflow

### 1. Establish Scope and Repository Rules

Inspect the active repository, branch, and applicable repository instructions. Identify which GitHub and Azure DevOps systems are in scope. Respect their configured access and use the preferred native tools available in the environment.

Clarify the validation paths to analyze only when the repository or request does not make them reasonably clear. Do not modify pipeline code as part of this analysis unless the user separately asks for implementation.

### 2. Map the Configured Architecture

Inspect relevant sources, including:

- GitHub Actions workflows, reusable workflows, composite actions, and required checks
- Azure DevOps pipelines and templates
- scripts invoked from CI/CD
- MSBuild files, solution/project files, `Directory.Build.*`
- `package.json`, npm/pnpm scripts, TypeScript and test configuration
- packaging configuration and relevant repository documentation

Follow references all the way to the actual operations. Do not stop at `workflow -> script`; trace:

```text
Workflow or pipeline -> job/stage -> script -> build/orchestration target
                     -> actual build, test, restore, package, or publish work
```

Determine whether orchestration currently lives in CI/CD, repository build logic, scripts, or multiple layers. Map each important or required GitHub Check to its workflow or external pipeline, job, commands, and actual operation. Check for overlap by tracing work, not by comparing names.

Produce an end-to-end graph adapted to the repository, for example:

```text
Pull request
  +-- Required check A -> GitHub workflow -> job -> repository script
  +-- Required check B -> GitHub workflow -> job -> build/test target
  +-- Required check C -> Azure pipeline -> template -> script

CI/CD -> repository orchestration -> build/test/package tools
```

### 3. Gather Execution Evidence

Use real, representative GitHub and Azure DevOps runs when accessible. Select a recent time range and enough executions to distinguish typical behavior from outliers. State:

- which systems and runs were available
- time range and execution count, when known
- whether durations include queue/setup time
- relevant gaps, incomplete history, or access limitations

Do not invent measurements. Separate measured facts, configuration evidence, inference, and recommendations.

Measure latency separately from compute:

- **Developer latency:** end-to-end validation, critical path, queue and setup/bootstrap time, time to actionable failure, and retry impact.
- **Compute:** total agent/job time, repeated build/restore/install/test work, artifact transfer overhead, and retries.
- **Frequency:** how often each expensive path runs. Account for small costs repeated often as well as large, infrequent costs.

If run data is unavailable, report that limitation and use configuration only for what it proves. Identify the specific measurements needed for a stronger decision.

### 4. Trace Build and Test Behavior

Determine:

1. Where source and test projects are built.
2. Where dependencies are restored or installed.
3. Whether any of these operations repeat within one validation.
4. Whether outputs are reused, could be reused, and what prevents reuse.
5. Whether saved work would be offset by artifact transfer or added orchestration and maintenance.
6. Whether eliminating repeated work materially changes latency or compute.

Do not recommend reuse merely because it is technically possible. Compare the cost of rebuilding with the cost of preserving, transferring, and restoring outputs plus the complexity introduced.

### 5. Evaluate Significant Boundaries

For each major workflow, job, or stage boundary, identify its demonstrated benefit and cost. Consider platform, architecture, agent/pool, security, credentials, artifact or promotion handoff, parallelism, failure isolation, execution frequency, ownership, retry behavior, and troubleshooting.

Explain whether removing or changing a boundary would improve or worsen the system. Do not assume fewer jobs, more parallelism, or combined Build/Test is better.

### 6. Assess only Material Deviations

Compare observed behavior with the principles only after mapping the system and its execution economics. For each meaningful deviation, provide:

- **Evidence:** exact workflow, pipeline, check, file, target, script, job, stage, or execution data.
- **Current cost:** demonstrated latency, compute, duplication, maintenance, reliability, troubleshooting, local reproducibility, or portability impact.
- **Future risk:** likely consequences supported by repository evidence; avoid speculative scenarios.
- **Smallest practical change:** do not default to a new build framework.
- **Migration difficulty:** Low, Medium, or High, with the main reasons.
- **Expected value:** Low, Medium, or High, grounded in observed evidence.
- **Recommendation:** exactly one of **Fix now**, **Fix opportunistically**, **Leave as-is**, or **Investigate further**, with rationale.

Order findings by engineering value, not by how far they differ from the reference model. Omit insignificant imperfections.

### 7. Make the Investment Decision

Compare:

```text
migration effort + risk + added complexity + future maintenance
```

against:

```text
latency saved + compute saved + maintenance/reliability/troubleshooting
improved + future flexibility gained
```

When run history supports it, estimate:

```text
cost per execution x execution frequency = ongoing cost
```

Use reliable financial cost only when available; otherwise use agent-minutes, wall-clock minutes, and frequency. Do not manufacture dollar estimates. Give a rough payback period only when the evidence supports one.

## Required Output

### 1. Executive Conclusion

Start with exactly one:

- **KEEP AS-IS**
- **INCREMENTALLY IMPROVE**
- **REDESIGN**

Then state briefly whether the architecture is healthy, its most important current costs, whether issues are structural or localized, and whether investment is justified now.

### 2. Current Architecture

Show the actual end-to-end flow from required checks through GitHub Actions and/or Azure DevOps, jobs/stages, repository orchestration/scripts, and build/test/packaging tools. Explicitly state where orchestration lives.

### 3. Execution Economics

Use measured values where available. Mark estimates and unknowns explicitly.

| Path / validation | Frequency | Wall clock | Compute | Repeated work | Failure / retry cost |
| --- | ---: | ---: | ---: | --- | --- |

Identify the critical path, major compute consumers, main latency contributors, and meaningful duplicated work. Note the data source, sample size, and period.

### 4. Findings

Order by expected engineering value.

| Finding | Evidence | Cost today | Future risk | Change difficulty | Recommendation |
| --- | --- | --- | --- | --- | --- |

### 5. Recommended Investment

Group actions under:

- **Do now:** high-value changes whose benefits justify the cost and risk.
- **Do opportunistically:** improvements best made alongside related work.
- **Leave alone:** imperfections whose current and likely future cost do not justify change.
- **Need more data:** unresolved decisions, each with the specific evidence or measurement required.

## Decision Standard and Guardrails

The conclusion must answer:

> Given this repository's current maintenance cost, developer latency, compute use, and evidence about future evolution, is changing its build and CI/CD architecture a good engineering investment?

Use **KEEP AS-IS** when the system is healthy enough or known imperfections do not justify migration. Use **INCREMENTALLY IMPROVE** when localized, high-value changes exist but redesign is not justified. Use **REDESIGN** only when structural problems create enough present or evidence-based future cost to justify significant change.

- Do not treat the analysis as an architecture compliance review.
- Do not recommend change solely to match the reference model.
- Do not assume a particular build orchestrator is the correct target.
- Do not assume more abstraction, fewer jobs, or more parallelism is better.
- Trace commands and distinguish repeated work from similar-looking work.
- Account for wall-clock latency and total compute separately.
- Prefer measured evidence over architectural opinion.
- Do not invent execution data, financial costs, or future complexity.
- Preserve useful behavior and recommend the smallest change that creates meaningful value.
- Explicitly recommend leaving the system alone when that is the better engineering investment.
