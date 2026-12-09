# Fundev 3.0.0 重命名验证记录

## 第 1 阶段：包与 CLI

> 本文件是维护者批准的 W10 逐文件审计豁免之一。报告中的旧名只用于剩余项分类与最终零残留证明。

### 验证命令与结果

- `python -c "import fundev"`：通过，包可导入，阶段版本为 2.7.2。
- 源码 CLI `python -m fundev.cli --version` 与 `python -m fundev.cli version`：均输出 `fundev 2.7.2`。
- 隔离 wheel 与入口：fundev-2.7.2-py3-none-any.whl，SHA-256 fc6ff76e6210ce140e44ea6b378bd4b3c77298a1c56e2786f7cb8b259028344e；253 个包内 Python 文件；entry_points 仅 fundev；本地 distribution 仅 fundev，旧可执行文件不存在
- 完整单元测试：3940 passed, 2 skipped, 41 warnings（4679.67 秒；最终完整 tests/unit 运行）
- 全量测试：4532 passed, 3 skipped, 46 warnings（4884.10 秒；python scripts/run_isolated_pytest.py -q --timeout=120；退出码 0）
- 历史渲染器：`git mv` 相似度 100%，移动前后 SHA-256 均为 `d0b643c0607c6535b619a448594c4f761f0afca15a31c076ef7e89e19a6cea21`；历史哈希断言未改。
- `python scripts/check_normalization.py`：术语、版本、生成物均 0 命中。
- 当前生产包专项检查：`git grep -n -E 'super_dev|SuperDev' -- fundev/` 为 0 命中；剩余 `SUPER_DEV_*` 均为第 2 阶段环境变量与流程合约工作项。

直接在本机 HOME 运行 pytest 时，会话安全夹具发现真实 `C:\Users\admin\.dsh` 是连接点并阻止执行；未修改或绕过该目录。后续 pytest 均通过 `python scripts/run_isolated_pytest.py ...` 在临时 HOME 中运行。

第 1 阶段 wheel 验证环境使用了 `--system-site-packages`，不作为最终干净安装证明。第 4 阶段仍须在不继承系统包的新虚拟环境中重新构建、安装并执行 `init` / `status`。

### 替换与白名单跳过摘要

- 执行器修改 280 个代码/元数据文件；`super_dev` → `fundev` 1378 处，`SuperDev` → `Fundev` 341 处。
- 包目录 303 个 tracked 路径已移动；当前 index 中旧 `super_dev/` 路径为 0。
- 历史 fixture 整文件跳过 1 个；历史函数区间保留 6 行；第 3 阶段文件名保留 5 处。
- 精确 URL 区间保护 80 处；同一行 URL 外的当前产品名仍执行替换。
- `docs/releases/`、`.super-dev/changes/`、`CHANGELOG.md` 在本阶段diff中为 0；第 3 阶段脚本文件名和测试文件名仍保留，属于计划内后续项，不是白名单。

### 五种指定写法的剩余统计

| 旧值 | 出现次数 | 命中行 | 文件数 |
|---|---:|---:|---:|
| `super-dev` | 7714 | 6312 | 517 |
| `super_dev` | 1034 | 867 | 109 |
| `SUPER_DEV` | 277 | 271 | 117 |
| `Super Dev` | 1457 | 1414 | 353 |
| `superdev` | 137 | 135 | 70 |

大小写补漏扫描合计：718 个文件、8947 条命中行；8690 个非白名单出现次数已归入后续阶段，2131 个白名单出现次数逐文件列明理由。本报告自身按 W10 排除，不重复计入剩余统计。

### 按文件分组的剩余命中

状态说明：`P2` = 第 2 阶段配置/状态/环境变量/宿主/接口；`P3` = 第 3 阶段脚本/CI/文档/官网/生成证据；`P2/P3` = 同一文件含两类后续项。白名单文件按 W01–W10 给出理由。

