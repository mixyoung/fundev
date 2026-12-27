<div align="center">

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/fundev-website/public/fundev-lockup.png" alt="Fundev" width="326">

**AI Coding Harness**

# Steer AI development. Build what you envisioned.

[![PyPI](https://img.shields.io/pypi/v/fundev)](https://pypi.org/project/fundev/)
[![Python](https://img.shields.io/pypi/pyversions/fundev)](https://pypi.org/project/fundev/)
[![CI](https://github.com/mixyoung/fundev/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mixyoung/fundev/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/mixyoung/fundev)](https://github.com/mixyoung/fundev/blob/main/LICENSE)

[Website](https://mixyoung.github.io/fundev/en/) · [Quick start](#install) · [Workflow](#workflow) · [Tutorial](docs/tutorials/pottery-booking-en.md) · [Docs](https://mixyoung.github.io/fundev/en/docs/) · [简体中文](README.md)

</div>

**Fundev is an open-source tool that puts you in control of AI-assisted development.** It brings software engineering practices, technical expertise, and quality checks into the coding tools you already use. Your AI agent follows a clear workflow while you make the key decisions and verify the results.

> **[Tutorial · Build a pottery class booking app](docs/tutorials/pottery-booking-en.md)**
>
> Follow a feature from the initial request through design review, a working preview, and a repeatable integration test.

## Sponsor

<table>
  <tr>
    <td width="18%" align="center" valign="middle">
      <a href="https://9fun.dev/">
        <img src="https://9fun.dev/official-site/assets/favicon.svg" alt="9fun.dev" width="64">
      </a>
    </td>
    <td valign="middle">
      Thanks to <strong><a href="https://9fun.dev/">9fun.dev</a></strong> for supporting Fundev! Its enterprise AI gateway lets developers and teams use OpenAI models, Claude and Gemini in tools like DeepSeek Harness, Claude Code and Codex. Just enter your gateway URL and API key. The gateway supports the native OpenAI, Anthropic Messages and Google Gemini APIs, including streaming and tool calling. Pay as you go with FunKost or choose a 30-day FunPass subscription. (Ad)
    </td>
  </tr>
</table>

## Features

- **Project analysis.** Start a new project from a brief, or have your agent inspect an existing codebase and identify which behavior a change must preserve.
- **Design review.** Review the requirements, architecture, and UI design before your agent breaks the work into tasks. Try a working preview before backend development begins.
- **Stage enforcement.** Fundev checks the required files and approvals before advancing. Supported hooks and plugins can also block changes to files outside the scope of the current stage.
- **Requirements traceability.** Follow requirement IDs through tasks, implementation, and tests to find gaps before release.
- **Quality checks.** See test results and code review findings in one place. Rerun failed checks after a fix.
- **Resumable work.** The project keeps a record of decisions, open tasks, and verification results. Resume in a fresh session or hand the work to another developer.

<a id="install"></a>

## Quick start

### Ask your AI agent to install Fundev

Open your project in a coding tool with terminal access and paste this line into **chat**. It sets up the project and installs user skills for every tool Fundev detects.

```text
Install and configure Fundev (https://github.com/mixyoung/fundev) for me. Run the commands yourself and stop after setup and verification.  1. Check for Python 3.12+ and uv. Install missing prerequisites from official sources. Use uv to install or update fundev from PyPI for my account. Run fundev --version to verify the installation.  2. At the root of the current project, set up every AI coding tool you detect. Include project rules, commands, and both user skills, fundev and fundev-jam.  fundev detect --json --no-save  fundev install --auto --with-user-skills --yes  3. For tools that support hooks, replace <ID> with the detected host ID. Check first. Install missing hooks, then check again.  fundev enforce status --host <ID> --json  fundev enforce install --host <ID>  4. If you detect DeepSeek Harness, confirm that the desktop app has been opened at least once and is now fully closed. Then enable its plugin.  fundev install --host dsh --enable-dsh-plugin --yes  5. Run fundev doctor and verify each tool’s skills, hooks, and plugins. Tell me what’s ready, where to approve changes or restart an app, and give me one prompt to try. Preserve existing settings and scripts. Don’t force overwrites or grant permissions on my behalf. If no tools are detected, ask which one I use. If bulk setup stops, run the following command for each remaining tool.  fundev install --host <ID> --with-user-skills --yes
```

Follow any approval or restart prompts, then [start a task](#start). For project-only setup, use the manual instructions below.

### Users, hosts, and projects

| Scope | What it means |
| --- | --- |
| **User** | Applies to your account on this computer. Install the `fundev` CLI once and run it in any project. |
| **Host** | A host is the AI coding tool you use. Each tool has its own setup. For example, WorkBuddy and ZCode look for skills in different directories. |
| **Project** | Applies to the current project only. Each project can have its own rules, skills, and write restrictions. |

A single host can use both user and project settings. For example, ZCode loads shared skills from `~/.zcode/skills/` and project-specific skills from `.zcode/skills/` at the project root.

### Install and run Fundev

Fundev requires Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Install the CLI once per user account.

```bash
uv tool install fundev
fundev --version
```

Run the setup wizard at the root of each project and select your coding tool. The default option changes only the current project.

```bash
fundev
```

<a id="start"></a>

Open a new session in your coding tool and describe the task.

| Tool | How to start |
| --- | --- |
| DeepSeek Harness | Select `fundev` from the skills menu, or use `/fundev <task>` with the plugin enabled |
| Claude Code | `/fundev <task>` |
| Codex desktop | Type `/`, select `fundev`, and describe the task |
| Codex CLI | `$fundev <task>` |
| WorkBuddy | `fundev: <task>` |
| ZCode | `/skill fundev <task>` |

<details>
<summary>Share skills across projects</summary>

To install skills for your account without touching project files or hooks, run the following command.

```bash
fundev install --user-skills-only
```

To set up the current project and install personal skills in one step, use this option. Your personal rules and commands stay unchanged.

```bash
fundev install --with-user-skills
```

[Installation options, upgrades, and removal](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md)

</details>

## Integrations

The [integration directory](https://github.com/mixyoung/fundev/blob/main/docs/HOST_MATRIX.md) lists **41 hosts** (17 CLI hosts, 15 IDE hosts, and 9 desktop assistants). It lists the entry point and support level for each tool, with separate sections for manual setup and legacy integrations.

DeepSeek Harness is a **Certified** Fundev integration. The optional [`fundev-dsh` plugin](https://github.com/mixyoung/fundev/blob/main/docs/DSH_PLUGIN.md) adds native commands, task status checks, and stage-based write controls. Use matching versions of the plugin and the Fundev core.

Skills and project instructions guide the agent. Which actions Fundev can intercept depends on the tool, its version, and the permissions you enable. [Tool-specific setup](https://github.com/mixyoung/fundev/blob/main/docs/HOST_USAGE_GUIDE.md)

<a id="workflow"></a>

## Workflow

The standard workflow has nine stages. For projects with a UI, you review the plan and the running interface at separate approval points.

| Stages | Sequence | Outcome |
| --- | --- | --- |
| 01–03 | Requirements research → Core documents → **Core document approval** | Agreed scope, technical design, and acceptance criteria |
| 04–06 | Specification & tasks → Frontend & runtime verification → **Preview approval** | A task list and a working frontend you can try |
| 07–09 | Backend & integration → Quality verification → Delivery & release | Integration results, test reports, and release instructions |

Projects without a UI can skip the frontend and preview steps when they don’t apply. The project owner decides when to publish and deploy.

**JAM sprint mode** (`fundev-jam`) is designed for hackathons and time-boxed prototypes. Its eight stages retain plan approval, combine frontend and backend development, and leave time for testing, demo preparation, and handoff. There’s no separate preview approval.

<details>
<summary>Engineering roles by stage</summary>

Fundev draws on product, design, engineering, and testing practices at different stages. The table uses the stage IDs recorded in the project. Asking the same model to take on a different role still counts as self-review.

| Expert ID | Role | Stages |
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

## Project files and dashboard

Run `fundev web` from the project root to see progress, pending reviews, and check results in the local dashboard. You can also inspect the underlying files.

Use the delivery and review panel or run `fundev quality --type normalization` to [trace project definitions](docs/PROJECT_NORMALIZATION.md) across requirements, architecture, design, implementation and tests. Explicit conflicts block delivery without changing the weighted score.

| Path | Contents |
| --- | --- |
| `output/` | Research, design documents, run logs, quality reports, and delivery manifests |
| `.fundev/changes/` | Proposals, specifications, and tasks for each change |
| `.fundev/SESSION_BRIEF.md` | Current stage, blockers, and next steps |
| `.fundev/workflow-state.json` | Machine-readable state used to resume work |

## Documentation and resources

[Documentation](https://mixyoung.github.io/fundev/en/docs/) · [Workflow guide](https://github.com/mixyoung/fundev/blob/main/docs/WORKFLOW_GUIDE_EN.md) · [Tutorial](docs/tutorials/pottery-booking-en.md) · [Repository guide](docs/README.md)

- **Maintenance.** Check project setup with `fundev doctor`. For PyPI installations, run `uv tool upgrade fundev`. If you use GitHub releases, see `fundev update --help` and the [update and recovery guide](https://github.com/mixyoung/fundev/blob/main/docs/FORK_UPDATES.md).
- **Releases.** [PyPI](https://pypi.org/project/fundev/) · [GitHub Releases and checksums](https://github.com/mixyoung/fundev/releases) · [Changelog](https://mixyoung.github.io/fundev/en/changelog/)

## Contributing

We welcome bug reports, documentation improvements, and contributions to coding tool integrations. When reporting a bug, include the Fundev version, your coding tool and its version, steps to reproduce the problem, and the behavior you expected.

[Issues](https://github.com/mixyoung/fundev/issues) · [Contributing guide](https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md) · [Contribution policy](https://github.com/mixyoung/fundev/blob/main/docs/CONTRIBUTION_POLICY.md) · [Partner offers](https://mixyoung.github.io/fundev/en/benefits/)

<details open>
<summary>Join the Fundev community on WeChat or Feishu</summary>

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/docs/assets/fundev-community-qr.jpg" width="360" alt="Fundev community on WeChat and Feishu">

</details>

## License

Fundev is released under the [MIT License](https://github.com/mixyoung/fundev/blob/main/LICENSE).
