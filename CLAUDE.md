# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository contribution policy

Before changing Fundev itself, read and follow [the contribution policy](docs/CONTRIBUTION_POLICY.md) and [CONTRIBUTING.md](CONTRIBUTING.md). State the task scope; record knowledge/method/core changes in the confirmed change's `adoption.md`. Models cannot redefine product direction, approval gates, or acceptance criteria on their own. This is repository-only guidance; do not copy it into shipped Skills or generated host integration blocks.

See [the normalization principle](docs/NORMALIZATION_PRINCIPLE.md) for canonical-source rules and registered exceptions.

## Project Overview

Fundev is a Python CLI tool (v3.0.0) that orchestrates AI-driven development pipelines inside host environments (e.g., Claude Code). It provides governance, quality gates, and audit artifacts for commercial-grade software delivery. It is NOT an independent AI agent — it's a governance layer that runs inside a host's coding environment.

## Build & Development Commands

```bash
# Install in development mode (requires Python 3.10+)
pip install -e ".[dev]"

# Run the CLI
fundev

# Linting & formatting
ruff check fundev/              # lint
ruff check --fix fundev/        # auto-fix lint issues
black fundev/ --check           # check formatting
black fundev/                   # apply formatting

# Type checking
mypy fundev/

# Run all tests
pytest

# Run a single test file
pytest tests/unit/test_workflow.py

# Run a specific test
pytest tests/unit/test_workflow.py::test_function_name -v

# Run with coverage
pytest --cov=fundev
```

## Code Style

- Line length: 100 (configured in both ruff and black)
- Target Python: 3.10+
- Ruff rules: E, F, I, N, W, UP (E501 ignored)
- All imports must be sorted (ruff `I` rule)

## Architecture

### Core Pipeline (`fundev/`)

The CLI entry point is `fundev/cli.py`, built as a class composed via the following mixins:
- `cli_parser_mixin.py` — argparse command definitions
- `cli_analysis_mixin.py` — analysis subcommands
- `cli_governance_mixin.py` — governance/enforcement subcommands
- `cli_host_ops_mixin.py` — host tool operations
- `cli_deploy_runtime_mixin.py` — deployment/runtime commands
- `cli_release_quality_mixin.py` — release & quality commands
- `cli_spec_mixin.py` — spec management commands

### Pipeline Orchestration (`fundev/orchestrator/`)
- `engine.py` — main pipeline engine driving phase transitions
- `governance.py` — governance policy enforcement during pipeline
- `knowledge.py` / `knowledge_pusher.py` — knowledge injection into pipeline stages
- `quality.py` — quality gate evaluation
- `contracts.py` — pipeline contract definitions

### Document & Artifact Generation (`fundev/creators/`)
- `document_generator.py` — PRD, architecture, UIUX document generation
- `prompt_generator.py` / `prompt_templates.py` — LLM prompt construction
- `frontend_builder.py` — frontend implementation playbooks
- `implementation_builder.py` — backend implementation references
- `spec_builder.py` — spec generation from documents
- `adr_generator.py` — Architecture Decision Record generation

### Quality & Review (`fundev/reviewers/`)
- `quality_gate.py` — quality threshold enforcement (product default: 80; this repository overrides it to 90)
- `redteam.py` — security red-team analysis
- `code_review.py` — automated code review
- `ui_review.py` — UI compliance review
- `validation_rules.py` — configurable validation rules engine

### Enforcement (`fundev/enforcement/`)
- `validation.py` — file-level validation (no emoji icons, color tokens, etc.)
- `pre_code_gate.py` — pre-coding checks
- `host_hooks.py` — hook integration with host tools

### Deployment (`fundev/deployers/`)
- `delivery.py` — delivery packaging
- `cicd.py` — CI/CD pipeline generation
- `rehearsal.py` / `rehearsal_runner.py` — deployment rehearsals

### Knowledge System (`knowledge/`)
Large curated knowledge base organized by domain (frontend, backend, security, database, architecture, etc.). Used by the pipeline to inject domain-specific constraints into each stage.

- `fundev/knowledge_tracker.py` — tracks knowledge references
- `fundev/knowledge_evolution.py` — knowledge base evolution

### Web API (`fundev/web/`)
- `api.py` — FastAPI-based web interface for the pipeline