| 文件 | 命中行 | 出现次数 | 白名单次数 | 待改次数 | 状态与理由 |
|---|---:|---:|---:|---:|---|
| `.agents/plugins/marketplace.json` | 4 | 4 | 0 | 4 | P2 |
| `.agents/skills/super-dev-seeai/SKILL.md` | 21 | 23 | 0 | 23 | P2 |
| `.agents/skills/super-dev/SKILL.md` | 48 | 59 | 0 | 59 | P2 |
| `.azure-pipelines.yml` | 5 | 5 | 0 | 5 | P3 |
| `.claude-plugin/marketplace.json` | 5 | 5 | 0 | 5 | P2 |
| `.claude/CLAUDE.md` | 30 | 51 | 0 | 51 | P2 |
| `.claude/README.md` | 27 | 27 | 0 | 27 | P2 |
| `.claude/agents/super-dev.md` | 16 | 23 | 0 | 23 | P2 |
| `.claude/commands/super-dev-seeai.md` | 6 | 6 | 0 | 6 | P2 |
| `.claude/commands/super-dev.md` | 18 | 33 | 0 | 33 | P2 |
| `.claude/launch.json` | 1 | 1 | 0 | 1 | P2 |
| `.claude/skills/super-dev/SKILL.md` | 52 | 70 | 0 | 70 | P2 |
| `.claude/workflows/pipeline-workflow.md` | 19 | 19 | 0 | 19 | P2 |
| `.claude/workflows/spec-driven-development.md` | 18 | 18 | 0 | 18 | P2 |
| `.clinerules/super-dev.md` | 13 | 24 | 0 | 24 | P2 |
| `.codex/AGENTS.md` | 14 | 21 | 0 | 21 | P2 |
| `.cursor/commands/super-dev-seeai.md` | 6 | 6 | 0 | 6 | P2 |
| `.cursor/commands/super-dev.md` | 17 | 30 | 0 | 30 | P2 |
| `.cursor/rules/super-dev.mdc` | 12 | 18 | 0 | 18 | P2 |
| `.cursor/workflows/spec-driven-development.md` | 28 | 28 | 0 | 28 | P2 |
| `.cursorrules` | 13 | 13 | 0 | 13 | P2 |
| `.dsh/skills/super-dev-seeai/SKILL.md` | 20 | 28 | 0 | 28 | P2 |
| `.dsh/skills/super-dev/SKILL.md` | 55 | 76 | 0 | 76 | P2 |
| `.env.deploy.example` | 1 | 1 | 0 | 1 | P2 |
| `.env.example` | 11 | 11 | 0 | 11 | P2 |
| `.github/CODEOWNERS` | 5 | 5 | 0 | 5 | P2 |
| `.github/copilot-instructions.md` | 11 | 17 | 0 | 17 | P2 |
| `.github/pull_request_template.md` | 1 | 1 | 0 | 1 | P2 |
| `.github/workflows/cd.yml` | 9 | 9 | 3 | 6 | P2/P3；部分 URL/区间为 W07 外部示例域名 |
| `.github/workflows/ci.yml` | 4 | 4 | 0 | 4 | P2/P3 |
| `.github/workflows/website-pages.yml` | 6 | 6 | 1 | 5 | P2/P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `.gitignore` | 23 | 23 | 0 | 23 | P2 |
| `.gitlab-ci.yml` | 10 | 12 | 2 | 10 | P3；部分 URL/区间为 W07 外部示例域名 |
| `.junie/AGENTS.md` | 12 | 20 | 0 | 20 | P2 |
| `.kilocode/rules/super-dev.md` | 12 | 20 | 0 | 20 | P2 |
| `.openclaw/commands/super-dev-seeai.md` | 7 | 8 | 0 | 8 | P2 |
| `.openclaw/commands/super-dev.md` | 33 | 38 | 0 | 38 | P2 |
| `.openclaw/rules/super-dev.md` | 24 | 38 | 0 | 38 | P2 |
| `.roo/commands/super-dev.md` | 17 | 23 | 0 | 23 | P2 |
| `.roo/rules/super-dev.md` | 12 | 20 | 0 | 20 | P2 |
| `.super-dev/AGENTS.md` | 11 | 12 | 0 | 12 | P2 |
| `.super-dev/BACKLOG-2.3.0.md` | 2 | 2 | 0 | 2 | P2 |
| `.super-dev/COMMAND_ROUTING.md` | 95 | 98 | 0 | 98 | P2 |
| `.super-dev/README.md` | 8 | 8 | 0 | 8 | P2 |
| `.super-dev/baselines/windows-test-foundation/baseline-summary.md` | 1 | 1 | 1 | 0 | 白名单：W07/W08 第一方仓库、Pages 或历史深链 URL |
| `.super-dev/baselines/windows-test-foundation/latest.json` | 1 | 1 | 1 | 0 | 白名单：W07/W08 第一方仓库、Pages 或历史深链 URL |
| `.super-dev/changes/adaptive-nine-stage-ledger/proposal.md` | 22 | 22 | 22 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md` | 6 | 6 | 6 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/adaptive-nine-stage-ledger/tasks.md` | 9 | 9 | 9 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/architecture-decoupling-foundation/proposal.md` | 5 | 5 | 5 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/architecture-decoupling-foundation/spec.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/adoption.md` | 122 | 128 | 128 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/closure-plan.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/minimal-rule-fixes.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/pilot-candidate-001.md` | 5 | 5 | 5 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/pilot-candidate-002.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/pilot-candidate-003.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/plan.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/proposal.md` | 9 | 11 | 11 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/review.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/specs/cli-project-scope/spec.md` | 4 | 4 | 4 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/specs/fresh-verification/spec.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/tasks.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/completion-verification/validation.md` | 13 | 37 | 37 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/contribution-output-encoding/adoption.md` | 4 | 4 | 4 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/contribution-output-encoding/validation.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/contribution-policy/adoption.md` | 6 | 7 | 7 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/contribution-policy/proposal.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/contribution-policy/validation.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/copy-consistency-2026-12-06/adoption.md` | 48 | 75 | 75 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/framework-maintenance-2026-09-12/adoption.md` | 76 | 78 | 78 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/framework-maintenance-2026-09-12/ledger.json` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/framework-maintenance-2026-09-12/plan.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/framework-maintenance-2026-09-12/validation.md` | 7 | 8 | 8 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/governance-remediation-2026-09/adoption.md` | 39 | 54 | 54 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/governance-remediation-2026-09/proposal.md` | 5 | 8 | 8 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/governance-remediation-2026-09/tasks.md` | 7 | 7 | 7 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/knowledge-expert-guidance/adoption.md` | 51 | 54 | 54 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/knowledge-expert-guidance/validation-eight-fixes.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/minimal-extension-platform/acceptance.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/minimal-extension-platform/plan.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/minimal-extension-platform/proposal.md` | 8 | 8 | 8 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/minimal-extension-platform/specs/minimal-extension-platform/spec.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/normalization-checks-2026-12-07/adoption.md` | 31 | 55 | 55 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/normalization-principle-2026-12-07/adoption.md` | 4 | 4 | 4 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/oil-tone-adoption-2026-11-22/adoption.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md` | 13 | 13 | 13 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/proof-pack-target-binding-2026-10-06/proposal.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/proof-pack-target-binding-2026-10-06/validation.md` | 2 | 5 | 5 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md` | 15 | 16 | 16 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/quality-scan-efficiency-2026-10-06/specs/source-inventory/spec.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md` | 11 | 15 | 15 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-2-5-0/adoption.md` | 22 | 25 | 25 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-2-5-0/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-2-7-0-doc-sync/adoption.md` | 5 | 5 | 5 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-2-7-0-preparation/adoption.md` | 20 | 23 | 23 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-boundary-validation/adoption.md` | 9 | 9 | 9 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-env-baseline/adoption.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-hardening-finalization/plan.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-hardening-finalization/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-hardening-finalization/specs/release-hardening-finalization/spec.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-platform-security/adoption.md` | 15 | 15 | 15 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-type-contracts/adoption.md` | 8 | 8 | 8 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/release-windows-readiness/adoption.md` | 12 | 12 | 12 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/adoption.md` | 53 | 66 | 66 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/change.yaml` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/checklist.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/ledger.json` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/plan.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/proposal.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/specs/super-dev-2-6-reliability/spec.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/tasks.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-2-6-reliability/validation.md` | 4 | 4 | 4 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-dsh-desktop/adoption.md` | 89 | 123 | 123 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-dsh-desktop/change.yaml` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-dsh-desktop/ledger.json` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-dsh-desktop/plan.md` | 3 | 6 | 6 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md` | 12 | 26 | 26 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-dsh-desktop/tasks.md` | 33 | 76 | 76 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-method-absorption/closure-validation.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-method-absorption/proposal.md` | 3 | 5 | 5 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-method-absorption/tasks.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/super-dev-method-absorption/validation.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md` | 12 | 12 | 12 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/target-knowledge-patches-2026-10-05/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/target-knowledge-patches-2026-10-05/validation.md` | 3 | 3 | 3 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/terminal-host-model-alignment/proposal.md` | 4 | 5 | 5 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/terminal-host-model-alignment/tasks.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/ui-review-evidence-boundary/adoption.md` | 43 | 45 | 45 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/ui-review-evidence-boundary/ledger.json` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/uma-harness-adoption-2026-11-26/adoption.md` | 41 | 48 | 48 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/umadev-latest-soft-content/adoption.md` | 14 | 16 | 16 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/umadev-latest-soft-content/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/umadev-latest-soft-content/validation.md` | 7 | 10 | 10 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/umadev-soft-content/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/umadev-soft-content/tasks.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/umadev-soft-content/validation.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md` | 119 | 144 | 144 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/v3-intelligence-upgrade/proposal.md` | 18 | 18 | 18 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/v3-intelligence-upgrade/tasks.md` | 19 | 19 | 19 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/windows-test-foundation/proposal.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/windows-test-foundation/specs/windows-test-foundation/spec.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md` | 17 | 19 | 19 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/workflow-reliability-regressions-2026-11-13/tasks.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/workflow-reliability-regressions-2026-11-13/validation.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md` | 19 | 19 | 19 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/workspace-consolidation-2026-11-28/plan.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/rules/custom_rules.yaml` | 1 | 1 | 0 | 1 | P2 |
| `AGENTS.md` | 83 | 128 | 0 | 128 | P2 |
| `CHANGELOG.md` | 57 | 67 | 67 | 0 | 白名单：W02 既有更新日志条目保留 |
| `CLAUDE.md` | 62 | 87 | 0 | 87 | P2 |
| `CODEBUDDY.md` | 17 | 34 | 0 | 34 | P2 |
| `CODEOWNERS` | 8 | 8 | 0 | 8 | P2 |
| `CONTRIBUTING.md` | 9 | 11 | 2 | 9 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `Dockerfile` | 9 | 14 | 0 | 14 | P3 |
| `Jenkinsfile` | 9 | 11 | 0 | 11 | P3 |
| `LICENSE` | 1 | 1 | 0 | 1 | P2 |
| `README.md` | 35 | 45 | 11 | 34 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `README_EN.md` | 36 | 46 | 11 | 35 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `artifacts-local/core-verification/environment.json` | 1 | 1 | 0 | 1 | P3 |
| `artifacts-local/core-verification/pytest-1.xml` | 1 | 5 | 0 | 5 | P3 |
| `artifacts-local/core-verification/pytest-2.xml` | 1 | 37 | 0 | 37 | P3 |
| `artifacts-local/core-verification/pytest-3.xml` | 10 | 27 | 3 | 24 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL、W08 外部测试 URL |
| `artifacts-local/core-verification/pytest-output-3.txt` | 10 | 10 | 0 | 10 | P3 |
| `artifacts-local/core-verification/result.json` | 15 | 15 | 0 | 15 | P3 |
| `artifacts-local/core-verification/user-surfaces-after.json` | 250 | 250 | 0 | 250 | P3 |
| `artifacts-local/core-verification/user-surfaces-before.json` | 250 | 250 | 0 | 250 | P3 |
| `backend/API_CONTRACT.md` | 10 | 12 | 0 | 12 | P2 |
| `backend/migrations/001_create_core.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/002_create_content.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/002_create_experience.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/002_create_profile.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/002_create_workflow.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/003_create_content.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/003_create_operation.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/003_create_workflow.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/migrations/004_create_analytics.sql` | 1 | 1 | 0 | 1 | P2 |
| `backend/package-lock.json` | 2 | 2 | 0 | 2 | P2 |
| `bitbucket-pipelines.yml` | 11 | 11 | 0 | 11 | P3 |
| `charts/01-架构全景脑图.html` | 4 | 4 | 0 | 4 | P3 |
| `charts/02-九段式流水线流程图.html` | 2 | 2 | 0 | 2 | P3 |
| `charts/03-专家角色雷达图.html` | 2 | 2 | 0 | 2 | P3 |
| `charts/04-质量保障体系图.html` | 2 | 2 | 0 | 2 | P3 |
| `charts/05-知识库矩阵图.html` | 3 | 3 | 0 | 3 | P3 |
| `charts/06-从0到1-vs-从1到N对比图.html` | 4 | 4 | 0 | 4 | P3 |
| `charts/07-多宿主兼容与交付证据图.html` | 4 | 4 | 0 | 4 | P3 |
| `docker-compose.yml` | 8 | 12 | 0 | 12 | P3 |
| `docs/CONTRIBUTION_POLICY.md` | 7 | 8 | 0 | 8 | P3 |
| `docs/FORK_UPDATES.md` | 7 | 8 | 0 | 8 | P3 |
| `docs/HOST_CAPABILITY_AUDIT.md` | 28 | 38 | 0 | 38 | P3 |
| `docs/HOST_INSTALL_SURFACES.md` | 17 | 30 | 0 | 30 | P3 |
| `docs/HOST_MATRIX.md` | 117 | 171 | 0 | 171 | P3 |
| `docs/HOST_RUNTIME_VALIDATION.md` | 4 | 4 | 0 | 4 | P3 |
| `docs/HOST_USAGE_GUIDE.md` | 142 | 185 | 0 | 185 | P3 |
| `docs/INSTALL_OPTIONS.md` | 35 | 45 | 8 | 37 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/INTEGRATION_GUIDE.md` | 41 | 78 | 0 | 78 | P3 |
| `docs/NORMALIZATION_PRINCIPLE.md` | 14 | 25 | 0 | 25 | P3 |
| `docs/PRODUCT_AUDIT.md` | 6 | 8 | 0 | 8 | P3 |
| `docs/PRODUCT_BLUEPRINT_2.4.0.md` | 19 | 19 | 0 | 19 | P3 |
| `docs/PUBLISHING.md` | 2 | 3 | 2 | 1 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/QUICKSTART.md` | 18 | 22 | 4 | 18 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/README.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/REFERENCE_SOURCES.md` | 21 | 34 | 0 | 34 | P3 |
| `docs/REFERENCE_UPDATES.md` | 7 | 11 | 0 | 11 | P3 |
| `docs/RELEASE_RUNBOOK.md` | 3 | 4 | 1 | 3 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/RENAME_MAP.md` | 66 | 97 | 97 | 0 | 白名单：W10 维护者批准的逐文件映射审计豁免 |
| `docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md` | 57 | 64 | 0 | 64 | P3 |
| `docs/UMADEV_SOFT_CONTENT_ADOPTION.md` | 10 | 13 | 0 | 13 | P3 |
| `docs/WORKFLOW_GUIDE.md` | 103 | 108 | 1 | 107 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/WORKFLOW_GUIDE_EN.md` | 96 | 102 | 0 | 102 | P3 |
| `docs/assets/architecture/en/module-topology.mmd` | 1 | 1 | 0 | 1 | P3 |
| `docs/assets/architecture/en/pipeline-12-phase.mmd` | 1 | 1 | 0 | 1 | P3 |
| `docs/assets/architecture/en/system-overview.mmd` | 2 | 2 | 0 | 2 | P3 |
| `docs/assets/architecture/module-topology.archify.json` | 31 | 32 | 1 | 31 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/assets/architecture/module-topology.html` | 23 | 113 | 54 | 59 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/assets/architecture/pipeline-12-phase.archify.json` | 1 | 1 | 0 | 1 | P3 |
| `docs/assets/architecture/pipeline-12-phase.html` | 3 | 3 | 0 | 3 | P3 |
| `docs/assets/architecture/system-overview.archify.json` | 24 | 24 | 1 | 23 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/assets/architecture/system-overview.html` | 23 | 85 | 36 | 49 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/references/.upstream_tracking.json` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/README.md` | 3 | 3 | 1 | 2 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `docs/references/decisions/ADR-DOC-001-to-008-standards-basis.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-001-umadev-soft-content-boundaries.md` | 5 | 7 | 0 | 7 | P3 |
| `docs/references/decisions/ADR-REF-002-superpowers-boundaries.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-003-bmad-method-boundaries.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-006-forge-disambiguation.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-012-grill-with-docs-absorption.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-013-skill-creator-identity-and-verification.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-014-oil-tone-adoption.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-015-uma-studio-harness-adoption.md` | 4 | 9 | 0 | 9 | P3 |
| `docs/references/reader_wiki/DOC-standards.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-001-umadev.md` | 2 | 2 | 0 | 2 | P3 |
| `docs/references/reader_wiki/REF-002-superpowers.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-006-forge.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-007-agent-skills.md` | 1 | 2 | 0 | 2 | P3 |
| `docs/references/reader_wiki/REF-008-gh-aw.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-015-uma-studio.md` | 2 | 2 | 0 | 2 | P3 |
| `docs/references/reader_wiki/methods/blind-forward-verification.md` | 4 | 4 | 0 | 4 | P3 |
| `docs/references/reader_wiki/methods/expert-persona-contracts.md` | 4 | 4 | 0 | 4 | P3 |
| `docs/references/reader_wiki/methods/forge-idea.md` | 5 | 5 | 0 | 5 | P3 |
| `docs/references/reader_wiki/methods/grill-with-docs.md` | 5 | 5 | 0 | 5 | P3 |
| `docs/references/reader_wiki/methods/natural-precise-writing.md` | 5 | 5 | 0 | 5 | P3 |
| `docs/references/reader_wiki/methods/systematic-debugging.md` | 4 | 4 | 0 | 4 | P3 |
| `docs/releases/2.2.0.md` | 5 | 5 | 5 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.3.0.md` | 39 | 40 | 40 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.3.1.md` | 12 | 13 | 13 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.3.2.md` | 4 | 4 | 4 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.3.3.md` | 11 | 17 | 17 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.3.4.md` | 1 | 1 | 1 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.3.7.md` | 10 | 13 | 13 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.4.0.md` | 23 | 24 | 24 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.5.0.md` | 7 | 10 | 10 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.5.1.md` | 3 | 4 | 4 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.6.0.md` | 8 | 11 | 11 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.7.0.md` | 9 | 14 | 14 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.7.1.md` | 10 | 13 | 13 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/releases/2.7.2.md` | 10 | 17 | 17 | 0 | 白名单：W01 历史发布说明，整文件保留 |
| `docs/reviews/knowledge-expert-guidance-2026-09-11.md` | 9 | 10 | 0 | 10 | P3 |
| `examples/todo-app/super-dev.yaml` | 2 | 2 | 0 | 2 | P2 |
| `frontend/src/App.tsx` | 1 | 1 | 0 | 1 | P2 |
| `fundev/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/_enforcement_bridge.py` | 1 | 2 | 0 | 2 | P2 |
| `fundev/agent_contract.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/analyzer/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/analyzer/baseline_audit.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/analyzer/detectors.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/analyzer/feature_checklist.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/analyzer/models.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/analyzer/product_audit.py` | 9 | 10 | 0 | 10 | P2 |
| `fundev/analyzer/regression_guard.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/artifact_utils.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/baseline_governance.py` | 8 | 8 | 0 | 8 | P2 |
| `fundev/branding.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/catalogs.py` | 44 | 56 | 0 | 56 | P2 |
| `fundev/change_ledger.py` | 5 | 5 | 0 | 5 | P2 |
| `fundev/cli.py` | 21 | 23 | 0 | 23 | P2 |
| `fundev/cli_analysis_mixin.py` | 32 | 36 | 0 | 36 | P2 |
| `fundev/cli_design_mixin.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/cli_extension_mixin.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/cli_governance_mixin.py` | 5 | 5 | 1 | 4 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `fundev/cli_host_commands_mixin.py` | 29 | 30 | 0 | 30 | P2 |
| `fundev/cli_host_discovery_mixin.py` | 45 | 55 | 0 | 55 | P2 |
| `fundev/cli_host_guidance_mixin.py` | 39 | 50 | 0 | 50 | P2 |
| `fundev/cli_integration_runtime_mixin.py` | 16 | 16 | 0 | 16 | P2 |
| `fundev/cli_parser_mixin.py` | 47 | 49 | 0 | 49 | P2 |
| `fundev/cli_pipeline_runtime_mixin.py` | 9 | 10 | 0 | 10 | P2 |
| `fundev/cli_release_quality_mixin.py` | 3 | 4 | 0 | 4 | P2 |
| `fundev/cli_spec_mixin.py` | 14 | 14 | 0 | 14 | P2 |
| `fundev/cli_workflow_runtime_mixin.py` | 42 | 59 | 0 | 59 | P2 |
| `fundev/config/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/config/manager.py` | 8 | 8 | 0 | 8 | P2 |
| `fundev/config/schema_validator.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/creators/__init__.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/creators/adr_generator.py` | 3 | 3 | 0 | 3 | P2/P3 |
| `fundev/creators/api_contract.py` | 2 | 2 | 0 | 2 | P2/P3 |
| `fundev/creators/component_scaffold.py` | 52 | 52 | 0 | 52 | P2/P3 |
| `fundev/creators/document_generator.py` | 3 | 3 | 0 | 3 | P2/P3 |
| `fundev/creators/frontend_builder.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/creators/frontend_framework_projects_mixin.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/creators/implementation_builder.py` | 13 | 13 | 0 | 13 | P2/P3 |
| `fundev/creators/implementation_project_templates_mixin.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/creators/prompt_generator.py` | 12 | 14 | 0 | 14 | P2/P3 |
| `fundev/creators/task_executor.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/delivery_facts.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/deployers/cicd.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/deployers/delivery.py` | 8 | 8 | 0 | 8 | P2/P3 |
| `fundev/deployers/migration.py` | 5 | 5 | 0 | 5 | P2/P3 |
| `fundev/deployers/rehearsal_runner.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `fundev/enforcement/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/enforcement/debt_verification.py` | 7 | 7 | 0 | 7 | P2 |
| `fundev/enforcement/edit_debt.py` | 6 | 6 | 0 | 6 | P2 |
| `fundev/enforcement/hook_runner.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/enforcement/host_hooks.py` | 14 | 14 | 0 | 14 | P2 |
| `fundev/enforcement/pre_code_gate.py` | 8 | 10 | 0 | 10 | P2 |
| `fundev/enforcement/validation.py` | 9 | 9 | 0 | 9 | P2 |
| `fundev/error_handler.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/evidence_contract.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/exceptions.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/experts/behavioral_prompts.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/experts/builtin/ARCHITECT.md` | 2 | 2 | 0 | 2 | P2 |
| `fundev/experts/builtin/PM.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/experts/builtin/RCA.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/experts/loader.py` | 7 | 7 | 0 | 7 | P2 |
| `fundev/experts/playbooks/product_playbook.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/experts/playbooks/ui_playbook.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/extensions/builtins/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/extensions/builtins/contract_probe.yaml` | 2 | 2 | 0 | 2 | P2 |
| `fundev/extensions/builtins/fresh_verification.yaml` | 3 | 3 | 0 | 3 | P2 |
| `fundev/extensions/evidence.py` | 22 | 22 | 0 | 22 | P2 |
| `fundev/extensions/executor.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/extensions/models.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/extensions/path_guard.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/extensions/pytest_receipt.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/extensions/repair_capsule.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/extensions/service.py` | 7 | 7 | 0 | 7 | P2 |
| `fundev/hooks/manager.py` | 9 | 9 | 0 | 9 | P2 |
| `fundev/hooks/models.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/host_adapters.py` | 126 | 169 | 0 | 169 | P2 |
| `fundev/host_diagnostics.py` | 11 | 13 | 0 | 13 | P2 |
| `fundev/host_entry_decisions.py` | 5 | 6 | 0 | 6 | P2 |
| `fundev/host_experience_profile.py` | 178 | 216 | 0 | 216 | P2 |
| `fundev/host_registry.py` | 51 | 127 | 0 | 127 | P2 |
| `fundev/host_runtime_probe.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/host_runtime_validation.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/host_session_resume.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/host_usage_profile.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/host_workflow_context.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/i18n.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/integrations/catalog_mixin.py` | 252 | 284 | 0 | 284 | P2 |
| `fundev/integrations/dsh_plugin_snapshot.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/integrations/dsh_primary_bridge.py` | 16 | 17 | 0 | 17 | P2 |
| `fundev/integrations/dsh_primary_bundle/README.md` | 7 | 9 | 0 | 9 | P2 |
| `fundev/integrations/dsh_primary_bundle/cordis.patch.yml` | 2 | 2 | 0 | 2 | P2 |
| `fundev/integrations/dsh_primary_bundle/index.js` | 12 | 14 | 0 | 14 | P2 |
| `fundev/integrations/dsh_primary_bundle/package.json` | 2 | 2 | 0 | 2 | P2 |
| `fundev/integrations/install_manifest.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/integrations/managed_content.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/integrations/manager.py` | 242 | 287 | 0 | 287 | P2 |
| `fundev/integrations/manager_content_mixin.py` | 266 | 367 | 8 | 359 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `fundev/knowledge_evolution.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/memory/consolidator.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/metrics/pipeline_metrics.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/migrate.py` | 10 | 10 | 0 | 10 | P2 |
| `fundev/orchestrator/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/orchestrator/context_compact.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/orchestrator/engine.py` | 8 | 8 | 0 | 8 | P2 |
| `fundev/orchestrator/experts.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/orchestrator/governance.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/orchestrator/knowledge.py` | 7 | 7 | 0 | 7 | P2 |
| `fundev/orchestrator/knowledge_pusher.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/orchestrator/overseer.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/orchestrator/plan_executor.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/orchestrator/quality.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/parking_lot.py` | 7 | 7 | 0 | 7 | P2 |
| `fundev/pipeline_cost.py` | 5 | 5 | 0 | 5 | P2 |
| `fundev/policy/manager.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/proof_pack.py` | 15 | 15 | 0 | 15 | P2 |
| `fundev/release_channel.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/release_readiness.py` | 17 | 18 | 0 | 18 | P2 |
| `fundev/reminders.py` | 13 | 13 | 0 | 13 | P2 |
| `fundev/review_state.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/reviewers/architecture_drift.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/fresh_verification_evidence.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/mechanical_sweep.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/reviewers/quality_advisor.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/quality_gate.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/quality_gate_evidence_mixin.py` | 12 | 12 | 0 | 12 | P2 |
| `fundev/reviewers/redteam.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/reviewers/review_agents.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/reviewers/rules/code_quality_rules.yaml` | 2 | 2 | 0 | 2 | P2 |
| `fundev/reviewers/rules/default_rules.yaml` | 4 | 4 | 0 | 4 | P2 |
| `fundev/reviewers/rules/redteam_extended_rules.yaml` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/rules/redteam_rules.yaml` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/source_inventory.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/spec_compliance.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/reviewers/test_integrity.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/ui_review.py` | 7 | 7 | 0 | 7 | P2 |
| `fundev/reviewers/ui_review_evidence.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/reviewers/ui_review_execution_mixin.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/uiux_compliance.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/reviewers/validation_rules.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/session/brief.py` | 6 | 6 | 0 | 6 | P2 |
| `fundev/session_checkpoint.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/shadow_ledger_lifecycle.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/shadow_ledger_store.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/skills/__init__.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/skills/manager.py` | 47 | 53 | 0 | 53 | P2 |
| `fundev/skills/skill_template.py` | 114 | 141 | 0 | 141 | P2 |
| `fundev/specs/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/specs/consistency_checker.py` | 9 | 9 | 0 | 9 | P2 |
| `fundev/specs/generator.py` | 13 | 14 | 0 | 14 | P2 |
| `fundev/specs/manager.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/specs/traceability.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/specs/validator.py` | 12 | 12 | 0 | 12 | P2 |
| `fundev/state_store.py` | 12 | 12 | 0 | 12 | P2 |
| `fundev/templates/architecture_template_v1.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/templates/manifest.yaml` | 4 | 4 | 0 | 4 | P2 |
| `fundev/templates/prd_template_v1.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/templates/ui-review-evidence.md` | 4 | 4 | 0 | 4 | P2 |
| `fundev/templates/uiux_template_v1.md` | 1 | 1 | 0 | 1 | P2 |
| `fundev/terminal.py` | 3 | 3 | 0 | 3 | P2 |
| `fundev/ui_contract_governance.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/update_hosts.py` | 4 | 6 | 0 | 6 | P2 |
| `fundev/utils/structured_logging.py` | 6 | 7 | 0 | 7 | P2 |
| `fundev/version_check.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/web/api.py` | 31 | 32 | 0 | 32 | P2 |
| `fundev/web/api_host_support.py` | 53 | 66 | 0 | 66 | P2 |
| `fundev/web/frontend/dist/index.html` | 35 | 40 | 0 | 40 | P2 |
| `fundev/web/rate_limit.py` | 5 | 5 | 0 | 5 | P2 |
| `fundev/webhooks.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/work_item_identity.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/work_mode.py` | 1 | 1 | 0 | 1 | P2 |
| `fundev/workflow_contract.py` | 2 | 2 | 0 | 2 | P2 |
| `fundev/workflow_harness.py` | 4 | 4 | 0 | 4 | P2 |
| `fundev/workflow_state.py` | 33 | 44 | 0 | 44 | P2 |
| `install.sh` | 20 | 25 | 1 | 24 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `k8s/configmap.yaml` | 1 | 1 | 0 | 1 | P2/P3 |
| `k8s/deployment.yaml` | 8 | 8 | 0 | 8 | P2/P3 |
| `k8s/ingress.yaml` | 5 | 5 | 0 | 5 | P2/P3 |
| `k8s/secret.yaml` | 2 | 2 | 0 | 2 | P2/P3 |
| `k8s/service.yaml` | 3 | 3 | 0 | 3 | P2/P3 |
| `knowledge/00-governance/governance-capabilities.md` | 42 | 46 | 0 | 46 | P3 |
| `knowledge/00-governance/maintenance-policy.md` | 3 | 3 | 0 | 3 | P3 |
| `knowledge/00-governance/review-checklist.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/api/01-standards/rest-api-design-guide.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/architecture/01-standards/microservices-patterns-complete.md` | 2 | 2 | 0 | 2 | P3 |
| `knowledge/architecture/adr-template-and-examples.md` | 3 | 5 | 0 | 5 | P3 |
| `knowledge/backend/01-standards/django-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/blockchain/01-standards/blockchain-basics.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/blockchain/01-standards/smart-contract-development.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/data-engineering/01-standards/airflow-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/data-engineering/01-standards/kafka-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/data-engineering/02-playbooks/spark-etl-playbook.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/data/01-standards/elasticsearch-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/data/01-standards/postgresql-complete.md` | 2 | 2 | 0 | 2 | P3 |
| `knowledge/data/01-standards/redis-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/database/02-playbooks/postgresql-optimization-quick.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/database/02-playbooks/postgresql-performance-optimization.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/design/ui-full-lifecycle-cross-platform-playbook.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/elasticsearch-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/git-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/golang-complete.md` | 2 | 2 | 0 | 2 | P3 |
| `knowledge/development/01-standards/graphql-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/javascript-typescript-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/jest-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/linux-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/mongodb-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/oauth2-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/performance-optimization-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/playwright-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/postgresql-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/pytest-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/python-async-programming.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/python-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/python-decorators-complete.md` | 2 | 2 | 0 | 2 | P3 |
| `knowledge/development/01-standards/redis-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/rest-api-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/rust-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/development/01-standards/web-security-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/devops/01-standards/cicd-pipeline-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/devops/01-standards/github-actions-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/devops/01-standards/kubernetes-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/devops/02-playbooks/docker-compose-playbook.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/devops/02-playbooks/docker-production-playbook.md` | 2 | 2 | 0 | 2 | P3 |
| `knowledge/edge-iot/01-standards/edge-iot-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/frontend/01-standards/react-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/frontend/01-standards/react-hooks-complete-guide.md` | 2 | 2 | 0 | 2 | P3 |
| `knowledge/frontend/01-standards/vue-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/frontend/01-standards/vue3-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/frontend/02-playbooks/performance-optimization-playbook.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/industries/ecommerce/ecommerce-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/industries/education/education-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/industries/fintech/fintech-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/industries/gaming/gaming-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/industries/healthcare/healthcare-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/low-code/01-standards/low-code-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/operations/01-standards/prometheus-monitoring-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/product/product-discovery-and-prd-deep-dive.md` | 6 | 7 | 0 | 7 | P3 |
| `knowledge/quantum/01-standards/quantum-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/security/01-standards/container-runtime-security.md` | 3 | 5 | 0 | 5 | P3 |
| `knowledge/security/01-standards/owasp-top10-complete.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/security/01-standards/web-security-checklist.md` | 1 | 1 | 0 | 1 | P3 |
| `knowledge/testing/01-standards/unit-testing-best-practices.md` | 1 | 1 | 0 | 1 | P3 |
| `plugins/super-dev-claude/.claude-plugin/plugin.json` | 6 | 6 | 2 | 4 | P2；部分 URL/区间为 W06 上游仓库 URL |
| `plugins/super-dev-claude/README.md` | 9 | 11 | 0 | 11 | P2 |
| `plugins/super-dev-claude/skills/super-dev/SKILL.md` | 52 | 70 | 0 | 70 | P2 |
| `plugins/super-dev-codex/.codex-plugin/plugin.json` | 14 | 14 | 6 | 8 | P2；部分 URL/区间为 W06 上游仓库 URL |
| `plugins/super-dev-codex/README.md` | 12 | 12 | 0 | 12 | P2 |
| `plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md` | 21 | 23 | 0 | 23 | P2 |
| `plugins/super-dev-codex/skills/super-dev/SKILL.md` | 48 | 59 | 0 | 59 | P2 |
| `plugins/super-dev-dsh/README.md` | 7 | 14 | 0 | 14 | P2 |
| `plugins/super-dev-dsh/cordis.patch.yml` | 2 | 2 | 0 | 2 | P2 |
| `plugins/super-dev-dsh/index.js` | 7 | 7 | 0 | 7 | P2 |
| `plugins/super-dev-dsh/package.json` | 2 | 2 | 0 | 2 | P2 |
| `plugins/super-dev-dsh/test/status.test.js` | 1 | 1 | 0 | 1 | P2 |
| `pyproject.toml` | 5 | 5 | 4 | 1 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `requirements.lock` | 1 | 1 | 0 | 1 | P3 |
| `scripts/README.md` | 2 | 2 | 0 | 2 | P2/P3 |
| `scripts/check_contribution_policy.py` | 3 | 3 | 0 | 3 | P2/P3 |
| `scripts/check_delivery_ready.py` | 5 | 6 | 0 | 6 | P2/P3 |
| `scripts/check_host_compatibility.py` | 4 | 4 | 0 | 4 | P2/P3 |
| `scripts/check_normalization.py` | 11 | 11 | 0 | 11 | P2/P3 |
| `scripts/check_reference_updates.py` | 3 | 3 | 0 | 3 | P2/P3 |
| `scripts/delivery_smoke_browser.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `scripts/knowledge_graph_builder.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `scripts/knowledge_scorer.py` | 2 | 2 | 0 | 2 | P2/P3 |
| `scripts/release.sh` | 5 | 7 | 3 | 4 | P2/P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `scripts/run_isolated_pytest.py` | 1 | 1 | 0 | 1 | P2/P3 |
| `scripts/sync_super_dev_skills.py` | 14 | 18 | 0 | 18 | P2/P3 |
| `scripts/validate-superdev.sh` | 4 | 4 | 0 | 4 | P2/P3 |
| `super-dev-website/app/changelog/page.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/app/docs/page.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/app/en/changelog/page.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/app/en/docs/page.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/app/en/page.tsx` | 2 | 2 | 0 | 2 | P3 |
| `super-dev-website/app/en/showcase/page.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/app/icon.svg` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/app/layout.tsx` | 10 | 10 | 0 | 10 | P3 |
| `super-dev-website/app/showcase/page.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/components/layout/Footer.tsx` | 17 | 17 | 14 | 3 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/layout/Nav.tsx` | 5 | 5 | 0 | 5 | P3 |
| `super-dev-website/components/pages/ChangelogPageContent.tsx` | 49 | 76 | 76 | 0 | 白名单：W03 官网历史发布条目保留、W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/pages/DocsPageContent.tsx` | 95 | 160 | 6 | 154 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/pages/ShowcasePageContent.tsx` | 10 | 14 | 1 | 13 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/sections/BottomCta.tsx` | 13 | 22 | 4 | 18 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/sections/CodeDemoSection.tsx` | 16 | 18 | 2 | 16 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/sections/FaqSection.tsx` | 12 | 14 | 0 | 14 | P3 |
| `super-dev-website/components/sections/HeroSection.tsx` | 7 | 12 | 1 | 11 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/components/sections/HostCompatSection.tsx` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/components/sections/UseCasesSection.tsx` | 5 | 5 | 0 | 5 | P3 |
| `super-dev-website/components/sections/ValuePropsSection.tsx` | 6 | 6 | 0 | 6 | P3 |
| `super-dev-website/lib/constants.ts` | 47 | 61 | 2 | 59 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/lib/github.ts` | 3 | 3 | 2 | 1 | P3；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/lib/site-locale.ts` | 3 | 3 | 2 | 1 | P3；部分 URL/区间为 W07 远端 Pages 位置派生常量、W07/W08 第一方仓库、Pages 或历史深链 URL |
| `super-dev-website/next.config.mjs` | 1 | 1 | 1 | 0 | 白名单：W07 远端 Pages 位置派生常量 |
| `super-dev-website/package-lock.json` | 2 | 2 | 0 | 2 | P3 |
| `super-dev-website/package.json` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/public/apple-icon.svg` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/public/favicon.svg` | 1 | 1 | 0 | 1 | P3 |
| `super-dev-website/public/super-dev-icon.svg` | 1 | 1 | 0 | 1 | P3 |
| `super-dev.yaml` | 3 | 3 | 0 | 3 | P2 |
| `templates/.cursorrules.template` | 5 | 5 | 0 | 5 | P2 |
| `templates/.windsurfrules.template` | 13 | 14 | 1 | 13 | P2；部分 URL/区间为 W06 上游仓库 URL |
| `templates/README.md` | 9 | 9 | 2 | 7 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `tests/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/benchmark.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/conftest.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/e2e/test_full_flow.py` | 7 | 7 | 0 | 7 | P2 |
| `tests/e2e/test_smoke.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/extensions/conftest.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/extensions/helpers.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/extensions/test_cli.py` | 26 | 26 | 0 | 26 | P2 |
| `tests/extensions/test_config.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/extensions/test_evidence.py` | 12 | 13 | 0 | 13 | P2 |
| `tests/extensions/test_fresh_verification_service.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/extensions/test_path_guard.py` | 10 | 10 | 0 | 10 | P2 |
| `tests/extensions/test_service.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/extensions/test_verification_diagnostics.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/extensions/test_verification_replay_contract.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/extensions/test_verification_replay_runner.py` | 6 | 6 | 0 | 6 | P2 |
| `tests/fixtures/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/fixtures/frozen_skill_template.py` | 3 | 3 | 3 | 0 | 白名单：W05 历史渲染器或测试专用历史包解析桥 |
| `tests/fixtures/historical_imports.py` | 6 | 6 | 6 | 0 | 白名单：W05 历史渲染器或测试专用历史包解析桥 |
| `tests/integration/dsh_native_scope.mjs` | 27 | 27 | 0 | 27 | P2 |
| `tests/integration/test_cli.py` | 283 | 292 | 0 | 292 | P2 |
| `tests/integration/test_quality_scan_entrypoints.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/integration/test_web_api.py` | 183 | 191 | 0 | 191 | P2 |
| `tests/integration/test_web_api_proof_pack_target_binding.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/integration/test_web_api_write_boundaries.py` | 9 | 9 | 0 | 9 | P2 |
| `tests/integration/test_workflow_gate_unified.py` | 6 | 6 | 0 | 6 | P2 |
| `tests/integration/test_workflow_reliability_boundaries.py` | 11 | 11 | 0 | 11 | P2 |
| `tests/support/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/support/release_ready_inputs.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/support/run_safe_baseline.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/support/run_update_acceptance.py` | 5 | 5 | 1 | 4 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `tests/support/run_verification_replays.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/support/ui_evidence_inputs.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/support/workflow_reliability.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_analyzer.py` | 10 | 10 | 0 | 10 | P2 |
| `tests/unit/test_api_contract.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_artifact_utils.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_catalogs.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_change_ledger.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_check_reference_updates.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_cicd_generator.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_cli_host_report_renderers.py` | 26 | 30 | 0 | 30 | P2 |
| `tests/unit/test_cli_resume.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/unit/test_compliance_evidence_identity.py` | 6 | 6 | 0 | 6 | P2 |
| `tests/unit/test_component_scaffold.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_config.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/unit/test_config_manager_enhanced.py` | 24 | 24 | 0 | 24 | P2 |
| `tests/unit/test_confirmation_atomicity.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_consistency_checker.py` | 11 | 11 | 0 | 11 | P2 |
| `tests/unit/test_contribution_policy.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_delivery_browser_smoke.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_delivery_enhanced.py` | 10 | 10 | 0 | 10 | P2 |
| `tests/unit/test_delivery_packager.py` | 7 | 7 | 0 | 7 | P2 |
| `tests/unit/test_document_generator_enhanced.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_dsh_integration.py` | 73 | 90 | 0 | 90 | P2 |
| `tests/unit/test_dsh_native_scope.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_dsh_plugin_snapshot.py` | 11 | 12 | 0 | 12 | P2 |
| `tests/unit/test_dsh_primary_bridge.py` | 11 | 12 | 0 | 12 | P2 |
| `tests/unit/test_dsh_progress_transactions.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_dsh_review_cli.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_dsh_shared_save_archive.py` | 9 | 9 | 0 | 9 | P2 |
| `tests/unit/test_dsh_spec_documents.py` | 9 | 9 | 0 | 9 | P2 |
| `tests/unit/test_edit_debt_verification.py` | 9 | 9 | 0 | 9 | P2 |
| `tests/unit/test_enforcement.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_expert_profile_v2.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_expert_service.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_find_available_port.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_fork_update.py` | 7 | 7 | 3 | 4 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL、W08 外部测试 URL |
| `tests/unit/test_hook_manager.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_host_adaptation_contract.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_host_adapters.py` | 9 | 9 | 0 | 9 | P2 |
| `tests/unit/test_host_compat_gate_script.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_host_diagnostics.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_host_entry_decisions.py` | 25 | 28 | 0 | 28 | P2 |
| `tests/unit/test_host_experience_profile.py` | 45 | 45 | 0 | 45 | P2 |
| `tests/unit/test_host_registry.py` | 5 | 6 | 0 | 6 | P2 |
| `tests/unit/test_host_runtime_governance.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_host_runtime_probe.py` | 11 | 11 | 0 | 11 | P2 |
| `tests/unit/test_implementation_builder.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_install_ui.py` | 14 | 16 | 0 | 16 | P2 |
| `tests/unit/test_integration_manager.py` | 247 | 250 | 0 | 250 | P2 |
| `tests/unit/test_integration_manager_enhanced.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_js_quality_cache.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_knowledge_evolution.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_method_absorption.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/unit/test_migrate.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/unit/test_migration_generator.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_minimal_rule_fixes.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/unit/test_new_module_edges.py` | 12 | 12 | 0 | 12 | P2 |
| `tests/unit/test_new_modules.py` | 8 | 8 | 0 | 8 | P2 |
| `tests/unit/test_normalization_checker.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/unit/test_offline_version_notifications.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_overseer.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_parking_lot.py` | 32 | 32 | 0 | 32 | P2 |
| `tests/unit/test_pipeline_cost.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_pipeline_quality_threshold.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_pipeline_state_retirement.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_plan_executor.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_product_audit.py` | 30 | 44 | 0 | 44 | P2 |
| `tests/unit/test_prompt_generator.py` | 8 | 8 | 0 | 8 | P2 |
| `tests/unit/test_prompt_guidance_scope.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_prompt_knowledge_binding.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/unit/test_proof_pack_enhanced.py` | 14 | 14 | 0 | 14 | P2 |
| `tests/unit/test_quality_advisor.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_quality_gate.py` | 22 | 22 | 0 | 22 | P2 |
| `tests/unit/test_redteam_enhanced.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/unit/test_reference_integration_regressions.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/unit/test_release_minimal_regressions.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/unit/test_release_observation.py` | 4 | 4 | 2 | 2 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `tests/unit/test_release_readiness.py` | 14 | 17 | 0 | 17 | P2 |
| `tests/unit/test_release_readiness_enhanced.py` | 7 | 7 | 0 | 7 | P2 |
| `tests/unit/test_release_readiness_evidence_dimensions.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_release_readiness_target_binding.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_release_script_routing.py` | 8 | 9 | 1 | 8 | P2；部分 URL/区间为 W07/W08 第一方仓库、Pages 或历史深链 URL |
| `tests/unit/test_release_version.py` | 5 | 6 | 0 | 6 | P2 |
| `tests/unit/test_s04_final_boundaries.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_safe_baseline_runner.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_scope_declaration.py` | 5 | 5 | 0 | 5 | P2 |
| `tests/unit/test_session_brief_paths.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_shadow_ledger_lifecycle.py` | 8 | 8 | 0 | 8 | P2 |
| `tests/unit/test_shadow_ledger_store.py` | 8 | 8 | 0 | 8 | P2 |
| `tests/unit/test_shadow_validation.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_skill_manager.py` | 26 | 31 | 0 | 31 | P2 |
| `tests/unit/test_skill_manager_enhanced.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_skill_version_comparison.py` | 1 | 2 | 0 | 2 | P2 |
| `tests/unit/test_source_inventory.py` | 7 | 7 | 0 | 7 | P2 |
| `tests/unit/test_spec_gate_unified.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_spec_manager.py` | 6 | 6 | 0 | 6 | P2 |
| `tests/unit/test_spec_manager_enhanced.py` | 8 | 8 | 0 | 8 | P2 |
| `tests/unit/test_state_store.py` | 14 | 16 | 0 | 16 | P2 |
| `tests/unit/test_super_dev_skill_contracts.py` | 12 | 14 | 0 | 14 | P2 |
| `tests/unit/test_task_executor.py` | 4 | 4 | 0 | 4 | P2 |
| `tests/unit/test_terminal.py` | 6 | 6 | 0 | 6 | P2 |
| `tests/unit/test_traceability.py` | 7 | 8 | 0 | 8 | P2 |
| `tests/unit/test_ui_intelligence.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_ui_quality_scope_routing.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_ui_review_evidence.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_ui_review_scope.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_uma_harness_adoption.py` | 13 | 13 | 0 | 13 | P2 |
| `tests/unit/test_uma_integration_regressions.py` | 21 | 21 | 0 | 21 | P2 |
| `tests/unit/test_umadev_latest_soft_content.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_upstream_method_absorption.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_user_directories.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_user_surface_snapshot.py` | 2 | 2 | 0 | 2 | P2 |
| `tests/unit/test_validation_rules.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_work_item_identity.py` | 11 | 11 | 0 | 11 | P2 |
| `tests/unit/test_work_mode.py` | 3 | 4 | 0 | 4 | P2 |
| `tests/unit/test_workflow.py` | 1 | 1 | 0 | 1 | P2 |
| `tests/unit/test_workflow_guard_active_change.py` | 3 | 3 | 0 | 3 | P2 |
| `tests/unit/test_workflow_reliability_regressions.py` | 10 | 10 | 0 | 10 | P2 |
| `tests/unit/test_workflow_state.py` | 46 | 54 | 0 | 54 | P2 |
| `tools/__init__.py` | 1 | 1 | 0 | 1 | P2 |
| `tools/shadow_comparison.py` | 1 | 1 | 0 | 1 | P2 |
| `uv.lock` | 1 | 1 | 0 | 1 | P3 |

