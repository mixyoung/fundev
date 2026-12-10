# Fundev Command Routing Map

> Version: 2.3.0 | Last updated: 2026-03-31

## Routing Principle

There are exactly TWO execution contexts:

1. **Terminal** — The user's shell. Only used for `pip install fundev`.
2. **Host** — The AI coding host (Claude Code, Cursor, Codex, etc.). Everything else.

When the host receives `/fundev <args>`, it routes based on the first token:

- **Known subcommand** → Execute via Bash tool: `fundev <full args>`
- **Natural language** → Enter pipeline mode (research-first workflow)
- **No args** → Execute via Bash tool: `fundev` (check status, continue)

---

## Terminal ONLY

```bash
pip install fundev           # Install
pip install -U fundev        # Upgrade
pip install fundev[dev]      # Install with dev dependencies
```

These are the ONLY commands a user ever runs in a terminal.

---

## Host Commands (via `/fundev <args>`)

All commands below are entered in the host as `/fundev <command>`.
The host executes them via Bash tool automatically.
You do NOT need to open a terminal.

### Pipeline Flow

| Command | What it does |
|:--------|:-------------|
| `/fundev <natural language>` | Start new pipeline with requirement |
| `/fundev` (no args) | Check status and continue current pipeline |
| `/fundev run <phase>` | Jump to specific phase (research/prd/architecture/uiux/spec/frontend/backend/quality/delivery) |
| `/fundev status` | Show current pipeline status |
| `/fundev next` | Recommend next step |
| `/fundev continue` | Continue current phase |
| `/fundev resume` | Resume after break (reads SESSION_BRIEF) |
| `/fundev confirm <phase>` | Confirm a gate (docs/preview/ui/architecture/quality) |
| `/fundev jump <stage>` | Jump to a specific stage |

### Project Setup

| Command | What it does |
|:--------|:-------------|
| `/fundev init` | Initialize project config (fundev.yaml) |
| `/fundev bootstrap` | Initialize workflow contract and bootstrap summary |
| `/fundev setup <host>` | One-step host integration (rules + skill + slash) |
| `/fundev install` | Interactive host selection and setup |
| `/fundev start` | Non-technical user onboarding |
| `/fundev onboard` | Full onboarding wizard |
| `/fundev detect --auto` | Detect installed hosts and report compatibility |
| `/fundev doctor --fix` | Diagnose and fix integration issues |
| `/fundev migrate` | Migrate project config to latest version |
| `/fundev update` | Check for and install CLI updates |

### Governance & Quality

| Command | What it does |
|:--------|:-------------|
| `/fundev enforce install` | Install enforcement hooks |
| `/fundev enforce validate` | Run validation checks |
| `/fundev enforce status` | View enforcement status |
| `/fundev quality` | Run quality gate |
| `/fundev review docs` | View/update three-document confirmation |
| `/fundev review ui` | View/update UI review state |
| `/fundev review preview` | View/update preview confirmation |
| `/fundev review architecture` | View/update architecture revision |
| `/fundev review quality` | View/update quality revision |
| `/fundev parking list` / `add` / `resolve` / `check` | Manage standalone `.fundev/parking-lot.json` deferred items |
| `/fundev governance report` | Generate governance report |

### Delivery

| Command | What it does |
|:--------|:-------------|
| `/fundev release readiness` | Release readiness check |
| `/fundev release proof-pack` | Generate delivery evidence package |

### Spec Management

| Command | What it does |
|:--------|:-------------|
| `/fundev spec list` | List all changes |
| `/fundev spec show <id>` | Show change details |
| `/fundev spec propose <id>` | Create change proposal |
| `/fundev spec validate` | Validate spec format |
| `/fundev spec view` | Interactive spec dashboard |
| `/fundev spec trace <id>` | Requirements traceability matrix |
| `/fundev spec quality <id>` | Spec completeness score |
| `/fundev spec consistency <id>` | Spec-code drift detection |
| `/fundev spec acceptance <id>` | Generate acceptance checklist |
| `/fundev task list` | List spec tasks |
| `/fundev task status <id>` | Task completion status |

### Analysis

| Command | What it does |
|:--------|:-------------|
| `/fundev analyze` | Analyze project structure |
| `/fundev repo-map` | Generate repository structure map |
| `/fundev impact <description>` | Change impact analysis |
| `/fundev regression-guard <desc>` | Regression checklist |
| `/fundev dependency-graph` | Dependency graph and critical paths |
| `/fundev feature-checklist` | PRD scope coverage audit |
| `/fundev product-audit` | Cross-team product audit report |

### Query

| Command | What it does |
|:--------|:-------------|
| `/fundev config list` | View project config |
| `/fundev memory list` | View memory entries |
| `/fundev experts list` | View expert roles |
| `/fundev hooks list` | View configured hooks |
| `/fundev compact list` | View compact summaries |
| `/fundev policy show` | View current policy |
| `/fundev knowledge stats` | Knowledge usage statistics |
| `/fundev metrics` | Pipeline metrics |

### Code Generation

| Command | What it does |
|:--------|:-------------|
| `/fundev create <description>` | One-shot: docs + spec from description |
| `/fundev pipeline <description>` | Full pipeline with advanced options |
| `/fundev fix <description>` | Bugfix mode |
| `/fundev wizard` | Zero-barrier guided mode |
| `/fundev generate scaffold` | Generate project scaffold |
| `/fundev generate components` | Generate UI component stubs |
| `/fundev generate types` | Generate shared TypeScript types |
| `/fundev generate tailwind` | Generate tailwind config from UIUX |
| `/fundev expert <role>` | Invoke specific expert |

### Design

| Command | What it does |
|:--------|:-------------|
| `/fundev design search <query>` | Search design assets |
| `/fundev design generate` | Generate design system |
| `/fundev design tokens` | Generate design tokens |
| `/fundev design landing` | Landing page patterns |
| `/fundev design chart <desc>` | Chart type recommendations |
| `/fundev design ux <query>` | UX best practices |
| `/fundev design stack <name>` | Tech stack best practices |
| `/fundev design codegen <comp>` | Component code snippets |

### Host Integration

| Command | What it does |
|:--------|:-------------|
| `/fundev skill install fundev -t <host>` | Install skill for host |
| `/fundev skill list -t <host>` | List installed skills |
| `/fundev skill uninstall <name> -t <host>` | Remove skill |
| `/fundev integrate setup -t <host>` | Generate integration config |
| `/fundev integrate audit --auto` | Audit all detected hosts |

### Misc

| Command | What it does |
|:--------|:-------------|
| `/fundev deploy --docker` | Generate Dockerfile |
| `/fundev deploy --cicd github` | Generate CI/CD config |
| `/fundev clean` | Clean old output artifacts |
| `/fundev feedback` | Open GitHub Issues page |
| `/fundev completion zsh` | Generate shell completions |

---

## Complete Known Subcommand List

These are the tokens that trigger Bash execution (not pipeline mode):

```
init, bootstrap, setup, install, start, onboard, detect, doctor, migrate, update,
run, status, next, continue, resume, jump, confirm,
review, release, quality, enforce, parking,
spec, task, config, policy, governance, knowledge,
memory, hooks, experts, compact,
analyze, repo-map, impact, regression-guard, dependency-graph,
feature-checklist, product-audit,
create, pipeline, fix, wizard,
generate, design, deploy, preview, expert, metrics,
skill, integrate, clean, completion, feedback,
studio, workflow
```

Anything NOT in this list is treated as natural language and enters pipeline mode.