### Host Integration
- `fundev/hooks/` — hook system for host tool integration
- `fundev/integrations/` — integration manager for external tools
- `fundev/skills/` — skill definitions for host environments

### Configuration
- `fundev.yaml` — project-level configuration (domain, tech stack, quality gate, phases, experts)
- `fundev/config/` — configuration management

## Test Structure

- `tests/unit/` — unit tests for individual modules
- `tests/integration/` — integration tests (CLI, web API)
- `tests/e2e/` — end-to-end smoke tests
- `tests/benchmark.py` — performance benchmarks

## Key Concepts

- **Pipeline phases**: discovery → intelligence → drafting → redteam → qa → delivery → deployment
- **Fundev flow contract**: research → docs → docs_confirm → spec → frontend → preview_confirm → backend → quality → delivery
- **Quality gate**: configurable threshold (product default 80/100; this repository sets 90/100; policy minimums are 80/82/85 for default/balanced/enterprise), enforced before merge
- **Experts**: PM, ARCHITECT, UI, UX, SECURITY, CODE (configurable in fundev.yaml)
- **Output directory**: `output/` — all generated artifacts (PRD, architecture, UIUX, research, specs)
- **Session state**: `.fundev/` — workflow state, session briefs, review state, decisions (ADRs)

## Fundev Pipeline Governance

When the user triggers `/fundev`, `fundev:`, or `fundev：`, enter the Fundev pipeline mode. The pipeline follows a strict phase chain with confirmation gates:

1. **Research** — read `knowledge/` and research similar products, write `output/*-research.md`
2. **Core Documents** — generate PRD, architecture, UIUX documents in `output/`
3. **Docs Confirmation Gate** — stop and wait for user approval before proceeding
4. **Spec & Tasks** — generate execution plan and task breakdown
5. **Frontend** — implement frontend first with runtime verification
6. **Preview Confirmation Gate** — stop and wait for user approval
7. **Backend** — implement backend, tests
8. **Quality** — run quality gates, red-team review
9. **Delivery** — proof pack, release readiness

### Coding Constraints (enforced during all coding phases)
- Check `package.json` / framework versions before writing code
- Icons from declared library only (Lucide/Heroicons/Tabler), never emoji
- UI changes follow the approved brand; avoid unconsidered purple/pink gradient defaults
- Frontend fetch URLs must match backend route definitions exactly
- Run `fundev enforce validate` after UI code, `fundev quality` after features

### Session Continuity
- `.fundev/SESSION_BRIEF.md` — active workflow state, read before responding
- `.fundev/workflow-state.json` — machine-readable workflow state
- User replies like `确认`, `通过`, `继续`, `修改` stay within the current Fundev stage

<!-- BEGIN FUNDEV CLAUDE -->
# Fundev Claude Code Integration

This project uses a pipeline-driven development model.

## Positioning
- Fundev does not own a model endpoint.
- Claude Code remains the execution host for coding capability.
- Fundev provides governance: protocol, gates, and audit artifacts.

## Runtime Contract
- Treat Fundev as the local Python workflow tool plus Claude Code `CLAUDE.md + Skills` integration.
- Primary surfaces are project-root `CLAUDE.md`, compatibility mirror `.claude/CLAUDE.md`, project-level `.claude/skills/fundev/`, and user-level `~/.claude/skills/fundev/`.
- Compatibility surface `.claude/commands/fundev.md` remains installed so older Claude Code builds still converge onto the same Fundev workflow.
- Optional repo enhancement surfaces `.claude-plugin/marketplace.json` and `plugins/fundev-claude/.claude-plugin/plugin.json` can expose a richer Claude-native plugin layer without replacing the base `CLAUDE.md + Skills` contract.
- When the user triggers `/fundev`, `fundev:`, or `fundev：`, enter the Fundev pipeline immediately rather than handling it like casual chat.
- Use Claude Code browse/search for research and Claude Code terminal/editing for implementation.
- Use local `fundev` commands whenever you need to generate/update docs, spec artifacts, quality reports, and delivery outputs.