### 白名单使用汇总

| 理由 | 纯白名单命中行计数 |
|---|---:|
| W01 历史发布说明，整文件保留 | 152 |
| W02 既有更新日志条目保留 | 57 |
| W03 官网历史发布条目保留 | 48 |
| W04 历史 change 回执与目录名保留 | 1209 |
| W05 历史渲染器或测试专用历史包解析桥 | 9 |
| W06 上游仓库 URL | 8 |
| W06 上游仓库 URL（同一文件仍有待改项） | 1 |
| W07 外部示例域名 | 5 |
| W07 远端 Pages 位置派生常量 | 2 |
| W07/W08 第一方仓库、Pages 或历史深链 URL | 69 |
| W07/W08 第一方仓库、Pages 或历史深链 URL（同一文件仍有待改项） | 79 |
| W08 外部测试 URL | 1 |
| W08 外部测试 URL（同一文件仍有待改项） | 1 |
| W10 维护者批准的逐文件映射审计豁免 | 66 |

### 旧名路径

- 旧 `super_dev/` 包路径：0。
- W04 历史 change 路径：164，全部原样保留。
- 其他旧名路径：124，均为第 2/3 阶段计划内配置、宿主、插件、官网、脚本、文档或测试路径；本报告不把它们列为白名单。

本阶段剩余非白名单文本和路径均为后续阶段的明确工作项。本报告不声称第 2–4 阶段或最终零残留已完成。

