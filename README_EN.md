<div align="center">

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/fundev-website/public/fundev-lockup.png" alt="Fundev" width="326">

**AI Coding Harness**

# Steer AI development. Build what you envisioned.

[Quick start](#install) · [Worked example](#workflow) · [Website](https://mixyoung.github.io/fundev/en/) · [Documentation](https://mixyoung.github.io/fundev/en/docs/) · [简体中文](https://github.com/mixyoung/fundev/blob/main/README.md)

</div>

Fundev gives you a chance to review the plan before your coding agent writes code. You can try the interface while it’s still easy to change, then check the finished software against the requirements you agreed on.

Take a booking app for a pottery studio. Two people try to book the last seat at the same time. Who gets it? What does the other person see? Fundev helps you settle those questions early and turn the answers into tests.

Keep working in DeepSeek Harness, Claude Code, or Codex. Your agent writes the code and runs the tests. Fundev saves the plan and results in your project. **For apps with a UI, you approve the plan first and try a working preview before backend development begins.**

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

<a id="install"></a>

## Quick start

### 1. Install the CLI once

With Python 3.10 or later and [uv](https://docs.astral.sh/uv/) installed, run the following commands in your terminal. One installation covers all your projects.

```bash
uv tool install fundev
fundev --version
```

### 2. Set up a project

Open a terminal at the root of your project. If you’re starting from scratch, an empty directory works.

```bash
fundev
```

Choose **This project only**. The wizard preselects the tools it detects. Use the arrow keys to move, Space to toggle a selection, and Enter to install. Run `fundev` again in each new project you want to set up.

<details>
<summary>Want the same skills in every project?</summary>

A skill is a set of instructions your coding agent can load on demand. The wizard offers two more options.

**User skills only** installs the skills for your account and leaves the project untouched. To choose this option directly, run the following command.

```bash
fundev install --user-skills-only
```

**This project and user skills** sets up the current project and makes the skills available elsewhere. Your personal rules and commands stay as they are.

```bash
fundev install --with-user-skills
```

Skills alone can’t block file changes. If you need write controls, set up the project and enable the hooks or plugin your tool supports. [See which files each option creates](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md)

</details>

### 3. Give your agent a task

Reopen the project if prompted. Start a new session and enter your request **in your coding tool’s chat or prompt box**.

| Tool | How to start |
| --- | --- |
| DeepSeek Harness | Select `fundev` from the skills menu and describe the app. With the plugin enabled, type `/fundev Build a booking app for a pottery studio` |
| Claude Code | `/fundev Build a booking app for a pottery studio` |
| Codex desktop | Type `/`, select `fundev`, and describe the app |
| Codex CLI | `$fundev Build a booking app for a pottery studio` |
| WorkBuddy | `fundev: Build a booking app for a pottery studio` |
| ZCode | `/skill fundev Build a booking app for a pottery studio` |

For a new project, a sentence is enough to get started. In an existing project, your agent first reviews the code with you to establish what should change and what needs to keep working.

The [integration directory](https://github.com/mixyoung/fundev/blob/main/docs/HOST_MATRIX.md) lists **41 hosts** (17 CLI hosts, 15 IDE hosts, and 9 desktop assistants). Look up your tool for setup instructions, supported commands, and separate integration and runtime ratings.

### Optional plugin for DeepSeek Harness

Fundev rates DeepSeek Harness (DSH) **Certified** for both integration and runtime support. The skills menu works without the plugin. To use native commands, check task status, or restrict file changes by stage, enable `fundev-dsh`.

1. Launch DSH once, then quit it completely.
2. Run `fundev install --host dsh --enable-dsh-plugin` in your project directory.
3. Reopen the project in DSH. In a new session, ask your agent to run `fundev_status` to check the installation.

To add the plugin manually, run `fundev install --host dsh --with-dsh-plugin`. In DSH, go to **Plugins → Add plugin**, choose the directory shown in your terminal, enable the plugin, and restart DSH. Use the same version of the plugin and the Python core. [Setup guide with screenshots](https://github.com/mixyoung/fundev/blob/main/docs/DSH_PLUGIN.md)

<a id="workflow"></a>

## From a booking request to a working app

Here’s a request you can try.

> Each pottery class has 12 seats. Once a class fills up, let students join a waitlist. When someone cancels, give the seat to the first person in line. Instructors need to see the class roster and the waitlist in order. Leave payments out of the first release.

At the first review, check whether the booking rules match how the studio works. At the second, try the app as a student and as an instructor. You can ask for changes at either point.

| Stage | What happens in the booking app |
| --- | --- |
| 01 Requirements research | Explore how studios handle waitlists and decide whether a student can book twice. |
| 02 Core documents | Review the requirements, technical design, and screen layouts side by side. |
| **03 Core document approval** | Confirm that the next student gets the seat automatically, without a call from the instructor. |
| 04 Specification & tasks | Define a test for each booking rule and break the work into tasks. |
| 05 Frontend & runtime verification | Try booking an open class and joining a full one on your phone. |
| **06 Preview approval** | If both screens say “Booked,” ask for “First on the waitlist” and try again. |
| 07 Backend & integration | Refresh the page and check that the student’s booking matches the instructor’s roster. |
| 08 Quality verification | Submit two bookings for the last seat at the same time. Send the same cancellation request twice. |
| 09 Delivery & release | Review the test results, version, and instructions. Decide when to go live. |

**What should a passing test look like?** Start with 11 students. After two simultaneous bookings, the instructor should see 12 names on the roster and one on the waitlist. Cancel a confirmed booking. The student on the waitlist should get the seat. Repeat the same cancellation request. Neither list should change.

Fundev checks required approvals before advancing the workflow. Whether it can block a particular file change depends on your coding tool, its version, and the plugins you’ve enabled. Projects without a UI can skip the frontend and preview steps when they don’t apply.

For a hackathon, choose **JAM sprint mode** (`fundev-jam`). The eight-stage workflow keeps plan approval, combines frontend and backend work, and leaves time for testing and a demo. There’s no separate preview approval. [Read the workflow guide](https://github.com/mixyoung/fundev/blob/main/docs/WORKFLOW_GUIDE_EN.md)

<details>
<summary>Which engineering roles contribute at each stage?</summary>

The table uses the same stage IDs as the project files. Asking the same model to take on a different role still counts as self-review.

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

## Pick up where you left off

Open the same project and ask your agent, “Where did we stop? What’s done, and what do you need me to decide?”

Run `fundev web` from the project root to open the local dashboard, or inspect the files directly.

| Question | Where to look |
| --- | --- |
| What was I working on? | `.fundev/SESSION_BRIEF.md` for a summary and `.fundev/workflow-state.json` for the saved state |
| What did we agree to build? | Requirements, architecture, and screen designs in `output/` |
| What’s left to do? | The relevant `tasks.md` under `.fundev/changes/` |
| Which features have been tested? | Run logs and test reports in `output/`. Check deployment records separately to see what’s live. |

## FAQ

**Can I review the app without reading code?** Describe a real situation and the outcome you expect. Ask your agent to show you the class roster before and after a cancellation, for instance.

**What if a rule changes?** Tell your agent what’s different. For example, “Stop filling seats automatically two hours before class.” Ask which screens and tests will change, review the revised plan, and rerun the affected tests.

**Why can’t I edit files in a new DSH session?** With the plugin enabled for a project, a new session can read files and check status. Start a task with `/fundev` or `/fundev-jam` and your request. The current stage determines which files the agent can edit. Running `fundev_status` only checks the current state.

**How do I update Fundev?** For a PyPI installation, run `uv tool upgrade fundev`. If you use GitHub releases, start with `fundev update --help`. [Updates and recovery](https://github.com/mixyoung/fundev/blob/main/docs/FORK_UPDATES.md) · [Releases and checksums](https://github.com/mixyoung/fundev/releases) · [Tool-specific guides](https://github.com/mixyoung/fundev/blob/main/docs/HOST_USAGE_GUIDE.md)

## Community and contributions

[Documentation](https://mixyoung.github.io/fundev/en/docs/) · [Partner offers](https://mixyoung.github.io/fundev/en/benefits/) · [Project structure](https://github.com/mixyoung/fundev/blob/main/docs/README.md) · [Issues](https://github.com/mixyoung/fundev/issues) · [Contributing](https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md) · [Contribution policy](https://github.com/mixyoung/fundev/blob/main/docs/CONTRIBUTION_POLICY.md) · [Changelog](https://mixyoung.github.io/fundev/en/changelog/)

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/docs/assets/fundev-community-qr.jpg" width="360" alt="Fundev community on WeChat and Feishu">

[MIT License](https://github.com/mixyoung/fundev/blob/main/LICENSE)