## First-Response Contract
- On the first reply after a host-supported Fundev entry (for example `/fundev ...`, `$fundev`, `fundev: ...`, `fundev：...`, `/fundev-jam ...`, `$fundev-jam`, `fundev-jam: ...`, or `fundev-jam：...`), explicitly state that the matching Fundev mode is now active rather than normal chat mode.
- A read-only explanation, analysis or review does not authorize implementation, file changes or workflow state transitions, even when workflow artifacts exist. Keep existing state unchanged. In mixed requests, act only on explicitly authorized changes; do not ask again for authority already given. Reading these rules as review material does not activate their workflow. For execution requests, continue Fundev from the valid recorded change and phase rather than restarting.
- Execution requests resume the explicitly active change and valid phase; artifacts or timestamps alone do not select a task.
- Before the first reply, read `.fundev/WORKFLOW.md` and `output/*-bootstrap.md` when present, and treat them as the explicit bootstrap contract for this repository.
- The first reply must report the actual phase: new standard work follows its work-mode entry (new: the current phase is `research`; evolve/variant/patch: baseline), while new JAM work starts at research. For resume, read SESSION_BRIEF and continue the recorded phase and pending gates; do not restart. Read knowledge and do research when that stage is pending.
- In standard mode, continue pending stages: research -> three core documents -> docs confirmation -> Spec/tasks -> applicable frontend runtime verification -> wait for user preview confirmation -> backend/tests/delivery. Non-UI work keeps the existing not-applicable path.
- In JAM mode, the next sequence is research -> compact competition docs -> wait for user confirmation -> compact Spec -> full-stack sprint -> polish / handoff.
- Both modes must explicitly promise that they will stop after the three core documents and wait for approval before creating Spec or writing code.

## Local Knowledge Contract
- Read relevant files under `knowledge/` before drafting PRD, architecture, and UIUX.
- If `output/knowledge-cache/*-knowledge-bundle.json` exists, read it first and inherit its local knowledge hits into later stages.
- Knowledge requirements without explicit applicability conditions remain mandatory. Apply explicitly conditional requirements according to their stated conditions, and explain why each selected requirement applies. Retrieval is not permission to silently weaken requirements, extend task scope, or change confirmed decisions. Explicit examples and optional methods retain that declared status. Preserve project configuration and existing default quality requirements; report unresolved conflicts instead of choosing a lower standard or rewriting the knowledge base.

## Conversation Continuity Contract
- If `.fundev/SESSION_BRIEF.md` exists, read it before responding and treat it as the active workflow state.
- If the workflow is waiting for docs confirmation, preview confirmation, UI revision, architecture revision, or quality revision, then user replies like `修改`, `补充`, `继续改`, `确认`, `通过`, `继续`, or detailed feedback remain inside the current Fundev stage.
- After each requested revision inside a gate, stay in the same stage, update the required artifacts, summarize what changed, and wait again for explicit confirmation.
- Do not silently exit Fundev mode because the user asked for several edits, follow-up questions, or extra constraints.
- Only leave the current Fundev workflow if the user explicitly says to cancel the workflow, restart from scratch, or switch back to normal chat.
- Record deferred decisions or temporary compromises in `.fundev/parking-lot.json` via `fundev parking add` (never leave `TBD`/deferral patches in core PRD/architecture docs); before calling `fundev parking resolve`, update and cite a real non-empty core doc target.

## Before coding
1. If Claude Code browse/search is available, research similar products first and write output/*-research.md as a real repository file
2. Read output/*-prd.md
3. Read output/*-architecture.md
4. Read output/*-uiux.md
5. Summarize the three core documents to the user and wait for explicit confirmation before creating Spec or coding
6. Chat-only summaries do not count as completion; the required artifacts must exist in the workspace
7. Read output/*-execution-plan.md
8. Follow .fundev/changes/*/tasks.md after confirmation, with applicable frontend runtime verification and standard-mode user preview confirmation before backend work

9. If the user requests a UI redesign or says the UI is unsatisfactory, first update `output/*-uiux.md`, then redo the frontend, and rerun frontend runtime + UI review before continuing.