## 第 2 阶段：配置、状态、环境变量与宿主

> 上一节的命中统计是第 1 阶段完成时的快照。本节记录第 2 阶段当前工作树；报告自身按 W10 排除，不重复计数。

### 实施范围

- 41 个 tracked 文件路径完成移动：当前配置 2 个、非历史状态 9 个、宿主文件 18 个、插件文件 12 个。`.super-dev/changes/**` 的 164 个 tracked 路径未移动、未改写。
- 当前配置只认 `fundev.yaml`，当前状态只认 `.fundev/`，环境变量与流程合约只认 `FUNDEV_*`；没有旧名回退或双读。
- Skill、宿主触发词、Agent/Command 文件、插件目录与清单、DSH 包和工具注册名均切换为 Fundev。
- 删除旧产品 Skill 别名和清理路径。通用宿主兼容与非产品名版本迁移保留；内置 Skill 分派优先识别 `fundev`，避免与包目录同名冲突，默认只写主 Skill 路径，不新增兼容镜像。
- Web API 请求头、浏览器存储键、证据格式值和模板占位符同步切换；官网当前宿主首句和 `fundev:github-stars` 缓存键与后端一致，通用官网品牌仍属第 3 阶段，第一方仓库 URL 保持不变。
- 通用 2.6 托管面保留原哈希，并从冻结生成器的 Fundev 归一化输出为 28 个表面追加 62 个内容哈希条目。历史渲染夹具原始字节和断言哈希未改。
- 回放合同复制为当前 `tests/fixtures/replay-scenarios.yaml`，历史 change 中的原合同保持不变；当前回放执行器不再读取历史状态目录。
- 扩展来源锁同步当前 YAML 清单摘要，Python 源摘要不变；`uv.lock` 通过 `uv lock --offline` 更新第一方包记录。

