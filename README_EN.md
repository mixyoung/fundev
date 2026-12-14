<div align="center">

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/fundev-website/public/fundev-lockup.png" alt="Fundev" width="326">

**AI Coding Harness**

# Steer AI development. Build what you envisioned.

[Workflow](#workflow) · [Quick start](#install) · [Website](https://mixyoung.github.io/fundev/en/) · [Documentation](https://mixyoung.github.io/fundev/en/docs/) · [简体中文](https://github.com/mixyoung/fundev/blob/main/README.md)

</div>

## What is Fundev?

Fundev helps you guide AI as it builds your software. In the coding tool you already use, you can review the design, try a working preview and check the finished software against your original requirements.

<table>
  <tr>
    <td width="18%" align="center" valign="middle">
      <a href="https://9fun.dev/">
        <picture>
          <source media="(max-width: 600px)" srcset="https://9fun.dev/official-site/assets/favicon.svg">
          <source media="(prefers-color-scheme: dark)" srcset="https://9fun.dev/official-site/assets/logo-dark.svg">
          <img src="https://9fun.dev/official-site/assets/logo-light.svg" alt="9fun.dev" width="150">
        </picture>
      </a>
    </td>
    <td valign="middle">
      Thanks to <strong><a href="https://9fun.dev/">9fun.dev</a></strong> for supporting Fundev! Its enterprise AI gateway lets developers and teams use OpenAI models, Claude and Gemini in tools like DeepSeek Harness, Claude Code and Codex. Just enter your gateway URL and API key. The gateway supports the native OpenAI, Anthropic Messages and Google Gemini APIs, including streaming and tool calling. Pay as you go with FunKost or choose a 30-day FunPass subscription. (Ad)
    </td>
  </tr>
</table>

<a id="install"></a>

## Installation and quick start

You’ll need Python 3.10 or later and [uv](https://docs.astral.sh/uv/).

**1. Install the CLI once for your user account.** All your projects share the same `fundev` command.

```bash
uv tool install fundev
fundev --version
```

**2. Run the wizard once at the root of each project you want to connect.** Repeat only this step for a new project.

```bash
fundev
```

Choose your coding tool, reload the project when prompted and start a new session. The current source build writes rules and supported skills to this project by default. To share user-level skills across projects as well, run `fundev install --with-user-surfaces` instead.

> **Using PyPI 4.0.2?** Its wizard may also install user-level skills. For project-only Codex setup, use `fundev integrate setup --target codex` in step 2. [See installation options](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md)

### Using DeepSeek Harness

**Install and enable `fundev-dsh` for native commands, status checks and stage-based write permissions.** You can skip the plugin if you only need project skills.

- **Version 4.0.2** — Run `fundev install --host dsh --with-dsh-plugin` in your project. In DSH, open **Plugins → Add plugin**, select the directory shown in your terminal, enable the plugin and restart DSH.
- **Latest source** — Add and enable the local plugin in DSH, then approve setup when you send your first request. If you prefer the terminal, open DSH once, quit it completely and run `fundev install --host dsh --enable-dsh-plugin`.

Use matching versions of the plugin and Python core. Reopen your project and run `fundev_status` in a new session to check the connection. [Setup instructions and screenshots](https://github.com/mixyoung/fundev/blob/main/docs/DSH_PLUGIN.md)

[Installation options](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md) · [Host guide](https://github.com/mixyoung/fundev/blob/main/docs/HOST_USAGE_GUIDE.md) · [Releases and checksums](https://github.com/mixyoung/fundev/releases)

## Supported coding tools

The [public host directory](https://github.com/mixyoung/fundev/blob/main/docs/HOST_MATRIX.md) lists **31 hosts** across 12 CLI hosts, 13 IDE hosts, and 6 desktop assistants. Cline, Kilo Code, Roo Code and Copilot in VS Code are experimental, opt-in entries. Check actual behavior in your environment.

| Environment | Start in your coding tool |
| --- | --- |
| DeepSeek Harness | Choose the project skill or, with the plugin enabled, type `/fundev Build a class booking app` |
| Claude Code | `/fundev Build a class booking app` |
| Codex desktop | Select Fundev from the skill menu, then describe your goal |
| Codex CLI | `$fundev Build a class booking app` |
| Text-based integrations | `fundev: Build a class booking app` |

For a new project, start by exploring the requirements. For an existing one, review what’s already there and agree on the scope of the change. Fundev pauses when it needs your approval.

## Why use it?

Imagine a pottery class with one seat left. Two people click Book at the same time. A working interface tells you very little about who gets the seat, who joins the waiting list or what happens when someone cancels.

Decisions like these affect the interface, the data model and the tests. Fundev helps you agree on the rules early, review the experience during development and verify the outcome before accepting it.

## Who does what?

- **You** define the goal, decide between options, request changes and accept the result.
- **Your AI coding tool** supplies the model, project context and tools that research, implement and run the software.
- **Fundev** provides engineering guidance, stage requirements, approval checkpoints and quality checks. It records progress and helps explain what is blocking the next step.

Ask your coding agent what has been completed, which decisions are yours and which requirements still need evidence. Use the project records to review its answer.

<a id="workflow"></a>

## The nine-stage engineering workflow

The standard UI workflow includes two key human approvals. Here is how each stage contributes to a class booking application.

| Stage | What happens | What to review before moving on |
| --- | --- | --- |
| 01 Requirements research | Explore comparable products and clarify booking rules | Findings, assumptions and unresolved choices |
| 02 Core documents | Specify the 12-seat limit, concurrency handling and waiting-list states | Requirements, architecture and UI/UX agree |
| **03 Core document approval** | Choose automatic promotion and defer payments | You approve the current documents |
| 04 Specification & tasks | Break capacity, queue order and cancellation into tasks | Each requirement has an acceptance check |
| 05 Frontend & runtime verification | Run the interface with available and full classes | A working preview and runtime evidence |
| **06 Preview approval** | Make waiting-list entries clearly distinct from confirmed seats | You try the revised experience and approve it |
| 07 Backend & integration | Connect bookings, cancellations and staff views to the database | Check real requests and stored records |
| 08 Quality verification | Test simultaneous bookings and repeated cancellations | Resolve failures and rerun applicable checks |
| 09 Delivery & release | Review the roster, version, instructions and results | Check the manifest and applicable rehearsals. Authorize and verify publication separately |

### How the workflow is enforced

Skills and project instructions guide AI. On managed paths, Fundev Core checks the work item, the current artifacts and applicable approvals. Missing approvals can block progression. Changes to approved work require rechecking the evidence. Failed quality checks call for correction and fresh verification.

Tool-level restrictions depend on the host, version and active integration. A skill alone cannot intercept every write.

### Your decisions

Review the business rules and technical trade-offs before approving the proposal. Try the running interface and request changes before approving the preview. At acceptance, compare actual behavior with your requirements.

Existing projects begin with a baseline review when applicable. Define inherited behavior for variants, reproduce bugs before fixing them and resume interrupted work from its recorded checkpoint. Frontend and preview may be inapplicable to projects without a UI.

**JAM sprint mode** uses eight stages. Focused research, compact documents, approval and a sprint specification lead to integrated frontend and backend development, demo polish, rapid quality checks and handoff. JAM has no separate preview approval.

[Workflow guide](https://github.com/mixyoung/fundev/blob/main/docs/WORKFLOW_GUIDE_EN.md)

<details>
<summary>Engineering roles by stage</summary>

These roles represent areas of expertise. A model reviewing its own work is a self-check. Independent review needs separate evidence. The table includes baseline checks and JAM sprint steps.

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

## A worked example

> Each pottery class has 12 seats. When it fills up, allow waiting-list entries. Promote the first eligible person after a cancellation and give staff a live roster.

Compare automatic and manual promotion. A small studio might prefer automatic promotion to save staff time. Review the preview to make sure students can tell whether they have a seat. Capture that decision in the design, tasks and tests.

Now start with 11 confirmed students. Submit two bookings simultaneously. Exactly one person should get a confirmed seat. Cancel one valid booking twice. Only one waiting-list entry should be promoted. If the behavior differs, correct it and repeat the checks.

This example illustrates the process. Your acceptance decision depends on evidence from your own project.

## Verification, delivery and maintenance

Run `fundev web` in your project directory to see what’s done, what needs your input and which checks have passed.

| Question | Where to look |
| --- | --- |
| Where did work stop? | `.fundev/SESSION_BRIEF.md` and `.fundev/workflow-state.json` |
| What did we agree to build? | Research and core documents under `output/` |
| Which tasks cover it? | Proposals and tasks under `.fundev/changes/` |
| What passed? | Current runtime, quality, rehearsal and delivery records under `output/` |

Implementation, passing tests, delivery readiness, publication and deployment are separate milestones. Commercial use requires additional evidence for your business and operating environment. For future changes, revisit the current baseline and check which prior results still apply.

For PyPI installations use `uv tool upgrade fundev`. For the GitHub release channel, review `fundev update --help` and the [update guide](https://github.com/mixyoung/fundev/blob/main/docs/FORK_UPDATES.md).

## Frequently asked questions

**Do I need prior software engineering experience?** Start with a business need. Ask for the options, their implications and how you can evaluate the delivered behavior.

**Can I change my requirements?** Describe the new goal, update the affected design and tasks, then repeat applicable approvals and checks.

**Why can't I edit files after enabling the DSH plugin?** In a project set up with Fundev, new sessions can read files and check status. Start a task with `/fundev` or `/fundev-jam` followed by your request. The current stage determines which files you can edit. Running `fundev_status` alone doesn’t start a task.

## Community and contributions

[Documentation](https://mixyoung.github.io/fundev/en/docs/) · [Partner offers](https://mixyoung.github.io/fundev/en/benefits/) · [Project structure](https://github.com/mixyoung/fundev/blob/main/docs/README.md) · [Issues](https://github.com/mixyoung/fundev/issues) · [Contributing](https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md) · [Contribution policy](https://github.com/mixyoung/fundev/blob/main/docs/CONTRIBUTION_POLICY.md) · [Changelog](https://mixyoung.github.io/fundev/en/changelog/)

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/docs/assets/fundev-community-qr.jpg" width="360" alt="Fundev community on WeChat and Feishu">

[MIT License](https://github.com/mixyoung/fundev/blob/main/LICENSE)