## Output Quality
- Keep security/performance constraints from red-team report.
- Ensure quality gate threshold is met before merge.
- UI must follow output/*-uiux.md and avoid AI-looking templates (purple gradient, emoji icons, default-font-only).
- Before any UI implementation, lock the icon library, typography, design token system, component ecosystem, and page skeleton from output/*-uiux.md.
- Do not use emoji as functional icons or placeholders.
- For non-conversational AI products, avoid Claude / ChatGPT-style shells unless the UI plan explicitly justifies them.
- UI implementation must define typography system, design tokens, page hierarchy and component states before polishing visuals.
- Prioritize real screenshots, trust modules, proof points and task flows over decorative hero sections.

## Coding Constraints (active during ALL coding phases)

These rules apply every time you write or edit a file. They are NOT suggestions:

### Tech Stack Pre-Research
- Before writing code, read the actual project dependency manifest (pyproject.toml / requirements.txt / package.json / go.mod as applicable). UI libraries, tokens and page skeletons are required only for UI changes.
- If unsure about an API for the installed version, use WebFetch to read official docs first.
- Never guess API signatures. Check docs.

### Icon & Visual Rules
- Icons MUST come from a declared icon library (Lucide/Heroicons/Tabler). No emoji as icons.
- For UI changes, follow the approved brand and typography; avoid unconsidered template defaults.
- For UI changes, check functional icon usage; do not delete emoji in user input or analyzed examples.

### Frontend/Backend Alignment
- Frontend fetch URLs must exactly match backend route definitions.
- Define API paths as shared constants when possible.

### Per-File Self-Check
- Check relevant imports and interfaces; UI-only icon and token rules do not constrain non-UI text or code.
- After completing a feature, run build + lint. Fix errors before moving on.

### Host-First Governance During Coding
- 完成 UI 后，优先在宿主里继续当前流程并触发 `/fundev-review ui`，不要把内部 CLI 当成日常开发入口。
- 需要进入质量与交付时，优先在宿主里继续当前流程或用 `/fundev-run quality`、`/fundev-review quality` 这类宿主交互面。
- 终端侧 `fundev` CLI 保留给维护与治理补救，不负责日常脚手架、实现与返工调度。

## Four-Layer Governance Model

Fundev governance operates at four layers:

**Layer 1 — CLAUDE.md (Persistent Rules)**
Project-root `CLAUDE.md` is the canonical persistent memory surface. `.claude/CLAUDE.md` is kept as a compatibility mirror for builds that still read nested memory files.

**Layer 2 — Skills (Primary Execution Contract)**
Project-level `.claude/skills/fundev/` and user-level `~/.claude/skills/fundev/` carry the primary Fundev execution contract. Claude Code uses only `fundev` as the skill name; no historical product aliases are installed or read.

**Layer 3 — Hooks (Runtime Enforcement)**
Configured PreToolUse hooks check supported calls against the current Core workflow. PostToolUse records edit notifications.
Project setup writes hooks. Verify they load in the actual session before relying on enforcement.

**Layer 4 — CLI Commands & Optional Plugin Enhancement (On-Demand Checks)**
Maintenance-only CLI checks may still exist behind the scenes, but ordinary development should stay on host entry surfaces instead of teaching users `enforce` / `quality` command habits.
If Claude Code surfaces repo plugins, `.claude-plugin/marketplace.json` + `plugins/fundev-claude/.claude-plugin/plugin.json` should enhance the same Fundev flow rather than fork it.

## Fundev System Flow Contract
- FUNDEV_FLOW_CONTRACT_V1
- PHASE_CHAIN: research>docs>docs_confirm>spec>frontend>preview_confirm>backend>quality>delivery
- DOC_CONFIRM_GATE: required
- PREVIEW_CONFIRM_GATE: required
- HOST_PARITY: required

## 面向中国大陆用户的语言与术语契约（强制）
- 面向中国大陆用户的用户界面、聊天、确认问题、错误提示和报告，优先使用自然、直接、符合中国大陆语言习惯的中文。
- 优先使用中国大陆日常开发和产品沟通中的常见说法；避免生僻词、直译腔、翻译软件式句子和不必要的中英混杂。
- 技术概念第一次出现时，使用“中文名称（英文代码名）”；后续优先只用中文名称，仅在精确核对时再次显示英文代码名。
- 状态统一显示为通过（`PASS`）、失败（`FAIL`）、受阻（`BLOCKED`）；不得面向用户只显示裸英文状态。
- `candidate` 面向用户统一称“当前代码版本”，只在证据详情中显示字段（`candidate_digest`）。
- 命令、文件名和程序字段保留精确英文原文并使用代码格式；解释仍先用中文。
- 内部日志、JSON 和 API 字段可以保留英文，但不得直接照搬成用户文案。
<!-- END FUNDEV CLAUDE -->