### 验证命令与结果

- 隔离临时项目真实执行 `python -m fundev.cli init phase2-smoke -f next -b node`：退出码 0；仅生成 `fundev.yaml`、`.fundev/` 和 `output/`，未生成旧配置或旧状态目录。随后 `status` 退出码 0。
- 新增负向测试证明旧配置、旧状态、旧环境变量前缀和旧内置 Skill 名不会被读取、创建或清理。
- 关键 Skill 与托管内容回归：122 项通过；随后冻结字节与归一化等价比较 5 项通过，Windsurf 用户修改保护 3 项通过。
- 首轮全量失败的扩展、编辑债务、发布、Kimi、Windsurf、官网镜像和完整性测试均已分组重跑；最后剩余回放与锁文件 11 项、合同路径 1 项也分别通过。
- `node --test plugins/fundev-dsh/test/status.test.js`：5 项通过。
- `node --check tests/integration/dsh_native_scope.mjs`：语法检查通过。该脚本运行需要显式隔离 DSH runtime，本轮未执行其运行时场景。
- 浏览器实际打开官网：`sessionStorage` 键仅包含 `fundev:github-stars`；宿主列表使用 Fundev 首句，GitHub 演示 URL 保持原仓库地址；浏览器控制台与服务端错误均为 0。预览后已停止服务。
- `python scripts/sync_super_dev_skills.py`：`FUNDEV_SKILLS_IN_SYNC=yes`。
- `python scripts/check_normalization.py`：术语、版本、生成物均 0 命中。
- `uv lock --check`：通过。
- 手工编辑文件的 Black 检查、相关文件 Ruff 检查、`compileall` 与 `git diff --check`：通过。
- 当前隔离测试 wheel：`fundev-2.7.2-py3-none-any.whl`，SHA-256 `b54b7770ba9af600c30c075032bb9896fcd73065e0301b1e930478b8f3f46f2f`；已安装到临时验证环境，隔离子进程不会加载第 1 阶段 wheel。
- 全量 pytest：4538 passed, 3 skipped, 46 warnings（4554.02 秒；`python scripts/run_isolated_pytest.py -q --timeout=120`；退出码 0）。

