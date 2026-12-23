# Fundev 5.0.0 安装恢复与 Python 最低版本

## 问题与现有覆盖

已登记规则缺失时，旧版将文件被删除与文件仍在但标记损坏混为一类。接入流程会在失败后提示已修复，校验跳过缺失文件。用户要求保护已有项目文件，并将 Fundev 的最低 Python 版本提高到 3.12。

## 来源与适用条件

在隔离项目中使用已发布的 4.4.0 和 4.5.0 复现 DeepSeek Harness、Claude Code 的重装问题。以现有安装清单中记录的原始归属、托管边界、文件摘要及当前宿主选择为依据。最低版本来自本次用户决定。

## 取舍与核心影响

文件存在但边界受损、原有用户内容或归属不明时，失败并保留现场。只有明确由 Fundev 独立创建且已删除的规则文件可重建。安装范围、确认权限和质量门槛保持原样。Python 3.10、3.11 不再满足安装要求，按破坏性变更发布主版本。同步两组稳定版检查，保留严格模式和 GitHub Actions 来源。更新时间和枚举接口时保留已有日志和 JSON 格式。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .github/workflows/ci.yml
- .github/workflows/python-preview.yml
- .github/workflows/reference-watch.yml
- AGENTS.md
- CHANGELOG.md
- CLAUDE.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- deploy/ci/gitlab-ci.yml
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/RELEASE_RUNBOOK.md
- docs/releases/5.0.0.md
- docs/reviews/async-workflow-refactor.md
- docs/tutorials/pottery-booking-en.md
- docs/tutorials/pottery-booking.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/components/pages/DocsPageContent.tsx
- fundev-website/components/sections/CodeDemoSection.tsx
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/_enums.py
- fundev/agent_contract.py
- fundev/analyzer/baseline_audit.py
- fundev/analyzer/detectors.py
- fundev/analyzer/product_audit.py
- fundev/change_ledger.py
- fundev/cli_analysis_mixin.py
- fundev/cli_design_mixin.py
- fundev/cli_host_commands_mixin.py
- fundev/cli_host_discovery_mixin.py
- fundev/cli_host_report_renderers.py
- fundev/cli_pipeline_runtime_mixin.py
- fundev/cli_workflow_runtime_mixin.py
- fundev/creators/implementation_project_templates_mixin.py
- fundev/delivery_facts.py
- fundev/deployers/cicd.py
- fundev/deployers/rehearsal_runner.py
- fundev/design/aesthetics.py
- fundev/design/charts.py
- fundev/design/codegen.py
- fundev/design/landing.py
- fundev/design/tech_stack.py
- fundev/design/ux_guide.py
- fundev/enforcement/edit_debt.py
- fundev/evidence_contract.py
- fundev/evidence_identity.py
- fundev/extensions/evidence.py
- fundev/extensions/executor.py
- fundev/extensions/models.py
- fundev/extensions/repair_capsule.py
- fundev/framework_harness.py
- fundev/hook_harness.py
- fundev/hooks/manager.py
- fundev/hooks/models.py
- fundev/host_diagnostics.py
- fundev/host_registry.py
- fundev/host_runtime_validation.py
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/dsh_plugin_bridge.py
- fundev/integrations/install_manifest.py
- fundev/integrations/managed_content.py
- fundev/integrations/manager.py
- fundev/knowledge_evolution.py
- fundev/knowledge_tracker.py
- fundev/memory/consolidator.py
- fundev/memory/extractor.py
- fundev/memory/store.py
- fundev/metrics/pipeline_metrics.py
- fundev/operational_harness.py
- fundev/orchestrator/context_compact.py
- fundev/orchestrator/contracts.py
- fundev/orchestrator/engine.py
- fundev/orchestrator/governance.py
- fundev/orchestrator/knowledge.py
- fundev/orchestrator/overseer.py
- fundev/orchestrator/phase_runtime.py
- fundev/orchestrator/plan_executor.py
- fundev/orchestrator/standards_context.py
- fundev/orchestrator/telemetry.py
- fundev/parking_lot.py
- fundev/pipeline_cost.py
- fundev/project_version.py
- fundev/proof_pack.py
- fundev/release_observation.py
- fundev/release_readiness.py
- fundev/review_state.py
- fundev/reviewers/architecture_drift.py
- fundev/reviewers/mechanical_sweep.py
- fundev/reviewers/quality_advisor.py
- fundev/reviewers/spec_compliance.py
- fundev/reviewers/ui_review_evidence.py
- fundev/reviewers/uiux_compliance.py
- fundev/reviewers/validation_rules.py
- fundev/runtime_evidence.py
- fundev/session/brief.py
- fundev/session_checkpoint.py
- fundev/shadow_ledger_lifecycle.py
- fundev/specs/consistency_checker.py
- fundev/specs/manager.py
- fundev/specs/models.py
- fundev/specs/traceability.py
- fundev/stage_policy.py
- fundev/state_store.py
- fundev/update_runtime.py
- fundev/update_windows.py
- fundev/utils/structured_logging.py
- fundev/web/api.py
- fundev/webhooks.py
- fundev/workflow_contract.py
- fundev/workflow_guard.py
- fundev/workflow_harness.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- requirements.lock
- scripts/check_cloud_tests.py
- scripts/check_normalization.py
- scripts/check_release_artifacts.py
- tests/integration/test_web_api.py
- tests/support/run_safe_baseline.py
- tests/support/run_verification_replays.py
- tests/tools/shadow_comparison.py
- tests/unit/test_ci_test_routing.py
- tests/unit/test_evidence_contract.py
- tests/unit/test_fork_update.py
- tests/unit/test_install_recovery.py
- tests/unit/test_plan_executor.py
- tests/unit/test_public_release_docs.py
- tests/unit/test_reference_integration_guards.py
- tests/unit/test_release_version.py
- tests/unit/test_shadow_validation.py
- tests/unit/test_spec_manager_enhanced.py
- tests/unit/test_stage_policy.py
- tests/unit/test_version_naming.py
- uv.lock

## 验证与未验证

修复前 11 项定向回归中 10 项失败。云端首轮发现 Web 诊断测试仍要求缺少必需规则时通过，修订为检查两个具体路径并保留可选命令的排除断言。补充保护后加写的用户内容和损坏标记用例。Windows 仅运行安装、诊断、版本及相关专项，静态检查覆盖整个 Python 包。全量结果和 3.16 专项以对应提交的 GitHub 检查为准。真实用户项目未改动，未将预览解释器视作完整兼容证明。

## 决定与回退

分批提交安装修复、版本调整、标准库迁移和发布资料。旧解释器需要重新创建工具环境。回退可在备份项目规则和安装清单后重新安装上个兼容版本，不覆盖已发布制品。恢复旧分支前同步其实际需要的检查。
