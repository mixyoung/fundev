# Fundev Workflow Guide

> End users should start with:
> - [README.md](../README.md)
> - [docs/QUICKSTART.md](QUICKSTART.md)
> - [docs/HOST_USAGE_GUIDE.md](HOST_USAGE_GUIDE.md)
>
> This guide also contains maintainer workflow controls, Spec/Task loops, and release boundaries. It is not the first document most end users should read.

This is the practical handbook for running Fundev in real projects. It covers:

- command usage and operator flow
- greenfield delivery (0 to 1)
- iterative delivery on existing systems (1 to N+1, including 1-to-1+N rollouts)
- commercial release gates and handoff standards

---

## 1. Start Here

The [standard nine stages](PRODUCT_TERMS.md) cover research, documents, approval, specification and tasks, frontend verification, preview approval, backend integration, quality verification, and delivery and release. Internal operations have their own progress records. Publishing requires a separate decision.


### Recommended entrypoint

Use the [pinned PyPI release in the installation instructions](../README_EN.md#first-time-installation).

Use the terminal to onboard a host or preview what uninstalling would remove.

```bash
fundev
fundev uninstall --dry-run
```

To upgrade a PyPI installation, reinstall the desired release using the [installation instructions](INSTALL_OPTIONS.md).

The preferred path is to trigger Fundev inside the host session:

```text
Native slash hosts: /fundev Build an enterprise project management platform with auth, RBAC, projects, tasks, and analytics
Codex App/Desktop: choose fundev from the / list
Codex CLI: $fundev
Natural-language fallback: fundev: Build an enterprise project management platform with auth, RBAC, projects, tasks, and analytics
```

Regular users should primarily remember these host-side prompts:

```text
/fundev <goal>
/fundev-jam <goal>
continue the current flow
what is the next step
```

Work modes are fixed as:

- `new`: greenfield 0-to-1 delivery
- `evolve`: additive work on an existing project
- `variant`: 1-N+1 derivative built from the current project
- `patch`: bugfix / remediation on the current project
- `resume`: continue the interrupted workflow

Hard rules:

- `new` can move directly into `research -> docs`
- `evolve / variant / patch` must start with `baseline`
- `resume` is the default scenario; reopening the host or returning the next day should restore the current workflow instead of restarting from scratch

If you are unsure which host to use on the current machine, run:

```bash
fundev
```

Host hard gate is enabled by default. If no `ready` host is available, pipeline execution is blocked until onboarding is complete.

Typical host-side examples:

```text
/fundev Build an enterprise project management platform with auth, RBAC, projects, tasks, and analytics
/fundev Add a billing center to the current CRM
/fundev continue the current flow
/fundev docs confirmed, continue the current flow
```

That host-side entry triggers the governed pipeline:

1. `new`: research -> docs -> docs_confirm -> spec -> frontend -> preview_confirm -> backend -> quality -> delivery
2. `evolve / variant / patch`: baseline -> delta research -> docs -> docs_confirm -> spec -> frontend -> preview_confirm -> backend -> quality -> delivery

Additional rules:

- Bugfix work does not skip documentation; it follows a lighter patch path that captures symptoms, reproduction steps, impact scope, and regression risk before implementation.
- The analysis stage excludes non-project source directories such as `.venv`, `site-packages`, and `node_modules`.
- When the requirement is ambiguous, PRD should surface clarification questions first, and architecture should include a key sequence diagram by default.

### Workflow control

If the project is already in a later stage, you do not need to restart from zero.

End users should first rely on host-side recovery phrases:

```text
/fundev continue the current workflow
/fundev what is the next step
/fundev resume frontend implementation and runtime validation
```

Resume truth sources:

- `.fundev/SESSION_BRIEF.md`
- `.fundev/workflow-state.json`
- `.fundev/workflow-history/latest.json`
- `.fundev/review-state/*`
- `output/*`

Maintainers should use lower-level CLI controls only when the reports explicitly require them:

```bash
fundev status
fundev run --resume
fundev review docs
fundev review preview
```

Usage:

- `status`: inspect the current governance state
- `run --resume`: continue the paused workflow
- `review *`: maintainer-only gate synchronization, not an end-user entrypoint

Document confirmation should normally happen inside the host. Maintainers should enter the terminal gate flow only when they need to sync state:

```bash
fundev review docs
```

If the frontend visual quality is unsatisfactory, start a formal UI revision loop instead of making ad hoc CSS edits:

```bash
fundev review ui
fundev review ui --status revision_requested --comment "Hero feels empty and lacks brand presence; redesign the first screen"
fundev review ui --status confirmed --comment "UI revision approved"
```

The required order for UI revision is:

1. Update `output/*-uiux.md`
2. Redo the frontend implementation
3. Rerun frontend runtime and UI review
4. Continue delivery only after the revision is approved

If the user says the technical plan, module boundaries, or API design are wrong, start a formal architecture revision loop:

```bash
fundev review architecture
fundev review architecture --status revision_requested --comment "Service boundaries are too coarse and the API contract must be redesigned"
fundev review architecture --status confirmed --comment "Architecture revision approved"
```

The required order for architecture revision is:

1. Update `output/*-architecture.md`
2. Realign Spec / tasks and the implementation plan
3. Continue only after the architecture revision is approved

If the user says quality, security, or delivery evidence is still unacceptable, start a formal quality revision loop:

```bash
fundev review quality
fundev review quality --status revision_requested --comment "Quality gate still fails and security issues remain"
fundev review quality --status confirmed --comment "Quality revision approved"
```

The required order for quality revision is:

1. Fix the quality / security issues
2. Rerun the quality gate and refresh delivery evidence if the reports require it
3. Continue delivery or resume execution only after the revision is approved

### Explicit work modes

Only specify the mode manually when auto-detection is not enough:

```text
/fundev-work new <goal>
/fundev-work evolve <goal>
/fundev-work patch <bug>
/fundev-work variant <goal>
```

These explicit modes are advanced maintainer-facing prompts. Regular users should still prefer plain host-side requirements, "continue the current flow", or "what is the next step".

Optional: set enterprise knowledge controls in `fundev.yaml`:

```yaml
knowledge_allowed_domains:
  - openai.com
  - python.org
knowledge_cache_ttl_seconds: 1800
language_preferences:
  - python
  - typescript
  - rust
host_compatibility_min_score: 80
host_compatibility_min_ready_hosts: 1
host_profile_targets:
  - codex-cli
  - claude-code
  - qwen-code
host_profile_enforce_selected: true
```

---

## 2. Command Map

### Core orchestration

```text
Native slash hosts: /fundev <requirement>
Codex App/Desktop: choose fundev from the / list
Codex CLI: $fundev
Natural-language fallback: fundev: <requirement>
```

```text
Slash-native host: /fundev <requirement>
Codex App/Desktop: choose fundev from the / list
Codex CLI: $fundev
Natural-language fallback: fundev: <requirement>
Preferred recovery: /fundev continue the current flow
Maintainer controls: /fundev-work / /fundev-run / /fundev-review
```

### Maintainer loop: spec and task execution

The `spec / task` commands below are maintenance-facing workflow controls. Regular users should still stay inside the host and continue through `/fundev`, `fundev:`, or plain-language recovery prompts.

```bash
fundev spec init
fundev spec show <change_id>
fundev spec propose <change_id> --title "<title>" --description "<description>"
fundev spec propose <change_id> --title "<title>" --description "<description>" --no-scaffold
fundev spec add-req <change_id> <spec_name> <req_name> "<requirement text>"
fundev spec scaffold <change_id>
fundev spec validate
fundev spec quality <change_id>
fundev spec quality <change_id> --json
fundev spec archive <change_id>

fundev task list
fundev task status <change_id>
```

These `spec / task` commands are maintainer-only. Regular users should continue inside the host through `/fundev`, `/fundev-work`, and `/fundev-review`.

#### Spec quality score and remediation plan

`spec quality` evaluates six dimensions (proposal/spec/plan/tasks/checklist/validation) and returns an `action_plan` with priority and executable commands.

```bash
fundev spec quality add-billing
fundev spec quality add-billing --json > output/add-billing-spec-quality.json
```

Recommended CI gate:

```bash
fundev spec quality add-billing --json > /tmp/spec-quality.json
python - <<'PY'
import json,sys
p=json.load(open('/tmp/spec-quality.json'))
ok = p.get('score', 0) >= 75
print('spec_quality_score=', p.get('score'), 'ok=', ok)
sys.exit(0 if ok else 1)
PY
```

### Quality, risk, and release prep

`quality / review / release` remain part of the maintenance surface. End users should keep working inside the host; maintainers only return to these commands when the reports explicitly call for evidence refresh or gate synchronization.

### Design tooling

```bash
fundev design list
fundev design recommend
fundev design apply <slug>
```

Notes:
- `design` is an advanced UI/UX enhancement capability for curated inspiration, direction recommendation, and writing the chosen design preference back into project config.
- It improves the quality of `uiux.md`, but it is not the main delivery path. Day-to-day delivery should still continue inside the host through the core pipeline.

### Integration and skills

`integrate` and `skill` remain maintainer-only. They are for host injection, validation, and repair, not for normal delivery work.

---

## 3. 0-to-1 Delivery (Greenfield)

Use this path when you have requirements but no production codebase yet.

### Maintainer step-by-step flow

```bash
mkdir new-product && cd new-product
fundev
```

Then return to the host and say:

```text
/fundev Build a B2B CRM with leads, accounts, opportunities, role-based access, and audit trail
```

### What to inspect after generation

- `output/*-research.md` (enriched requirement context)
- `output/*-prd.md` (product contract)
- `output/*-architecture.md` (technical contract)
- `output/*-uiux.md` (design contract)
- `.fundev/changes/*/tasks.md` (implementation queue)
- `output/*-task-execution.md` (execution and auto-repair trace)
- `output/*-redteam.md` (security/performance/architecture risk report)
- `output/*-quality-gate.md` (delivery score and blockers)
- `output/delivery/*-delivery-manifest.json` (delivery readiness state)

### Recommended execution rhythm

1. Validate generated docs with product and architecture owners.
2. Land frontend demo paths first for requirement validation.
3. Implement backend/data tasks from Spec in order.
4. Resolve red-team blockers and quality gate failures.
5. Package and hand off using `output/delivery/` artifacts.

---

## 4. 1-to-N+1 Delivery (Existing Project Iteration)

Use this when your system already exists and you are adding capabilities in controlled increments.

This includes the common `1-to-1+N` pattern: one established product, multiple staged capability rollouts.

### Step-by-step flow

```bash
cd existing-project
fundev spec init
fundev spec propose add-billing --title "Introduce Billing Center" --description "Plans, subscriptions, invoices, callbacks"
fundev spec add-req add-billing billing subscription "The system SHALL support subscription lifecycle management"
fundev spec add-req add-billing billing webhook "The system SHALL process payment callbacks idempotently"
fundev task status add-billing
```

### Increment strategy that scales

1. Keep each `change_id` narrowly scoped to one capability area.
2. Require independent quality pass for each change.
3. Merge and release in small slices instead of multi-domain bundles.
4. Treat red-team and quality outputs as hard release gates.

---

## 5. Commercial Readiness Gates

A change is considered release-ready only if all are true:

1. No red-team critical blockers remain.
2. Quality gate score is `>= 80`.
3. Spec execution status is complete or explicitly waived with rationale.
4. CI/CD assets are generated and mapped to the target platform.
5. Delivery manifest reports `ready`.
6. Delivery evidence must be aggregated and current before the change is considered release-ready.

`release proof-pack` and `release readiness` also ingest the active change's `spec quality` result so the unified release panel includes proposal/spec/plan/tasks/checklist/validation maturity. They also ingest scope coverage so pipeline completion stays separate from full PRD scope completion.

To confirm that a host really completed research, wrote the three core docs to disk, and stopped at the confirmation gate, prefer the host-side resume card plus `doctor / detect`; enter `integrate validate` only when a maintainer needs to record formal runtime acceptance evidence.

If the system says the pipeline is complete but your gap analysis still lists major unimplemented items, inspect `product-audit`, `release proof-pack`, and `release readiness` for scope coverage and high-priority gaps.

Use it to distinguish:
- `Pipeline Completed`
- `Delivery Ready`
- `Scope Coverage`

Run full preflight before tagging:

```bash
./scripts/preflight.sh
```

If you need a local constrained run:

```bash
./scripts/preflight.sh --allow-dirty --skip-benchmark --skip-package
```

---

## 6. Platform Integration Targets

Supported AI coding environments:

- CLI: `claude-code`, `codex-cli`, `opencode`, `droid-cli`, `gemini-cli`, `kiro-cli`, `cursor-cli`, `copilot-cli`, `qoder-cli`, `codebuddy-cli`, `kimi-code`, `qwen-code`
- IDE: `antigravity`, `cursor`, `windsurf`, `kiro`, `trae`, `trae-cn`, `codebuddy`, `codebuddy-cn`, `qoder`
- Desktop assistants: `claude`, `codex`, `workbuddy`, `trae-solo`, `trae-solocn`

Recommended auto-detect flow:

This is maintainer-only onboarding/repair flow, not the regular daily development path.

```bash
fundev detect --json
fundev detect --auto --save-profile
fundev onboard --auto --yes --force
fundev doctor --auto --repair --force
```

`detect` generates by default:

- `output/<project>-host-compatibility.json`
- `output/<project>-host-compatibility.md`
- `output/host-compatibility-history/*.json`
- `output/host-compatibility-history/*.md`

With `--save-profile`, Fundev also updates `fundev.yaml`:

- `host_profile_targets`
- `host_profile_enforce_selected=true`

Each pipeline run emits contract-audit artifacts:

- `output/*-pipeline-contract.json`
- `output/*-pipeline-contract.md`

Recommended enterprise flow:

2. Run `fundev detect --auto --save-profile` before pipeline execution.
3. Populate `required_hosts` with the hosts your team actually uses.
4. Enable `enforce_required_hosts_ready=true` only when you want hard host readiness enforcement, then set `min_required_host_score`.

After installing Fundev, run the interactive host setup in your project directory.

```bash
fundev
```

For non-interactive setup from the repository on macOS or Linux, see [installation options](INSTALL_OPTIONS.md) for the shell helper.

```bash
./install.sh --targets all
```

---

## 7. Troubleshooting

### Pipeline stops at red-team

Read `output/*-redteam.md`, fix critical/high findings first, then rerun.

### Quality gate fails

Read `output/*-quality-gate.md`, then rerun task closure and quality checks:

```bash
fundev task status <change_id>
fundev quality --type all
```

### Need to inspect current execution state

```bash
fundev task status <change_id>
fundev run --resume
```

---

## 8. Daily Playbooks

### Greenfield quick playbook

```bash
fundev
```

Then continue inside the host:

```text
/fundev <requirement>
continue current workflow
what is the next step now
```

### Iteration quick playbook

```bash
/fundev add a new capability to the current project
/fundev baseline confirmed, continue current flow
continue current workflow
```

---

## 9. Related Docs

- Chinese workflow guide: `docs/WORKFLOW_GUIDE.md`
- Integration guide: `docs/INTEGRATION_GUIDE.md`
- Quickstart: `docs/QUICKSTART.md`
- Maintainer publishing entry: `docs/PUBLISHING.md`
- Maintainer release runbook: `docs/RELEASE_RUNBOOK.md`