### 当前旧名扫描

五种指定写法如下；不同写法可能在同一行重叠，不能直接相加。

| 旧值 | 出现次数 | 命中行 | 文件数 |
|---|---:|---:|---:|
| `super-dev` | 3035 | 2380 | 206 |
| `super_dev` | 986 | 819 | 101 |
| `SUPER_DEV` | 66 | 62 | 33 |
| `Super Dev` | 454 | 431 | 166 |
| `superdev` | 80 | 78 | 63 |

大小写补漏扫描为 349 个文件、3694 条命中行。按精确区间分类：

- 第 3 阶段待改：2461 个出现次数，属于普通文档、知识库、官网通用品牌、部署/CI、生成证据，以及明确保留到第 3 阶段移动的文件名。
- 白名单：2192 个出现次数。W01=186、W02=67、W03=75、W04=1482、W05=45、W06=12、W07/W08=228、W10=97。
- 当前第 2 阶段额外残留：0；意外旧名 tracked 路径：0。
- 旧名 tracked 路径共 247 个：164 个为 W04 历史 change，另外 83 个均为第 3 阶段明确路径项。

### 本地状态与未验证边界

- 忽略规则改名后，维护者本机既有、此前被忽略的 `.super-dev/` 未跟踪状态重新出现在 `git status` 中。这些文件没有修改、删除或纳入提交；Git tracked 扫描不包含它们。
- 归一性与测试完整性检查只豁免非当前本地状态和归档 change，不豁免普通未跟踪源码；对应合成测试已加入。
- `npm ci` 按锁文件安装官网依赖后报告 25 个依赖漏洞（12 moderate、11 high、2 critical）。未运行 `npm audit fix`，避免在重命名任务中升级依赖。
- 第 3 阶段文档/官网/脚本/CI、第 4 阶段 3.0.0、真正干净的新虚拟环境安装、全量 lint/format、14 项 CI 与最终零残留仍未完成。

