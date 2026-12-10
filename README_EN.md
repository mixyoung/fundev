# Fundev

<div align="center">

<img src="docs/assets/fundev-logo.png" alt="Fundev features, supported hosts, and nine-stage delivery workflow" width="100%">

### Host Coaching System for Commercial-Grade Delivery

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Type Checks](https://img.shields.io/badge/type%20checks-mypy-success)](https://mypy-lang.org/)
[![Lint](https://img.shields.io/badge/lint-ruff-success)](https://docs.astral.sh/ruff/)
[![CI / Actions](https://img.shields.io/badge/Actions-CI%20%26%20Watcher-brightgreen)](https://github.com/mixyoung/super-dev/actions)

[简体中文](README.md) | English

</div>

## Introduction and Version

Fundev brings governed software delivery to hosts such as Claude Code, Codex, and OpenCode. The host supplies the model and executes the work; Fundev supplies documents, stage gates, quality checks, and delivery evidence.

Current version: `3.0.0` (**pending release**). See the draft release notes for publication status and verification boundaries.

- [3.0.0 draft release notes](docs/releases/3.0.0.md)
- [3.0.0 breaking rename migration guide](docs/MIGRATION_3.0.md)
- The latest published version remains 2.7.2: [historical release notes](docs/releases/2.7.2.md) / [GitHub Release: v2.7.2](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)
- [CI and inspection runs](https://github.com/mixyoung/super-dev/actions)
- Before contributing to this repository, read the [contribution guide](CONTRIBUTING.md) and [repository evolution policy](docs/CONTRIBUTION_POLICY.md). These rules do not change the end-user workflow.

## What Is Fundev

Fundev is not another command collection, scaffolding shell, or standalone model service. It turns a host's existing reasoning, research, and coding capabilities into a consistent, transparent, and auditable delivery process for commercial software.

- **The host executes**: model inference, web research, code generation, terminal commands, and file edits.
- **Fundev governs**: PRD, architecture, and UI/UX blueprints; workflow and approval gates; design constraints; quality gates; audit artifacts; and delivery standards.

It addresses the gap between writing code and delivering reliably:

- Turns requirements into actionable, traceable documents, specs, tasks, and delivery manifests.
- Organizes work around explicit stages and approval gates, with support for resume, existing projects, and governed rework.
- Brings security, UI, testing, and release checks into the process instead of leaving them until the end.
- Gives 27 CLI, IDE, and desktop hosts the same project-first onboarding and delivery standards.

## Core Features

### 1. Resumable Pipelines and Approval Gates

- New work: `research -> docs -> docs_confirm -> spec -> frontend -> preview_confirm -> backend -> quality -> delivery`.
- Existing projects: complete `baseline -> baseline_confirm` before delta research, the three core documents, and later stages.
- Document and frontend-preview approvals are explicit gates. Document changes, preview changes, UI redesign, architecture rework, and quality remediation stay in one state machine.
- `new / evolve / variant / patch / resume` cover greenfield work, iteration, derivatives, fixes, and recovery. `.fundev/SESSION_BRIEF.md` and the workflow state provide the recovery context.
- SEEAI competition mode retains research, the three core documents, document approval, and Spec, then moves into an integrated full-stack sprint without a separate preview gate.

### 2. Core Documents, Spec, and Expert Collaboration

| Artifact | Primary content |
| --- | --- |
| PRD | User profiles, feature matrix, acceptance criteria, competitive research, and business rules |
| Architecture | System architecture, data models, API contracts, security strategy, and deployment plan |
| UIUX | Design tokens, page skeletons, component inventory, interaction states, and responsive behavior |
| Spec / tasks | Implementation scope, tasks, and verification derived from the approved documents |

Eleven domain experts cover product, project management, architecture, UI, UX, security, engineering, database, quality, operations, and root-cause analysis. Each has an explicit contract for applicability, inputs, outputs, authority limits, evidence, and handoff, with knowledge and rules supplied by stage. Switching roles within one model remains self-review, not independent review.

<details>
<summary>View the 11 experts and their injection stages</summary>

| Expert | Role | Injection stages |
| --- | --- | --- |
| PRODUCT | Product Lead | baseline, research, docs_confirm, preview_confirm, quality, delivery, polish |
| PM | Product Manager | research, docs, docs_confirm, spec, build_fullstack |
| ARCHITECT | System Architect | baseline, research, docs, spec, backend, build_fullstack |
| UI | Interface Designer | docs, frontend, preview_confirm, build_fullstack, polish |
| UX | Interaction Designer | docs, frontend, preview_confirm, polish |
| SECURITY | Security Engineer | quality |
| CODE | Software Engineer | baseline, spec, frontend, backend, build_fullstack |
| DBA | Database Architect | backend |
| QA | Quality Assurance | frontend, backend, quality, delivery, build_fullstack, polish |
| DEVOPS | DevOps Engineer | delivery |
| RCA | Root Cause Analyst | quality |

</details>

Bug fixes use a lightweight patch path that still records symptoms, reproduction conditions, blast radius, and regression risk. Analysis excludes non-source directories such as `.venv`, `site-packages`, and `node_modules` by default.

### 3. Knowledge-Driven Governance

- Retrieves relevant local architecture, security, design, testing, operations, and other domain knowledge from the project's `knowledge/` directory.
- Uses progressive L1 index, L2 file, and L3 passage loading with a controlled token budget.
- Carries matched standards, scenario packs, and checklists into the core documents, Spec, and implementation; existing knowledge-bundle caches can be inherited.
- Combines host-side web research with local knowledge, while usage tracking informs later knowledge weighting.

### 4. UI Contracts and Runtime Verification

- 119 color palettes, 39 component libraries, and 17 typography presets across 11 frontend stacks and 10 industry directions.
- Freezes color scales, typography, spacing, shadows, motion, component states, and page skeletons, including dark mode, responsive behavior, and accessibility.
- `output/*-uiux.md`, `output/*-ui-contract.json`, and `output/frontend/design-tokens.css` form one shared UI contract.
- UI review, frontend runtime verification, quality gates, proof packs, and release-readiness checks verify that the contract reaches both source code and running results.

### 5. Quality Gates and Auditable Delivery

- Declarative YAML rules, `default / balanced / enterprise` policies, Spec quality scoring, and Spec-to-code consistency checks.
- Accessibility, performance budgets, and security/architecture red-team review, with prioritized remediation guidance.
- `product-audit` distinguishes a completed pipeline from a completed scope and feeds scope gaps into remediation and release decisions.
- `proof-pack`, delivery manifests, traceability matrices, frontend runtime evidence, and `release readiness` form an auditable delivery loop.

### 6. Host Onboarding and Maintenance Boundaries

- Onboards 12 CLI hosts, 9 IDE hosts, and 6 desktop assistants through one matrix. Project surfaces come first; user-level or global surfaces require an explicit choice.
- The installer and diagnostics provide host recommendations, first prompts, restart requirements, readiness, and repair guidance, with dry-run, stable-only, and custom-path options.
- Installed does not mean verified. Acceptance requires a real host trigger and runtime evidence.
- `doctor / review / quality / release / spec / task` remain maintenance surfaces rather than everyday end-user commands.

## 5-Minute Start

Complete the installation below, then start onboarding from the target project root:

```bash
cd /your/projects/folder
fundev
```

1. Select the target hosts in the installer. Project-level surfaces are the default; add user-level or global surfaces only when you explicitly want them shared across projects.
2. Open `output/maintenance/host-onboard-smoke-*.md`. Copy the standard-flow or competition-flow first prompt and review the post-onboard checks, framework focus, and official workflow checks.
3. Trigger that prompt in the host. Common entries are shown below, but the generated smoke guide is authoritative:

```text
/fundev your requirement
fundev: your requirement
/fundev-seeai your competition brief
```

4. Confirm that the first response enters `research -> three core documents -> wait for approval`. Existing projects must complete baseline approval first. To resume, ask the host to continue the current flow.

The terminal is primarily for onboarding, the Dashboard, and uninstalling. Requirements, documents, approvals, coding, and delivery stay in the host. Run `fundev uninstall --dry-run` to preview cleanup before removing anything.

## Install

This project is published only through GitHub Release and is not published to PyPI. Version 3.0.0 is **pending release**. Once published, the recommended path installs the verified Release wheel with `uv`; the pinned-tag command below is also available.

### First-Time Installation

Python 3.10+ and `uv` are required. Before upgrading from 2.x, read the [breaking rename migration guide](docs/MIGRATION_3.0.md).

**The following 3.0.0 command is pending release; do not run it before the formal release:**

```bash
uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
fundev --version
```

After publication, the reported version should be `fundev 3.0.0`. Then follow the 5-minute start to onboard a project. Windows, macOS, and Linux all use the same `fundev` entry point. The repository's `install.sh` is only a convenience for macOS/Linux.

### Dependency Boundaries and Optional Initialization

`uv` installs Fundev's own Python dependencies, including `rich`, `pyyaml`, `ddgs`, `requests`, `fastapi`, and `uvicorn`.

It does not install host applications, Node.js, Docker, databases, or project-specific dependencies. It also does not provide host accounts, sign-in state, network permission, or browser capabilities.

To initialize the project contract explicitly before onboarding:

```bash
fundev init my-project --platform web --frontend next --backend node
```

This generates `.fundev/WORKFLOW.md` and `output/*-bootstrap.md`, fixing the initialization rules, trigger method, and stage order.

See [installation options](docs/INSTALL_OPTIONS.md) for full installation, version-pinning, and source-development paths. See [update boundaries and recovery](docs/FORK_UPDATES.md) for refresh scope, backups, and recovery.

## Local Web Dashboard

Run this command from the project root:

```bash
fundev web
```

The default address is `http://127.0.0.1:7890`; occupied ports are incremented automatically. The service runs in the foreground, so keep the terminal open while using it. Pressing `Ctrl+C` or closing the window stops the service.

```bash
# Use explicit command-line options
fundev web --host 127.0.0.1 --port 8080

# Or set the port for this command
FUNDEV_API_PORT=8080 fundev web
```

The Dashboard brings together:

1. The current pipeline stage and the waiting, blocked, and approved states of the document and frontend-preview gates.
2. Reviews from the 11 experts, quality-gate results, test integrity, and architecture-consistency checks.
3. Requirement-to-code-and-test traceability, plus the runtime and test evidence recorded in the proof pack.

## How It Works

1. The user runs `fundev` in the project directory. The onboarding wizard writes rules, Skills, and applicable command mappings to the selected hosts.
2. The user submits a requirement through the host's supported `/fundev`, `fundev:`, or Skill entry.
3. The host enters the Fundev flow, reads relevant knowledge, and receives stage-specific constraints from the 11 experts.
4. The host handles research, reasoning, coding, and execution. Fundev Core remains the sole owner of lifecycle state, approval gates, and recovery boundaries.
5. Spec and tasks are created only after document approval. Backend work, testing, and delivery follow frontend runtime verification and preview approval.
6. Project state and evidence live in `.fundev/` and `output/`; the local CLI can generate or refresh quality reports and delivery artifacts.

## Architecture Overview

Fundev has five cooperating responsibility areas: host onboarding, contracts and orchestration, knowledge and expert injection, generation and implementation guidance, and verification and delivery audit.

### System Flow Architecture

Shows the relationships among users, host tools, the orchestration engine, and final artifacts.

[Interactive diagram](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.html) · [Archify source](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.archify.json)

![System flow architecture](docs/assets/architecture/en/system-overview.png)

### Standard Nine-Stage Workflow

Shows stage progression, approval gates, and recovery after each host trigger.

[Interactive diagram](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.html) · [Archify source](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.archify.json)

![Standard nine-stage workflow](docs/assets/architecture/en/pipeline-12-phase.png)

### Core Module Topology

Shows the responsibility boundaries and call relationships among the core source directories under `fundev`.

[Interactive diagram](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.html) · [Archify source](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.archify.json)

![Core module topology](docs/assets/architecture/en/module-topology.png)

## Unified Host Matrix

The current public matrix contains 12 CLI hosts, 9 IDE hosts, and 6 desktop assistants: 27 in total. Project-first onboarding is the default. `Codex` and `Codex CLI` are separate hosts, as are `Claude` and `Claude Code`.

- **Certified**: specifically adapted and recommended first.
- **Compatible**: complete integration path, with more long-term runtime validation still needed.
- **Experimental**: available for evaluation, with broader real-project validation still needed.

DSH adaptation completed: plugin loading, native commands, write gates, receipts, and the research-to-docs flow were verified on DSH 0.2.3-alpha.4 Desktop. Obscured-window scenarios and computer-use authorization are separate desktop-capability checks and remain blocked; they do not change the completed adaptation result. See the [2.7.1 release notes](docs/releases/2.7.1.md) for evidence and limits.

Product naming: Cursor is now Grok Build, and the terminal product is Grok Build TUI. The `cursor` / `cursor-cli` internal identifiers, `.cursor/` configuration paths, and existing `agent` automations remain compatible.

The full inventory, per-host triggers, restart requirements, and integration surfaces are maintained in one place rather than duplicated here:

- [Unified host matrix](docs/HOST_MATRIX.md)
- [Host usage guide](docs/HOST_USAGE_GUIDE.md)
- [Host integration surfaces](docs/HOST_INSTALL_SURFACES.md)

## Community

<div align="center">

<img src="docs/assets/fundev-community-qr.jpg" alt="QR codes for the Fundev AI technical community on WeChat and Feishu" width="420">

Scan a QR code to join the Fundev AI technical community on WeChat or Feishu.

</div>

## Documentation

- [Documentation overview](docs/README.md)
- [Quick start](docs/QUICKSTART.md)
- [Installation options](docs/INSTALL_OPTIONS.md)
- [3.0.0 breaking rename migration guide (pending release)](docs/MIGRATION_3.0.md)
- [Workflow guide](docs/WORKFLOW_GUIDE_EN.md)
- [Integration guide](docs/INTEGRATION_GUIDE.md)
- [Host usage guide](docs/HOST_USAGE_GUIDE.md)
- [Host capability audit](docs/HOST_CAPABILITY_AUDIT.md)
- [Host runtime validation matrix](docs/HOST_RUNTIME_VALIDATION.md)
- [Product audit](docs/PRODUCT_AUDIT.md)
- [External reference knowledge board](docs/references/README.md)
- [3.0.0 draft release notes](docs/releases/3.0.0.md)
- [Contribution guide](CONTRIBUTING.md) and [repository evolution policy](docs/CONTRIBUTION_POLICY.md)

## License

[MIT](LICENSE)