## 第 3 阶段：脚本、CI、文档与官网

> 本节记录第 3 阶段当前工作树。第 1、2 节保留各阶段完成时的快照；本报告自身按 W10 排除，不重复计数。

### 实施范围

- 通过 8 组明确 `git mv` 操作消除 83 个非历史旧名 tracked 路径：维护脚本 2 个、文档计划 1 个、测试文件 1 个、文档图片 2 个、官网目录内 77 个文件；官网图标在目录移动后再单独改名。最终旧名 tracked 路径仅剩 164 个 W04 历史 change。
- 映射执行器在 195 个当前文本文件中完成 1755 处替换，保护 87 个 URL/外部名称区间。没有使用全库 sed，没有改写历史发布、历史 change、历史渲染夹具或四个 W10 审计文档。
- `scripts/sync_fundev_skills.py`、`scripts/validate-fundev.sh`、CI、容器和部署配置同步为 Fundev；GitHub 仓库 slug、Pages URL、`repoName`、`SITE_BASE_PATH` 和外部示例域名保持原值。复核中恢复了一处被误改的 Pages 注释，实际 `basePath=/super-dev` 不变。
- README、当前 docs、knowledge、charts、示例与官网品牌、命令、SEO、OG/Twitter 和 npm 根包记录均切换到 Fundev。官网 lockfile 由 npm 更新，第三方依赖名称和版本未机械替换。
- 新增 `docs/MIGRATION_3.0.md`，说明无兼容层、本机配置/状态手工迁移、本仓库历史 change 保留、环境变量/API 请求头/宿主集成迁移及验证方式；3.0.0 安装命令明确标“待发布”，无可点击 3.0.0 安装或 Release 链接。
- 按 P3-19 删除 `artifacts-local/core-verification/` 下 11 个过期本地生成文件。原快照包含旧代码和一次失败结果，未通过文本替换伪造成当前通过证据。
- 三张架构图从更新后的 Archify JSON 重新生成；源证据 revision 更新为已包含 Fundev 包路径的第 2 阶段提交。工作流图按诊断紧凑节点宽度，节点和关系语义不变。生成 HTML 的模板行尾通过精确 `.gitattributes` 路径规则保留，避免手改生成字节破坏 provenance。
- `docs/assets/fundev-logo.png` 和 `docs/assets/fundev-community-qr.jpg` 已重制并实际看图。ZXing 本地解码验证原图/新图均为 2 个二维码且 payload 完全一致，未输出 payload 内容。
- 旧演示视频经 6 个时间点抽帧确认含旧品牌和本机个人信息，已替换为无个人信息的 Fundev 终端式演示；新 H.264 视频为 1114×720、20 秒，编码后帧已实际查看。

### 验证命令与结果

- 定向 Python 回归：98 项通过（180.22 秒），覆盖 Skill 合同、归一性、贡献检查、发布脚本、宿主兼容、基线入口、浏览器交付和 JS 质量缓存。
- 官网 `npm ci`：按锁文件安装 392 个包；`npm run build`、`npm run lint`、`npm run type-check` 全部通过，静态生成 12 个页面。
- 官网实际浏览器验收：桌面和 375×812 移动端均无横向溢出；标题、description、OG 文案、Logo 和 Fundev 命令正确，非 URL 可见旧名为 0，可点击 3.0.0 链接为 0，`sessionStorage` 仅使用 `fundev:github-stars`；控制台无错误。预览服务已停止。
- 三张架构图均由 Archify `validate`、`deliver`、严格 `check` 通过；自带 `browser-check` 因本机 Chrome DevTools read pipe 在检查前断开而未完成，不能记为 Archify 全门禁通过。另用宿主浏览器逐张实际打开并看图，标题为 Fundev，非 URL 旧名、横向溢出和控制台错误均为 0。临时静态服务已停止，机器相关 delivery receipt 移出仓库。
- `python scripts/check_normalization.py`：术语、版本、生成物均 0 命中。
- `python scripts/sync_fundev_skills.py`：`FUNDEV_SKILLS_IN_SYNC=yes`。
- 变更 Python 文件的 Ruff 和 Black 检查通过；3 个变更文件由 Black 格式化。`git diff --check` 通过。
- 当前隔离测试 wheel：`fundev-2.7.2-py3-none-any.whl`，SHA-256 `6eedb0c41746088b5b441895b76eeb0198601ca0d87faafd792c1e23ada39ead`；已重建并安装到临时验证环境。
- 全量 pytest：4538 passed、3 skipped、46 warnings，4557.62 秒（1:15:57），退出码 0。警告均为 `asyncio.iscoroutinefunction` 的既有弃用警告；本阶段未借此扩大修复范围。

### 当前旧名扫描

五种指定写法如下；不同写法可能在同一行重叠，不能直接相加。统计不包含本报告自身。

| 旧值 | 出现次数 | 命中行 | 文件数 |
|---|---:|---:|---:|
| `super-dev` | 1259 | 954 | 151 |
| `super_dev` | 751 | 681 | 66 |
| `SUPER_DEV` | 44 | 42 | 22 |
| `Super Dev` | 97 | 97 | 61 |
| `superdev` | 13 | 12 | 5 |

大小写补漏扫描为 173 个文件、1747 条命中行。按精确区间分类：

- 当前非白名单文本残留：0；意外旧名 tracked 路径：0。
- 白名单：2192 个出现次数。W01=186、W02=67、W03=75、W04=1482、W05=45、W06=12、W07/W08=186、W10=139。
- 旧名 tracked 路径共 164 个，全部为 W04 `.super-dev/changes/**`；其他 83 个旧名路径均已迁移。
- 新建迁移指南已显式纳入索引后再次扫描，未因 `git grep` 默认不含未跟踪文件而漏计。

### 未验证与后续边界

- 当前版本仍为 2.7.2；第 4 阶段统一升级 3.0.0，更新当前安装示例、CHANGELOG、3.0.0 待发布说明和对应 adoption。
- Archify 自带浏览器门禁仍受本机 Chrome DevTools 管道问题阻断；宿主浏览器渲染和实际看图已完成，但二者不混记为同一项通过。
- `npm ci` 仍报告 25 个依赖漏洞（12 moderate、11 high、2 critical）。未运行 `npm audit fix`，避免在重命名任务中升级依赖。
- 第 4 阶段真正干净的新虚拟环境安装、全量 Ruff/Black、贡献策略检查、14 项远端 CI 与最终发布前验收仍未完成。
- 未 push、未打标签、未建 Release、未合并或修改远端设置。
