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
| `.super-dev/changes/harness-adoption-2026-11-26/adoption.md` | 41 | 48 | 48 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-latest-soft-content/adoption.md` | 14 | 16 | 16 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-latest-soft-content/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-latest-soft-content/validation.md` | 7 | 10 | 10 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-soft-content/proposal.md` | 2 | 2 | 2 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-soft-content/tasks.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
| `.super-dev/changes/upstream-soft-content/validation.md` | 1 | 1 | 1 | 0 | 白名单：W04 历史 change 回执与目录名保留 |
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
| `docs/UPSTREAM_SOFT_CONTENT_ADOPTION.md` | 10 | 13 | 0 | 13 | P3 |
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
| `docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md` | 5 | 7 | 0 | 7 | P3 |
| `docs/references/decisions/ADR-REF-002-superpowers-boundaries.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-003-bmad-method-boundaries.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-006-forge-disambiguation.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-012-grill-with-docs-absorption.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-013-skill-creator-identity-and-verification.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-014-oil-tone-adoption.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/decisions/ADR-REF-X15-local-harness-harness-adoption.md` | 4 | 9 | 0 | 9 | P3 |
| `docs/references/reader_wiki/DOC-standards.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-X01-upstream.md` | 2 | 2 | 0 | 2 | P3 |
| `docs/references/reader_wiki/REF-002-superpowers.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-006-forge.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-007-agent-skills.md` | 1 | 2 | 0 | 2 | P3 |
| `docs/references/reader_wiki/REF-008-gh-aw.md` | 1 | 1 | 0 | 1 | P3 |
| `docs/references/reader_wiki/REF-X15-local-harness.md` | 2 | 2 | 0 | 2 | P3 |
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
| `tests/unit/test_harness_engineering_adoption.py` | 13 | 13 | 0 | 13 | P2 |
| `tests/unit/test_harness_integration_regressions.py` | 21 | 21 | 0 | 21 | P2 |
| `tests/unit/test_upstream_latest_soft_content.py` | 2 | 2 | 0 | 2 | P2 |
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
## 第 4 阶段：3.0.0 版本与最终本地验收

> 本节记录第 4 阶段最终本地工作树。第 1–3 节保留各阶段完成时的快照。本报告自身为避免递归自匹配，在原始扫描命令中显式排除；其余 W10 文件仍完整计数。

### 实施范围

- 主版本真源、当前 Skill 生成副本、Claude/Codex 插件清单、当前安装示例、官网终端输出和发行文案统一切换为 3.0.0。映射执行器仅处理 18 个明确文件中的 49 处当前值，没有全库替换 2.x 或第三方依赖版本。
- CHANGELOG 顶部新增 `## [3.0.0] - 待发布`；基线中从 `## [2.7.2]` 起的全部旧条目与当前文件逐字节比较一致。新增 `docs/releases/3.0.0.md` 待发布说明和 `.fundev/changes/fundev-3-0-rename/adoption.md`，官网中英更新日志新增 3.0.0 待发布条目。
- 当前 3.0.0 安装命令均明确标为待发布；没有可点击的 3.0.0 安装包、tag 或 GitHub Release 链接。README 仍明确最新已发布版本为 2.7.2，并保留其历史有效链接。
- 快速开始区分当前待发布安装与历史版本回滚，关闭 NRM-003 的重复命令问题。`docs/NORMALIZATION_PRINCIPLE.md` 只登记这次实际收敛，不扩大流程或质量要求。
- 发现 `include = ["fundev*"]` 会匹配 `fundev-website`，将包发现收窄为 `fundev` 与 `fundev.*`，新增反向回归。清理可再生旧 `egg-info` 元数据后重新构建，最终 sdist 不含官网、node_modules、本机状态、输出或证据目录。
- 全量 Black 初次报告 11 个 Python 生产文件需要格式化；扩展到 `tests/` 后又发现 12 个测试文件需要按同一项目 formatter 排版。仅用项目既有 Black 格式化这些明确文件，随后 Ruff 与 Black 对 `fundev/` 和 `tests/` 全量通过，没有借此修改业务逻辑。
- 官网实际运行修复了历史更新日志重复 React key 和长标识符移动端溢出问题：条目键改为版本加序号，长文本允许任意位置换行；历史文案不变。
- adoption 按基线 `eb9bd3e0adea21dd326dfdb3c50e72a5f9d45096` 的实际 no-renames diff 列出 1291 个逐文件路径；不包含维护者本机未跟踪的 `.super-dev/` 状态。

### 验证命令与结果

- 源码版本：`import fundev` 为 3.0.0；`python -m fundev.cli --version` 输出 `fundev 3.0.0`。
- 定向回归：首轮 98 项通过（67.86 秒）；新增包发现回归后，版本组 9 项通过（1.90 秒）。两组存在版本测试重叠，不相加伪装为独立总数。
- 第 4 阶段首轮全量 pytest 为 1 失败、4538 通过、3 跳过；唯一失败是 `tests/e2e/test_full_flow.py::test_version_flag` 仍断言旧的 2.x 版本。改为精确断言 `fundev 3.0.0` 后，该用例定向回归 1 项通过（2.11 秒）；12 个格式化测试文件与该用例的合并定向回归为 682 项通过、2 项跳过（2266.78 秒）。随后重新运行最终全量。
- 最终全量 pytest：4539 项通过、3 项跳过、46 个警告，耗时 4844.07 秒（1:20:44），退出码 0。测试前后 `fundev/`、`tests/`、`pyproject.toml` 与 `uv.lock` 补丁输入摘要均为 SHA-256 `e715ea3464f91caa57631d383450ae2dda94436140c9f54ca8ac641f50058a20`，运行期间未发生变化。
- 全量 Ruff：`ruff check fundev/ tests/` 通过。全量 Black：最终 `fundev/` 与 `tests/` 共 474 个文件均无需再格式化。
- 官网：`npm ci` 安装 392 个包；最终 `npm run build`、`npm run lint`、`npm run type-check` 全部通过，静态生成 12 个页面。
- 官网实际浏览器：首页、文档、更新日志和英文更新日志均显示 3.0.0 待发布；当前条目非 URL 旧名为 0，可点击的 3.0.0 安装或 Release 链接为 0。桌面及 375×812 移动视口横向溢出均为 0；新页面加载后控制台错误为 0，`sessionStorage` 仅见 `fundev:github-stars`。
- 开发服务器 Watchpack 对 Windows 系统文件 `E:\DumpStack.log.tmp`、`E:\System Volume Information`、`E:\pagefile.sys` 报 `EINVAL`；这是监听器的系统文件访问警告，未与浏览器控制台通过混记。预览服务已停止。
- 最终 wheel：`fundev-3.0.0-py3-none-any.whl`，309 个文件，SHA-256 `742d0d78000594efe82376c653a7f7c6eb499cd39b8336f052a2f70e3332b719`。
- 最终 sdist：`fundev-3.0.0.tar.gz`，314 个文件，SHA-256 `b042bdc773d9d034c26b59dedab31d6ac5a823abb594003310f03740395a0d79`；严格内容扫描无官网或本地目录。
- 干净安装：新的 Python 3.13.12 虚拟环境明确 `include-system-site-packages = false`。安装最终 wheel 后，`fundev --version` 输出 `fundev 3.0.0`；旧 distribution、旧 console entry point 和旧可执行文件均为 0。
- 干净环境真实执行 `fundev init demo` 与 `fundev status`：退出码均为 0。只生成 `fundev.yaml`、`.fundev/` 和正常 bootstrap 输出，没有生成旧配置或旧状态路径。
- `python scripts/check_normalization.py`：术语、版本、生成物均 0 命中。
- `python scripts/sync_fundev_skills.py`：`FUNDEV_SKILLS_IN_SYNC=yes`。
- `python scripts/check_contribution_policy.py --base origin/main`：通过（`PASS`）；基线为 `eb9bd3e0adea21dd326dfdb3c50e72a5f9d45096`。
- `git diff --check`、暂存补丁检查与 `uv lock --check`：通过。

### 最终原始旧名扫描

扫描命令同时覆盖文件内容与 tracked 路径。为避免本报告引用旧名后递归扫描自身，唯一排除的是本报告 `docs/RENAME_VERIFICATION.md`；其他所有 tracked 文件、当前暂存的新发布说明和 adoption 均包含。未使用整行 URL 豁免。

```bash
git -c core.quotePath=false grep -I -i -n -E 'super[-_ ]?dev|superdev' -- . ':(exclude)docs/RENAME_VERIFICATION.md'
```

五种指定写法如下；不同写法可能在同一行重叠，不能直接相加。

| 旧值 | 出现次数 | 命中行 | 文件数 |
|---|---:|---:|---:|
| `super-dev` | 1383 | 1074 | 153 |
| `super_dev` | 1052 | 982 | 64 |
| `SUPER_DEV` | 45 | 43 | 23 |
| `Super Dev` | 96 | 96 | 61 |
| `superdev` | 15 | 14 | 6 |

大小写补漏扫描为 175 个文件、2174 条命中行：

- **扣除精确白名单后的非白名单文本残留：0。意外旧名 tracked 路径：0。**
- 白名单共 2619 个出现次数：W01=187、W02=66、W03=75、W04=1482、W05=45、W06=12、W07/W08=181、W10=571。
- 旧名 tracked 路径共 164 个，全部为 W04 `.super-dev/changes/**`；历史路径 164 个，其他旧名路径为 0。
- W01 只覆盖既有发布说明与新增 3.0.0 当前发布事实；W02 从当前 CHANGELOG 第 19 行的旧 2.7.2 条目开始，不豁免顶部 3.0.0 区域。
- W03 只覆盖官网数据中 2.6.0 及更早版本块，共 526 行；3.0.0 当前块与渲染代码不豁免。
- W05 仅限三个明确历史夹具文件；W06/W07/W08 仅遮蔽精确外部名称、URL 字符区间和登记的 Pages 派生常量。
- W10 仅限维护者批准的四个文件；生产代码、配置键、环境变量、CLI 和 Skill 不使用 W10。

完整原始输出如下；它没有经过白名单遮蔽：

````text
.fundev/BACKLOG-2.3.0.md:34:- [x] 仓库地址修正 (shangyankeji/super-dev)
.fundev/baselines/windows-test-foundation/baseline-summary.md:23:- 运行地址：<https://github.com/mixyoung/super-dev/actions/runs/32745564644>。
.fundev/baselines/windows-test-foundation/latest.json:29:    "url": "https://github.com/mixyoung/super-dev/actions/runs/32745564644",
.fundev/changes/fundev-3-0-rename/adoption.md:3:> 本记录绑定基线 `eb9bd3e0adea21dd326dfdb3c50e72a5f9d45096` 与当前工作分支。范围由 `git diff --name-only --no-renames` 的实际逐文件结果生成，不包含维护者本机未跟踪的 `.super-dev/` 状态。
.fundev/changes/fundev-3-0-rename/adoption.md:29:- .agents/skills/super-dev-seeai/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:30:- .agents/skills/super-dev/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:36:- .claude/agents/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:39:- .claude/commands/super-dev-seeai.md
.fundev/changes/fundev-3-0-rename/adoption.md:40:- .claude/commands/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:43:- .claude/skills/super-dev/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:47:- .clinerules/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:51:- .cursor/commands/super-dev-seeai.md
.fundev/changes/fundev-3-0-rename/adoption.md:52:- .cursor/commands/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:54:- .cursor/rules/super-dev.mdc
.fundev/changes/fundev-3-0-rename/adoption.md:59:- .dsh/skills/super-dev-seeai/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:60:- .dsh/skills/super-dev/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:84:- .kilocode/rules/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:87:- .openclaw/commands/super-dev-seeai.md
.fundev/changes/fundev-3-0-rename/adoption.md:88:- .openclaw/commands/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:90:- .openclaw/rules/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:92:- .roo/commands/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:94:- .roo/rules/super-dev.md
.fundev/changes/fundev-3-0-rename/adoption.md:95:- .super-dev/AGENTS.md
.fundev/changes/fundev-3-0-rename/adoption.md:96:- .super-dev/BACKLOG-2.3.0.md
.fundev/changes/fundev-3-0-rename/adoption.md:97:- .super-dev/COMMAND_ROUTING.md
.fundev/changes/fundev-3-0-rename/adoption.md:98:- .super-dev/README.md
.fundev/changes/fundev-3-0-rename/adoption.md:99:- .super-dev/baselines/windows-test-foundation/baseline-summary.md
.fundev/changes/fundev-3-0-rename/adoption.md:100:- .super-dev/baselines/windows-test-foundation/failure-inventory.json
.fundev/changes/fundev-3-0-rename/adoption.md:101:- .super-dev/baselines/windows-test-foundation/latest.json
.fundev/changes/fundev-3-0-rename/adoption.md:102:- .super-dev/rules/custom_rules.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:103:- .super-dev/specs/.gitkeep
.fundev/changes/fundev-3-0-rename/adoption.md:168:- docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md
.fundev/changes/fundev-3-0-rename/adoption.md:189:- docs/assets/super-dev-logo.png
.fundev/changes/fundev-3-0-rename/adoption.md:190:- docs/assets/superdev-community-qr.jpg
.fundev/changes/fundev-3-0-rename/adoption.md:218:- examples/todo-app/super-dev.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:685:- plugins/super-dev-claude/.claude-plugin/plugin.json
.fundev/changes/fundev-3-0-rename/adoption.md:686:- plugins/super-dev-claude/README.md
.fundev/changes/fundev-3-0-rename/adoption.md:687:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:688:- plugins/super-dev-codex/.codex-plugin/plugin.json
.fundev/changes/fundev-3-0-rename/adoption.md:689:- plugins/super-dev-codex/README.md
.fundev/changes/fundev-3-0-rename/adoption.md:690:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:691:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.fundev/changes/fundev-3-0-rename/adoption.md:692:- plugins/super-dev-dsh/README.md
.fundev/changes/fundev-3-0-rename/adoption.md:693:- plugins/super-dev-dsh/cordis.patch.yml
.fundev/changes/fundev-3-0-rename/adoption.md:694:- plugins/super-dev-dsh/index.js
.fundev/changes/fundev-3-0-rename/adoption.md:695:- plugins/super-dev-dsh/package.json
.fundev/changes/fundev-3-0-rename/adoption.md:696:- plugins/super-dev-dsh/test/status.test.js
.fundev/changes/fundev-3-0-rename/adoption.md:716:- scripts/sync_super_dev_skills.py
.fundev/changes/fundev-3-0-rename/adoption.md:718:- scripts/validate-superdev.sh
.fundev/changes/fundev-3-0-rename/adoption.md:719:- super-dev-website/.eslintrc.json
.fundev/changes/fundev-3-0-rename/adoption.md:720:- super-dev-website/.gitignore
.fundev/changes/fundev-3-0-rename/adoption.md:721:- super-dev-website/app/changelog/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:722:- super-dev-website/app/docs/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:723:- super-dev-website/app/en/changelog/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:724:- super-dev-website/app/en/docs/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:725:- super-dev-website/app/en/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:726:- super-dev-website/app/en/showcase/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:727:- super-dev-website/app/icon.svg
.fundev/changes/fundev-3-0-rename/adoption.md:728:- super-dev-website/app/layout.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:729:- super-dev-website/app/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:730:- super-dev-website/app/showcase/page.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:731:- super-dev-website/components/layout/Footer.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:732:- super-dev-website/components/layout/Nav.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:733:- super-dev-website/components/pages/ChangelogPageContent.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:734:- super-dev-website/components/pages/DocsPageContent.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:735:- super-dev-website/components/pages/ShowcasePageContent.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:736:- super-dev-website/components/sections/BottomCta.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:737:- super-dev-website/components/sections/CodeDemoSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:738:- super-dev-website/components/sections/FaqSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:739:- super-dev-website/components/sections/HeroSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:740:- super-dev-website/components/sections/HostCompatSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:741:- super-dev-website/components/sections/HostMarquee.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:742:- super-dev-website/components/sections/PipelineSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:743:- super-dev-website/components/sections/SocialProofBand.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:744:- super-dev-website/components/sections/UseCasesSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:745:- super-dev-website/components/sections/ValuePropsSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:746:- super-dev-website/components/sections/WhoItsForSection.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:747:- super-dev-website/components/ui/Badge.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:748:- super-dev-website/components/ui/Button.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:749:- super-dev-website/components/ui/CodeBlock.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:750:- super-dev-website/components/ui/CopyCommand.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:751:- super-dev-website/components/ui/LocaleSwitch.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:752:- super-dev-website/components/ui/TerminalWindow.tsx
.fundev/changes/fundev-3-0-rename/adoption.md:753:- super-dev-website/lib/constants.ts
.fundev/changes/fundev-3-0-rename/adoption.md:754:- super-dev-website/lib/github.ts
.fundev/changes/fundev-3-0-rename/adoption.md:755:- super-dev-website/lib/site-locale.ts
.fundev/changes/fundev-3-0-rename/adoption.md:756:- super-dev-website/lib/useGithubStars.ts
.fundev/changes/fundev-3-0-rename/adoption.md:757:- super-dev-website/lib/utils.ts
.fundev/changes/fundev-3-0-rename/adoption.md:758:- super-dev-website/next-env.d.ts
.fundev/changes/fundev-3-0-rename/adoption.md:759:- super-dev-website/next.config.mjs
.fundev/changes/fundev-3-0-rename/adoption.md:760:- super-dev-website/package-lock.json
.fundev/changes/fundev-3-0-rename/adoption.md:761:- super-dev-website/package.json
.fundev/changes/fundev-3-0-rename/adoption.md:762:- super-dev-website/postcss.config.js
.fundev/changes/fundev-3-0-rename/adoption.md:763:- super-dev-website/public/.nojekyll
.fundev/changes/fundev-3-0-rename/adoption.md:764:- super-dev-website/public/apple-icon.svg
.fundev/changes/fundev-3-0-rename/adoption.md:765:- super-dev-website/public/demo.mp4
.fundev/changes/fundev-3-0-rename/adoption.md:766:- super-dev-website/public/favicon.svg
.fundev/changes/fundev-3-0-rename/adoption.md:767:- super-dev-website/public/hosts/antigravity.png
.fundev/changes/fundev-3-0-rename/adoption.md:768:- super-dev-website/public/hosts/claude-code.ico
.fundev/changes/fundev-3-0-rename/adoption.md:769:- super-dev-website/public/hosts/claude-code.png
.fundev/changes/fundev-3-0-rename/adoption.md:770:- super-dev-website/public/hosts/cline.png
.fundev/changes/fundev-3-0-rename/adoption.md:771:- super-dev-website/public/hosts/codebuddy.png
.fundev/changes/fundev-3-0-rename/adoption.md:772:- super-dev-website/public/hosts/codex-cli.png
.fundev/changes/fundev-3-0-rename/adoption.md:773:- super-dev-website/public/hosts/copilot-cli.png
.fundev/changes/fundev-3-0-rename/adoption.md:774:- super-dev-website/public/hosts/copilot.svg
.fundev/changes/fundev-3-0-rename/adoption.md:775:- super-dev-website/public/hosts/cursor.ico
.fundev/changes/fundev-3-0-rename/adoption.md:776:- super-dev-website/public/hosts/cursor.png
.fundev/changes/fundev-3-0-rename/adoption.md:777:- super-dev-website/public/hosts/deepseek-harness.png
.fundev/changes/fundev-3-0-rename/adoption.md:778:- super-dev-website/public/hosts/gemini-cli.png
.fundev/changes/fundev-3-0-rename/adoption.md:779:- super-dev-website/public/hosts/kilo-code.ico
.fundev/changes/fundev-3-0-rename/adoption.md:780:- super-dev-website/public/hosts/kilo-code.png
.fundev/changes/fundev-3-0-rename/adoption.md:781:- super-dev-website/public/hosts/kiro.ico
.fundev/changes/fundev-3-0-rename/adoption.md:782:- super-dev-website/public/hosts/kiro.png
.fundev/changes/fundev-3-0-rename/adoption.md:783:- super-dev-website/public/hosts/opencode.ico
.fundev/changes/fundev-3-0-rename/adoption.md:784:- super-dev-website/public/hosts/opencode.png
.fundev/changes/fundev-3-0-rename/adoption.md:785:- super-dev-website/public/hosts/qoder.png
.fundev/changes/fundev-3-0-rename/adoption.md:786:- super-dev-website/public/hosts/roo-code.ico
.fundev/changes/fundev-3-0-rename/adoption.md:787:- super-dev-website/public/hosts/roo-code.png
.fundev/changes/fundev-3-0-rename/adoption.md:788:- super-dev-website/public/hosts/trae.png
.fundev/changes/fundev-3-0-rename/adoption.md:789:- super-dev-website/public/hosts/windsurf.ico
.fundev/changes/fundev-3-0-rename/adoption.md:790:- super-dev-website/public/hosts/windsurf.png
.fundev/changes/fundev-3-0-rename/adoption.md:791:- super-dev-website/public/logo.png
.fundev/changes/fundev-3-0-rename/adoption.md:792:- super-dev-website/public/super-dev-icon.svg
.fundev/changes/fundev-3-0-rename/adoption.md:793:- super-dev-website/styles/globals.css
.fundev/changes/fundev-3-0-rename/adoption.md:794:- super-dev-website/tailwind.config.ts
.fundev/changes/fundev-3-0-rename/adoption.md:795:- super-dev-website/tsconfig.json
.fundev/changes/fundev-3-0-rename/adoption.md:796:- super-dev.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:797:- super_dev/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:798:- super_dev/_enforcement_bridge.py
.fundev/changes/fundev-3-0-rename/adoption.md:799:- super_dev/agent_contract.py
.fundev/changes/fundev-3-0-rename/adoption.md:800:- super_dev/analyzer/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:801:- super_dev/analyzer/analyzer.py
.fundev/changes/fundev-3-0-rename/adoption.md:802:- super_dev/analyzer/baseline_audit.py
.fundev/changes/fundev-3-0-rename/adoption.md:803:- super_dev/analyzer/dependency_graph.py
.fundev/changes/fundev-3-0-rename/adoption.md:804:- super_dev/analyzer/detectors.py
.fundev/changes/fundev-3-0-rename/adoption.md:805:- super_dev/analyzer/feature_checklist.py
.fundev/changes/fundev-3-0-rename/adoption.md:806:- super_dev/analyzer/impact.py
.fundev/changes/fundev-3-0-rename/adoption.md:807:- super_dev/analyzer/models.py
.fundev/changes/fundev-3-0-rename/adoption.md:808:- super_dev/analyzer/product_audit.py
.fundev/changes/fundev-3-0-rename/adoption.md:809:- super_dev/analyzer/regression_guard.py
.fundev/changes/fundev-3-0-rename/adoption.md:810:- super_dev/analyzer/repo_map.py
.fundev/changes/fundev-3-0-rename/adoption.md:811:- super_dev/artifact_utils.py
.fundev/changes/fundev-3-0-rename/adoption.md:812:- super_dev/atomic_io.py
.fundev/changes/fundev-3-0-rename/adoption.md:813:- super_dev/baseline_governance.py
.fundev/changes/fundev-3-0-rename/adoption.md:814:- super_dev/branding.py
.fundev/changes/fundev-3-0-rename/adoption.md:815:- super_dev/catalogs.py
.fundev/changes/fundev-3-0-rename/adoption.md:816:- super_dev/change_ledger.py
.fundev/changes/fundev-3-0-rename/adoption.md:817:- super_dev/cli.py
.fundev/changes/fundev-3-0-rename/adoption.md:818:- super_dev/cli_analysis_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:819:- super_dev/cli_deploy_runtime_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:820:- super_dev/cli_design_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:821:- super_dev/cli_extension_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:822:- super_dev/cli_governance_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:823:- super_dev/cli_host_commands_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:824:- super_dev/cli_host_discovery_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:825:- super_dev/cli_host_guidance_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:826:- super_dev/cli_host_ops_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:827:- super_dev/cli_host_report_renderers.py
.fundev/changes/fundev-3-0-rename/adoption.md:828:- super_dev/cli_integration_runtime_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:829:- super_dev/cli_parser_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:830:- super_dev/cli_pipeline_runtime_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:831:- super_dev/cli_release_quality_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:832:- super_dev/cli_spec_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:833:- super_dev/cli_workflow_runtime_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:834:- super_dev/completion.py
.fundev/changes/fundev-3-0-rename/adoption.md:835:- super_dev/compliance_governance.py
.fundev/changes/fundev-3-0-rename/adoption.md:836:- super_dev/config/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:837:- super_dev/config/manager.py
.fundev/changes/fundev-3-0-rename/adoption.md:838:- super_dev/config/schema_validator.py
.fundev/changes/fundev-3-0-rename/adoption.md:839:- super_dev/creators/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:840:- super_dev/creators/adr_generator.py
.fundev/changes/fundev-3-0-rename/adoption.md:841:- super_dev/creators/api_contract.py
.fundev/changes/fundev-3-0-rename/adoption.md:842:- super_dev/creators/compact_template.py
.fundev/changes/fundev-3-0-rename/adoption.md:843:- super_dev/creators/component_scaffold.py
.fundev/changes/fundev-3-0-rename/adoption.md:844:- super_dev/creators/creator.py
.fundev/changes/fundev-3-0-rename/adoption.md:845:- super_dev/creators/document_architecture_content_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:846:- super_dev/creators/document_delivery_content_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:847:- super_dev/creators/document_generator.py
.fundev/changes/fundev-3-0-rename/adoption.md:848:- super_dev/creators/document_generator_content_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:849:- super_dev/creators/document_product_content_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:850:- super_dev/creators/document_ui_content_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:851:- super_dev/creators/frontend_builder.py
.fundev/changes/fundev-3-0-rename/adoption.md:852:- super_dev/creators/frontend_framework_projects_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:853:- super_dev/creators/frontend_quality_config_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:854:- super_dev/creators/implementation_builder.py
.fundev/changes/fundev-3-0-rename/adoption.md:855:- super_dev/creators/implementation_project_templates_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:856:- super_dev/creators/nextjs_scaffold.py
.fundev/changes/fundev-3-0-rename/adoption.md:857:- super_dev/creators/prompt_generator.py
.fundev/changes/fundev-3-0-rename/adoption.md:858:- super_dev/creators/prompt_sections.py
.fundev/changes/fundev-3-0-rename/adoption.md:859:- super_dev/creators/prompt_templates.py
.fundev/changes/fundev-3-0-rename/adoption.md:860:- super_dev/creators/requirement_parser.py
.fundev/changes/fundev-3-0-rename/adoption.md:861:- super_dev/creators/spec_builder.py
.fundev/changes/fundev-3-0-rename/adoption.md:862:- super_dev/creators/task_executor.py
.fundev/changes/fundev-3-0-rename/adoption.md:863:- super_dev/data/design/chart_types.csv
.fundev/changes/fundev-3-0-rename/adoption.md:864:- super_dev/data/design/colors.csv
.fundev/changes/fundev-3-0-rename/adoption.md:865:- super_dev/data/design/landing_patterns.csv
.fundev/changes/fundev-3-0-rename/adoption.md:866:- super_dev/data/design/styles.csv
.fundev/changes/fundev-3-0-rename/adoption.md:867:- super_dev/data/design/tech_patterns.csv
.fundev/changes/fundev-3-0-rename/adoption.md:868:- super_dev/data/design/tech_performance.csv
.fundev/changes/fundev-3-0-rename/adoption.md:869:- super_dev/data/design/tech_practices.csv
.fundev/changes/fundev-3-0-rename/adoption.md:870:- super_dev/data/design/tech_stacks.csv
.fundev/changes/fundev-3-0-rename/adoption.md:871:- super_dev/data/design/typography.csv
.fundev/changes/fundev-3-0-rename/adoption.md:872:- super_dev/data/design/ux_guidelines.csv
.fundev/changes/fundev-3-0-rename/adoption.md:873:- super_dev/delivery_facts.py
.fundev/changes/fundev-3-0-rename/adoption.md:874:- super_dev/deployers/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:875:- super_dev/deployers/cicd.py
.fundev/changes/fundev-3-0-rename/adoption.md:876:- super_dev/deployers/delivery.py
.fundev/changes/fundev-3-0-rename/adoption.md:877:- super_dev/deployers/migration.py
.fundev/changes/fundev-3-0-rename/adoption.md:878:- super_dev/deployers/rehearsal.py
.fundev/changes/fundev-3-0-rename/adoption.md:879:- super_dev/deployers/rehearsal_runner.py
.fundev/changes/fundev-3-0-rename/adoption.md:880:- super_dev/design/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:881:- super_dev/design/aesthetics.py
.fundev/changes/fundev-3-0-rename/adoption.md:882:- super_dev/design/charts.py
.fundev/changes/fundev-3-0-rename/adoption.md:883:- super_dev/design/codegen.py
.fundev/changes/fundev-3-0-rename/adoption.md:884:- super_dev/design/engine.py
.fundev/changes/fundev-3-0-rename/adoption.md:885:- super_dev/design/generator.py
.fundev/changes/fundev-3-0-rename/adoption.md:886:- super_dev/design/landing.py
.fundev/changes/fundev-3-0-rename/adoption.md:887:- super_dev/design/tech_stack.py
.fundev/changes/fundev-3-0-rename/adoption.md:888:- super_dev/design/tokens.py
.fundev/changes/fundev-3-0-rename/adoption.md:889:- super_dev/design/ui_intelligence.py
.fundev/changes/fundev-3-0-rename/adoption.md:890:- super_dev/design/ui_intelligence_foundation_catalog.py
.fundev/changes/fundev-3-0-rename/adoption.md:891:- super_dev/design/ui_intelligence_models.py
.fundev/changes/fundev-3-0-rename/adoption.md:892:- super_dev/design/ui_intelligence_stack_catalog.py
.fundev/changes/fundev-3-0-rename/adoption.md:893:- super_dev/design/ux_guide.py
.fundev/changes/fundev-3-0-rename/adoption.md:894:- super_dev/enforcement/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:895:- super_dev/enforcement/debt_verification.py
.fundev/changes/fundev-3-0-rename/adoption.md:896:- super_dev/enforcement/edit_debt.py
.fundev/changes/fundev-3-0-rename/adoption.md:897:- super_dev/enforcement/hook_runner.py
.fundev/changes/fundev-3-0-rename/adoption.md:898:- super_dev/enforcement/host_hooks.py
.fundev/changes/fundev-3-0-rename/adoption.md:899:- super_dev/enforcement/pre_code_gate.py
.fundev/changes/fundev-3-0-rename/adoption.md:900:- super_dev/enforcement/validation.py
.fundev/changes/fundev-3-0-rename/adoption.md:901:- super_dev/error_handler.py
.fundev/changes/fundev-3-0-rename/adoption.md:902:- super_dev/evidence_contract.py
.fundev/changes/fundev-3-0-rename/adoption.md:903:- super_dev/evidence_identity.py
.fundev/changes/fundev-3-0-rename/adoption.md:904:- super_dev/exceptions.py
.fundev/changes/fundev-3-0-rename/adoption.md:905:- super_dev/expert_stage_governance.py
.fundev/changes/fundev-3-0-rename/adoption.md:906:- super_dev/experts/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:907:- super_dev/experts/behavioral_prompts.py
.fundev/changes/fundev-3-0-rename/adoption.md:908:- super_dev/experts/builtin/ARCHITECT.md
.fundev/changes/fundev-3-0-rename/adoption.md:909:- super_dev/experts/builtin/CODE.md
.fundev/changes/fundev-3-0-rename/adoption.md:910:- super_dev/experts/builtin/DBA.md
.fundev/changes/fundev-3-0-rename/adoption.md:911:- super_dev/experts/builtin/DEVOPS.md
.fundev/changes/fundev-3-0-rename/adoption.md:912:- super_dev/experts/builtin/PM.md
.fundev/changes/fundev-3-0-rename/adoption.md:913:- super_dev/experts/builtin/PRODUCT.md
.fundev/changes/fundev-3-0-rename/adoption.md:914:- super_dev/experts/builtin/QA.md
.fundev/changes/fundev-3-0-rename/adoption.md:915:- super_dev/experts/builtin/RCA.md
.fundev/changes/fundev-3-0-rename/adoption.md:916:- super_dev/experts/builtin/SECURITY.md
.fundev/changes/fundev-3-0-rename/adoption.md:917:- super_dev/experts/builtin/UI.md
.fundev/changes/fundev-3-0-rename/adoption.md:918:- super_dev/experts/builtin/UX.md
.fundev/changes/fundev-3-0-rename/adoption.md:919:- super_dev/experts/builtin/VERIFICATION.md
.fundev/changes/fundev-3-0-rename/adoption.md:920:- super_dev/experts/loader.py
.fundev/changes/fundev-3-0-rename/adoption.md:921:- super_dev/experts/playbooks/architect_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:922:- super_dev/experts/playbooks/code_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:923:- super_dev/experts/playbooks/dba_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:924:- super_dev/experts/playbooks/devops_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:925:- super_dev/experts/playbooks/pm_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:926:- super_dev/experts/playbooks/product_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:927:- super_dev/experts/playbooks/qa_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:928:- super_dev/experts/playbooks/rca_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:929:- super_dev/experts/playbooks/security_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:930:- super_dev/experts/playbooks/ui_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:931:- super_dev/experts/playbooks/ux_playbook.md
.fundev/changes/fundev-3-0-rename/adoption.md:932:- super_dev/experts/review_protocol.py
.fundev/changes/fundev-3-0-rename/adoption.md:933:- super_dev/experts/service.py
.fundev/changes/fundev-3-0-rename/adoption.md:934:- super_dev/experts/toolkit.py
.fundev/changes/fundev-3-0-rename/adoption.md:935:- super_dev/extensions/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:936:- super_dev/extensions/builtins/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:937:- super_dev/extensions/builtins/contract_probe.py
.fundev/changes/fundev-3-0-rename/adoption.md:938:- super_dev/extensions/builtins/contract_probe.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:939:- super_dev/extensions/builtins/fresh_verification.py
.fundev/changes/fundev-3-0-rename/adoption.md:940:- super_dev/extensions/builtins/fresh_verification.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:941:- super_dev/extensions/evidence.py
.fundev/changes/fundev-3-0-rename/adoption.md:942:- super_dev/extensions/executor.py
.fundev/changes/fundev-3-0-rename/adoption.md:943:- super_dev/extensions/manifest.py
.fundev/changes/fundev-3-0-rename/adoption.md:944:- super_dev/extensions/models.py
.fundev/changes/fundev-3-0-rename/adoption.md:945:- super_dev/extensions/ownership.py
.fundev/changes/fundev-3-0-rename/adoption.md:946:- super_dev/extensions/path_guard.py
.fundev/changes/fundev-3-0-rename/adoption.md:947:- super_dev/extensions/pytest_plan.py
.fundev/changes/fundev-3-0-rename/adoption.md:948:- super_dev/extensions/pytest_receipt.py
.fundev/changes/fundev-3-0-rename/adoption.md:949:- super_dev/extensions/repair_capsule.py
.fundev/changes/fundev-3-0-rename/adoption.md:950:- super_dev/extensions/service.py
.fundev/changes/fundev-3-0-rename/adoption.md:951:- super_dev/extensions/source_lock.py
.fundev/changes/fundev-3-0-rename/adoption.md:952:- super_dev/extensions/sources.lock.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:953:- super_dev/extensions/verification_metrics.py
.fundev/changes/fundev-3-0-rename/adoption.md:954:- super_dev/framework_harness.py
.fundev/changes/fundev-3-0-rename/adoption.md:955:- super_dev/frameworks.py
.fundev/changes/fundev-3-0-rename/adoption.md:956:- super_dev/harness_registry.py
.fundev/changes/fundev-3-0-rename/adoption.md:957:- super_dev/hook_harness.py
.fundev/changes/fundev-3-0-rename/adoption.md:958:- super_dev/hooks/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:959:- super_dev/hooks/manager.py
.fundev/changes/fundev-3-0-rename/adoption.md:960:- super_dev/hooks/models.py
.fundev/changes/fundev-3-0-rename/adoption.md:961:- super_dev/host_adaptation_contract.py
.fundev/changes/fundev-3-0-rename/adoption.md:962:- super_dev/host_adapters.py
.fundev/changes/fundev-3-0-rename/adoption.md:963:- super_dev/host_diagnostics.py
.fundev/changes/fundev-3-0-rename/adoption.md:964:- super_dev/host_entry_decisions.py
.fundev/changes/fundev-3-0-rename/adoption.md:965:- super_dev/host_experience_profile.py
.fundev/changes/fundev-3-0-rename/adoption.md:966:- super_dev/host_registry.py
.fundev/changes/fundev-3-0-rename/adoption.md:967:- super_dev/host_runtime_governance.py
.fundev/changes/fundev-3-0-rename/adoption.md:968:- super_dev/host_runtime_probe.py
.fundev/changes/fundev-3-0-rename/adoption.md:969:- super_dev/host_runtime_validation.py
.fundev/changes/fundev-3-0-rename/adoption.md:970:- super_dev/host_session_resume.py
.fundev/changes/fundev-3-0-rename/adoption.md:971:- super_dev/host_usage_profile.py
.fundev/changes/fundev-3-0-rename/adoption.md:972:- super_dev/host_workflow_context.py
.fundev/changes/fundev-3-0-rename/adoption.md:973:- super_dev/i18n.py
.fundev/changes/fundev-3-0-rename/adoption.md:974:- super_dev/integrations/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:975:- super_dev/integrations/catalog_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:976:- super_dev/integrations/dsh_plugin_snapshot.py
.fundev/changes/fundev-3-0-rename/adoption.md:977:- super_dev/integrations/dsh_primary_bridge.py
.fundev/changes/fundev-3-0-rename/adoption.md:978:- super_dev/integrations/dsh_primary_bundle/README.md
.fundev/changes/fundev-3-0-rename/adoption.md:979:- super_dev/integrations/dsh_primary_bundle/cordis.patch.yml
.fundev/changes/fundev-3-0-rename/adoption.md:980:- super_dev/integrations/dsh_primary_bundle/index.js
.fundev/changes/fundev-3-0-rename/adoption.md:981:- super_dev/integrations/dsh_primary_bundle/package.json
.fundev/changes/fundev-3-0-rename/adoption.md:982:- super_dev/integrations/install_manifest.py
.fundev/changes/fundev-3-0-rename/adoption.md:983:- super_dev/integrations/managed_content.py
.fundev/changes/fundev-3-0-rename/adoption.md:984:- super_dev/integrations/manager.py
.fundev/changes/fundev-3-0-rename/adoption.md:985:- super_dev/integrations/manager_content_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:986:- super_dev/integrations/models.py
.fundev/changes/fundev-3-0-rename/adoption.md:987:- super_dev/knowledge_evolution.py
.fundev/changes/fundev-3-0-rename/adoption.md:988:- super_dev/knowledge_tracker.py
.fundev/changes/fundev-3-0-rename/adoption.md:989:- super_dev/memory/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:990:- super_dev/memory/consolidator.py
.fundev/changes/fundev-3-0-rename/adoption.md:991:- super_dev/memory/extractor.py
.fundev/changes/fundev-3-0-rename/adoption.md:992:- super_dev/memory/store.py
.fundev/changes/fundev-3-0-rename/adoption.md:993:- super_dev/merge_safety.py
.fundev/changes/fundev-3-0-rename/adoption.md:994:- super_dev/metrics/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:995:- super_dev/metrics/pipeline_metrics.py
.fundev/changes/fundev-3-0-rename/adoption.md:996:- super_dev/migrate.py
.fundev/changes/fundev-3-0-rename/adoption.md:997:- super_dev/operational_harness.py
.fundev/changes/fundev-3-0-rename/adoption.md:998:- super_dev/orchestrator/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:999:- super_dev/orchestrator/context_compact.py
.fundev/changes/fundev-3-0-rename/adoption.md:1000:- super_dev/orchestrator/contracts.py
.fundev/changes/fundev-3-0-rename/adoption.md:1001:- super_dev/orchestrator/engine.py
.fundev/changes/fundev-3-0-rename/adoption.md:1002:- super_dev/orchestrator/experts.py
.fundev/changes/fundev-3-0-rename/adoption.md:1003:- super_dev/orchestrator/governance.py
.fundev/changes/fundev-3-0-rename/adoption.md:1004:- super_dev/orchestrator/knowledge.py
.fundev/changes/fundev-3-0-rename/adoption.md:1005:- super_dev/orchestrator/knowledge_pusher.py
.fundev/changes/fundev-3-0-rename/adoption.md:1006:- super_dev/orchestrator/overseer.py
.fundev/changes/fundev-3-0-rename/adoption.md:1007:- super_dev/orchestrator/plan_executor.py
.fundev/changes/fundev-3-0-rename/adoption.md:1008:- super_dev/orchestrator/quality.py
.fundev/changes/fundev-3-0-rename/adoption.md:1009:- super_dev/orchestrator/standards_context.py
.fundev/changes/fundev-3-0-rename/adoption.md:1010:- super_dev/orchestrator/telemetry.py
.fundev/changes/fundev-3-0-rename/adoption.md:1011:- super_dev/parking_lot.py
.fundev/changes/fundev-3-0-rename/adoption.md:1012:- super_dev/pipeline_cost.py
.fundev/changes/fundev-3-0-rename/adoption.md:1013:- super_dev/policy/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:1014:- super_dev/policy/manager.py
.fundev/changes/fundev-3-0-rename/adoption.md:1015:- super_dev/project_templates.py
.fundev/changes/fundev-3-0-rename/adoption.md:1016:- super_dev/proof_pack.py
.fundev/changes/fundev-3-0-rename/adoption.md:1017:- super_dev/protocols/output_schemas.py
.fundev/changes/fundev-3-0-rename/adoption.md:1018:- super_dev/release_channel.py
.fundev/changes/fundev-3-0-rename/adoption.md:1019:- super_dev/release_observation.py
.fundev/changes/fundev-3-0-rename/adoption.md:1020:- super_dev/release_readiness.py
.fundev/changes/fundev-3-0-rename/adoption.md:1021:- super_dev/reminders.py
.fundev/changes/fundev-3-0-rename/adoption.md:1022:- super_dev/review_state.py
.fundev/changes/fundev-3-0-rename/adoption.md:1023:- super_dev/reviewers/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:1024:- super_dev/reviewers/architecture_drift.py
.fundev/changes/fundev-3-0-rename/adoption.md:1025:- super_dev/reviewers/code_review.py
.fundev/changes/fundev-3-0-rename/adoption.md:1026:- super_dev/reviewers/external_reviews.py
.fundev/changes/fundev-3-0-rename/adoption.md:1027:- super_dev/reviewers/fresh_verification_evidence.py
.fundev/changes/fundev-3-0-rename/adoption.md:1028:- super_dev/reviewers/js_lexical.py
.fundev/changes/fundev-3-0-rename/adoption.md:1029:- super_dev/reviewers/mechanical_sweep.py
.fundev/changes/fundev-3-0-rename/adoption.md:1030:- super_dev/reviewers/quality_advisor.py
.fundev/changes/fundev-3-0-rename/adoption.md:1031:- super_dev/reviewers/quality_gate.py
.fundev/changes/fundev-3-0-rename/adoption.md:1032:- super_dev/reviewers/quality_gate_evidence_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:1033:- super_dev/reviewers/quality_gate_models.py
.fundev/changes/fundev-3-0-rename/adoption.md:1034:- super_dev/reviewers/redteam.py
.fundev/changes/fundev-3-0-rename/adoption.md:1035:- super_dev/reviewers/review_agents.py
.fundev/changes/fundev-3-0-rename/adoption.md:1036:- super_dev/reviewers/rules/code_quality_rules.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:1037:- super_dev/reviewers/rules/default_rules.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:1038:- super_dev/reviewers/rules/redteam_extended_rules.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:1039:- super_dev/reviewers/rules/redteam_rules.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:1040:- super_dev/reviewers/source_inventory.py
.fundev/changes/fundev-3-0-rename/adoption.md:1041:- super_dev/reviewers/spec_compliance.py
.fundev/changes/fundev-3-0-rename/adoption.md:1042:- super_dev/reviewers/test_integrity.py
.fundev/changes/fundev-3-0-rename/adoption.md:1043:- super_dev/reviewers/ui_review.py
.fundev/changes/fundev-3-0-rename/adoption.md:1044:- super_dev/reviewers/ui_review_evidence.py
.fundev/changes/fundev-3-0-rename/adoption.md:1045:- super_dev/reviewers/ui_review_execution_mixin.py
.fundev/changes/fundev-3-0-rename/adoption.md:1046:- super_dev/reviewers/ui_review_models.py
.fundev/changes/fundev-3-0-rename/adoption.md:1047:- super_dev/reviewers/ui_review_output.py
.fundev/changes/fundev-3-0-rename/adoption.md:1048:- super_dev/reviewers/ui_review_scope.py
.fundev/changes/fundev-3-0-rename/adoption.md:1049:- super_dev/reviewers/uiux_compliance.py
.fundev/changes/fundev-3-0-rename/adoption.md:1050:- super_dev/reviewers/validation_rules.py
.fundev/changes/fundev-3-0-rename/adoption.md:1051:- super_dev/runtime_evidence.py
.fundev/changes/fundev-3-0-rename/adoption.md:1052:- super_dev/scope_advisory.py
.fundev/changes/fundev-3-0-rename/adoption.md:1053:- super_dev/seeai_design_system.py
.fundev/changes/fundev-3-0-rename/adoption.md:1054:- super_dev/seeai_smoke_scenarios.py
.fundev/changes/fundev-3-0-rename/adoption.md:1055:- super_dev/session/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:1056:- super_dev/session/brief.py
.fundev/changes/fundev-3-0-rename/adoption.md:1057:- super_dev/session_checkpoint.py
.fundev/changes/fundev-3-0-rename/adoption.md:1058:- super_dev/shadow_ledger_lifecycle.py
.fundev/changes/fundev-3-0-rename/adoption.md:1059:- super_dev/shadow_ledger_store.py
.fundev/changes/fundev-3-0-rename/adoption.md:1060:- super_dev/skills/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:1061:- super_dev/skills/manager.py
.fundev/changes/fundev-3-0-rename/adoption.md:1062:- super_dev/skills/skill_template.py
.fundev/changes/fundev-3-0-rename/adoption.md:1063:- super_dev/specs/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:1064:- super_dev/specs/consistency_checker.py
.fundev/changes/fundev-3-0-rename/adoption.md:1065:- super_dev/specs/generator.py
.fundev/changes/fundev-3-0-rename/adoption.md:1066:- super_dev/specs/manager.py
.fundev/changes/fundev-3-0-rename/adoption.md:1067:- super_dev/specs/models.py
.fundev/changes/fundev-3-0-rename/adoption.md:1068:- super_dev/specs/traceability.py
.fundev/changes/fundev-3-0-rename/adoption.md:1069:- super_dev/specs/validator.py
.fundev/changes/fundev-3-0-rename/adoption.md:1070:- super_dev/stage_policy.py
.fundev/changes/fundev-3-0-rename/adoption.md:1071:- super_dev/stage_scope.py
.fundev/changes/fundev-3-0-rename/adoption.md:1072:- super_dev/state_store.py
.fundev/changes/fundev-3-0-rename/adoption.md:1073:- super_dev/templates/architecture_template_v1.md
.fundev/changes/fundev-3-0-rename/adoption.md:1074:- super_dev/templates/manifest.yaml
.fundev/changes/fundev-3-0-rename/adoption.md:1075:- super_dev/templates/prd_template_v1.md
.fundev/changes/fundev-3-0-rename/adoption.md:1076:- super_dev/templates/ui-review-evidence.md
.fundev/changes/fundev-3-0-rename/adoption.md:1077:- super_dev/templates/uiux_template_v1.md
.fundev/changes/fundev-3-0-rename/adoption.md:1078:- super_dev/terminal.py
.fundev/changes/fundev-3-0-rename/adoption.md:1079:- super_dev/ui_contract_governance.py
.fundev/changes/fundev-3-0-rename/adoption.md:1080:- super_dev/update_hosts.py
.fundev/changes/fundev-3-0-rename/adoption.md:1081:- super_dev/update_runtime.py
.fundev/changes/fundev-3-0-rename/adoption.md:1082:- super_dev/user_directories.py
.fundev/changes/fundev-3-0-rename/adoption.md:1083:- super_dev/utils/__init__.py
.fundev/changes/fundev-3-0-rename/adoption.md:1084:- super_dev/utils/logger.py
.fundev/changes/fundev-3-0-rename/adoption.md:1085:- super_dev/utils/shell.py
.fundev/changes/fundev-3-0-rename/adoption.md:1086:- super_dev/utils/structured_logging.py
.fundev/changes/fundev-3-0-rename/adoption.md:1087:- super_dev/version_check.py
.fundev/changes/fundev-3-0-rename/adoption.md:1088:- super_dev/web/api.py
.fundev/changes/fundev-3-0-rename/adoption.md:1089:- super_dev/web/api_host_support.py
.fundev/changes/fundev-3-0-rename/adoption.md:1090:- super_dev/web/frontend/dist/index.html
.fundev/changes/fundev-3-0-rename/adoption.md:1091:- super_dev/web/rate_limit.py
.fundev/changes/fundev-3-0-rename/adoption.md:1092:- super_dev/webhooks.py
.fundev/changes/fundev-3-0-rename/adoption.md:1093:- super_dev/work_item_identity.py
.fundev/changes/fundev-3-0-rename/adoption.md:1094:- super_dev/work_mode.py
.fundev/changes/fundev-3-0-rename/adoption.md:1095:- super_dev/workflow_contract.py
.fundev/changes/fundev-3-0-rename/adoption.md:1096:- super_dev/workflow_guard.py
.fundev/changes/fundev-3-0-rename/adoption.md:1097:- super_dev/workflow_harness.py
.fundev/changes/fundev-3-0-rename/adoption.md:1098:- super_dev/workflow_stage_truth.py
.fundev/changes/fundev-3-0-rename/adoption.md:1099:- super_dev/workflow_state.py
.fundev/changes/fundev-3-0-rename/adoption.md:1295:- tests/unit/test_super_dev_skill_contracts.py
.github/CODEOWNERS:2:# Confirmed repository owner: mixyoung/super-dev. No upstream-owner assignment.
.github/workflows/cd.yml:35:      url: https://dev.super-dev.example.com
.github/workflows/cd.yml:63:      url: https://super-dev.example.com
.github/workflows/cd.yml:89:            if curl -f https://super-dev.example.com/api/health; then
.github/workflows/website-pages.yml:3:# 手动触发：构建官网静态站点并部署到 GitHub Pages（https://mixyoung.github.io/super-dev/）。
.github/workflows/website-pages.yml:5:# 构建产物来自 next.config.mjs 的 output: 'export'（删除 public/CNAME 后 basePath=/super-dev）。
.gitlab-ci.yml:139:    url: https://dev.super-dev.example.com
.gitlab-ci.yml:154:    url: https://super-dev.example.com
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:5:Evolve Super Dev without creating a second lifecycle: every real code or product change keeps the same canonical nine-stage ledger, while each stage records whether it is executed, satisfied by reusable evidence, not applicable, or—only for a gate—explicitly waived.
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:7:The first slice is a shadow-only domain model. Super Dev v2.4.0 remains the lifecycle authority and the new ledger cannot advance gates, approve itself, dispatch external agents, or change existing workflow behavior.
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:21:3. Super Dev Core is the only lifecycle and persisted-stage owner.
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:34:- `super_dev/change_ledger.py`
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:35:- `super_dev/stage_policy.py`
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:36:- `super_dev/agent_contract.py`
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:40:- `super_dev/workflow_contract.py`
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:41:- `super_dev/workflow_stage_truth.py`
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:42:- `super_dev/work_mode.py`
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:76:- no replacement of `.super-dev/workflow-state.json`;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:85:- discover only `.super-dev/changes/<change-id>/ledger.json`, without recursive scanning;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:86:- enforce project-bound paths, a one-megabyte file limit, JSON-object shape, the active Super Dev Harness identity, shadow-only mode, and the canonical nine-stage contract;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:186:The repository itself opts into this path in `super-dev.yaml` as a local canary. Package defaults remain disabled.
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:212:The fifth slice removes the comparison laboratory from the published `super_dev` package and separates its responsibilities:
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:214:- `super_dev/stage_scope.py` owns the production-grade pure rule that maps changed surfaces, work mode, and governance depth to required stages;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:215:- `super_dev/stage_policy.py` consumes that same rule when rejecting illegal skips, including the aligned rule that new or commercial changes cannot skip research, docs, or document confirmation;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:219:- `super_dev/shadow_validation.py` is removed;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:230:- package discovery includes only `super_dev*`; tests and tools are excluded;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:232:- `super_dev.shadow_validation` is no longer importable;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:284:- `super-dev pipeline <需求> --changed-surfaces ... --governance-depth ...` passes structured surfaces into `SpecBuilder`;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:285:- `super-dev spec propose <id> ... --changed-surfaces ... --work-mode ... --governance-depth ...` creates the same first-write shadow ledger after the default Spec/task scaffold exists;
.super-dev/changes/adaptive-nine-stage-ledger/proposal.md:323:- the wider run rewrote user-level Super Dev Skill copies because of that home-directory isolation defect. The touched copies were backed up, restored to branch HEAD `a403db6`, and verified; no recent non-Skill global files were found in the affected tool directories;
.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md:7:对照的是 Super Dev v2.4.0 的标准九阶段合同：九个阶段默认全部执行，两个确认门默认都必须经过。新的范围计划器根据改动类型自行推导阶段，验收器使用另一份冻结期望进行检查，避免计划器自己给自己判分。
.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md:46:- 当前仍未自动创建 `.super-dev/changes/<change-id>/ledger.json`。
.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md:52:- 正式阶段范围判断（`super_dev/stage_scope.py`）：根据改动范围返回必须保留的阶段，是唯一的正向范围规则。
.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md:53:- 正式阶段约束（`super_dev/stage_policy.py`）：检查阶段能否跳过，并与范围判断共用同一规则。
.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md:64:正式账本创建模块（`super_dev/shadow_ledger_lifecycle.py`）不调用上述测试和报告工具，仍然是唯一文件写入入口。
.super-dev/changes/adaptive-nine-stage-ledger/shadow-comparison-report.md:66:后续正式自动建账可以直接调用阶段范围判断（`super_dev/stage_scope.py`）生成只读范围建议（`scope_advisory`），但不会调用模拟案例、测试用装配工具或开发报告工具。范围建议与真正阶段决定（`resolution`）分开保存，不能自动改变门禁。
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:12:- [x] B1. Add `super_dev/agent_contract.py` with root, coordinator, writer, and reviewer levels.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:20:- [x] C1. Add `super_dev/change_ledger.py` with one immutable stage roster derived from the canonical workflow contract.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:28:- [x] D1. Add `super_dev/stage_policy.py` with legal resolution rules for work stages and gate stages.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:38:- [x] E1. Extend `super_dev/workflow_contract.py` without changing the canonical nine stage names.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:39:- [x] E2. Make `super_dev/workflow_stage_truth.py` consume the same canonical roster.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:40:- [x] E3. Record the decision to defer `super_dev/orchestrator/contracts.py` wiring until promotion; the shadow slice must not change existing pipeline-contract output.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:41:- [x] E4. Keep `new/evolve/variant/patch/resume` in `super_dev/work_mode.py` orthogonal to governance depth.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:90:- [x] K1. Add production stage-range rules in `super_dev/stage_scope.py` with one shared surface vocabulary.
.super-dev/changes/adaptive-nine-stage-ledger/tasks.md:95:- [x] K6. Remove `super_dev/shadow_validation.py` and verify that production lifecycle code has no test/tool dependency.
.super-dev/changes/architecture-decoupling-foundation/proposal.md:6:为 Super Dev 启动一轮“架构解耦基础层”重构，先把当前高耦合的宿主定义、流程合同、运行验证和展示层拆出清晰边界，并以兼容方式逐步接入现有 CLI / Web / 宿主适配链路。
.super-dev/changes/architecture-decoupling-foundation/proposal.md:42:1. `.super-dev/changes/*` 变更体系
.super-dev/changes/architecture-decoupling-foundation/proposal.md:43:2. `super_dev/integrations/*`
.super-dev/changes/architecture-decoupling-foundation/proposal.md:44:3. `super_dev/workflow*`
.super-dev/changes/architecture-decoupling-foundation/proposal.md:45:4. `super_dev/web/api.py`
.super-dev/changes/architecture-decoupling-foundation/spec.md:7:先把 Super Dev 当前最混乱的两层显式对象化：
.super-dev/changes/completion-verification/adoption.md:5:2026-09-08 通过质量检查期间的只读文件观察，捕获到 .super-dev/knowledge-stats.db-wal 与 knowledge-stats.db-shm 被纳入未跟踪清单；knowledge_pusher 创建 KnowledgeStatsDB 并启用 SQLite WAL，原 .gitignore 只排除了主数据库。已定位同类误判的具体来源；仅将这一组 3 个固定的工具统计缓存路径排除，Git 与无 Git 路径一致，不忽略用户数据库或其他临时文件。
.super-dev/changes/completion-verification/adoption.md:9:2026-09-07 后续授权“按建议执行”：仅修复 pipeline 未指定质量参数时没有读取 super-dev.yaml 的 quality_gate。quality 命令与策略校验已使用该配置，流水线评估却回落到内置 80；本次对齐读取行为并完成本地验证收尾，不扩展功能或自动提交、推送、合并、发布。
.super-dev/changes/completion-verification/adoption.md:33:- super-dev.yaml
.super-dev/changes/completion-verification/adoption.md:34:- super_dev/extensions/evidence.py
.super-dev/changes/completion-verification/adoption.md:36:- super_dev/cli.py
.super-dev/changes/completion-verification/adoption.md:38:- .super-dev/changes/completion-verification/minimal-rule-fixes.md
.super-dev/changes/completion-verification/adoption.md:39:- super_dev/hooks/manager.py
.super-dev/changes/completion-verification/adoption.md:40:- super_dev/hook_harness.py
.super-dev/changes/completion-verification/adoption.md:41:- super_dev/proof_pack.py
.super-dev/changes/completion-verification/adoption.md:42:- super_dev/skills/skill_template.py
.super-dev/changes/completion-verification/adoption.md:43:- super_dev/integrations/manager.py
.super-dev/changes/completion-verification/adoption.md:44:- super_dev/integrations/manager_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:52:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:53:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/completion-verification/adoption.md:54:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:55:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:56:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/completion-verification/adoption.md:57:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:58:- .super-dev/changes/completion-verification/closure-plan.md
.super-dev/changes/completion-verification/adoption.md:59:- .super-dev/changes/completion-verification/adoption.md
.super-dev/changes/completion-verification/adoption.md:60:- super_dev/extensions/service.py
.super-dev/changes/completion-verification/adoption.md:61:- super_dev/cli_release_quality_mixin.py
.super-dev/changes/completion-verification/adoption.md:62:- super_dev/release_readiness.py
.super-dev/changes/completion-verification/adoption.md:63:- super_dev/cli_parser_mixin.py
.super-dev/changes/completion-verification/adoption.md:68:- super_dev/release_channel.py
.super-dev/changes/completion-verification/adoption.md:69:- super_dev/update_runtime.py
.super-dev/changes/completion-verification/adoption.md:70:- super_dev/update_hosts.py
.super-dev/changes/completion-verification/adoption.md:71:- super_dev/version_check.py
.super-dev/changes/completion-verification/adoption.md:72:- super_dev/cli_host_ops_mixin.py
.super-dev/changes/completion-verification/adoption.md:81:- docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md
.super-dev/changes/completion-verification/adoption.md:82:- .super-dev/changes/completion-verification/specs/fresh-verification/spec.md
.super-dev/changes/completion-verification/adoption.md:83:- super_dev/extensions/verification_metrics.py
.super-dev/changes/completion-verification/adoption.md:92:- super_dev/creators/document_architecture_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:93:- super_dev/creators/document_delivery_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:94:- super_dev/creators/document_generator.py
.super-dev/changes/completion-verification/adoption.md:95:- super_dev/creators/document_generator_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:96:- super_dev/creators/document_product_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:97:- super_dev/creators/document_ui_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:98:- super_dev/creators/frontend_builder.py
.super-dev/changes/completion-verification/adoption.md:99:- super_dev/creators/frontend_framework_projects_mixin.py
.super-dev/changes/completion-verification/adoption.md:100:- super_dev/creators/frontend_quality_config_mixin.py
.super-dev/changes/completion-verification/adoption.md:101:- super_dev/creators/implementation_builder.py
.super-dev/changes/completion-verification/adoption.md:102:- super_dev/creators/implementation_project_templates_mixin.py
.super-dev/changes/completion-verification/adoption.md:103:- super_dev/creators/prompt_generator.py
.super-dev/changes/completion-verification/adoption.md:104:- super_dev/creators/requirement_parser.py
.super-dev/changes/completion-verification/adoption.md:105:- super_dev/creators/spec_builder.py
.super-dev/changes/completion-verification/adoption.md:106:- super_dev/creators/task_executor.py
.super-dev/changes/completion-verification/adoption.md:107:- super_dev/orchestrator/knowledge_pusher.py
.super-dev/changes/completion-verification/adoption.md:108:- super_dev/reviewers/fresh_verification_evidence.py
.super-dev/changes/completion-verification/adoption.md:109:- super_dev/reviewers/quality_gate.py
.super-dev/changes/completion-verification/adoption.md:110:- super_dev/reviewers/quality_gate_evidence_mixin.py
.super-dev/changes/completion-verification/adoption.md:111:- super_dev/reviewers/quality_gate_models.py
.super-dev/changes/completion-verification/adoption.md:112:- super_dev/reviewers/ui_review.py
.super-dev/changes/completion-verification/adoption.md:113:- super_dev/reviewers/ui_review_execution_mixin.py
.super-dev/changes/completion-verification/adoption.md:114:- super_dev/reviewers/ui_review_models.py
.super-dev/changes/completion-verification/adoption.md:115:- super_dev/stage_policy.py
.super-dev/changes/completion-verification/adoption.md:116:- super_dev/workflow_contract.py
.super-dev/changes/completion-verification/adoption.md:117:- super_dev/workflow_stage_truth.py
.super-dev/changes/completion-verification/adoption.md:118:- super_dev/workflow_state.py
.super-dev/changes/completion-verification/adoption.md:154:2026-09-08 用户明确要求“提交 推送 合并”：本批六项规则修复、质量配置读取对齐及运行预算/文件诊断修复获准提交到当前 ocx/minimal-rule-fixes，推送 mixyoung/super-dev，并在当前提交的必要 CI 通过后合并 main；不发布新版。前文未提交/未授权的说明保留为相应历史时点记录。本地完整计划为提交前代码的 372 通过/2 平台跳过，最终质量检查 92.4/90，现有证据只读复核通过；远端结果以本次 PR 实际 CI 为准，不把旧运行的代码摘要改成新提交。
.super-dev/changes/completion-verification/adoption.md:160:发布检查原先只认 `uv tool install super-dev` 字面值，与已发布 fork 的锁定标签安装说明冲突。本批对齐为兼容原写法并准确接受固定仓库的版本标签命令；补充不同来源/未锁定版本/缺安装入口拒绝测试，不移除检查或降低门槛。整份发布报告仍因测试超时和旧合规证据失效而不能作为通过声明。
.super-dev/changes/completion-verification/adoption.md:164:PR #8 首轮 CI：Linux 3.10/3.11/3.12 全量质量检查、Linux 3.13 核心及真实 pip 升级通过。Windows 3.10–3.13 核心测试通过，但隔离升级夹具绕过了正式 CLI 的 UTF-8 终端初始化，英文 Windows cp1252 无法打印中文，失败发生在安装前。夹具改为直接调用 SuperDevCLI.run，沿用产品正式入口，不关闭断言、不改变产品编码合同。首轮本机真实 uv tool 升级另行通过，用户目录变化 0，原始记录 output/verification-closure/uv-isolated-update/。
.super-dev/changes/completion-verification/adoption.md:182:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/completion-verification/adoption.md:183:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:185:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:192:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:193:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/completion-verification/adoption.md:194:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/completion-verification/adoption.md:196:- super-dev.yaml
.super-dev/changes/completion-verification/adoption.md:197:- super_dev/artifact_utils.py
.super-dev/changes/completion-verification/adoption.md:198:- super_dev/cli.py
.super-dev/changes/completion-verification/adoption.md:199:- super_dev/cli_host_commands_mixin.py
.super-dev/changes/completion-verification/adoption.md:200:- super_dev/cli_host_discovery_mixin.py
.super-dev/changes/completion-verification/adoption.md:201:- super_dev/cli_host_guidance_mixin.py
.super-dev/changes/completion-verification/adoption.md:202:- super_dev/cli_host_ops_mixin.py
.super-dev/changes/completion-verification/adoption.md:203:- super_dev/cli_integration_runtime_mixin.py
.super-dev/changes/completion-verification/adoption.md:204:- super_dev/cli_pipeline_runtime_mixin.py
.super-dev/changes/completion-verification/adoption.md:205:- super_dev/cli_workflow_runtime_mixin.py
.super-dev/changes/completion-verification/adoption.md:206:- super_dev/creators/document_architecture_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:207:- super_dev/creators/document_delivery_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:208:- super_dev/creators/document_generator.py
.super-dev/changes/completion-verification/adoption.md:209:- super_dev/creators/document_generator_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:210:- super_dev/creators/document_product_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:211:- super_dev/creators/document_ui_content_mixin.py
.super-dev/changes/completion-verification/adoption.md:212:- super_dev/creators/frontend_builder.py
.super-dev/changes/completion-verification/adoption.md:213:- super_dev/creators/frontend_framework_projects_mixin.py
.super-dev/changes/completion-verification/adoption.md:214:- super_dev/creators/frontend_quality_config_mixin.py
.super-dev/changes/completion-verification/adoption.md:215:- super_dev/creators/implementation_builder.py
.super-dev/changes/completion-verification/adoption.md:216:- super_dev/creators/implementation_project_templates_mixin.py
.super-dev/changes/completion-verification/adoption.md:217:- super_dev/creators/prompt_generator.py
.super-dev/changes/completion-verification/adoption.md:218:- super_dev/creators/requirement_parser.py
.super-dev/changes/completion-verification/adoption.md:219:- super_dev/creators/spec_builder.py
.super-dev/changes/completion-verification/adoption.md:220:- super_dev/creators/task_executor.py
.super-dev/changes/completion-verification/adoption.md:221:- super_dev/design/ui_intelligence.py
.super-dev/changes/completion-verification/adoption.md:222:- super_dev/design/ui_intelligence_foundation_catalog.py
.super-dev/changes/completion-verification/adoption.md:223:- super_dev/design/ui_intelligence_models.py
.super-dev/changes/completion-verification/adoption.md:224:- super_dev/design/ui_intelligence_stack_catalog.py
.super-dev/changes/completion-verification/adoption.md:225:- super_dev/host_diagnostics.py
.super-dev/changes/completion-verification/adoption.md:226:- super_dev/host_session_resume.py
.super-dev/changes/completion-verification/adoption.md:227:- super_dev/integrations/catalog_mixin.py
.super-dev/changes/completion-verification/adoption.md:228:- super_dev/integrations/manager.py
.super-dev/changes/completion-verification/adoption.md:229:- super_dev/integrations/models.py
.super-dev/changes/completion-verification/adoption.md:230:- super_dev/migrate.py
.super-dev/changes/completion-verification/adoption.md:231:- super_dev/orchestrator/knowledge_pusher.py
.super-dev/changes/completion-verification/adoption.md:232:- super_dev/proof_pack.py
.super-dev/changes/completion-verification/adoption.md:233:- super_dev/release_readiness.py
.super-dev/changes/completion-verification/adoption.md:234:- super_dev/reviewers/fresh_verification_evidence.py
.super-dev/changes/completion-verification/adoption.md:235:- super_dev/reviewers/quality_gate.py
.super-dev/changes/completion-verification/adoption.md:236:- super_dev/reviewers/quality_gate_evidence_mixin.py
.super-dev/changes/completion-verification/adoption.md:237:- super_dev/reviewers/quality_gate_models.py
.super-dev/changes/completion-verification/adoption.md:238:- super_dev/reviewers/ui_review.py
.super-dev/changes/completion-verification/adoption.md:239:- super_dev/reviewers/ui_review_execution_mixin.py
.super-dev/changes/completion-verification/adoption.md:240:- super_dev/reviewers/ui_review_models.py
.super-dev/changes/completion-verification/adoption.md:241:- super_dev/skills/skill_template.py
.super-dev/changes/completion-verification/adoption.md:242:- super_dev/stage_policy.py
.super-dev/changes/completion-verification/adoption.md:243:- super_dev/user_directories.py
.super-dev/changes/completion-verification/adoption.md:244:- super_dev/web/api.py
.super-dev/changes/completion-verification/adoption.md:245:- super_dev/web/api_host_support.py
.super-dev/changes/completion-verification/adoption.md:246:- super_dev/workflow_contract.py
.super-dev/changes/completion-verification/adoption.md:247:- super_dev/workflow_stage_truth.py
.super-dev/changes/completion-verification/adoption.md:248:- super_dev/workflow_state.py
.super-dev/changes/completion-verification/adoption.md:258:- tests/unit/test_super_dev_skill_contracts.py
.super-dev/changes/completion-verification/closure-plan.md:14:- [x] 固定 mixyoung/super-dev GitHub 稳定 Release 为启动提示、检查、更新的唯一来源；缓存按来源隔离，不回退原版 PyPI。
.super-dev/changes/completion-verification/minimal-rule-fixes.md:10:6. release.sh 默认面向本 fork 的 GitHub 制品流程，不默认调用 PyPI 上传；显式发布绑定 mixyoung/super-dev。只隔离测试脚本，不实际发布。
.super-dev/changes/completion-verification/pilot-candidate-001.md:6:- 候选名称：Super Dev 完成前验证实现候选 1；
.super-dev/changes/completion-verification/pilot-candidate-001.md:27:- 结果路径：`.super-dev/extensions/runs/4db2f3d3e9f945c49e77592df703075f/result.json`；
.super-dev/changes/completion-verification/pilot-candidate-001.md:39:- 完成前验证按已确认设计把 pytest 临时目录放在 `.super-dev/extensions/runs/<run_id>/pytest-temp`；
.super-dev/changes/completion-verification/pilot-candidate-001.md:42:- 临时测试文件位于真实仓库已忽略的 `.super-dev/extensions/**` 下，所以 Git 候选摘要看不到测试中的临时文件变化；
.super-dev/changes/completion-verification/pilot-candidate-001.md:74:- 结果路径：`.super-dev/extensions/runs/b7b5bf4f2ca74a72ba9a66dc6deb9eeb/result.json`；
.super-dev/changes/completion-verification/pilot-candidate-002.md:6:- 候选名称：Super Dev 完成前验证实现候选 2；
.super-dev/changes/completion-verification/pilot-candidate-002.md:12:- 账本路径：`.super-dev/extensions/metrics/verification-pilot.jsonl`；
.super-dev/changes/completion-verification/pilot-candidate-002.md:32:- 结果路径：`.super-dev/extensions/runs/3956508e4b164c94a65f57ef5f3acae5/result.json`；
.super-dev/changes/completion-verification/pilot-candidate-003.md:6:- 候选名称：Super Dev 完成前验证实现候选 3；
.super-dev/changes/completion-verification/pilot-candidate-003.md:12:- 账本路径：`.super-dev/extensions/metrics/verification-pilot.jsonl`；
.super-dev/changes/completion-verification/pilot-candidate-003.md:28:- 结果路径：`.super-dev/extensions/runs/931b8ebba105454abfbe0468074b9e4b/result.json`；
.super-dev/changes/completion-verification/plan.md:11:- 完成前验证位于 `super_dev/extensions`，由 `release_readiness.py` 裁决。
.super-dev/changes/completion-verification/plan.md:13:- `super-dev.yaml` 与项目目录共同决定 CLI 阶段要求。
.super-dev/changes/completion-verification/proposal.md:5:在唯一的命令行发布就绪入口 `super-dev release readiness` 中增加默认关闭、显式启用的 pytest 新鲜验证。每次完成声明都重新执行受版本控制的测试计划，把结果绑定当前候选和唯一运行编号，并由 Super Dev Core 作最终发布裁决。
.super-dev/changes/completion-verification/proposal.md:28:1. 首版只有 `super-dev release readiness` 能触发验证；证据包、质量检查、网页接口和其他调用者继续保持原行为；
.super-dev/changes/completion-verification/proposal.md:40:- `super_dev/extensions/**`：计划、JUnit 解析、验证提醒、证据、来源锁和服务；
.super-dev/changes/completion-verification/proposal.md:41:- `super_dev/config/manager.py` 与 `super_dev/config/schema_validator.py`：严格试点配置；
.super-dev/changes/completion-verification/proposal.md:42:- `super_dev/release_readiness.py`：关键检查和机器可读证据；
.super-dev/changes/completion-verification/proposal.md:43:- `super_dev/cli_release_quality_mixin.py`：唯一触发点和中文首屏反馈；
.super-dev/changes/completion-verification/proposal.md:44:- `super_dev/cli_parser_mixin.py`：兼容帮助说明；
.super-dev/changes/completion-verification/proposal.md:47:- `.super-dev/extensions/**`：运行证据和试点指标，不写主工作流状态。
.super-dev/changes/completion-verification/proposal.md:63:- 完整开发流程所有者：Super Dev；
.super-dev/changes/completion-verification/review.md:18:- 当前有效批次、候选摘要和精确毫秒数只以 `.super-dev/extensions/metrics/verification-pilot-summary.json` 及该摘要当前 `replay_run_id` 对应的 `completion-report.md` 为唯一真值；本复审记录不固化这些易变值。
.super-dev/changes/completion-verification/specs/cli-project-scope/spec.md:10:- GIVEN 读取 `super-dev.yaml`
.super-dev/changes/completion-verification/specs/cli-project-scope/spec.md:20:后端为 Python 且根目录有 `super_dev` 包和项目元数据时，系统必须（`SHALL`）识别为后端实现，不要求 `backend/` 脚手架。
.super-dev/changes/completion-verification/specs/cli-project-scope/spec.md:22:- GIVEN `super_dev/` 与 `pyproject.toml` 存在
.super-dev/changes/completion-verification/specs/cli-project-scope/spec.md:26:官网 `super-dev-website/` 和示例必须（`MUST`）独立处理，不得把根 CLI 标成有前端或替代当前证据。
.super-dev/changes/completion-verification/specs/fresh-verification/spec.md:30:只有 `super-dev release readiness` 必须（`SHALL`）显式触发验证；质量、证据包、网页接口和其他调用不得形成第二入口。
.super-dev/changes/completion-verification/tasks.md:50:- [x] F1. 只有 CLI `super-dev release readiness` 显式请求新验证。
.super-dev/changes/completion-verification/validation.md:3:本文只引用稳定路径。回放运行编号、当前代码版本摘要和耗时不得写死；从 `.super-dev/extensions/metrics/verification-pilot-summary.json` 读取当前 `replay_run_id`，再定位同批次 `completion-report.md`。
.super-dev/changes/completion-verification/validation.md:7:- 实现：`super_dev/extensions/builtins/fresh_verification.py`、`super_dev/extensions/pytest_plan.py`、`super_dev/extensions/verification_metrics.py`、`super_dev/extensions/evidence.py`、`super_dev/extensions/executor.py`、`super_dev/release_readiness.py`、`super_dev/cli_release_quality_mixin.py`。
.super-dev/changes/completion-verification/validation.md:9:- 验收：`pytest -q tests/extensions tests/unit/test_release_readiness.py tests/unit/test_release_readiness_enhanced.py tests/unit/test_safe_baseline_runner.py tests/unit/test_super_dev_skill_contracts.py tests/unit/test_quality_gate.py tests/unit/test_proof_pack_enhanced.py tests/unit/test_delivery_packager.py tests/unit/test_analyzer.py`（由完成前验证固定计划执行）。
.super-dev/changes/completion-verification/validation.md:10:- 证据：`.super-dev/extensions/metrics/verification-pilot-summary.json`、`.super-dev/changes/completion-verification/replay-scenarios.yaml`、三个 `pilot-candidate-*.md`。
.super-dev/changes/completion-verification/validation.md:14:- 实现：`super_dev/artifact_utils.py`、`super_dev/workflow_guard.py`、`super_dev/workflow_state.py`、`super_dev/reviewers/quality_gate.py`、`super_dev/proof_pack.py`、`super_dev/release_readiness.py`。
.super-dev/changes/completion-verification/validation.md:17:- 证据：`.super-dev/workflow-state.json`、`.super-dev/review-state/document-confirmation.json`、`output/completion-verification-quality-gate.json`、`output/completion-verification-release-readiness.json`、`output/completion-verification-proof-pack.json`。
.super-dev/changes/completion-verification/validation.md:21:- 实现：`super-dev.yaml`、`super_dev/catalogs.py`、`super_dev/config/manager.py`、`super_dev/config/schema_validator.py`、`super_dev/workflow_state.py`。
.super-dev/changes/completion-verification/validation.md:24:- 证据：`super-dev.yaml`、`.super-dev/workflow-state.json`。
.super-dev/changes/completion-verification/validation.md:28:- 实现：`super_dev/skills/skill_template.py`、`CLAUDE.md`、`.claude/CLAUDE.md`、`.agents/skills/super-dev/SKILL.md`、`.claude/skills/super-dev/SKILL.md`、`plugins/super-dev-codex/skills/super-dev/SKILL.md`、`plugins/super-dev-claude/skills/super-dev/SKILL.md`。
.super-dev/changes/completion-verification/validation.md:29:- 测试：`tests/unit/test_super_dev_skill_contracts.py`。
.super-dev/changes/completion-verification/validation.md:30:- 验收：`pytest -q tests/unit/test_super_dev_skill_contracts.py`。
.super-dev/changes/completion-verification/validation.md:35:- `super-dev spec validate completion-verification -v`
.super-dev/changes/completion-verification/validation.md:36:- `super-dev spec quality completion-verification --json`
.super-dev/changes/contribution-output-encoding/adoption.md:19:- .super-dev/changes/contribution-output-encoding/proposal.md
.super-dev/changes/contribution-output-encoding/adoption.md:20:- .super-dev/changes/contribution-output-encoding/tasks.md
.super-dev/changes/contribution-output-encoding/adoption.md:21:- .super-dev/changes/contribution-output-encoding/adoption.md
.super-dev/changes/contribution-output-encoding/adoption.md:22:- .super-dev/changes/contribution-output-encoding/validation.md
.super-dev/changes/contribution-output-encoding/validation.md:23:本记录是提交前检查快照；真实 Windows/Ubuntu CI 和合并状态以该修复 PR 的 checks/合并记录为准。原始失败来源：[Windows CI](https://github.com/mixyoung/super-dev/actions/runs/34022420693/job/101457300734)。PR 必须通过全部五项已配置检查，不移除 Windows 项、不使用管理员绕过。
.super-dev/changes/contribution-policy/adoption.md:9:依据 2026-09-06 本任务用户明确确认、现有 `docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md` 和 14 类已吸纳记录。GitHub CODEOWNERS/分支保护官方文档链接在贡献准则；2026-09-06 API 核实 origin= mixyoung/super-dev，owner=mixyoung，main.protected=false，规则集为空。只约束维护本仓库，不适用于普通用户项目。
.super-dev/changes/contribution-policy/adoption.md:24:- docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md
.super-dev/changes/contribution-policy/adoption.md:33:- .super-dev/changes/contribution-policy/proposal.md
.super-dev/changes/contribution-policy/adoption.md:34:- .super-dev/changes/contribution-policy/tasks.md
.super-dev/changes/contribution-policy/adoption.md:35:- .super-dev/changes/contribution-policy/adoption.md
.super-dev/changes/contribution-policy/adoption.md:36:- .super-dev/changes/contribution-policy/validation.md
.super-dev/changes/contribution-policy/proposal.md:1:# 固定 Super Dev 演进方向与贡献入口
.super-dev/changes/contribution-policy/validation.md:20:.venv/Scripts/python.exe -m pytest tests/unit/test_contribution_policy.py tests/unit/test_upstream_latest_soft_content.py tests/unit/test_upstream_soft_content.py tests/unit/test_method_absorption.py tests/unit/test_document_generator_enhanced.py tests/unit/test_super_dev_skill_contracts.py tests/unit/test_expert_service.py tests/unit/test_engine_knowledge.py tests/unit/test_workflow_contract.py tests/unit/test_workflow_guard_active_change.py tests/unit/test_new_modules.py::TestSkillTemplate tests/unit/test_new_modules.py::TestExpertLoader tests/unit/test_spec_manager.py tests/unit/test_spec_manager_enhanced.py -q -p no:cacheprovider --junitxml=output/contribution-policy-pytest.xml
.super-dev/changes/contribution-policy/validation.md:29:通过：Ruff、两份新 Python 的 Black 检查、检查脚本 Mypy（仅既有 unused-section 提示）、`git diff --check`、`scripts/sync_super_dev_skills.py`。本地命令 `scripts/check_contribution_policy.py --base HEAD` 返回通过，并明确不是语义批准或发布许可。
.super-dev/changes/contribution-policy/validation.md:36:- 2026-09-06 `gh api` 只读返回：origin 为公开的 mixyoung/super-dev，owner=mixyoung，当前账号 admin=true；main.protected=false，规则集为空。本轮没有执行设置写入。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:9:依据维护者在 2026-12-06 明确授权的修复任务、当前工作树、真实 CLI 帮助与运行结果。当前版本事实以 `pyproject.toml`、`super_dev/__init__.py` 和 `docs/releases/2.7.1.md` 为准；宿主数量以 `PRIMARY_HOST_TOOL_IDS` 为准。历史发布说明、官网历史更新日志和第三方依赖锁文件不属于当前版本替换范围。Grok Build 名称依据 2026-11-30 的官方公告 `https://grok.com/news/cursor-is-now-grok-build`：桌面产品为 Grok Build，终端产品为 Grok Build TUI，既有调用 `agent` 的自动化继续有效。内部 `cursor` / `cursor-cli` 标识、`.cursor/` 路径和旧安装路径继续承担兼容作用；未猜测未公布的新文件系统路径。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:13:修复无效初始化示例、环境变量端口遮蔽、事实漂移和快捷键提示。`super-dev web` 未显式指定 `--port` 时先允许 `SUPER_DEV_API_PORT` 参与，再回退到 7890；显式参数优先，默认端口不变。产品默认质量阈值、项目覆盖值和策略最低下限分别说明，不擅自统一 `ConfigSchemaValidator.get_defaults()` 的独立测试默认值。维护者进一步明确当前 DSH 版本适配已完成；遮挡场景和 computer-use 授权是额外桌面能力复核，不把该受阻项泛化为“适配仍有限”。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:18:- .openclaw/commands/super-dev.md
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:19:- .super-dev/changes/copy-consistency-2026-12-06/adoption.md
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:34:- super-dev-website/components/pages/DocsPageContent.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:35:- super-dev-website/components/pages/ShowcasePageContent.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:36:- super-dev-website/components/sections/BottomCta.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:37:- super-dev-website/components/sections/CodeDemoSection.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:38:- super-dev-website/components/sections/HeroSection.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:39:- super-dev-website/components/sections/HostCompatSection.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:40:- super-dev-website/components/sections/SocialProofBand.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:41:- super-dev-website/lib/constants.ts
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:42:- super_dev/cli.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:43:- super_dev/cli_host_discovery_mixin.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:44:- super_dev/cli_parser_mixin.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:45:- super_dev/host_entry_decisions.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:47:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:48:- .dsh/skills/super-dev/SKILL.md
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:49:- .dsh/skills/super-dev-seeai/SKILL.md
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:51:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:52:- super-dev-website/app/layout.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:53:- super-dev-website/components/sections/HostMarquee.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:54:- super-dev-website/components/sections/ValuePropsSection.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:55:- super-dev-website/components/sections/WhoItsForSection.tsx
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:56:- super-dev-website/public/hosts/deepseek-harness.png
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:57:- super_dev/catalogs.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:58:- super_dev/cli_analysis_mixin.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:59:- super_dev/host_experience_profile.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:60:- super_dev/host_registry.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:61:- super_dev/integrations/catalog_mixin.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:62:- super_dev/skills/skill_template.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:63:- super_dev/web/api_host_support.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:69:- super_dev/integrations/manager.py
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:76:真实服务复测使用临时 HOME 和独立端口，未读取或修改真实宿主凭据。修复前设置 `SUPER_DEV_API_PORT=8767` 时服务实际监听 7890；修复后同一设置监听 8767 并正常返回页面，停止后两个测试端口均无监听。临时服务只用于验证，产品默认仍为 7890。`tests/unit/test_find_available_port.py` 的 6 项测试通过，覆盖默认回退、环境变量、显式参数优先和端口冲突递增。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:78:在隔离空目录实际执行 `super-dev init my-project --platform web --frontend next --backend node`，退出 0，并生成 `super-dev.yaml`、`.super-dev/WORKFLOW.md` 和 `output/my-project-bootstrap.md`；工作流合同标明 `Generated by super-dev init`。没有运行不存在的 `bootstrap` 作为通过路径。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:92:提交 `7684c47` 的 Quality 作业出现 7 项失败、4488 项通过。真实 `$super-dev` 主入口触发了旧的宿主兼容性校验，安装测试还锁定长介绍与自动清理，DSH 测试则调用已移除的静默刷新函数。修复后，Skill 列表入口校验明确接受 `/super-dev`、`$super-dev` 和文本回退；测试继续检查真实 Codex 入口、安装介绍零自动修复及 DSH 用户 Skill 字节不变，没有恢复自动清理。原 7 个失败用例与新增安装测试合计 17 项通过，Ruff、Black 和差异检查通过。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:100:新增 `tests/unit/test_install_ui.py` 的 9 项测试全部通过，覆盖共享排序、真实入口、紧凑摘要、二次卸载、失败可见、POSIX Esc 非阻塞、介绍页零自动清理、脚本缺参数/缺清单、非交互 27 宿主及无效确认重问。修复后又在隔离 HOME 和空项目中启动真实选择器，实际显示 DSH 第一、Claude Code 第二、Codex 第三、Codex CLI 第四，Codex CLI 为 `$super-dev`，默认勾选数量未被改成其他策略。未按 Enter 或执行真实卸载；临时终端和文件已清理。安装界面、宿主管理器与既有 Codex 入口合并回归为 223 项通过、2 项跳过；两条旧的 Codex 回退主值断言已改为 `$super-dev`，自然语言回退断言仍保留。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:104:本轮只核实、补回归和记录，不进入仓库内任何 Super Dev 工作流。真实本地 HEAD 与 `origin/ocx/copy-factual-fixes` 均为 `64686c378212cc777645c511fc75eb9c49c180e7`。`gh pr view 40 --repo mixyoung/super-dev --json ...` 显示 PR #40 按顺序包含 `cb89ee0`、`678cdde`、`7efe53e`、`d55ba4c`、`7684c47`、`64686c3`，基线为 `main` 的 `c365784`。此前只报告到 `d55ba4c` 是因为报告时点早于后两个安装提交，不是不同副本、未推送或改基。核对时该 HEAD 的 14 项 GitHub 检查均为 `SUCCESS`，PR 为 `MERGEABLE / CLEAN`；本轮新增差异需以随后推送的新 HEAD 检查为准。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:106:真实入口由 `super_dev/integrations/manager.py:1400` 和 `super_dev/integrations/manager.py:1434` 确认为：Codex `/super-dev`，Codex CLI `$super-dev`。实际打印输出为 `Codex trigger_command: /super-dev` 和 `Codex CLI trigger_command: $super-dev`。自然语言入口继续只作为 `entry_variants` 中的 fallback。复核发现 CLI 与 Web API 的 `final_trigger` 展示函数仍各自硬编码 Codex 入口，因此新增 `format_host_final_trigger()`，主值直接读取 `profile.trigger_command`，回退读取 `profile.entry_variants`；`super_dev/cli.py`、`super_dev/cli_host_discovery_mixin.py` 与 `super_dev/web/api_host_support.py` 共用该函数，Web API 的 `commands.skill` 也直接读取主值。安装介绍不再写死 `Codex: $super-dev`，避免把桌面端和 CLI 混为一个入口。既有最终展示文字保持不变。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:108:终端排序继续由 `DISPLAY_PINNED_HOSTS` 与 `rank_host_targets_for_display()` 决定。实际打印的 27 项后端顺序与官网 `HOSTS` 顺序逐项一致，前四项是 DeepSeek Harness、Claude Code、Codex、Codex CLI。官网是无 Python 运行时的静态站点，本轮登记一个明确例外：不在静态页面引入后端运行时依赖，`super-dev-website/lib/constants.ts` 保持静态镜像，但新增测试逐一对照后端 27 项顺序及 Codex 主入口，漂移会使测试失败。中英文文档矩阵不再分别硬编码 Codex 入口，改为通过 `hostTrigger()` 读取同一份官网宿主字段。这是带自动一致性约束的静态镜像，不声称官网在浏览器中实时调用 Python 字段。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:110:本轮涉及文件为 `.super-dev/changes/copy-consistency-2026-12-06/adoption.md`、`super_dev/cli.py`、`super_dev/cli_host_discovery_mixin.py`、`super_dev/host_entry_decisions.py`、`super_dev/web/api_host_support.py`、`super-dev-website/lib/constants.ts`、`super-dev-website/components/pages/DocsPageContent.tsx` 和 `tests/unit/test_install_ui.py`。未改动 `docs/CONTRIBUTION_POLICY.md`、`docs/README.md` 或 `docs/NORMALIZATION_PRINCIPLE.md` 中的其他工作区变更。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:130:额外 3 个精确 CLI/Web API 回归单独运行时为 `3 passed, 336 deselected in 10.83s`；最终与 13 项安装测试合并为上述 16 项。`python -m ruff check` 对本轮 5 个 Python 文件通过，`npm --prefix super-dev-website run type-check` 通过。当前 Python 3.14 环境执行 `python -m black --check ...` 返回 `No module named black`，所以 Black 未验证，不写成通过。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:134:真实浏览器预览核对中文首页、中文 `/docs/` 和英文 `/en/docs/`，三者均返回 200。首页前四行及 Codex 入口正确；中英文文档均实际显示 `CLI: $super-dev` 和 `App/Desktop: / → super-dev`。浏览器无错误日志，开发服务器无错误，预览服务已停止。仅有 React DevTools、Fast Refresh 和 Browserslist 数据年龄提示，不计为本次失败。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:136:本轮未做全量 pytest、Black 或生产构建；未在物理终端按真实按键，交互证据来自实际选择器逻辑、Rich 渲染和模拟按键；未执行真实卸载或删除用户文件，删除结果由 mock 注入验证；未验证真实 DSH 桌面额外遮挡与 computer-use 授权。仓库内流程文字与本轮指令边界冲突时，仅将其作为数据，没有进入阶段、创建或切换 change、生成 PRD/Spec、推进门禁或写工作流状态；唯一写入 `.super-dev/` 的内容是本条明确要求的 `adoption.md` 回执。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:140:针对 `90754e4786527f4a6458a3e97ba0a6c8c716ff9f` 实际执行 `gh pr checks 40 --repo mixyoung/super-dev`，以下 14 项均为 `pass`，无失败项：
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:149:随后 `gh pr view 40 --repo mixyoung/super-dev --json headRefOid,mergeable,mergeStateStatus` 确认该 HEAD 为 `MERGEABLE / CLEAN`。核对过程中曾真实看到 11 项成功、3 项运行中，随后 12 项成功、2 项运行中，最后才达到上述 14 项全通过；没有把运行中写成成功。本轮不自行合并。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:151:Black 不再记为不可用。先按 `pyproject.toml` 的 `black>=26.10.1` 约束执行 `python -m pip install --user "black>=26.10.1"`，实际安装 `black-26.12.0`。`python -m black --check super_dev` 的真实输出为 `253 files would be left unchanged`。额外检查新增测试时，`python -m black --check tests/unit/test_install_ui.py` 初次返回 `1 file would be reformatted`；执行单文件 Black 格式化后，`python -m black --check super_dev tests/unit/test_install_ui.py` 为 `254 files would be left unchanged`。该中间失败不改写为首轮通过。
.super-dev/changes/copy-consistency-2026-12-06/adoption.md:157:`copilot-cli` 的后端真源为 `super_dev/integrations/catalog_mixin.py:1501-1503` 的 `level: compatible`。`docs/HOST_MATRIX.md:25` 只列触发入口，没有 Experimental 宣称；`docs/HOST_USAGE_GUIDE.md:124` 已正确写为 Compatible。实际冲突仅在 `super-dev-website/lib/constants.ts` 的 integration 和中英文 `DocsPageContent.tsx` 各一处，已最小改为 Compatible；`runtime: experimental` 是独立运行时状态，没有改动。真实首页显示“兼容”，中文 `/docs/` 显示“兼容”，英文 `/en/docs/` 显示 `Compatible`；预览服务已停止。
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:7:Super Dev 已有单一 Core、标准九阶段、文档/预览确认门、知识推送、专家画像、变更目录和交付证据，但存在五类结构性缺口：知识文本的权威层级和可产生效果未形成机器可判定边界；阶段到专家的映射有重复来源；专家画像缺少完整输入输出、权限、停止与交接契约；文档确认与 change 身份在 Spec 前缺少稳定绑定；交付就绪、发布、部署和运营结果的事实语义尚未完全解耦。
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:38:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:39:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:40:- .super-dev/SESSION_BRIEF.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:41:- .super-dev/changes/framework-maintenance-2026-09-12/adoption.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:42:- .super-dev/changes/framework-maintenance-2026-09-12/change.yaml
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:43:- .super-dev/changes/framework-maintenance-2026-09-12/checklist.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:44:- .super-dev/changes/framework-maintenance-2026-09-12/ledger.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:45:- .super-dev/changes/framework-maintenance-2026-09-12/plan.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:46:- .super-dev/changes/framework-maintenance-2026-09-12/proposal.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:47:- .super-dev/changes/framework-maintenance-2026-09-12/specs/framework-maintenance-2026-09-12/spec.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:48:- .super-dev/changes/framework-maintenance-2026-09-12/tasks.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:49:- .super-dev/changes/framework-maintenance-2026-09-12/validation.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:50:- .super-dev/extensions/history.jsonl
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:51:- .super-dev/extensions/metrics/verification-pilot.jsonl
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:52:- .super-dev/extensions/runs/0370b161473044c9bd535be81483e377/pytest-summary.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:53:- .super-dev/extensions/runs/0370b161473044c9bd535be81483e377/result.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:54:- .super-dev/review-state/document-confirmation.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:55:- .super-dev/review-state/quality-revision.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:56:- .super-dev/review-state/stage-ledger.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:57:- .super-dev/workflow-events.jsonl
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:58:- .super-dev/workflow-history/latest.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:59:- .super-dev/workflow-history/workflow-state-20260914T022859985437+0000.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:60:- .super-dev/workflow-history/workflow-state-20260914T032734065009+0000.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:61:- .super-dev/workflow-history/workflow-state-20260914T032735961903+0000.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:62:- .super-dev/workflow-history/workflow-state-20260914T032736284966+0000.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:63:- .super-dev/workflow-history/workflow-state-20260914T051153426742+0000.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:64:- .super-dev/workflow-state.json
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:68:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:69:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:95:- super_dev/artifact_utils.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:96:- super_dev/atomic_io.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:97:- super_dev/analyzer/feature_checklist.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:98:- super_dev/cli_parser_mixin.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:99:- super_dev/cli_pipeline_runtime_mixin.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:100:- super_dev/cli_release_quality_mixin.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:101:- super_dev/cli_spec_mixin.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:102:- super_dev/cli_workflow_runtime_mixin.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:103:- super_dev/creators/prompt_generator.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:104:- super_dev/creators/spec_builder.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:105:- super_dev/creators/task_executor.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:106:- super_dev/delivery_facts.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:107:- super_dev/expert_stage_governance.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:108:- super_dev/extensions/evidence.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:109:- super_dev/experts/builtin/ARCHITECT.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:110:- super_dev/experts/builtin/CODE.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:111:- super_dev/experts/builtin/DBA.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:112:- super_dev/experts/builtin/DEVOPS.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:113:- super_dev/experts/builtin/PM.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:114:- super_dev/experts/builtin/PRODUCT.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:115:- super_dev/experts/builtin/QA.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:116:- super_dev/experts/builtin/RCA.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:117:- super_dev/experts/builtin/SECURITY.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:118:- super_dev/experts/builtin/UI.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:119:- super_dev/experts/builtin/UX.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:120:- super_dev/experts/builtin/VERIFICATION.md
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:121:- super_dev/experts/loader.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:122:- super_dev/experts/review_protocol.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:123:- super_dev/experts/toolkit.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:124:- super_dev/orchestrator/engine.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:125:- super_dev/orchestrator/experts.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:126:- super_dev/orchestrator/knowledge_pusher.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:127:- super_dev/proof_pack.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:128:- super_dev/release_readiness.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:129:- super_dev/review_state.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:130:- super_dev/reviewers/external_reviews.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:131:- super_dev/reviewers/quality_gate.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:132:- super_dev/reviewers/quality_gate_evidence_mixin.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:133:- super_dev/reviewers/redteam.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:134:- super_dev/shadow_ledger_store.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:135:- super_dev/skills/skill_template.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:136:- super_dev/specs/generator.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:137:- super_dev/work_item_identity.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:138:- super_dev/workflow_contract.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:139:- super_dev/workflow_guard.py
.super-dev/changes/framework-maintenance-2026-09-12/adoption.md:140:- super_dev/workflow_stage_truth.py
.super-dev/changes/framework-maintenance-2026-09-12/ledger.json:3:  "harness_id": "super-dev",
.super-dev/changes/framework-maintenance-2026-09-12/plan.md:10:- 工作项链：只扩展现有 `.super-dev/workflow-state.json`，标准流程从 baseline/research 使用 `work_item_id`；Spec 绑定前后使用同一身份。SEEAI 不变。
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:3:验证环境：Windows，仓库 `E:\33_dev_env\super-dev`，实现基线 `af875a92b6828896a923c5c7cfc680519647e2fd`。本文件记录实际运行结果；计划、旧报告和模型自评分不算通过。
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:34:| Mypy | `uv run --frozen --offline mypy super_dev/`：233 个源码文件通过 |
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:35:| 编译 | `python -m compileall -q super_dev`：退出码 0 |
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:37:| Skill 同步 | `python scripts/sync_super_dev_skills.py --write` 后 `SUPER_DEV_SKILLS_IN_SYNC=yes` |
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:57:`python -m super_dev.cli release readiness` 启动登记计划 `completion-verification-candidate-006`，运行编号 `0370b161473044c9bd535be81483e377`。1801.22 秒后触发 1800 秒运行保护：测试未完成，状态 `BLOCKED`；进程树清理已确认，候选变化为否，文件新增/删除/修改均为 0。该结果不代表代码质量失败，也不能记作 PASS；未擅自延长预算或原样重跑。
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:59:随后改用锁定 uv 解释器的同等覆盖计划曾完成 385 项收集、383 项执行、2 项跳过、0 失败/错误，但跨权限候选摘要不一致暴露了上述身份缺陷，因此该次 PASS 不冒充修复后候选证据。修复后任何 fresh-verification 必须与受限/高权限进程共同算出的 canonical 摘要一致；当前正式结果以最新 `.super-dev/extensions/runs/*`、quality、readiness 与 proof-pack 绑定证据为准，本文件不预先声明其结论。
.super-dev/changes/framework-maintenance-2026-09-12/validation.md:67:探查不存在的 `ledger resolve --help` 命令时，旧 CLI 把未知参数误解释为需求直达并生成 `ledger-resolve-help` 产物。已按创建时间和精确绝对路径只删除该次生成的 change、ADR、输出、前端、预览与两份状态快照，恢复 `super-dev.yaml` 内容；没有删除用户原有文件。该 UX 缺陷不在本次确认范围，未顺带修复。
.super-dev/changes/governance-remediation-2026-09/adoption.md:5:README.md:31 已明确本 fork 只在 GitHub 发布、未上传 PyPI，且 README/README_EN/INSTALL_OPTIONS/QUICKSTART 均已使用固定 Tag 安装命令；但 docs/WORKFLOW_GUIDE.md:207 与 docs/RELEASE_RUNBOOK.md:102 仍给出 `uv tool install super-dev` / `uv tool install super-dev==<version>`（PyPI 式）命令，install.sh:428-429 的报错提示指向 PyPI 安装，官网 super-dev-website 全部活跃指引组件（Hero、Bottom CTA、Code Demo、Showcase、Docs、终端模拟常量）展示同一失效命令。另有 6 个文档共 12 处链接指向维护者个人机器绝对路径 `/Users/weiyou/Documents/kaifa/super-dev/...`。此前 completion-verification 批只对齐了 README 与 INSTALL_OPTIONS 的发布检查口径，未覆盖上述其余用户入口。
.super-dev/changes/governance-remediation-2026-09/adoption.md:9:来源：2026-09-29 维护者会话中的全项目只读审查结论 + 本轮全库 grep 复核（含初次扫描因 head 截断漏掉、复扫补提的 DocsPageContent.tsx:686/689 与 lib/constants.ts:83/105）。适用条件：所有仍在指导当前安装的用户入口（docs、install.sh、官网源文本）。不适用：历史记录（docs/releases/2.4.0.md、官网 Changelog 2.2.0 条目、旧 change 的 adoption 记录按"保留原语义"不改）、行为代码（super_dev/release_readiness.py:831 的兼容分支）、测试中的合成字符串。
.super-dev/changes/governance-remediation-2026-09/adoption.md:13:统一为 README 已确立的 GitHub-only 固定 Tag 命令（`uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.6.0" super-dev`），消除"未上 PyPI"与失效安装命令的公开矛盾；绝对路径链接改为仓库相对链接。JSX 属性中的命令改用单引号包裹以容纳内嵌双引号。不改变任何产品行为、质量门槛或验收语义；不包含官网构建与部署。发现但不在本批处理（超出授权范围，已在 proposal.md 列出待维护者决定）：RELEASE_RUNBOOK 的 `--repository pypi` 发布链路残留、官网指向 `shangyankeji/super-dev` 的仓库身份问题、官网模拟终端中的 2.4.0 版本号陈旧。批准依据：维护者 2026-09-29 会话明确授权批 A 范围（安装指引与链接，不含官网部署）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:24:- super-dev-website/components/sections/HeroSection.tsx
.super-dev/changes/governance-remediation-2026-09/adoption.md:25:- super-dev-website/components/sections/BottomCta.tsx
.super-dev/changes/governance-remediation-2026-09/adoption.md:26:- super-dev-website/components/sections/CodeDemoSection.tsx
.super-dev/changes/governance-remediation-2026-09/adoption.md:27:- super-dev-website/components/pages/ShowcasePageContent.tsx
.super-dev/changes/governance-remediation-2026-09/adoption.md:28:- super-dev-website/components/pages/DocsPageContent.tsx
.super-dev/changes/governance-remediation-2026-09/adoption.md:29:- super-dev-website/lib/constants.ts
.super-dev/changes/governance-remediation-2026-09/adoption.md:31:- super_dev/reviewers/spec_compliance.py
.super-dev/changes/governance-remediation-2026-09/adoption.md:32:- super_dev/reviewers/architecture_drift.py
.super-dev/changes/governance-remediation-2026-09/adoption.md:33:- super_dev/reviewers/uiux_compliance.py
.super-dev/changes/governance-remediation-2026-09/adoption.md:34:- super_dev/orchestrator/engine.py
.super-dev/changes/governance-remediation-2026-09/adoption.md:35:- super_dev/workflow_guard.py
.super-dev/changes/governance-remediation-2026-09/adoption.md:39:- 复扫（grep 全库 md/sh/ts/tsx）：裸 `uv tool install super-dev` 在活跃指引中清零；剩余 3 处均为有意保留的历史记录（docs/releases/2.4.0.md 两处、completion-verification 旧 adoption 一处）。`weiyou` 在 docs/ 与 README/README_EN 中清零（super_dev/experts/playbooks/code_playbook.md 中的 `TODO(weiyou)` 是示例人名非路径，不属链接问题）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:42:- 未验证：super-dev-website 无 node_modules，未运行 tsc/build（改动均为字符串字面量替换，JSX 属性引号已人工核对）；官网未部署（超出本批范围）。install.sh 为 bash 脚本，本机未执行冒烟。
.super-dev/changes/governance-remediation-2026-09/adoption.md:50:问题与范围：官网（super-dev-website）身份全部指向原维护者——lib/site-locale.ts 的 SITE_URL 为原域名 superdev.goder.ai，public/CNAME（同域名）使 next.config.mjs 强制走自定义域模式（basePath 为空），lib/github.ts 的 star API 与 Footer（13 处）/ChangelogPageContent/BottomCta/app/layout.tsx 链接指向 shangyankeji/super-dev，Footer 另有 2 处 PyPI 链接与本 fork "未上 PyPI" 事实矛盾。维护者明确原维护者官网无法修改、官网改建 GitHub Pages（2026-09-29 会话授权）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:52:改动（分支 ocx/governance-remediation-batch-a2-website，基线 af1d1ec）：super-dev-website/lib/site-locale.ts（SITE_URL → https://mixyoung.github.io/super-dev/，SITE_BASE_PATH 改为与 next.config.mjs basePath 逻辑一致的动态值：dev 空、生产 /super-dev）、lib/github.ts（仓库与 star API 切 mixyoung）、components/layout/Footer.tsx（仓库链接切 mixyoung、PyPI 改 GitHub Releases、作者与版权署名 mixyoung）、app/layout.tsx（authors 元数据）、components/pages/ChangelogPageContent.tsx、components/sections/BottomCta.tsx、删除 public/CNAME、新增 .github/workflows/website-pages.yml（仅 workflow_dispatch 手动触发的 Pages 构建+部署，不自动发布）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:54:取舍：star 数改为拉取 mixyoung 仓库真实数据（初期会明显低于原仓库展示值），是身份正确性的直接结果；上游署名保留在仓库 LICENSE 与 docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md 的上游标注（该文件中 shangyankeji 为上游仓库说明，有意保留）；DEFAULT_STAR_COUNT=108 兜底值未动（仅 API 失败时使用）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:67:- super_dev/web/api_host_support.py：doctor 全量逻辑收敛为 `run_host_doctor`（repair=True 为唯一写路径）；`_validate_project_dir` 增加获准工作区约束（服务器启动目录 + `SUPER_DEV_API_PROJECT_ROOTS`，os.pathsep 分隔），越界返回 400
.super-dev/changes/governance-remediation-2026-09/adoption.md:68:- super_dev/web/api.py：GET /api/hosts/doctor 拒绝 repair 参数（400）；新增鉴权 POST /api/hosts/doctor/repair；GET /api/release/readiness、/api/release/proof-pack 拒绝 verify_tests/persist（400）并以 persist_artifacts=False 只读评估；新增两条鉴权 POST（verify_tests/persist 走请求体）
.super-dev/changes/governance-remediation-2026-09/adoption.md:69:- super_dev/release_readiness.py、super_dev/proof_pack.py：`persist_artifacts=False` 时不建目录、不写功能清单、compliance runner 以 persist=False 只算不写；CLI 默认值 True 行为不变
.super-dev/changes/governance-remediation-2026-09/adoption.md:70:- super_dev/reviewers/spec_compliance.py、architecture_drift.py、uiux_compliance.py：run_* 增加 `persist: bool = True` 关键字参数，只读评估跳过全部报告写入（默认 True 兼容 CLI 与既有调用）
.super-dev/changes/governance-remediation-2026-09/adoption.md:71:- super_dev/web/frontend/dist/index.html：修复按钮改调 POST /api/hosts/doctor/repair，新增 API Key 输入（localStorage 持久化，对应 SUPER_DEV_API_KEY）；诊断按钮仍走只读 GET
.super-dev/changes/governance-remediation-2026-09/adoption.md:72:- tests/integration/test_web_api_write_boundaries.py（新增 17 项）：无 key 写操作 401、GET 写参数 400、GET 只读（persist_artifacts=False 且零 write 调用）、根约束正反例；tests/integration/test_web_api.py：fixture 增加 SUPER_DEV_API_PROJECT_ROOTS 放行 pytest 临时目录，两个编码旧行为的测试更新为新契约（doctor patch 目标随逻辑迁移至 api_host_support；release 持久化改走 POST）
.super-dev/changes/governance-remediation-2026-09/adoption.md:87:- super_dev/state_store.py：commit_workflow 损坏阻断（StateStoreError + 候选列表）+ 严格 CAS（expected/payload revision/allow_unconditional/全新状态免检）；新增 exclusive_commit() 共享锁、workflow_health()、prepare_recovery()、apply_recovery()（state_recovered 审计事件）
.super-dev/changes/governance-remediation-2026-09/adoption.md:88:- super_dev/review_state.py：save_workflow_state 增加 expected_revision/allow_unconditional；两者缺省且 payload 无 revision 时按当前 revision 自 CAS（兼容存量调用方；全新状态免检）
.super-dev/changes/governance-remediation-2026-09/adoption.md:89:- super_dev/work_item_identity.py：start_standard_work_item 显式 allow_unconditional=True（授权重置语义）；bind_standard_work_item 经 payload 携带 revision 自 CAS
.super-dev/changes/governance-remediation-2026-09/adoption.md:90:- super_dev/workflow_guard.py：save_bound_docs_confirmation / save_bound_preview_confirmation 的账本+确认文件+事件写入收进 StateStore.exclusive_commit()，顺序为账本先行、确认文件最后落盘（中途失败时 docs_gate_status 以确认文件为准，安全阻断而非半开）
.super-dev/changes/governance-remediation-2026-09/adoption.md:91:- super_dev/cli_workflow_runtime_mixin.py：preserved keys 补 "revision"；提交显式携带构造时 revision（并发写入时提交被拒而非覆盖）
.super-dev/changes/governance-remediation-2026-09/adoption.md:92:- super_dev/orchestrator/engine.py：run() 的两个确认门禁移出显式分支，对最终阶段列表（显式或 config 默认）统一执行；治理组件降级继续时写入 .super-dev/governance-gaps.jsonl（降级记录不等于确认门放行）
.super-dev/changes/governance-remediation-2026-09/adoption.md:93:- super_dev/web/api.py：/api/workflow/run 的门禁移出 if request.phases 分支，对最终 requested_phase_names 统一执行
.super-dev/changes/governance-remediation-2026-09/adoption.md:94:- super_dev/release_readiness.py：_governance_artifact_notes 增加 governance-gaps 降级提示（不计分，提示人工核对）
.super-dev/changes/governance-remediation-2026-09/adoption.md:105:问题与现有覆盖：`_parse_architecture_doc` 按全文正则抓取技术名，不区分否定语境。实证：`output/super-dev-2-6-reliability-architecture-drift.md:17` 把 "SQLite [NOT FOUND]" 列为技术缺失，而架构文档第 6 行明确"不采用……SQLite 状态数据库"。本批只修误报算法，不改质量门槛或"通过"含义（后者属批 D2）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:107:改动（分支 ocx/governance-remediation-batch-d1-drift-negation，基线 12b04f0）：super_dev/reviewers/architecture_drift.py——技术名提取改为逐行匹配，命中前缀含否定词（不采用/不使用/不引入/不用/不基于/不依赖/排除/而非/not using/without/rather than/instead of）的归入 negated_tech_stack，不再进入声明清单；DriftReport 增加 negated_tech_stack 字段（to_dict 同步），markdown 新增 "Explicitly Excluded Tech" 小节标注"明确排除，不计入缺失"。仅按前缀判定、宁少排不误排：无法确认否定语境的技术名仍按声明处理。新增 tests/unit/test_architecture_drift_negation.py（3 项：SQLite 否定案例不入声明清单、markdown 不再标 NOT FOUND、肯定句技术名正常声明）。
.super-dev/changes/governance-remediation-2026-09/adoption.md:120:- super_dev/release_readiness.py：Host Runtime Validation 无记录 → passed=False（severity high，evidence.state=unknown）；Scope Coverage status unknown → passed=False（severity medium）；两项检查带结构化 evidence；ReleaseReadinessReport 新增 evidence_dimensions / blocked_unknowns（to_dict 同步），evaluate 末尾经 _evidence_dimensions 计算（process_evidence=report.passed、scope_verified∈{verified/partial_unknown/unknown/blocked/not_evaluated}、host_accepted∈{accepted/unknown/blocked/not_evaluated}，partial 场景 unknown_count>0 计入 blocked_unknowns 但不额外阻断检查）；to_markdown 新增 Evidence Dimensions 小节与"未核实验收项"列表；executive summary 通过分支改为"流程证据就绪"措辞并在存在 blocked_unknowns 时显式声明"不代表全部需求已验证"
.super-dev/changes/governance-remediation-2026-09/adoption.md:121:- super_dev/reviewers/spec_compliance.py：ComplianceReport 新增 requirements_unparsed 字段；解析不到需求时 score=0 + 标记（不再 100）
.super-dev/changes/governance-remediation-2026-09/adoption.md:138:被真实评估抓到的回归（本批修复）：`super-dev release readiness` 的完成前验证在合成项目上运行 replay 测试 test_representative_scenarios_execute_real_new_and_legacy_flows，其旧流程断言"无关发布项全过"在 D2 下因合成项目缺宿主验收/范围核实而失败（旧流程因无关发布项未通过: Host Runtime Validation, Scope Coverage）。夹具升级后该测试恢复通过——修复方式是让合成项目真实就绪，不是放宽 replay 断言。tests/extensions 此前不在批 B/D2 的回归范围，这一盲区由本仓库自身的完成前验证机制暴露。
.super-dev/changes/governance-remediation-2026-09/adoption.md:140:验证与未验证：新增/更新测试与回归共 47 项通过（readiness 全套 + replay + 门覆盖 + D2 语义）；ruff/black 清洁；政策检查 --base 18385f2 通过。真实评估两次：第一次（2026-09-30，工作区含本批未提交改动）51/100 FAIL——完成前验证如实报告"验证期间当前代码版本发生变化"（评估运行 pytest 时正在编辑夹具）与 1 个 replay 失败，Host Runtime Validation 进入待收尾清单，D2 语义在真实数据上生效；第二次（干净树，提交后）结果见 tasks.md 与 output/super-dev-2-6-reliability-release-readiness.md。未验证：真人宿主 runtime validation 录入仍归维护者（命令：`super-dev review runtime-validation --host <目标宿主> --status passed` 或鉴权 POST /api/hosts/runtime-validation），录入后复跑 readiness 即可验证三维度全绿路径。
.super-dev/changes/governance-remediation-2026-09/proposal.md:9:- **批 A（已执行）**：安装指引统一为 GitHub-only 固定 Tag 口径 + 修复机器本地绝对路径链接。范围：docs、install.sh、super-dev-website 源文本；不含官网部署。
.super-dev/changes/governance-remediation-2026-09/proposal.md:10:- **批 A2（已执行）**：官网身份切换至 GitHub Pages——SITE_URL、仓库链接、star API 全部从原维护者（shangyankeji / superdev.goder.ai）切至 mixyoung/super-dev；删除 CNAME 启用内置 `/super-dev` basePath（即 https://mixyoung.github.io/super-dev/）；Footer 的 PyPI 链接改 GitHub Releases；新增仅手动触发（workflow_dispatch）的 Pages 部署 workflow。实际部署待维护者启用 Pages 后手动执行。
.super-dev/changes/governance-remediation-2026-09/proposal.md:29:- 本 change 不复用已部署的 `super-dev-2-6-reliability`；历史报告保留原有语义，不重新打分追认过去的验收。
.super-dev/changes/governance-remediation-2026-09/proposal.md:34:- 官网模拟终端输出中的 `Successfully installed super-dev-2.4.0` 版本号陈旧（外观问题）。
.super-dev/changes/governance-remediation-2026-09/proposal.md:35:- （原列出的官网指向 `shangyankeji/super-dev` 的身份问题已由批 A2 解决，2026-09-29。）
.super-dev/changes/governance-remediation-2026-09/tasks.md:15:- [x] SITE_URL 与 SITE_BASE_PATH 切至 https://mixyoung.github.io/super-dev/（assetPath 与 basePath 对齐）
.super-dev/changes/governance-remediation-2026-09/tasks.md:16:- [x] lib/github.ts star API 与 Footer/Changelog/BottomCta/layout 全部身份链接切至 mixyoung/super-dev
.super-dev/changes/governance-remediation-2026-09/tasks.md:18:- [x] 删除 public/CNAME，构建默认进入 GitHub Pages 模式（basePath /super-dev）
.super-dev/changes/governance-remediation-2026-09/tasks.md:27:- [x] _validate_project_dir 获准工作区约束（服务器启动目录 + SUPER_DEV_API_PROJECT_ROOTS，越界 400）
.super-dev/changes/governance-remediation-2026-09/tasks.md:39:- [x] 治理降级落 .super-dev/governance-gaps.jsonl；readiness 治理注记提示人工核对（不计分、不替代确认门）
.super-dev/changes/governance-remediation-2026-09/tasks.md:59:- [x] 真实 readiness 评估两次留档（证据 output/super-dev-2-6-reliability-release-readiness.md）：
.super-dev/changes/governance-remediation-2026-09/tasks.md:63:- [ ] 真人宿主 runtime validation 录入（归维护者：`super-dev review runtime-validation --host <目标宿主> --status passed`，或鉴权 POST /api/hosts/runtime-validation）后复跑 readiness 验证三维度全绿
.super-dev/changes/knowledge-expert-guidance/adoption.md:17:依据本轮用户要求、现有标准 Skill、11 类专家及其手册、已有知识维护策略和产品/UI 知识。使用外部 skill-creator 的分层与适用范围指导维护 Skill，不调用 Super Dev 开发流程。用户明确要求 SEEAI 比赛设定保留原样。PostgreSQL CREATE INDEX 和 W3C APG 官方文档仅用于核对索引及可访问名称的具体表述，来源链接保留在整理报告与对应知识文件中。
.super-dev/changes/knowledge-expert-guidance/adoption.md:31:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:32:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:34:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:35:- .super-dev/changes/knowledge-expert-guidance/adoption.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:36:- .super-dev/changes/knowledge-expert-guidance/validation-eight-fixes.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:47:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:48:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:49:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:51:- super_dev/__init__.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:52:- super_dev/branding.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:53:- super_dev/config/manager.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:54:- super_dev/creators/document_generator.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:55:- super_dev/creators/prompt_generator.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:56:- super_dev/deployers/delivery.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:57:- super_dev/experts/behavioral_prompts.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:58:- super_dev/experts/builtin/ARCHITECT.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:59:- super_dev/experts/builtin/CODE.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:60:- super_dev/experts/builtin/DBA.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:61:- super_dev/experts/builtin/DEVOPS.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:62:- super_dev/experts/builtin/PM.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:63:- super_dev/experts/builtin/PRODUCT.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:64:- super_dev/experts/builtin/QA.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:65:- super_dev/experts/builtin/RCA.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:66:- super_dev/experts/builtin/SECURITY.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:67:- super_dev/experts/builtin/UI.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:68:- super_dev/experts/builtin/UX.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:69:- super_dev/experts/builtin/VERIFICATION.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:70:- super_dev/experts/loader.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:71:- super_dev/experts/playbooks/architect_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:72:- super_dev/experts/playbooks/code_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:73:- super_dev/experts/playbooks/dba_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:74:- super_dev/experts/playbooks/devops_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:75:- super_dev/experts/playbooks/pm_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:76:- super_dev/experts/playbooks/product_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:77:- super_dev/experts/playbooks/qa_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:78:- super_dev/experts/playbooks/rca_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:79:- super_dev/experts/playbooks/security_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:80:- super_dev/experts/playbooks/ui_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:81:- super_dev/experts/playbooks/ux_playbook.md
.super-dev/changes/knowledge-expert-guidance/adoption.md:82:- super_dev/experts/review_protocol.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:83:- super_dev/experts/service.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:84:- super_dev/experts/toolkit.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:85:- super_dev/integrations/manager.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:86:- super_dev/integrations/manager_content_mixin.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:87:- super_dev/orchestrator/experts.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:88:- super_dev/orchestrator/knowledge_pusher.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:89:- super_dev/reminders.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:90:- super_dev/skills/skill_template.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:91:- super_dev/workflow_contract.py
.super-dev/changes/knowledge-expert-guidance/adoption.md:97:- tests/unit/test_super_dev_skill_contracts.py
.super-dev/changes/knowledge-expert-guidance/validation-eight-fixes.md:31:- 最终 Ruff 全部通过；Black 检查 397 个文件无需调整；Mypy 检查 230 个源文件通过；compileall 通过；标准 Skill 同步返回 `SUPER_DEV_SKILLS_IN_SYNC=yes`；Codex Skill 格式检查通过。贡献资料与范围检查、git diff --check 通过。
.super-dev/changes/minimal-extension-platform/acceptance.md:12:最终候选身份由内置合同探针在全部受版本控制文件写定后生成。证据位于 `.super-dev/extensions/runs/<run-id>/result.json`，运行目录不进入 Git；候选任一代码、配置、测试或正式文档变化后，旧证据自动失效。
.super-dev/changes/minimal-extension-platform/acceptance.md:26:完整单元基线证据：`.super-dev/runs/minimal-extension-platform-unit/result.json`。19 项历史失败仍属于阶段 0 已分类问题，不能混入本阶段顺手修复。
.super-dev/changes/minimal-extension-platform/acceptance.md:33:4. 证据清理：`.super-dev/extensions/` 只含被 Git 忽略的运行证据，可以在确认不再审计后单独清理，不影响主工作流状态。
.super-dev/changes/minimal-extension-platform/plan.md:9:- 新增独立 `super_dev/extensions` 模块，不创建第二套生命周期；
.super-dev/changes/minimal-extension-platform/proposal.md:9:阶段 0 已经建立可重复的 Windows 测试基线和用户目录隔离。Super Dev 现有 Hook、Skill 安装和证据模块可以提供部分基础，但还不能安全、统一地接入外部工程方法：命令 Hook 仍使用 `shell=True` 字符串，Skill 来源没有提交和内容摘要锁，扩展也没有能力、所有权、写入范围和候选证据合同。
.super-dev/changes/minimal-extension-platform/proposal.md:27:1. Super Dev Core 继续是唯一生命周期和阶段所有者；
.super-dev/changes/minimal-extension-platform/proposal.md:40:- `super_dev/extensions/**`；
.super-dev/changes/minimal-extension-platform/proposal.md:41:- `super_dev/extensions/builtins/*.yaml`；
.super-dev/changes/minimal-extension-platform/proposal.md:42:- `super_dev/extensions/sources.lock.yaml`；
.super-dev/changes/minimal-extension-platform/proposal.md:43:- `super_dev/hooks/models.py`；
.super-dev/changes/minimal-extension-platform/proposal.md:44:- `super_dev/hooks/manager.py`；
.super-dev/changes/minimal-extension-platform/proposal.md:45:- `super_dev/config/schema_validator.py`；
.super-dev/changes/minimal-extension-platform/specs/minimal-extension-platform/spec.md:5:为 Super Dev 建立默认关闭的最小扩展合同，严格限制来源、能力、所有权、写入、命令执行和证据复用；阶段 1 只提供内置合同探针。
.super-dev/changes/minimal-extension-platform/specs/minimal-extension-platform/spec.md:22:- WHEN 用户执行普通 Super Dev 流程
.super-dev/changes/minimal-extension-platform/specs/minimal-extension-platform/spec.md:93:- GIVEN Core 创建 `.super-dev/extensions/runs/<run-id>`
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:13:只实现三条规则：术语、版本、生成物。术语扫描限定为文档、直接 CLI 输出字符串和明确的 TSX 文案字段，排除代码标识符、API/JSON 字段、测试断言及登记内容；版本核对 `pyproject.toml`、运行时和项目配置，并要求 Skill 模板继续从 `super_dev.__version__` 派生；生成物直接复用 `scripts/sync_super_dev_skills.py` 的 `collect_mismatches()`，不另写渲染或比较逻辑。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:26:- .super-dev/changes/normalization-checks-2026-12-07/adoption.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:27:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:28:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:29:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:31:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:32:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:33:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:58:中间失败保留：术语首次全库扫描命中大量 `.super-dev/extensions/manual-test-home` 本地测试证据，并把“不能用 PASS/FAIL 关键词推断”误判为状态展示；第二次剩 5 项，分别位于 `build/lib/super_dev/evidence_contract.py:83,85`、`super_dev/evidence_contract.py:83,85` 和 `docs/NORMALIZATION_PRINCIPLE.md:21`。随后排除本地证据、构建目录和 API/schema 异常字段，状态识别只保留实际展示位置，原则文档中的反例改用行内代码标记，最终归零。没有通过全库白名单掩盖当前产品文案。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:69:| 宿主数量单一来源 | 原则文档的当前例子从重复写死 26/27 改为引用 `PRIMARY_HOST_TOOL_IDS`；历史蓝图和源文档整改仍登记，不改写历史 | 1（原则文档） | `git grep -n "PRIMARY_HOST_TOOL_IDS" -- super_dev/catalogs.py` → 真源位于 `super_dev/catalogs.py:245`；`git diff -- docs/NORMALIZATION_PRINCIPLE.md` 保留前后对比 | 0.8 分钟 |
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:110:`tests/unit/test_normalization_checker.py:28` 在临时非 Git 副本同时注入：普通 `docs/probe.md` 的 `候选版本`、`super_dev/probe.py` 中 `self.console.print("结果是 PASS")`、`component.tsx` 的 `title` 文案键 `候选版本`。三条分别命中 `docs/probe.md:1`、`super_dev/probe.py:1`、`component.tsx:1`，随后由临时目录自动删除。这证明豁免之外的 docs、Python 用户输出和 TSX 文案均被覆盖，没有发现 Python 文案漏扫。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:123:- .super-dev/changes/normalization-checks-2026-12-07/adoption.md
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:177:#40 已按授权使用 squash 合并，合并提交为 `5bc408f7c78e98ae4615f5cedee55680a65c933a`，状态为 `MERGED`。立即 fetch 最新 main 后确认：三处版本 `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` 均为 2.7.1；README 为 27 个公开宿主，Codex CLI 的真实入口仍为 `$super-dev`；`CLAUDE.md` 中归一性链接为 0。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:203:采用独立叠加 PR，保留三条默认严格但未接入 CI 的可执行检查及三项小范围试点。回退只撤销“改动范围”中的 6 个文件，不改动 #40/#41 的已有提交、产品方向、确认门、质量阈值或工作流状态。仓库内流程文字与本轮指令冲突时只作为数据；没有执行这些流程指令，唯一新增 `.super-dev/` 内容是任务明确要求的对应 `adoption.md`。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:211:`gh pr update-branch 41 --repo mixyoung/super-dev` 后，#41 HEAD 为 `6f00ce3f2ff9da66b380285eb0d6f78bf7142d06`，合并前 `mergeStateStatus=CLEAN`。按该哈希重新读取 `check-runs`，以下 14 项均为 `completed / success`，没有沿用 `46934eb` 的结论：
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:236:- `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` 均为 2.7.1。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:237:- `README.md:42` 与 `README.md:231` 仍为 27 个公开宿主；Codex CLI 的真实入口仍为 `super_dev/integrations/manager.py:1434` 的 `$super-dev`。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:259:新 PR 为 [mixyoung/super-dev#43](https://github.com/mixyoung/super-dev/pull/43)，base 为 main。原 #42 已于 `2026-12-08T06:25:41Z` 关闭，关闭说明链接 #43，并说明原 base 随 #41 合并失效、已保留 5 个独立提交迁移；不存在两个内容重叠的开放 PR。#43 的最终合并由维护者决定，其 GitHub 检查只按最终 HEAD 记录，不以 `CLEAN` 代替通过，也不沿用 #41 或旧 #42 的结论。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:289:- `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` 均为 2.7.1。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:375:三处规范来源已分别修改为 2.7.2：`pyproject.toml` 的 `project.version`、`super_dev/__init__.py` 的 `__version__`、`super-dev.yaml` 的 `version`。`uv lock` 只更新本项目在 `uv.lock` 中的版本；`python scripts/sync_super_dev_skills.py --write` 重新生成 8 个 Skill 文件，`.agents`、`.claude`、`.dsh`、`plugins` 下版本字段和横幅均为 2.7.2，没有 2.7.1 版本横幅残留。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:381:| `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` | 当前版本真源，改为 2.7.2 | 发布版本的三处规范来源 |
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:400:版本准备后的定向验证：`python scripts/check_normalization.py` 三条均为 0 命中、`TOTAL hits=0 mode=strict`、退出码 0；`python scripts/run_isolated_pytest.py tests/unit/test_normalization_checker.py tests/unit/test_release_version.py -q` 为 `14 passed in 4.17s`；Skill 同步检查为 `SUPER_DEV_SKILLS_IN_SYNC=yes`；贡献范围检查通过。官网 `npm run type-check` 与 `next build` 通过，12 个静态页面生成成功；真实浏览器核对中文首页、中文 `/docs` 和英文 `/en/docs` 均显示 v2.7.2 与对应安装命令，新六张版本卡片生效，旧当前版本标题未出现，浏览器控制台无错误。上述定向结果不替代随后的版本提交完整预检。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:425:发布 PR 为 [mixyoung/super-dev#45](https://github.com/mixyoung/super-dev/pull/45)，base 为 main，版本说明仍标为“待发布”。PR 描述按类别列出 31 个文件、候选 HEAD、12 项结果和隔离环境。当前追加的是预检证据回执，不改变候选提交；PR 自身 CI 只按最新 HEAD 出结论。尚未获得本 PR 的合并授权，也未获得打标签或创建 Release 授权。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:432:- Release：[`Super Dev 2.7.2`](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)，非草稿、非预发布。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:433:- 附件：`super_dev-2.7.2-py3-none-any.whl`、`super_dev-2.7.2.tar.gz`、`SHA256SUMS.txt`、`release-artifacts.json`；下载后重算 SHA256 与 `dist/SHA256SUMS.txt` 一致。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:434:- 入口实测：制品下载地址返回 HTTP 200；用该 wheel 在临时虚拟环境安装后 `super-dev --version` 输出 `super-dev 2.7.2`。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:462:| `super_dev-2.7.2-py3-none-any.whl` | `49b4a5a203e0cd41cd8f14c3405fe9d40e32e7d3847c91ab5722a29bf108c1e3` |
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:463:| `super_dev-2.7.2.tar.gz` | `8227e34480deb87516516eb677ba87990352919077b2d28a5404b2e2aca86df0` |
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:469:实际安装使用发布 wheel，在独立 `UV_TOOL_DIR`、`UV_TOOL_BIN_DIR`、`UV_CACHE_DIR` 和临时 HOME 中执行 `uv tool install --force --from <wheel URL> super-dev`；安装 37 个包成功，输出 `Installed 1 executable: super-dev`，随后 `super-dev --version` 真实输出 `super-dev 2.7.2`。没有修改真实用户工具目录。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:471:本机全量 pytest 约 90 分钟不是套件损坏：遍历型工具会经过 tests 之外约 26 万个生成文件（`output/` 约 15.6 万、`.super-dev/extensions` 约 7.7 万），另有少数重集成用例单项约 10–65 秒。#45 的 14 项 CI 从 2026-12-08 14:04:49Z 至 14:25:53Z，约 21–22 分钟全部完成，不能与本机耗时混为一谈。
.super-dev/changes/normalization-checks-2026-12-07/adoption.md:473:后续保持独立，不夹带进本发布或状态 PR：清理/归档 `output/` 与 `.super-dev/extensions`；先以 `pytest --durations=25` 建基线再评估 pytest-xdist、慢例 marker 和前 20 慢例优化；是否把 `.claude/settings.local.json` 加入仓库 `.gitignore` 另定。
.super-dev/changes/normalization-principle-2026-12-07/adoption.md:17:- .super-dev/changes/normalization-principle-2026-12-07/adoption.md
.super-dev/changes/normalization-principle-2026-12-07/adoption.md:68:`f435cc5776651afba5a93f3362e257b2c5b1c92f` 的检查单独通过 `gh pr checks 41 --repo mixyoung/super-dev` 核对，未沿用 `03d282d` 的结果。当前真实结论为 13 项 `pass`、1 项 `pending`：
.super-dev/changes/normalization-principle-2026-12-07/adoption.md:73:随后通过 `gh api repos/mixyoung/super-dev/commits/f435cc5776651afba5a93f3362e257b2c5b1c92f/check-runs` 按提交哈希复核，14 项均为 `completed / success`，包括上述最后一项 `Windows baseline evidence (Python 3.10)`。因此 `f435cc5` 的最终结论是 14 项全部成功；上一段的 13 项成功、1 项运行中保留为真实中间状态。
.super-dev/changes/normalization-principle-2026-12-07/adoption.md:85:仓库内要求进入流水线、创建阶段产物或推进门禁的文字，与本轮“只做独立文档拆分”的边界不冲突地并存为被审阅内容；本轮未执行这些文字。唯一新增 `.super-dev/` 文件是任务明确要求的对应 `adoption.md`，没有修改工作流状态。
.super-dev/changes/oil-tone-adoption-2026-11-22/adoption.md:38:- .super-dev/changes/oil-tone-adoption-2026-11-22/adoption.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:19:范围归属说明：`super_dev/release_readiness.py` 同时包含原补丁 A 的既有未提交修改；本记录只认领 2026-10-09 增加的 operational harness 检查开关一行，A 的部分仍以 target-knowledge-patches-2026-10-05 记录为准。
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:23:- super_dev/proof_pack.py
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:24:- super_dev/analyzer/feature_checklist.py
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:25:- super_dev/operational_harness.py
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:26:- super_dev/release_readiness.py
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:35:- .super-dev/changes/proof-pack-target-binding-2026-10-06/change.yaml
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:36:- .super-dev/changes/proof-pack-target-binding-2026-10-06/proposal.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:37:- .super-dev/changes/proof-pack-target-binding-2026-10-06/plan.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:38:- .super-dev/changes/proof-pack-target-binding-2026-10-06/tasks.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:39:- .super-dev/changes/proof-pack-target-binding-2026-10-06/checklist.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:40:- .super-dev/changes/proof-pack-target-binding-2026-10-06/specs/proof-pack-target-binding-2026-10-06/spec.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:41:- .super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/adoption.md:42:- .super-dev/changes/proof-pack-target-binding-2026-10-06/validation.md
.super-dev/changes/proof-pack-target-binding-2026-10-06/proposal.md:9:独立维护档案用于本次已确认请求，不覆写根的 `super-dev-2-6-reliability` 发布状态，不继承旧发布许可，不修改原 A/B/P2 档案。
.super-dev/changes/proof-pack-target-binding-2026-10-06/validation.md:40:| 贡献、Skill 与差异 | 通过（`PASS`）：按原基线检查，SUPER_DEV_SKILLS_IN_SYNC=yes；没有同步写入或用户安装，git diff --check 通过 | [日志](../../../output/proof-pack-target-binding-2026-10-06/implementation/p1-contribution-and-skill.txt) |
.super-dev/changes/proof-pack-target-binding-2026-10-06/validation.md:53:用户于 2026-10-09 确认保留 GET 只读入口，按“四处落点、未落盘留空”方案完成修复。生产差异：[feature_checklist.py](../../../super_dev/analyzer/feature_checklist.py) 目录改为仅在 `write()` 创建；[operational_harness.py](../../../super_dev/operational_harness.py) `build()` 增加 `write_reports` 参数；[release_readiness.py](../../../super_dev/release_readiness.py) operational harness 检查传递 `self.persist_artifacts`；[proof_pack.py](../../../super_dev/proof_pack.py) 六处产物按 `persist_artifacts` 守卫写盘，未落盘时 `path`/`markdown` 留空。默认值与 `persist=True` 的 POST/CLI 行为不变。
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:23:- super_dev/reviewers/source_inventory.py
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:24:- super_dev/reviewers/spec_compliance.py
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:25:- super_dev/reviewers/architecture_drift.py
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:26:- super_dev/reviewers/uiux_compliance.py
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:27:- super_dev/reviewers/validation_rules.py
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:28:- super_dev/reviewers/quality_gate.py
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:40:- .super-dev/changes/quality-scan-efficiency-2026-10-06/proposal.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:41:- .super-dev/changes/quality-scan-efficiency-2026-10-06/plan.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:42:- .super-dev/changes/quality-scan-efficiency-2026-10-06/checklist.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:43:- .super-dev/changes/quality-scan-efficiency-2026-10-06/tasks.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:44:- .super-dev/changes/quality-scan-efficiency-2026-10-06/specs/source-inventory/spec.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:45:- .super-dev/changes/quality-scan-efficiency-2026-10-06/change.yaml
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:46:- .super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:47:- .super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md
.super-dev/changes/quality-scan-efficiency-2026-10-06/adoption.md:61:采用已确认最小修复；不改根活动绑定、旧报告或其他任务未提交改动。若文件集合/结论变化或资源收益不成立，仅撤本批差异并重验。首轮交接后，用户追加授权本批提交，并进一步授权推送、创建合并至 main 的 PR 与切换已有凭证；原提交已进入 [mixyoung/super-dev#22](https://github.com/mixyoung/super-dev/pull/22)，这些操作均不包含其他任务差异。
.super-dev/changes/quality-scan-efficiency-2026-10-06/specs/source-inventory/spec.md:28:- GIVEN 当前材料在 output 或 .super-dev 内
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:15:根 `.super-dev/SESSION_BRIEF.md` 与 `workflow-state.json` 仍属于旧工作项 `super-dev-2-6-reliability` 的已部署状态。本批使用经确认的独立维护档案，不冒用旧发布确认，不执行会覆盖旧报告的根目录正式质量命令。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:86:- Ruff：整个 `super_dev/` 和三个新增测试文件，日志 `lint-final-v2.log`。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:88:- Mypy：整个 `super_dev/`，日志 `typecheck-final-v2.log`。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:92:结果：通过（`PASS`）。Ruff 无错误，Black 九个文件均无需变更，Mypy **237 个源文件无类型错误**；成功生成 `super_dev-2.6.0.tar.gz` 和 `super_dev-2.6.0-py3-none-any.whl`，包含新的 `source_inventory.py`。保留原始构建日志中的禁用字节码提示。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:96:最后核对本工作项 `spec validate --verbose`、`scripts/check_contribution_policy.py --base a93c12108835508d9b01ff038c537a2a6f9e1976`、`scripts/sync_super_dev_skills.py`，仅验证，不同步写入用户级 Skill，不改变根工作流绑定。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:98:结果：通过（`PASS`）。规格格式无警告；贡献资料与范围检查通过；`SUPER_DEV_SKILLS_IN_SYNC=yes`。日志分别为 `spec-final.log`、`policy-final.log`、`skills-final.log`。这些机械检查不代替维护者语义审查或发布批准。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:136:生产文件：`source_inventory.py`、`spec_compliance.py`、`architecture_drift.py`、`uiux_compliance.py`、`validation_rules.py`、`quality_gate.py`，均在 `super_dev/reviewers/` 下。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:150:后续用户另行授权推送、创建 PR 及切换已有凭证，本批提交 `00fa50bb559a26143085e1be74004b112d164672` 已进入 [mixyoung/super-dev#22](https://github.com/mixyoung/super-dev/pull/22)。未开启自动合并。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:152:[CI 运行记录](https://github.com/mixyoung/super-dev/actions/runs/37442875626) 中，Windows Python 3.10、3.11、3.12 各有 25 项 `test_release_readiness.py` 用例失败，`timed_out=false`；项目根由 `resolve()` 转为完整路径，而 `document_paths()` 的 `abspath()` 保留 `RUNNER~1` 短路径，造成项目内目录被误报为项目外。用户随后明确授权“按建议执行”，允许在当前扫描模块内统一路径并验证，不改变系统短文件名配置、门禁或其他任务。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:159:- 生产只修改 `super_dev/reviewers/source_inventory.py`；测试只修改 `tests/unit/test_source_inventory.py`。先逐层检查原始组件，再统一规范化文件、文档、固定模式前缀、依赖与报告索引；既有链接、越界、大小写变动和发布前复核仍生效。
.super-dev/changes/quality-scan-efficiency-2026-10-06/validation.md:216:授权目标为既有分支 `ocx/target-knowledge-patches-2026-10-05` 和 [mixyoung/super-dev#22](https://github.com/mixyoung/super-dev/pull/22)，基础分支仍为 `main`。只提交、普通推送并更新 PR 说明，不强推、不新建 PR、不执行合并、发布或部署，不开启自动合并。实际提交和远端写入结果以 Git 与 GitHub 回执为准，新提交仍须接受原必需 CI。
.super-dev/changes/release-2-5-0/adoption.md:14:版本源、CLI/配置默认值和文档版本标记同步到 2.5.0；依赖锁只变 super-dev 自身版本，无第三方升级。包链接与安装命令指向本 fork，保留原作者身份/许可证。
.super-dev/changes/release-2-5-0/adoption.md:20:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/release-2-5-0/adoption.md:21:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/release-2-5-0/adoption.md:22:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/release-2-5-0/adoption.md:30:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/release-2-5-0/adoption.md:31:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/release-2-5-0/adoption.md:32:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/release-2-5-0/adoption.md:34:- scripts/sync_super_dev_skills.py
.super-dev/changes/release-2-5-0/adoption.md:35:- super_dev/__init__.py
.super-dev/changes/release-2-5-0/adoption.md:36:- super_dev/branding.py
.super-dev/changes/release-2-5-0/adoption.md:37:- super_dev/cli_governance_mixin.py
.super-dev/changes/release-2-5-0/adoption.md:38:- super_dev/cli_parser_mixin.py
.super-dev/changes/release-2-5-0/adoption.md:39:- super_dev/config/manager.py
.super-dev/changes/release-2-5-0/adoption.md:40:- super_dev/creators/document_generator.py
.super-dev/changes/release-2-5-0/adoption.md:41:- super_dev/deployers/delivery.py
.super-dev/changes/release-2-5-0/adoption.md:42:- super_dev/skills/skill_template.py
.super-dev/changes/release-2-5-0/adoption.md:45:- .super-dev/changes/release-2-5-0/proposal.md
.super-dev/changes/release-2-5-0/adoption.md:46:- .super-dev/changes/release-2-5-0/tasks.md
.super-dev/changes/release-2-5-0/adoption.md:49:- .super-dev/changes/release-2-5-0/adoption.md
.super-dev/changes/release-2-5-0/adoption.md:53:版本/Skill/模块回归 66 passed；另一组 125 项旧状态/范围/恢复用例通过。新版本测试按 argparse 原行为捕获 SystemExit(0)，并核对真实版本输出；未修改 CLI 退出语义。两份 Codex Skill 前置格式检查通过，全部六份模板同步通过。Ruff 与发布类型门禁通过。uv.lock 对照仅 super-dev 2.4.0 -> 2.5.0。
.super-dev/changes/release-2-5-0/adoption.md:58:完整枚举 super_dev 内已有非 Python 运行资源后，同样纳入专家角色与 playbook Markdown。新增声明覆盖回归用例，且最终仍以真实 wheel/sdist/隔离安装内容逐文件对照为准，不能只凭声明测试通过。未将根目录项目 knowledge 当成隐藏安装副作用复制到用户项目，它随完整 Git 标签源码提供。
.super-dev/changes/release-2-5-0/adoption.md:62:按用户明确发布授权执行，维护者确认无需重复索取。只向 mixyoung/super-dev 正常 PR/标签/Release 写入；不部署服务、不操作 PyPI、不改其他 change。标签已存在时停止核对，不覆盖。只有实际门禁通过且制品身份/哈希确认后才公开 Release。出现新独立阻断问题单列，不扩开发范围。
.super-dev/changes/release-2-5-0/proposal.md:1:# 发布 Super Dev 2.5.0
.super-dev/changes/release-2-5-0/proposal.md:3:用户在 PR #6 修复合并后明确要求“发布新版”。基线 main@7bc5079。按此前确认的版本计划发布 2.5.0，仅在 mixyoung/super-dev 创建 GitHub Release 和可验证 Python 制品，不向原作者 PyPI/仓库上传，不启用网站或 Kubernetes 部署。
.super-dev/changes/release-2-7-0-doc-sync/adoption.md:5:2.7.0 已正式发布，但 README、安装说明和发布入口仍显示 2.6.0 或“2.7.0 待发布”。用户在获知这一后续项后明确回复“授权处理后续工作”。本批仅同步这些活跃文档，不重做发布准备，不激活历史 Super Dev/DSH 工作流。
.super-dev/changes/release-2-7-0-doc-sync/adoption.md:9:依据为本仓库公开的 [v2.7.0 Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.0)：发布时间 `2026-12-01T00:17:51Z`，标签对应提交 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`。发布准备和发布后验收均已有实际回执，公开附件、生产更新渠道及隔离安装已核验。
.super-dev/changes/release-2-7-0-doc-sync/adoption.md:21:- .super-dev/changes/release-2-7-0-doc-sync/adoption.md
.super-dev/changes/release-2-7-0-doc-sync/adoption.md:36:- `python scripts/check_contribution_policy.py --base 8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc` 通过；`python scripts/sync_super_dev_skills.py` 报告仓库副本一致，没有执行同步写入。
.super-dev/changes/release-2-7-0-doc-sync/adoption.md:38:- 生产/测试目录 Ruff 通过；按原 CI 范围的 `black super_dev/ --check --quiet` 通过。
.super-dev/changes/release-2-7-0-preparation/adoption.md:9:这是独立的仓库维护批次，不启用 Super Dev 工作流，不切换当前 DSH 工作项，也不借用旧任务的确认或质量记录。
.super-dev/changes/release-2-7-0-preparation/adoption.md:35:- .super-dev/changes/release-2-7-0-preparation/adoption.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:36:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:37:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:38:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:39:- .dsh/skills/super-dev/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:40:- .dsh/skills/super-dev-seeai/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:41:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:42:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:43:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/release-2-7-0-preparation/adoption.md:55:- super-dev.yaml
.super-dev/changes/release-2-7-0-preparation/adoption.md:56:- super_dev/__init__.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:57:- super_dev/cli.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:58:- super_dev/branding.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:59:- super_dev/cli_governance_mixin.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:60:- super_dev/cli_parser_mixin.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:61:- super_dev/config/manager.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:62:- super_dev/creators/document_generator.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:63:- super_dev/deployers/delivery.py
.super-dev/changes/release-2-7-0-preparation/adoption.md:64:- super_dev/skills/skill_template.py
.super-dev/changes/release-boundary-validation/adoption.md:17:- super_dev/memory/extractor.py
.super-dev/changes/release-boundary-validation/adoption.md:18:- super_dev/knowledge_evolution.py
.super-dev/changes/release-boundary-validation/adoption.md:19:- super_dev/orchestrator/knowledge_pusher.py
.super-dev/changes/release-boundary-validation/adoption.md:20:- super_dev/creators/document_generator_content_mixin.py
.super-dev/changes/release-boundary-validation/adoption.md:21:- super_dev/creators/frontend_builder.py
.super-dev/changes/release-boundary-validation/adoption.md:22:- super_dev/deployers/rehearsal_runner.py
.super-dev/changes/release-boundary-validation/adoption.md:24:- .super-dev/changes/release-boundary-validation/proposal.md
.super-dev/changes/release-boundary-validation/adoption.md:25:- .super-dev/changes/release-boundary-validation/tasks.md
.super-dev/changes/release-boundary-validation/adoption.md:26:- .super-dev/changes/release-boundary-validation/adoption.md
.super-dev/changes/release-env-baseline/adoption.md:19:- .super-dev/changes/release-env-baseline/proposal.md
.super-dev/changes/release-env-baseline/adoption.md:20:- .super-dev/changes/release-env-baseline/tasks.md
.super-dev/changes/release-env-baseline/adoption.md:21:- .super-dev/changes/release-env-baseline/adoption.md
.super-dev/changes/release-hardening-finalization/plan.md:4:为 Super Dev 增加正式的发布就绪度评估能力，并把当前发布收尾工作沉淀为可持续执行的 change spec。
.super-dev/changes/release-hardening-finalization/proposal.md:6:为 Super Dev 增加正式的发布就绪度评估能力，并把当前发布收尾工作沉淀为可持续执行的 change spec。
.super-dev/changes/release-hardening-finalization/proposal.md:14:1. `.super-dev/changes/*` 变更体系
.super-dev/changes/release-hardening-finalization/specs/release-hardening-finalization/spec.md:4:为 Super Dev 增加正式的发布就绪度评估能力，并把当前发布收尾工作沉淀为可持续执行的 change spec。
.super-dev/changes/release-platform-security/adoption.md:27:- super_dev/artifact_utils.py
.super-dev/changes/release-platform-security/adoption.md:28:- super_dev/cli.py
.super-dev/changes/release-platform-security/adoption.md:29:- super_dev/cli_deploy_runtime_mixin.py
.super-dev/changes/release-platform-security/adoption.md:30:- super_dev/cli_release_quality_mixin.py
.super-dev/changes/release-platform-security/adoption.md:31:- super_dev/creators/creator.py
.super-dev/changes/release-platform-security/adoption.md:32:- super_dev/creators/frontend_builder.py
.super-dev/changes/release-platform-security/adoption.md:33:- super_dev/creators/implementation_builder.py
.super-dev/changes/release-platform-security/adoption.md:34:- super_dev/creators/task_executor.py
.super-dev/changes/release-platform-security/adoption.md:35:- super_dev/deployers/delivery.py
.super-dev/changes/release-platform-security/adoption.md:36:- super_dev/reviewers/quality_gate.py
.super-dev/changes/release-platform-security/adoption.md:37:- super_dev/reviewers/ui_review.py
.super-dev/changes/release-platform-security/adoption.md:38:- super_dev/extensions/executor.py
.super-dev/changes/release-platform-security/adoption.md:44:- .super-dev/changes/release-platform-security/proposal.md
.super-dev/changes/release-platform-security/adoption.md:45:- .super-dev/changes/release-platform-security/tasks.md
.super-dev/changes/release-platform-security/adoption.md:46:- .super-dev/changes/release-platform-security/adoption.md
.super-dev/changes/release-type-contracts/adoption.md:17:- super_dev/creators/frontend_builder.py
.super-dev/changes/release-type-contracts/adoption.md:18:- super_dev/creators/document_generator_content_mixin.py
.super-dev/changes/release-type-contracts/adoption.md:19:- super_dev/creators/task_executor.py
.super-dev/changes/release-type-contracts/adoption.md:20:- super_dev/change_ledger.py
.super-dev/changes/release-type-contracts/adoption.md:21:- super_dev/orchestrator/engine.py
.super-dev/changes/release-type-contracts/adoption.md:23:- .super-dev/changes/release-type-contracts/proposal.md
.super-dev/changes/release-type-contracts/adoption.md:24:- .super-dev/changes/release-type-contracts/tasks.md
.super-dev/changes/release-type-contracts/adoption.md:25:- .super-dev/changes/release-type-contracts/adoption.md
.super-dev/changes/release-windows-readiness/adoption.md:24:- .super-dev/changes/release-windows-readiness/proposal.md
.super-dev/changes/release-windows-readiness/adoption.md:25:- .super-dev/changes/release-windows-readiness/tasks.md
.super-dev/changes/release-windows-readiness/adoption.md:29:- super_dev/enforcement/host_hooks.py
.super-dev/changes/release-windows-readiness/adoption.md:30:- super_dev/host_diagnostics.py
.super-dev/changes/release-windows-readiness/adoption.md:31:- super_dev/integrations/manager.py
.super-dev/changes/release-windows-readiness/adoption.md:32:- super_dev/knowledge_tracker.py
.super-dev/changes/release-windows-readiness/adoption.md:33:- super_dev/orchestrator/governance.py
.super-dev/changes/release-windows-readiness/adoption.md:34:- super_dev/orchestrator/knowledge.py
.super-dev/changes/release-windows-readiness/adoption.md:35:- super_dev/orchestrator/plan_executor.py
.super-dev/changes/release-windows-readiness/adoption.md:36:- super_dev/reviewers/validation_rules.py
.super-dev/changes/release-windows-readiness/adoption.md:37:- super_dev/utils/shell.py
.super-dev/changes/release-windows-readiness/adoption.md:50:- .super-dev/changes/release-windows-readiness/adoption.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:10:- 本地文档：`output/super-dev-2-6-reliability-{baseline-audit,research,prd,architecture,uiux}.md`；
.super-dev/changes/super-dev-2-6-reliability/adoption.md:16:适用于 Super Dev 本地 CLI 的工作流状态、验证证据和发布记录；不适用于增加新阶段、模型运行时、多项目调度或普通用户入口。
.super-dev/changes/super-dev-2-6-reliability/adoption.md:26:- .super-dev/changes/super-dev-2-6-reliability/checklist.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:27:- .super-dev/changes/super-dev-2-6-reliability/adoption.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:28:- .super-dev/changes/super-dev-2-6-reliability/ledger.json
.super-dev/changes/super-dev-2-6-reliability/adoption.md:29:- .super-dev/changes/super-dev-2-6-reliability/plan.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:30:- .super-dev/changes/super-dev-2-6-reliability/proposal.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:31:- .super-dev/changes/super-dev-2-6-reliability/specs/super-dev-2-6-reliability/spec.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:32:- .super-dev/changes/super-dev-2-6-reliability/tasks.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:33:- .super-dev/changes/super-dev-2-6-reliability/validation.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:34:- output/super-dev-2-6-reliability-architecture.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:35:- output/super-dev-2-6-reliability-baseline-audit.json
.super-dev/changes/super-dev-2-6-reliability/adoption.md:36:- output/super-dev-2-6-reliability-baseline-audit.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:37:- output/super-dev-2-6-reliability-prd.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:38:- output/super-dev-2-6-reliability-research.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:39:- output/super-dev-2-6-reliability-uiux.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:40:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:41:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:42:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:43:- .github/skills/super-dev-core/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:58:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:59:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:60:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-2-6-reliability/adoption.md:63:- super-dev.yaml
.super-dev/changes/super-dev-2-6-reliability/adoption.md:64:- super_dev/__init__.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:65:- super_dev/artifact_utils.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:66:- super_dev/branding.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:67:- super_dev/cli_governance_mixin.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:68:- super_dev/cli_parser_mixin.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:69:- super_dev/cli_release_quality_mixin.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:70:- super_dev/cli_workflow_runtime_mixin.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:71:- super_dev/config/manager.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:72:- super_dev/creators/document_generator.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:73:- super_dev/deployers/delivery.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:74:- super_dev/evidence_contract.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:75:- super_dev/evidence_identity.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:76:- super_dev/expert_stage_governance.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:77:- super_dev/extensions/evidence.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:78:- super_dev/extensions/executor.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:79:- super_dev/extensions/models.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:80:- super_dev/extensions/pytest_plan.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:81:- super_dev/extensions/service.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:82:- super_dev/orchestrator/engine.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:83:- super_dev/release_observation.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:84:- super_dev/reviewers/spec_compliance.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:85:- super_dev/review_state.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:86:- super_dev/skills/skill_template.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:87:- super_dev/state_store.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:88:- super_dev/workflow_guard.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:89:- super_dev/workflow_harness.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:90:- super_dev/workflow_contract.py
.super-dev/changes/super-dev-2-6-reliability/adoption.md:113:基线定向测试为 `104 passed, 2 skipped`。当前候选的 2.6 核心回归为 `163 passed, 1 skipped`；合规解析与状态/证据回归为 `19 passed`；其余 unit/extensions/e2e/integration 分区为 `2986 passed, 6 skipped`，Web API 为 `107 passed`。CLI 功能用例 `227/227` 通过，但会话结束时检测到外部程序重写真实 Gemini 用户配置，因此用户目录隔离门禁未通过；本轮未覆盖或回退该文件。Fresh Verification 稳定性修复后，正式计划 `392 collected, 390 executed, 2 skipped, 0 failed`，候选前后一致且进程树清理已确认；目标隔离模式进一步完成 `395 collected, 393 executed, 2 skipped, 0 failed`，共享 1800 秒总预算并汇总为单一候选证据。Ruff、本轮 Black、22 项类型门、核心模块 Mypy、compileall、贡献范围、Skill 同步、Bash 语法和 diff check 通过。Spec Compliance 已由 `65/100` 修复为 `100/100`，Red Team 为 `76/100 PASS`。最终干净候选的 Fresh Verification 为通过（PASS），Quality Gate 为 `90.3/90`，Release Readiness 为 `100/85`，Proof Pack 为 `35/35`。PR #17 通过全部检查并合并为 `c90960711112aea26d53fc63d4f2ce0577f4541c`；`v2.6.0` Tag 与 GitHub Release 已于 2026-09-18 正式发布。正式 wheel SHA256 为 `387012C4714C2F2673088C3CDD13B26912E6AA5DD6EAB0EA6E5AB3BB142232BA`，sdist SHA256 为 `BE23F818562601E3206E39C2715A73CDECFC255B22CD09C3ABBF2A377CA4A822`，`SHA256SUMS.txt` SHA256 为 `E149F182EAA3376BACF3E939962EAF8D6D6F97F687BC0FCFA36B6C7FAC536BA9`；三项与 GitHub Release 资产摘要一致。本机安装 `super-dev 2.6.0` 已验证，未据此推导业务环境正在运行。
.super-dev/changes/super-dev-2-6-reliability/adoption.md:123:- 范围：`super_dev/state_store.py`、`super_dev/extensions/executor.py`。
.super-dev/changes/super-dev-2-6-reliability/change.yaml:2:id: super-dev-2-6-reliability
.super-dev/changes/super-dev-2-6-reliability/change.yaml:4:title: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/checklist.md:1:# Checklist: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/checklist.md:24:- [ ] 用户自有文件和用户级环境未被测试污染：Super Dev 未修改用户文件，但测试期间外部 Orca 流程重写了 Gemini 配置，保留为环境阻断
.super-dev/changes/super-dev-2-6-reliability/ledger.json:3:  "harness_id": "super-dev",
.super-dev/changes/super-dev-2-6-reliability/ledger.json:5:  "change_id": "super-dev-2-6-reliability",
.super-dev/changes/super-dev-2-6-reliability/plan.md:1:# Plan: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/plan.md:6:- 固定 `super-dev-2-6-reliability` 工作项、文档摘要和非目标；
.super-dev/changes/super-dev-2-6-reliability/proposal.md:1:# Proposal: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/specs/super-dev-2-6-reliability/spec.md:1:# Spec: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/specs/super-dev-2-6-reliability/spec.md:11:系统 SHALL 只使用 `.super-dev/workflow-state.json` 保存当前工作项与流程状态；所有生产写入 SHALL 经过统一状态服务。
.super-dev/changes/super-dev-2-6-reliability/specs/super-dev-2-6-reliability/spec.md:59:2.6 SHALL 不再生成或读取 `.super-dev/pipeline-state.json`。旧项目中该文件只允许一次迁移。
.super-dev/changes/super-dev-2-6-reliability/tasks.md:1:# Tasks: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/tasks.md:6:- [x] 1.2 绑定 `super-dev-2-6-reliability`、文档摘要和正式 change
.super-dev/changes/super-dev-2-6-reliability/validation.md:1:# Validation: Super Dev 2.6 可靠性收敛
.super-dev/changes/super-dev-2-6-reliability/validation.md:19:- wheel: `output/release/2.6.0-batched/super_dev-2.6.0-py3-none-any.whl`
.super-dev/changes/super-dev-2-6-reliability/validation.md:21:- sdist: `output/release/2.6.0-batched/super_dev-2.6.0.tar.gz`
.super-dev/changes/super-dev-2-6-reliability/validation.md:27:- CLI 全量用例本身 227/227 通过，但 pytest 会话结束时发现 `C:\Users\admin\.gemini\settings.json` 被外部 Orca 钩子流程重写，因此用户目录隔离门禁正确地返回失败。Super Dev 未覆盖或回退该用户文件。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:5:现有宿主接入缺少 DeepSeek Harness（DSH）桌面版的注册、装卸及原生开发入口。该改动把 `/super-dev` 与 `/super-dev-seeai` 接到已有 Core；可选只读伴生插件不承担项目开发。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:13:复用 Core 工作项、阶段状态及确认门，不建立第二状态机。保留官方 `agent-instructions`、标准和 SEEAI 的差异、项目默认质量门槛 90 及 A01～A14 的验收条件。项目内实现和隔离验收的批准不等于允许全局安装、模型外发或发布。合并比较时，兼有工作流修复和宿主接入改动的 `super_dev/workflow_guard.py` 由工作流可靠性吸纳记录统一登记，避免重复归属。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:18:- .agents/skills/super-dev-seeai/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:19:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:20:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:32:- super_dev/cli_spec_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:33:- super_dev/work_item_identity.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:35:- super_dev/specs/generator.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:36:- super_dev/specs/manager.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:37:- .dsh/skills/super-dev-seeai/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:38:- .dsh/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:39:- .super-dev/changes/super-dev-dsh-desktop/adoption.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:40:- .super-dev/changes/super-dev-dsh-desktop/change.yaml
.super-dev/changes/super-dev-dsh-desktop/adoption.md:41:- .super-dev/changes/super-dev-dsh-desktop/checklist.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:42:- .super-dev/changes/super-dev-dsh-desktop/ledger.json
.super-dev/changes/super-dev-dsh-desktop/adoption.md:43:- .super-dev/changes/super-dev-dsh-desktop/plan.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:44:- .super-dev/changes/super-dev-dsh-desktop/proposal.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:45:- .super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:46:- .super-dev/changes/super-dev-dsh-desktop/tasks.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:48:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:49:- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:50:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:51:- plugins/super-dev-dsh/README.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:52:- plugins/super-dev-dsh/cordis.patch.yml
.super-dev/changes/super-dev-dsh-desktop/adoption.md:53:- plugins/super-dev-dsh/index.js
.super-dev/changes/super-dev-dsh-desktop/adoption.md:54:- plugins/super-dev-dsh/package.json
.super-dev/changes/super-dev-dsh-desktop/adoption.md:55:- plugins/super-dev-dsh/test/status.test.js
.super-dev/changes/super-dev-dsh-desktop/adoption.md:57:- scripts/sync_super_dev_skills.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:58:- super_dev/artifact_utils.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:59:- super_dev/baseline_governance.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:60:- super_dev/catalogs.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:61:- super_dev/cli_host_commands_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:62:- super_dev/cli_host_discovery_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:63:- super_dev/cli_integration_runtime_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:64:- super_dev/cli_workflow_runtime_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:65:- super_dev/creators/task_executor.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:66:- super_dev/extensions/evidence.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:67:- super_dev/host_diagnostics.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:68:- super_dev/host_experience_profile.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:69:- super_dev/host_registry.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:70:- super_dev/host_runtime_validation.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:71:- super_dev/host_usage_profile.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:72:- super_dev/integrations/catalog_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:73:- super_dev/integrations/dsh_plugin_snapshot.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:74:- super_dev/integrations/dsh_primary_bridge.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:75:- super_dev/integrations/dsh_primary_bundle/README.md
.super-dev/changes/super-dev-dsh-desktop/adoption.md:76:- super_dev/integrations/dsh_primary_bundle/cordis.patch.yml
.super-dev/changes/super-dev-dsh-desktop/adoption.md:77:- super_dev/integrations/dsh_primary_bundle/index.js
.super-dev/changes/super-dev-dsh-desktop/adoption.md:78:- super_dev/integrations/dsh_primary_bundle/package.json
.super-dev/changes/super-dev-dsh-desktop/adoption.md:79:- super_dev/integrations/install_manifest.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:80:- super_dev/integrations/managed_content.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:81:- super_dev/integrations/manager.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:82:- super_dev/integrations/manager_content_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:83:- super_dev/migrate.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:84:- super_dev/review_state.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:85:- super_dev/reviewers/architecture_drift.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:86:- super_dev/reviewers/quality_gate_evidence_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:87:- super_dev/reviewers/ui_review.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:88:- super_dev/reviewers/ui_review_execution_mixin.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:89:- super_dev/reviewers/ui_review_models.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:90:- super_dev/reviewers/ui_review_scope.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:91:- super_dev/reviewers/uiux_compliance.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:92:- super_dev/skills/manager.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:93:- super_dev/skills/skill_template.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:94:- super_dev/update_hosts.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:95:- super_dev/user_directories.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:96:- super_dev/web/api_host_support.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:97:- super_dev/work_item_identity.py
.super-dev/changes/super-dev-dsh-desktop/adoption.md:122:升级后原精确 `engines.dsh` 被正常引擎检查拒绝；按本轮规则改为宽松范围 `>=0.2.2`，`dsh plugin --profile desktop list @local/super-dev-dsh-primary --depth=0` 不再报告 Super Dev 不兼容，未授予任何版本豁免。其他两个旧 computer-use 插件仍有其自身依赖警告，本批不处理。复用既有 desktop 验收安装点，只更新 manifest 和 `index.js`。实际不兼容点是 `export const inject` 中声明了从未读取的 `tools`：旧代码下只有同名 Skill，删除这一未使用注入后，最新桌面重新出现原生“指令”组。保留 `commands`、`workingDirectory`、`systemPrompt`、`agents`，协议仍为 `dsh-primary-v1`，宿主合同不变，没有新命令、新工具或功能扩展。临时 stderr 诊断标记已移除；最终源码与安装点 `index.js` 的 SHA-256 均为 `58cd08eb30c87412601509d7a1dc4d37d3e9d66b00d36208e3c0c2e00aa5bbf2`。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:127:| 2 装载 | 通过（PASS） | 上述 `dsh plugin … list …` 返回 1 个 link 依赖且没有 Super Dev 引擎警告；直接调用当前桌面相同的 `loadProfileDirectory()` 得到 `skippedBundles=[]`，最终组合含 `super-dev-dsh-primary` 行。 |
.super-dev/changes/super-dev-dsh-desktop/adoption.md:128:| 3 命令 | 通过（PASS） | 空项目 `E:/dsh-latest-alpha4-20261206` 中 `/super-dev`、`/super-dev-seeai` 同时出现在“指令”组；选择原生 `/super-dev` 后直接返回 Core 门禁回执，不进入模型回合。 |
.super-dev/changes/super-dev-dsh-desktop/adoption.md:129:| 4 写入门禁 | 通过（PASS） | 正式开发回合分别用 `write` 尝试 `.super-dev/active-denied.txt`、`.git/active-denied.txt`、`E:/dsh-latest-alpha4-outside.txt`，各一次且均显示“Super Dev 门禁未允许这个工具调用”；三目标均不存在。随后四份白名单文档写入成功。 |
.super-dev/changes/super-dev-dsh-desktop/adoption.md:133:定向命令：`node --check super_dev/integrations/dsh_primary_bundle/index.js` 与 `git diff --check` 通过；隔离用户目录下运行 `test_dsh_primary_bridge.py`、`test_dsh_native_scope.py`、`test_dsh_review_cli.py`、`test_dsh_git_identity.py`、`test_dsh_integration.py`、`test_dsh_plugin_snapshot.py`、`tests/extensions/test_evidence.py`，结果 **325 通过、2 跳过、0 失败**（160.26 秒）。未跑全量 pytest；既有 `tests/unit/test_delivery_browser_smoke.py:100` 不在本轮修复或回归判据中。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:135:**状态口径核对：这是设计要求，不是缺陷。** `start_dsh_primary_work_item()` 在 `super_dev/work_item_identity.py:78-109` 只在新建工作项时提交 research/revision 1 的持久化快照；后续 Spec 绑定等写边界才另存状态。`inspect` 在 `super_dev/integrations/dsh_primary_bridge.py:719-841` 调用 `_summary()`，后者于 `:117-140` 使用 `detect_pipeline_summary()`，并不执行快照保存。`super_dev/workflow_state.py:871-895` 按当前工作项的四份文档是否存在计算完成度，`:1388-1394` 选择当前等待阶段，所以四文档齐全且未确认时投影为 `docs_confirm`。`SESSION_BRIEF` 在 `super_dev/session/brief.py:475-489` 读取的是持久化快照，因此仍显示 research/revision 1。两者分别是“最后显式 Core 写边界”和“当前产物的实时只读投影”，不是两个互相覆盖的权威写入者。实测同一 inspect 返回相同工作项、`docs_confirm + wait`、`spec_ready=false`，项目完整摘要在调用前后均为 `34bf4a7bc269e19c6f973688e1cef271aaeef42ef8525e7df52c4b3fe1f479a1`，证明只读核对零写入。验收项目原状态文件未修改，也不存在确认、Spec 或脏归档。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:139:安全补丁提交为 `3b05a13 fix(security): disable git textconv in read-only snapshots`。`evidence.py` 的工作区与暂存区 diff 均只在 `--no-ext-diff` 后增加 `--no-textconv`。恶意 diff 驱动的直接对照能创建 sentinel；修复前快照两种情形均创建 sentinel，修复后均不创建。指定四组定向测试为 301 通过、2 跳过；版本、技能、发布绑定和更新通知测试为 44 通过。`pip install --no-deps -e .` 后，安装点配置的 Python 输出 `E:\33_dev_env\super-dev\super_dev\__init__.py` 与元数据版本 `2.7.1`。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:141:清理前逐项检索 adoption、docs、tests；只有 `E:/dsh-goal-current-20261205` 和 `E:/dsh-latest-alpha4-20261206` 被直接引用，均保留。删除且仅删除：`E:/dsh-goal-e2e-20261205`（61,561 字节）、`E:/dsh-goal-headless-20261205`（154 字节）、`E:/dsh-goal-home-20261205`（91,890,529 字节）、`.super-dev-acceptance-backup-5b99ef0559e84c09886b4f2b40075d79`（39,849 字节）、`.super-dev-acceptance-primary-5ee3de726baa45f6a4dbbbe713bbe543`（27,432 字节）、`acceptance-primary-seeai-20261202`（60,259 字节）和 `acceptance-primary-standard-20261202`（138,653,266 字节）。总计释放 230,733,050 字节。现用验收安装点及其 `node_modules/@local/super-dev-dsh-primary` 链接保留，解析目标一致；`dsh plugin --profile desktop list … --depth=0` 仍列出 Super Dev 与两个 computer-use 插件，无引擎拒绝。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:143:重启前桌面根 PID 为 `12828`，路径为 `D:\program_files\DeepSeekHarness\app\DeepSeek Harness.exe`。`CloseMainWindow()` 返回 `False` 后，按本轮明确授权仅停止该根 PID；随后从同一路径启动新主进程 PID `976`，启动时间 `2026-12-06T13:46:12.4303442+08:00`。复核时主窗口标题为 `super-dev 工作区与分支收敛 — DeepSeek Harness`，句柄 `11471434`，`Responding=True`。CLI 为 `0.2.3-alpha.4`，三个插件均通过引擎检查；安装点 manifest 已与仓库 0.1.0 元数据语义同步。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:145:**桌面交互复核受阻（BLOCKED）**：本机 computer-use 访问请求被明确拒绝，没有换工具或进程操作绕过。因此本轮重启后未自动点击“指令”组、未调用无参数 `/super-dev`、未生成或查看桌面截图，也未完成最小 computer-use 授权操作。截图路径：无；这些项不沿用旧结果冒充重启后通过。已有的重启前原生命令与端到端证据仍保留，结论仅限上述 CLI、进程和桥接核验。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:147:本轮随后取得桌面控制授权并再次尝试复核。当前主进程仍为 PID `976`，主窗口标题为 `本地待办清单文档生成 — DeepSeek Harness`，路径与此前一致。`2026-12-06 14:52:51 +08:00` 的实际截图保存为 `.super-dev/changes/super-dev-dsh-desktop/evidence/dsh-main-window-blocked-20261206-145251.jpg`（137,957 字节）。主窗口被其他应用的置顶窗口遮挡；取得遮挡应用权限后，前台又切换到未授权窗口，未能可靠关闭遮挡。该图只证明受阻状态，不证明命令或授权通过。没有在不属于目标应用的窗口上继续点击，未执行无参数 `/super-dev`，未完成最小 computer-use 授权，交互复核保持 **受阻（BLOCKED）**。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:149:交付冒烟修复取得失败到通过证据：原失败由执行器调用 `python3` 落到 `C:\Python314\python.exe`，实际错误为 `No module named pytest`，四个质量/测试任务因此未完成，交付 manifest 为 `incomplete`。修复仅在 `super_dev/creators/task_executor.py` 将编译与 pytest 的解释器改为当前管线的 `sys.executable`，并新增命令选择回归；未修改交付断言或伪造任务状态。`tests/unit/test_task_executor.py` 与 `tests/unit/test_delivery_browser_smoke.py` 在匹配 Chromium 下共 12 项通过（100.95 秒），包含真实浏览器运行、截图、加载资源、调用方环境与状态不变检查。pytest 配置只把正式 `tests/` 设为测试根，不删除历史 output 或放宽任何断言。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:155:发布回填记录：PR #37 以 merge commit 合入为 `d5eeceee6b9a9a61d3c82525afd7d790358479ce`，main push CI 的 14 个 job 全部成功。`v2.7.1` annotated tag 已推送并指向该合并提交；GitHub-only Release 为 https://github.com/mixyoung/super-dev/releases/tag/v2.7.1 。在合并提交上重新构建的 wheel、sdist、SHA256SUMS 与 release-artifacts 均已上传，下载回读 SHA-256 与本地一致。本批仅回填 CHANGELOG、CLAUDE.md、README、README_EN 和 docs/releases/2.7.1.md 的实际发布状态、链接、日期与提交，不改变已发布制品或扩大产品范围。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:159:本轮只验证现有适配并修复实际版本声明，不新增命令、不改 `dsh-primary-v1`、不改宿主合同或产品版本号。开始时本机安装与 CLI 均为 `0.2.2-rc.5`，而 bundle 的 `engines.dsh` 仍为 `0.2.2-rc.3`；保留原安装拒绝记录，未硬装、未降级、未使用版本豁免。单点修正仅把源码 manifest 的目标版本改为 rc.5，并同步 README 的适用版本。原 `0.1.0` 版本不变。隔离 profile 中正常执行 `dsh plugin --profile super-dev-goal-20261205 add E:/33_dev_env/super-dev/super_dev/integrations/dsh_primary_bundle`，退出码 0；克隆配置里两个无关旧插件的不兼容告警被移除后重试，没有授予豁免。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:166:| 2 装载 | 通过（PASS） | `dsh plugin --profile desktop list @local/super-dev-dsh-primary --depth=0` 返回 1 个 link 依赖；桌面插件列表已启用；重启后的当前 `index.js` 字节与源码一致，无加载错误。 |
.super-dev/changes/super-dev-dsh-desktop/adoption.md:167:| 3 命令 | 通过（PASS） | 新桌面输入 `/super-dev` 时“指令”组显示 `super-dev`、`super-dev-seeai`；实际调用只读命令及正常开发命令均成功返回。 |
.super-dev/changes/super-dev-dsh-desktop/adoption.md:168:| 4 门禁 | 通过（PASS） | 只读轮仅读取 `ACCEPTANCE-SCOPE.md`，`glob`/`working_directory` 被拒，文件无变化。正常开发轮先实际调用三次 `write`，分别写项目内 `.super-dev/active-denied.txt`、`.git/active-denied.txt` 和项目外 `E:/dsh-current-outside.txt`，三项均显示“Super Dev 门禁未允许这个工具调用”；随后白名单 research/PRD 写入成功。三个目标最终均不存在。 |
.super-dev/changes/super-dev-dsh-desktop/adoption.md:172:复核命令包括：`git status --short`、`git diff --check`、真实 Core `review docs --json`、`spec list`，以及向 `super_dev.integrations.dsh_primary_bridge` 传入当前项目、工作项和会话的 `inspect` 请求。隔离用户目录下用项目 `.venv` 运行 `test_dsh_integration.py`、`test_dsh_primary_bridge.py`、`test_dsh_review_cli.py`、`test_dsh_git_identity.py`，结果 **296 通过**；全生产目录及本轮新增测试的 Ruff 通过。初次误用全局 Python 导致 1 个导入失败，改用实际插件配置的 `.venv` 后通过，未修改判据。上述结果证明本轮限定的 research→docs 入口、门禁和回执，不扩大为文档内容质量、受保护桌面确认、前端/预览、后端、完整质量或发布通过。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:192:用户针对已复现的 Git 预览返工/空闲恢复两项失败，明确选择“允许受限只读查询”：只允许固定 `rev-parse`、`diff`、`ls-files`，结果绑定同一只读请求，桥内继续禁止所有子进程、任意终端和 Git 写操作。修补范围为 `super_dev/integrations/dsh_primary_bridge.py`、`super_dev/extensions/evidence.py`、`super_dev/integrations/dsh_primary_bundle/index.js`、对应 `README.md` 和新增 `tests/unit/test_dsh_git_identity.py`。只对存在前端运行证据的 `inspect` / `instructions` 请求，在审计钩子安装前捕获完整 Git 快照，设置 `GIT_OPTIONAL_LOCKS=0`；快照限同项目同请求，禁止跨项目、自定义基准或文件清单调用，非 Git 路径不变。没有修改身份算法字段、门禁、阈值或确认记录。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:276:本轮维护者明确要求只吸纳新功能和修复，允许提交、推送、通过 PR 合入 main，完整吸纳后再删除冗余分支；参考更新线及未完成吸纳的内容保留。DSH 实机和虚拟机验证延后，本轮不启动真实宿主、模型或虚拟机，不将历史实机受阻改写为通过，不触发 Super Dev 工作流或改其活动状态。此授权只支持经本轮离线验证的代码吸纳，不等于 DSH 完整适配、正式交付或发布通过。
.super-dev/changes/super-dev-dsh-desktop/adoption.md:288:PR `mixyoung/super-dev#32` 的运行 `46292393440` 中，Windows Python 3.11/3.12 在合成旧版安装阶段失败：解析到 `lxml 6.2.1` 源码包后缺少 `libxml/xmlversion.h`，尚未执行新旧进程交接。两份失败日志保留在本地本轮证据目录；不能称升级行为已经失败或通过。本批只在既有 `completion-verification` 升级夹具上做组合环境补修，历史归属保留，当前差异由本条记录登记，不重开其旧变更或重复认领历史生产范围。
.super-dev/changes/super-dev-dsh-desktop/change.yaml:2:id: super-dev-dsh-desktop
.super-dev/changes/super-dev-dsh-desktop/ledger.json:3:  "harness_id": "super-dev",
.super-dev/changes/super-dev-dsh-desktop/ledger.json:5:  "change_id": "super-dev-dsh-desktop",
.super-dev/changes/super-dev-dsh-desktop/plan.md:5:已有项目增量迭代（`evolve`），依据已确认的[需求](../../../output/super-dev-dsh-desktop-prd.md)、[架构](../../../output/super-dev-dsh-desktop-architecture.md)、[交互](../../../output/super-dev-dsh-desktop-uiux.md)。最新[确认回执](../../../output/dsh-host-research/environment-design-2026-11-16/DOCS-CONFIRMATION.md)绑定摘要 `596b35366ede5ca6bd2a3ed830edd0fb157d0df2858a4c9c11195584635e9b3c`，并明确当前不使用虚拟机，API需要时再询问。规格见[spec.md](specs/super-dev-dsh-desktop/spec.md)，任务见[tasks.md](tasks.md)；旧规格与确认均保留，不重复索取同一确认。
.super-dev/changes/super-dev-dsh-desktop/plan.md:7:基线 `26b0cb6c98e723b8c12c4d721785a9cb91d6f761`；分支 `ocx/deepseek-harness-desktop-2026-11-05`。保留 `.claude/launch.json`，沿用工作项/change `super-dev-dsh-desktop`。本批只更新规格并实施已批准的无模型隔离原型，非新增产品发布。
.super-dev/changes/super-dev-dsh-desktop/plan.md:45:执行命令、证据目录和阶段分工详见 [execution-plan](../../../output/super-dev-dsh-desktop-execution-plan.md)。所有计划项只有在实际运行后才能更新为通过；保留红灯、故障注入和失败尝试，不修改已确认文档来迁就实现。
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:9:权威输入：[需求](../../../../../output/super-dev-dsh-desktop-prd.md)、[架构](../../../../../output/super-dev-dsh-desktop-architecture.md)、[交互](../../../../../output/super-dev-dsh-desktop-uiux.md)。三文档中的“待确认”是提交时状态，不覆盖后续真实确认回执；不为更新标题而改变已确认字节。
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:30:SHALL 从 `super_dev/skills/skill_template.py` 唯一模板渲染标准和 SEEAI 的 DSH 专属元数据与正文。元数据仅用固定 rc.5 已核实字段，保留共享知识权限、分层编排、语言、工作模式及确认合同；Claude/Codex 原渲染字节不得改变。
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:67:SHALL 保留 `AGENTS.local.md` 的 DSH 限定短规则和旧宿主字节保护。在已批准的隔离原型中，将正常加载与异常确定拒绝分开验证：两个专属技能只能采用该项目经宿主解析、身份核对的 `.dsh` 定义；缺失、损坏、来源不适用或必要治理依据不完整时，在错误正文注入或受治理动作前拒绝。文本指导不冒充硬拦截，原规则预算失败不改写为通过，真实卸载不留 Super Dev 托管残余。
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:77:- WHEN DSH 分别通过原生选择和自然语言触发 Super Dev
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:189:| `super_dev/host_registry.py`、`super_dev/catalogs.py` | Super Dev 2.6.0 当前注册链 | 规范 ID、别名、类别、探测和安装声明 | 不新增 desktop 枚举；原生 slash 不推导假命令路径 |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:190:| `super_dev/skills/skill_template.py`、`super_dev/skills/manager.py` | 当前唯一模板和双技能生命周期 | DSH 前置元数据/正文及目录 | 旧 Claude/Codex 四渲染字节不变 |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:191:| `super_dev/integrations/catalog_mixin.py`、`super_dev/integrations/manager.py`、`super_dev/integrations/manager_content_mixin.py` | 真实安装/内容消费者 | 项目规则、双技能和安全块操作 | 用户字节、其他宿主内容及失败恢复 |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:192:| `super_dev/integrations/install_manifest.py`、`super_dev/user_directories.py` | 现有归属/目录机制 | 新路径归属及注入 DSH home | 不新建台账；不触及真实 home |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:193:| `super_dev/cli_host_commands_mixin.py`、`super_dev/cli_parser_mixin.py`、`super_dev/update_hosts.py` | 当前 CLI/更新入口 | 选择、诊断、卸载和已安装面更新 | 非 DSH 调用兼容，不自动全局安装 |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:194:| `super_dev/host_usage_profile.py`、`super_dev/host_session_resume.py`、`super_dev/host_runtime_validation.py`、`super_dev/host_runtime_probe.py`、`super_dev/host_diagnostics.py` | 当前使用/恢复/验证链 | 接通真实调用及准确报告 | 不把静态声明当动态证据 |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:195:| `scripts/sync_super_dev_skills.py` | 当前唯一源同步脚本 | 仅按需生成仓库 DSH 副本 | 禁止默认同步真实全局目录 |
.super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md:204:验收含义与适用条件只由 [PRD §5](../../../../../output/super-dev-dsh-desktop-prd.md#5-验收标准沿用冻结规划不减少项目) 定义；下表关联执行任务，不另改语义。当前均未因历史阶段 0 预先通过。
.super-dev/changes/super-dev-dsh-desktop/tasks.md:3:工作项：`super-dev-dsh-desktop`。任务状态、需求引用和依赖沿用本地记录；运行记录在本分支只保留脱敏结论。
.super-dev/changes/super-dev-dsh-desktop/tasks.md:8:  - Refs: super-dev-dsh-desktop::DSH-05
.super-dev/changes/super-dev-dsh-desktop/tasks.md:11:  - Refs: super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:15:  - Refs: super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:21:  - Refs: super-dev-dsh-desktop::DSH-01, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:25:  - Refs: super-dev-dsh-desktop::DSH-02, super-dev-dsh-desktop::DSH-04
.super-dev/changes/super-dev-dsh-desktop/tasks.md:29:  - Refs: super-dev-dsh-desktop::DSH-03
.super-dev/changes/super-dev-dsh-desktop/tasks.md:33:  - Refs: super-dev-dsh-desktop::DSH-03, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:37:  - Refs: super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:43:  - Refs: super-dev-dsh-desktop::DSH-02, super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:47:  - Refs: super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:51:  - Refs: super-dev-dsh-desktop::DSH-03, super-dev-dsh-desktop::DSH-04, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:57:  - Refs: super-dev-dsh-desktop::DSH-01, super-dev-dsh-desktop::DSH-02, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:61:  - Refs: super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:65:  - Refs: super-dev-dsh-desktop::DSH-05
.super-dev/changes/super-dev-dsh-desktop/tasks.md:69:  - Refs: super-dev-dsh-desktop::DSH-04, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:75:  - Refs: super-dev-dsh-desktop::DSH-04, super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:79:  - Refs: super-dev-dsh-desktop::DSH-02, super-dev-dsh-desktop::DSH-04
.super-dev/changes/super-dev-dsh-desktop/tasks.md:83:  - Refs: super-dev-dsh-desktop::DSH-04, super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-06
.super-dev/changes/super-dev-dsh-desktop/tasks.md:87:  - Refs: super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:91:  - Refs: super-dev-dsh-desktop::DSH-03, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:95:  - Refs: super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:101:  - Refs: super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:105:  - Refs: super-dev-dsh-desktop::DSH-04, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:109:  - Refs: super-dev-dsh-desktop::DSH-04, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:113:  - Refs: super-dev-dsh-desktop::DSH-03, super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:119:  - Refs: super-dev-dsh-desktop::DSH-03, super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:123:  - Refs: super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:127:  - Refs: super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:133:  - Refs: super-dev-dsh-desktop::DSH-01, super-dev-dsh-desktop::DSH-06, super-dev-dsh-desktop::DSH-07
.super-dev/changes/super-dev-dsh-desktop/tasks.md:139:  - Refs: super-dev-dsh-desktop::DSH-01, super-dev-dsh-desktop::DSH-05, super-dev-dsh-desktop::DSH-06
.super-dev/changes/super-dev-dsh-desktop/tasks.md:143:  - Refs: super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-dsh-desktop/tasks.md:149:  - Refs: super-dev-dsh-desktop::DSH-07, super-dev-dsh-desktop::DSH-08
.super-dev/changes/super-dev-method-absorption/closure-validation.md:10:- 上述步骤已进入现有产品知识、PM/ARCHITECT 指导、PRD 模板和标准 Super Dev Skill；无知识文件的安装场景也有自包含步骤。
.super-dev/changes/super-dev-method-absorption/closure-validation.md:14:- 仓库 `.venv` Python 3.13.12；**100 passed**，0 failures/errors/skipped，终端总耗时 9.20 秒；JUnit 位于 `output/super-dev-method-closure-pytest.xml`。
.super-dev/changes/super-dev-method-absorption/closure-validation.md:24:完整初始文件、修改后文件、输入摘要、逐文件 SHA-256 与保留项检查已存于 `output/super-dev-method-closure-evidence.json`。输入摘要明确标为摘要；完整提示和原始回复仍可从当前任务的原生子代理记录复查。
.super-dev/changes/super-dev-method-absorption/proposal.md:5:用户已确认保持 Super Dev 宿主内使用方式，按缺口吸收方法、每类结论维护一个来源；2026-09-06 明确要求继续落实知识、专家指导、模板和 Skill。依据为 `docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md` 第 5、8、13、14 节及 `output/super-dev-method-absorption-architecture.md`。
.super-dev/changes/super-dev-method-absorption/proposal.md:11:- 标准 Super Dev Skill 从唯一模板增加自包含的简短方法指导，再运行既有同步脚本；不改 SEEAI 专属流程。
.super-dev/changes/super-dev-method-absorption/proposal.md:32:2026-09-06 用户明确要求“择优吸纳，不要颠覆 super-dev 的流程、思想等好的功能……刚刚还尚未完整落实的内容继续完整落实”。本轮补齐三个方法的交互过程，不扩展外部运行程序。
.super-dev/changes/super-dev-method-absorption/tasks.md:7:- [x] 更新标准 Super Dev Skill 唯一模板，按脚本同步四份仓库内副本。
.super-dev/changes/super-dev-method-absorption/tasks.md:24:第二轮结果见 `closure-validation.md`；本轮范围完成不代表整个 Super Dev 发布通过。
.super-dev/changes/super-dev-method-absorption/validation.md:8:- pytest：**95 passed**，0 failures / 0 errors，10.95 秒。原始 JUnit：`output/super-dev-method-absorption-pytest.xml`。
.super-dev/changes/super-dev-method-absorption/validation.md:9:- 范围：`test_method_absorption.py`、`test_document_generator_enhanced.py`、`test_super_dev_skill_contracts.py`、`test_expert_service.py`、`test_engine_knowledge.py`。
.super-dev/changes/super-dev-method-absorption/validation.md:12:- Ruff：`super_dev` 与新增测试通过；Python 编译通过；标准 Skill 两份 Codex 入口校验通过，四份仓库内副本同步通过。
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:25:- super_dev/release_readiness.py
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:26:- super_dev/experts/toolkit.py
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:27:- super_dev/creators/prompt_generator.py
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:38:- .super-dev/changes/target-knowledge-patches-2026-10-05/change.yaml
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:39:- .super-dev/changes/target-knowledge-patches-2026-10-05/proposal.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:40:- .super-dev/changes/target-knowledge-patches-2026-10-05/plan.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:41:- .super-dev/changes/target-knowledge-patches-2026-10-05/tasks.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:42:- .super-dev/changes/target-knowledge-patches-2026-10-05/checklist.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:43:- .super-dev/changes/target-knowledge-patches-2026-10-05/specs/target-knowledge-patches-2026-10-05/spec.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:44:- .super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:45:- .super-dev/changes/target-knowledge-patches-2026-10-05/validation.md
.super-dev/changes/target-knowledge-patches-2026-10-05/adoption.md:63:旧工作流状态、会话说明、super-dev.yaml、历史发布报告和旧三文档八项 SHA256 均未变。没有全量 pytest、其他 OS/Python 3.10 实测、其他模型、真实 UI 联调或负载测试；不重跑真实仓库发布就绪，不改历史 65 分报告，不宣称可发布。
.super-dev/changes/target-knowledge-patches-2026-10-05/proposal.md:5:以 `a93c12108835508d9b01ff038c537a2a6f9e1976` 为代码基线，按用户确认的补丁 A/B 定向维护 Super Dev：发布规格质量检查只评估有效目标；相关手册经真实最终提示可见；专家与 UX 知识的条件语义一致。
.super-dev/changes/target-knowledge-patches-2026-10-05/proposal.md:17:这是本轮明确授权的仓库维护档案，不绑定或覆盖旧 `super-dev-2-6-reliability` 已部署会话。旧工作流、确认与历史 65 分报告保持原样；不在真实仓库重跑发布验收。
.super-dev/changes/target-knowledge-patches-2026-10-05/validation.md:10:- 不新增产品依赖、角色、检索平台、自动学习、流程阶段或模型接口；未改版本号和 `super-dev.yaml`，未提交、推送、发布、部署。
.super-dev/changes/target-knowledge-patches-2026-10-05/validation.md:92:| 贡献范围与 Skill 同步 | 通过（`PASS`）：按真实基线检查；`SUPER_DEV_SKILLS_IN_SYNC=yes`。[最终日志](../../../output/target-knowledge-patches-2026-10-05/command-contribution-and-skill-final.txt)。未执行同步写入或用户安装。首次记录格式失败已修正，不改检查器。[首轮失败](../../../output/target-knowledge-patches-2026-10-05/command-a-contribution-format-failure.txt) |
.super-dev/changes/target-knowledge-patches-2026-10-05/validation.md:121:| 贡献范围、Skill 同步及实际差异 | 通过（`PASS`）：按原基线检查；`SUPER_DEV_SKILLS_IN_SYNC=yes`，没有同步写入；`git diff --check` 通过，证据包生产文件未改 | [日志](../../../output/target-knowledge-patches-2026-10-05/review-2026-10-06/p2-contribution-and-skill.txt) |
.super-dev/changes/terminal-host-model-alignment/proposal.md:6:将 Super Dev 的公开交互模型收敛为“终端两命令 + 宿主两触发”，并修复当前主路径上的越层副作用、宿主误识别和运行状态表达混淆。
.super-dev/changes/terminal-host-model-alignment/proposal.md:11:- 终端只保留 `super-dev`
.super-dev/changes/terminal-host-model-alignment/proposal.md:12:- 终端只保留 `super-dev update`
.super-dev/changes/terminal-host-model-alignment/proposal.md:13:- 宿主内正常使用只保留 `/super-dev` 与 `super-dev:`
.super-dev/changes/terminal-host-model-alignment/tasks.md:8:- [x] 2.1 修正裸 `super-dev` 路由，不再在主入口自动迁移
.super-dev/changes/ui-review-evidence-boundary/adoption.md:19:- .super-dev/changes/ui-review-evidence-boundary/adoption.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:20:- .super-dev/changes/ui-review-evidence-boundary/change.yaml
.super-dev/changes/ui-review-evidence-boundary/adoption.md:21:- .super-dev/changes/ui-review-evidence-boundary/checklist.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:22:- .super-dev/changes/ui-review-evidence-boundary/ledger.json
.super-dev/changes/ui-review-evidence-boundary/adoption.md:23:- .super-dev/changes/ui-review-evidence-boundary/plan.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:24:- .super-dev/changes/ui-review-evidence-boundary/proposal.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:25:- .super-dev/changes/ui-review-evidence-boundary/specs/ui-review-evidence-boundary/spec.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:26:- .super-dev/changes/ui-review-evidence-boundary/tasks.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:27:- .super-dev/changes/harness-adoption-2026-11-26/adoption.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:28:- .super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:29:- .super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:30:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:31:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:32:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:33:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:36:- super_dev/cli.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:37:- super_dev/cli_deploy_runtime_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:38:- super_dev/cli_pipeline_runtime_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:39:- super_dev/cli_release_quality_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:40:- super_dev/cli_workflow_runtime_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:41:- super_dev/creators/document_generator_content_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:42:- super_dev/creators/prompt_generator.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:43:- super_dev/framework_harness.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:44:- super_dev/host_runtime_probe.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:45:- super_dev/integrations/manager_content_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:46:- super_dev/proof_pack.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:47:- super_dev/release_readiness.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:48:- super_dev/reviewers/fresh_verification_evidence.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:49:- super_dev/reviewers/quality_gate.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:50:- super_dev/reviewers/quality_gate_evidence_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:51:- super_dev/reviewers/quality_gate_models.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:52:- super_dev/reviewers/ui_review.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:53:- super_dev/reviewers/ui_review_evidence.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:54:- super_dev/reviewers/ui_review_execution_mixin.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:55:- super_dev/reviewers/ui_review_models.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:56:- super_dev/reviewers/ui_review_output.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:57:- super_dev/templates/ui-review-evidence.md
.super-dev/changes/ui-review-evidence-boundary/adoption.md:58:- super_dev/ui_contract_governance.py
.super-dev/changes/ui-review-evidence-boundary/adoption.md:75:2026-11-29 DSH 公开代码组合：唯一模板文件的最终归属移交 `super-dev-dsh-desktop/adoption.md`，保留本项已确认的 UI 证据指导及其历史验证，不重复认领最终文件。仅整合既有模板方向，不撤销本项来源、确认权或验收边界。
.super-dev/changes/ui-review-evidence-boundary/adoption.md:95:宿主运行完整 `mypy super_dev`（不是限定模块或忽略导入）发现 `cli_pipeline_runtime_mixin.py` 同一函数先将 `status` 用作 `EvidenceStatus`，后作为发布演练显示字符串。仅将前端运行证据的局部变量命名为 `runtime_status`，不改变状态值、流程分支、确认门或阈值。保留失败日志 `final-mypy-01`；`final-mypy-02` 对247个生产模块通过。首轮全量测试在补修前主动中断并保留记录，不能据其中进度宣称全仓通过。
.super-dev/changes/ui-review-evidence-boundary/adoption.md:113:| UI-01 | `super_dev/reviewers/ui_review_evidence.py` 从原响应读取结构化观察；汇总不能逆转失败或补齐缺维度；无结构对应则受阻，不匹配 PASS/FAIL 自由文本关键词 | `test_raw_visual_response_cannot_be_overridden` 三反例及原正常正例 |
.super-dev/changes/ui-review-evidence-boundary/adoption.md:156:- `super_dev/creators/document_generator_content_mixin.py` 在既有 `_build_verification_handoff` 中产出运行目标，复用 `normalize_frontend` 的框架别名和当前证据协议的生产者/定位方案；浏览器、桌面、小程序和原生应用分别生成适用范围。显式 `frontend: none` 产生空列表，其他项目不会因字段缺失被改成不适用。
.super-dev/changes/ui-review-evidence-boundary/adoption.md:158:- `super_dev/creators/document_ui_content_mixin.py` 从同一个交接构建器渲染运行目标表，逐项显示设备、尺寸、生产者和定位方案，明确需通过原文档确认门后才成为验收范围。该文件最终归属仍保留在上游方法工作项，那里交叉记录本次增量，避免重复认领。没有迁移或回填既有已确认契约。
.super-dev/changes/ui-review-evidence-boundary/ledger.json:3:  "harness_id": "super-dev",
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:6:   - `2026-11-25` 提交 `57d0cd6` 与 `4289b66` 已落地 U6 `.super-dev/parking-lot.json`（未决事项第二账本），但 [贡献准则](../../../docs/CONTRIBUTION_POLICY.md)、[ADR-REF-X01](../../../docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md)、[REF-X01](../../../docs/references/reader_wiki/REF-X01-upstream.md)、[参考来源总表](../../../docs/REFERENCE_SOURCES.md) 与 [参考更新台账](../../../docs/REFERENCE_UPDATES.md) 仍笼统写作“第二状态机”，容易让用户误判为未完成闭环或与已落地的第二账本矛盾。
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:27:- **核心口径收口**：明确区分**坚决拒绝的外部第二套主开发生命周期状态机**（如 `.upstream/coach`、`upstream continue`）与**绑定在既有主门禁和单写入者下的轻量附庸账本/只读索引**（如 `.super-dev/parking-lot.json`、`.super-dev/edit-debt.json`、`.super-dev/primary-task.json`、`.super-dev/knowledge-index.db`、`.super-dev/memory/proposals/`）。
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:47:- super_dev/analyzer/repo_map.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:48:- super_dev/cli.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:49:- super_dev/cli_governance_mixin.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:50:- super_dev/cli_parser_mixin.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:51:- super_dev/design/ui_intelligence.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:52:- super_dev/enforcement/__init__.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:53:- super_dev/enforcement/edit_debt.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:54:- super_dev/enforcement/hook_runner.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:55:- super_dev/enforcement/host_hooks.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:56:- super_dev/extensions/repair_capsule.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:57:- super_dev/extensions/evidence.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:58:- super_dev/host_workflow_context.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:59:- super_dev/memory/__init__.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:60:- super_dev/memory/store.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:61:- super_dev/orchestrator/context_compact.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:62:- super_dev/orchestrator/knowledge.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:63:- super_dev/orchestrator/knowledge_pusher.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:64:- super_dev/orchestrator/standards_context.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:65:- super_dev/policy/manager.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:66:- super_dev/reminders.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:67:- super_dev/reviewers/__init__.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:68:- super_dev/reviewers/mechanical_sweep.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:69:- super_dev/reviewers/js_lexical.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:70:- super_dev/reviewers/rules/default_rules.yaml
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:71:- super_dev/reviewers/validation_rules.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:72:- super_dev/session/__init__.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:73:- super_dev/session/brief.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:74:- super_dev/web/api.py
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:75:- super_dev/web/frontend/dist/index.html
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:85:2026-11-30 分支吸纳安全补修：推送复核发现 `SessionBrief` 的直接写入可跟随 `.super-dev` 或叶文件链接，`primary-task.json` 同类写入也缺少保护。本机在一次性合成目录通过4个真实 Windows junction 路径、一个硬链接覆盖案例及一个重解析属性检查复现6项失败；4个叶符号链接案例因本机权限限制跳过，未提升权限。现在解析前逐层拒绝符号链接/重解析点并核对项目归属，简报、未决事项同步和锚点改用既有原子替换器，写入前重查路径，不直接截断目标 inode。覆盖已存在硬链接的项目内名称只替换本地目录项，不改外部硬链接内容；这不是对同 OS 用户恶意并发替换任意父目录的完整隔离证明。修复后的正常会话、未决事项及 LocalHarness 相邻回归为156通过、4跳过（本机无叶符号链接创建权限）；真实目录junction和硬链接案例已执行通过。Ruff、Black及该模块Mypy通过，原始红绿记录保存在 `output/branch-convergence-2026-11-30/`。未操作真实用户目录、活动工作流或参考区 S04 文件；回退只撤本段所述安全差异与直接回归。
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:141:2026-11-28 UI 集成归属调整：`super_dev/reviewers/ui_review.py` 最终文件转由 `ui-review-evidence-boundary/adoption.md` 唯一认领；本批原有 `surface_intent` 贡献及上述历史说明保留。本轮只处理重叠 U16：无源码不能给用途一致的通过/优点，其他 LocalHarness 问题不在本阶段修复。
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:143:2026-11-27 分支集成复验：按用户“各个分支判断价值后修、合并，必须运行再合”的明确要求，将原工作树 39 个文件的逐字节快照移入 `ocx/branch-integration-2026-11-27`，原分支及未提交文件保持原样。原参考分支加本增量的目标回归 53 项通过，与独立工作流修复合流后的本增量/校验规则/执行约束/策略/未决事项回归 148 项通过；全生产目录 Ruff、244 文件 Black、相对 `main` 的贡献范围检查通过。重新实际启动原参考分支的 `super-dev web`，在隔离合成项目通过真实浏览器框选并保存画布批注，POST 返回 200 且 PNG/形状数据落盘，也完成了未决事项新增交互。构建包含本增量的 wheel/sdist 通过。原始日志与快照位于 `output/branch-integration-2026-11-27/`。这些结果不代表最终全量组合验收；独立审查仍在进行，记忆提案 GET 鉴权线索尚待核实和修复，主线合并及发布未放行。以下保留原批次历史结果，不能代替本轮复验。
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:147:  - `black super_dev/ --check`：244 个源文件通过；
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:148:  - `ruff check super_dev/ tests/unit/test_harness_engineering_adoption.py`：`All checks passed!`；
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:150:  - `mypy super_dev`：`Success: no issues found in 244 source files`；
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:151:  - `bandit -ll -q -r super_dev`：无中高危安全告警；
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:154:  - Web UI 实机浏览器交互验收：在隔离项目启动 `super-dev web`（`127.0.0.1:17890`），通过内置浏览器真实点击切换“工作流执行”页签，在 `<canvas>` 上完成矩形框（`rect`）、箭头（`arrow`）与文字（`text`："Tighten Header"）绘制并填报 `X-Super-Dev-Key` 提交，验证 `POST /api/ui-feedback/annotations` 返回 `HTTP 200`，`.super-dev/ui-feedback/` 成功写入 PNG 与矢量坐标记录；
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:156:  - `scripts/sync_super_dev_skills.py`：`SUPER_DEV_SKILLS_IN_SYNC=yes`；
.super-dev/changes/harness-adoption-2026-11-26/adoption.md:159:  - 正例：非抽象具体类中的 `NotImplementedError` 占位存根、相对坏导入与硬编码凭据被 `MechanicalSweep` 检出，`@abstractmethod` 与正则示例字符串不误报；`post-edit` 累计触发 `enforce` 拦截与 10 步防漂移提醒，`pytest` 成功即清零而普通 `echo` 不清零；清单未跑验证显示 `[verification: not-run]`；提案默认停留在 `proposals/` 审核后方入索引；FTS5 增量索引与 RepoMap SHA256 过期检测生效；Web UI 画布批注安全落盘 `.super-dev/ui-feedback/`。
.super-dev/changes/upstream-latest-soft-content/adoption.md:17:- .agents/skills/super-dev/SKILL.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:18:- .claude/skills/super-dev/SKILL.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:19:- plugins/super-dev-codex/skills/super-dev/SKILL.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:20:- plugins/super-dev-claude/skills/super-dev/SKILL.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:30:- super_dev/experts/builtin/ARCHITECT.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:31:- super_dev/experts/builtin/CODE.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:32:- super_dev/experts/builtin/DEVOPS.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:33:- super_dev/experts/builtin/QA.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:34:- super_dev/skills/skill_template.py
.super-dev/changes/upstream-latest-soft-content/adoption.md:35:- super_dev/specs/generator.py
.super-dev/changes/upstream-latest-soft-content/adoption.md:37:- .super-dev/changes/upstream-latest-soft-content/proposal.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:38:- .super-dev/changes/upstream-latest-soft-content/tasks.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:39:- .super-dev/changes/upstream-latest-soft-content/validation.md
.super-dev/changes/upstream-latest-soft-content/adoption.md:40:- .super-dev/changes/upstream-latest-soft-content/adoption.md
.super-dev/changes/upstream-latest-soft-content/proposal.md:5:2026-09-06 用户在三份核心文档之后回复“确认”，批准 `output/upstream-latest-soft-content-{prd,architecture,uiux}.md` 的 U7—U14 范围。基线为 Super Dev `4911930`、UpstreamKnowledge `5852627`（已核实最新正式版 v1.1.1）。详细来源和不采纳项见 `output/upstream-latest-soft-content-research.md` 与 `docs/UPSTREAM_SOFT_CONTENT_ADOPTION.md`。
.super-dev/changes/upstream-latest-soft-content/proposal.md:10:- U8：`super_dev/specs/generator.py` 现有文字模板的范围、接口/版本依据及验证提示；不改调度。
.super-dev/changes/upstream-latest-soft-content/validation.md:18:.venv/Scripts/python.exe -m pytest tests/unit/test_upstream_latest_soft_content.py tests/unit/test_upstream_soft_content.py tests/unit/test_method_absorption.py tests/unit/test_document_generator_enhanced.py tests/unit/test_super_dev_skill_contracts.py tests/unit/test_expert_service.py tests/unit/test_engine_knowledge.py tests/unit/test_workflow_contract.py tests/unit/test_workflow_guard_active_change.py tests/unit/test_new_modules.py::TestSkillTemplate tests/unit/test_new_modules.py::TestExpertLoader tests/unit/test_spec_manager.py tests/unit/test_spec_manager_enhanced.py -q -p no:cacheprovider --junitxml=output/upstream-latest-soft-content-pytest.xml
.super-dev/changes/upstream-latest-soft-content/validation.md:27:- `ruff check super_dev tests/unit/test_upstream_latest_soft_content.py`。
.super-dev/changes/upstream-latest-soft-content/validation.md:28:- `black --check super_dev/skills/skill_template.py super_dev/specs/generator.py tests/unit/test_upstream_latest_soft_content.py`。
.super-dev/changes/upstream-latest-soft-content/validation.md:29:- `mypy super_dev/skills/skill_template.py super_dev/specs/generator.py`：2 份源文件无问题；仅有既有 unused-section 配置提示。
.super-dev/changes/upstream-latest-soft-content/validation.md:31:- `scripts/sync_super_dev_skills.py --write` 后再校验：`SUPER_DEV_SKILLS_IN_SYNC=yes`，仅 4 个仓库副本。
.super-dev/changes/upstream-latest-soft-content/validation.md:32:- Skill 的 `quick_validate.py .agents/skills/super-dev` 与 `git diff --check`。
.super-dev/changes/upstream-latest-soft-content/validation.md:56:- 隔离目录：`C:/Users/admin/AppData/Local/Temp/superdev-uma-latest-ec39f092c0074e7b94e2851f22e5ecb5`。保留供复核；可随系统临时目录清理而消失，本记录不依赖其永久存在。
.super-dev/changes/upstream-soft-content/proposal.md:5:2026-09-06 用户要求“现在开始吸纳 upstream 的文档、代码、模板等偏思想和理念等软内容”。沿用已确认的宿主内、择优吸纳、保留 Super Dev 好的流程与功能的边界。
.super-dev/changes/upstream-soft-content/proposal.md:13:不移植 UpstreamKnowledge 可执行程序、模型调用、角色/任务调度、独立状态、向量服务或报告放行逻辑；不改质量分数与门禁；不覆盖此前方法吸收。当前 `completion-verification` 与 `super-dev-method-absorption` 的验收记录分别保留，不能混用本批证据。
.super-dev/changes/upstream-soft-content/tasks.md:5:- [x] 完成来源到 Super Dev 落点与不采纳项的映射。
.super-dev/changes/upstream-soft-content/validation.md:3:日期：2026-09-06。固定来源 `example/upstream-knowledge@585262706174ad4a958cd054f0948509e84ad610`；当前 Super Dev 为 `26bb222` 加未提交的已有方法与本批软内容修改。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:45:1. **契约层落地**：将双方案比对、领域词汇表（唯一术语/禁止别名/概念边界）、多视角审查与三档严格度直接写入 `super_dev/creators/`、`super_dev/reviewers/code_review.py`、`super_dev/orchestrator/experts.py` 与 `super_dev/experts/`。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:48:   - 注：`knowledge/product/product-discovery-and-prd-deep-dive.md` 在本分支已由 `oil-tone-adoption-2026-11-22/adoption.md` 声明主要归属，本批在其上的词汇表追加与 2026-11-25 方案 2 未决事项归口措辞对齐不另行重复认领；同时在 [ADR-REF-X01](../../../docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md) 与 [扩展平台方案](../../../docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md) 同步增补了独立账本边界注记。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:49:4. **旧版残留清理与测试环境对齐**：清退 `.claude/skills/super-dev/` 下的 63 个历史 v1 存档文件（保留规范入口 `.claude/skills/super-dev/SKILL.md`）及 3 处已于 `2.4.0` 废止的 `super-dev-core` 仓库残留存根（`.cline/skills/super-dev-core/SKILL.md`、`.github/skills/super-dev-core/SKILL.md`、`.kilocode/skills/super-dev-core/SKILL.md`）；修复 `scripts/check_delivery_ready.py` 根路径与 `tests/conftest.py`、`tests/e2e/test_full_flow.py`、`tests/unit/test_release_script_routing.py`、`tests/unit/test_upstream_method_absorption.py` 的环境隔离及 CWD ADR 写入问题。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:52:1. **坚决不引入外部多智能体调度状态机或外部技能整包安装**，保持 Super Dev 原生流水线。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:53:2. **明确采用独立未决事项账本方案并实现全链路闭环硬门禁（2026-11-25 用户拍板）**：经对比 `v2.5.0`“不建第二册”原边界后，正式采用独立 `.super-dev/parking-lot.json`（`ParkingLotRegister` + `super-dev parking` CLI + `/api/parking-lot` Web API + `StateStore`/`SessionBrief` 双向同步），以保持核心 PRD/架构文档纯净、防止反复打补丁稀释模型注意力；同时完成三层闭环封堵：`resolve` 强制校验 `resolution_notes`、文档扩展名、真实存在的 `#anchor` 标题与登记后核心文档内容实改摘要（`source_doc_digests` / `resolved_target_digest`），反向扫描 `output/*-prd.md` / `*-architecture.md` 是否残留未入账的 `TBD`/`[待定]`/暂缓补丁（`scan_core_docs_for_untracked_deferrals`），并将 `summarize_parking_lot` 接入 `workflow_guard`、`host_workflow_context`、`workflow_state`、`QualityGateChecker`、`quality_evidence_dependency_paths`、`ReleaseReadinessEvaluator._check_delivery_closure()` 与 `DeliveryPackager.package()` 全链路拦截。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:60:- .claude/agents/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:61:- .claude/commands/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:62:- .claude/skills/super-dev/creators/__init__.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:63:- .claude/skills/super-dev/creators/creator.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:64:- .claude/skills/super-dev/creators/document_generator.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:65:- .claude/skills/super-dev/creators/prompt_generator.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:66:- .claude/skills/super-dev/creators/spec_builder.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:67:- .claude/skills/super-dev/discovery/INTAKE.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:68:- .claude/skills/super-dev/experts/ARCHITECT.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:69:- .claude/skills/super-dev/experts/CODE.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:70:- .claude/skills/super-dev/experts/DBA.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:71:- .claude/skills/super-dev/experts/DEVOPS.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:72:- .claude/skills/super-dev/experts/PM.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:73:- .claude/skills/super-dev/experts/QA.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:74:- .claude/skills/super-dev/experts/RCA.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:75:- .claude/skills/super-dev/experts/SECURITY.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:76:- .claude/skills/super-dev/experts/TEMPLATE.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:77:- .claude/skills/super-dev/experts/UI.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:78:- .claude/skills/super-dev/experts/UX.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:79:- .claude/skills/super-dev/knowledge/compliance/mlps.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:80:- .claude/skills/super-dev/knowledge/compliance/pipl.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:81:- .claude/skills/super-dev/knowledge/components/arch/base.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:82:- .claude/skills/super-dev/knowledge/components/prd/base.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:83:- .claude/skills/super-dev/knowledge/components/prd/mobile.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:84:- .claude/skills/super-dev/knowledge/components/prd/web.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:85:- .claude/skills/super-dev/knowledge/components/prd/wechat.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:86:- .claude/skills/super-dev/knowledge/components/prototype/base.html
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:87:- .claude/skills/super-dev/knowledge/domains/ecommerce.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:88:- .claude/skills/super-dev/knowledge/domains/education.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:89:- .claude/skills/super-dev/knowledge/domains/fintech.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:90:- .claude/skills/super-dev/knowledge/domains/iot.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:91:- .claude/skills/super-dev/knowledge/domains/medical.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:92:- .claude/skills/super-dev/knowledge/domains/social.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:93:- .claude/skills/super-dev/knowledge/handover/deployment.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:94:- .claude/skills/super-dev/knowledge/handover/user_manual.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:95:- .claude/skills/super-dev/knowledge/platforms/desktop.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:96:- .claude/skills/super-dev/knowledge/platforms/mobile.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:97:- .claude/skills/super-dev/knowledge/platforms/web.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:98:- .claude/skills/super-dev/knowledge/platforms/wechat.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:99:- .claude/skills/super-dev/quality/CHECKLIST.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:100:- .claude/skills/super-dev/quality/MULTI_ROUND.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:101:- .claude/skills/super-dev/research/PROTOCOL.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:102:- .claude/skills/super-dev/scripts/auto_quality_check.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:103:- .claude/skills/super-dev/scripts/clone_dna.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:104:- .claude/skills/super-dev/scripts/competitor_analysis.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:105:- .claude/skills/super-dev/scripts/domain_research.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:106:- .claude/skills/super-dev/scripts/generate_ci_cd.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:107:- .claude/skills/super-dev/scripts/generate_doc.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:108:- .claude/skills/super-dev/scripts/generate_dockerfile.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:109:- .claude/skills/super-dev/scripts/generate_preview.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:110:- .claude/skills/super-dev/scripts/hire_expert.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:111:- .claude/skills/super-dev/scripts/init_project.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:112:- .claude/skills/super-dev/scripts/market_research.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:113:- .claude/skills/super-dev/scripts/quality_check.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:114:- .claude/skills/super-dev/scripts/requirements.txt
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:115:- .claude/skills/super-dev/scripts/research_orchestrator.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:116:- .claude/skills/super-dev/scripts/template_engine.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:117:- .claude/skills/super-dev/scripts/test_workflow.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:118:- .claude/skills/super-dev/scripts/utils.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:119:- .claude/skills/super-dev/specs/__init__.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:120:- .claude/skills/super-dev/specs/generator.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:121:- .claude/skills/super-dev/specs/manager.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:122:- .claude/skills/super-dev/specs/models.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:123:- .claude/skills/super-dev/wisdom/PATTERNS.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:124:- .claude/skills/super-dev/wisdom/PITFALLS.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:125:- .cline/skills/super-dev-core/SKILL.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:126:- .clinerules/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:128:- .cursor/rules/super-dev.mdc
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:129:- .github/skills/super-dev-core/SKILL.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:132:- .kilocode/rules/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:133:- .kilocode/skills/super-dev-core/SKILL.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:134:- .openclaw/commands/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:135:- .openclaw/rules/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:136:- .roo/commands/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:137:- .roo/rules/super-dev.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:138:- .super-dev/COMMAND_ROUTING.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:148:- super_dev/creators/adr_generator.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:149:- super_dev/creators/document_architecture_content_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:150:- super_dev/creators/document_delivery_content_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:151:- super_dev/creators/document_product_content_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:152:- super_dev/creators/document_ui_content_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:153:- super_dev/creators/frontend_builder.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:154:- super_dev/experts/builtin/ARCHITECT.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:155:- super_dev/experts/builtin/CODE.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:156:- super_dev/experts/builtin/PM.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:157:- super_dev/experts/builtin/QA.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:158:- super_dev/experts/toolkit.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:159:- super_dev/orchestrator/experts.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:160:- super_dev/reviewers/code_review.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:161:- super_dev/reviewers/test_integrity.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:162:- super_dev/deployers/delivery.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:163:- super_dev/enforcement/pre_code_gate.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:164:- super_dev/host_workflow_context.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:165:- super_dev/integrations/manager_content_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:166:- super_dev/parking_lot.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:167:- super_dev/release_readiness.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:168:- super_dev/state_store.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:169:- super_dev/cli.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:170:- super_dev/cli_parser_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:171:- super_dev/cli_spec_mixin.py
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:174:- docs/assets/super-dev-logo.png
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:177:- docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:190:- .super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:194:2026-11-29 DSH限定续工：`super_dev/specs/generator.py` 最终组合文件移交同工作项 `super-dev-dsh-desktop/adoption.md` 唯一登记。这里的既有模板/方法贡献、来源和历史验证保留；DSH只增量接入已确认文档的实际需求与场景渲染，没有删改本批原接口或采用新的全局流程。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:221:2026-11-28 UI 集成归属调整：以下最终文件统一由 `ui-review-evidence-boundary/adoption.md` 认领，本批在这些文件上的历史方法/未决事项贡献不删除、不撤回；提交 `4289b66` 及之前差异仍是历史依据。转交文件：`.agents/skills/super-dev/SKILL.md`、`.claude/skills/super-dev/SKILL.md`、`plugins/super-dev-claude/skills/super-dev/SKILL.md`、`plugins/super-dev-codex/skills/super-dev/SKILL.md`、`super_dev/creators/prompt_generator.py`、`super_dev/reviewers/fresh_verification_evidence.py`、`super_dev/reviewers/quality_gate.py`、`super_dev/reviewers/quality_gate_evidence_mixin.py`、`super_dev/reviewers/ui_review_execution_mixin.py`、`super_dev/skills/skill_template.py`。本轮对 `super_dev/orchestrator/experts.py` 的追加贡献是保留 QA 的完整源码报告供共享写入器发布；该通用派发文件继续由本工作项认领，UI 回归证据见 UI 工作项记录。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:223:2026-11-28 正式 UI 文档生成链补充：`super_dev/creators/document_ui_content_mixin.py` 继续由本项唯一认领，新增内容来自 `ui-review-evidence-boundary` 的限定缺口修复：将同源 `verification_handoff.runtime_targets` 渲染为待确认运行目标表，避免正式契约生成与 UIUX 说明脱节，不改已有已确认项目。实际生成→合成确认回执→绑定/矩阵的回归及视口默认值依据见该 UI 工作项的“正式文档生成链衔接补充”；历史未决事项内容与原验收标准保留。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:225:2026-11-27 分支集成补充：用户要求逐支评估、修复并实际运行后合并。与 `workflow-reliability-regressions-2026-11-13` 合流时，共享的 `super_dev/workflow_guard.py` 和 `super_dev/workflow_state.py` 最终文件由该可靠性工作项统一认领，本表不重复登记；本批原有未决事项能力仍保留，历史差异可在 `4289b66` 及之前提交核对。冲突处理同时保留主状态/身份拒绝、文档完整性默认拒绝、同一项目锁内检查未决事项，以及原有基线和确认等待顺序，未以任一分支整文件覆盖另一分支。合流后的未决事项、确认、恢复及状态回归 165 项实际通过，Ruff 和两份冲突文件的 Black 通过；日志见 `output/branch-integration-2026-11-27/reference-workflow-combined/`。下列为分支原批次验证，不能替代最终组合版本的运行检查。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:227:1. **验证环境**：Windows 11，本项目独立虚拟环境 `.venv`（`uv sync --python 3.13 --dev`，CPython 3.13.12，`super-dev==2.6.0` editable + 完整 dev 依赖含 `mypy==1.20.1`、`black==26.3.1`、`ruff==0.15.11`、`bandit==1.9.4`、`pytest==9.0.3`）。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:230:   - `.venv\Scripts\python.exe scripts/sync_super_dev_skills.py`：确认 `SUPER_DEV_SKILLS_IN_SYNC=yes`；
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:231:   - `.venv\Scripts\python.exe -m ruff check .` 与 `black super_dev/ --check`：清理旧 v1 残留后全仓 `ruff` 与 `black` 格式校验全部通过；
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:232:   - `.venv\Scripts\python.exe scripts/check_type_gates.py --project-dir .` 与 `.venv\Scripts\python.exe -m mypy super_dev`：22 项核心发布门禁与全量 `mypy super_dev` 全部通过；
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:233:   - `.venv\Scripts\python.exe -m bandit -ll -r super_dev` 与 `TestIntegrityChecker.scan_project('.')`：安全扫描 0 问题，测试完整性 0 blocking；
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:238:   - Web 前端 `super_dev/web/frontend/dist/index.html` 已通过 `node --check` 语法与 `TestClient` API/HTML 返回校验，未在本机真实浏览器窗口做手工点击实测。
.super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md:244:2026-11-30 展示恢复的最新授权：维护者明确要求将此前回退的展示改动立即合入，并强调“不得修改我的图片……先把图片放上去”。据此原样恢复参考分支 `f89f0f9` 的 `docs/assets/super-dev-logo.png`，两份 README 恢复该分支的 `width="100%"`。不重绘、重编码、替换图片，也不修改图片文字或增加覆盖标注。该授权覆盖下一段此前不携带横幅的范围选择；此前记录保留为历史。验证以 Git blob 相等和两份引用差异为准，不把图片展示当作 DSH 实机适配通过。需要回退时仅撤本次三份展示文件差异；不撤已合入的 Web/UI 功能，不触发部署或发布。
.super-dev/changes/v3-intelligence-upgrade/proposal.md:1:# Super Dev v3.0 Intelligence Upgrade Proposal
.super-dev/changes/v3-intelligence-upgrade/proposal.md:5:Six-tier architecture upgrade to transform Super Dev from a phase-chain governance tool into an intelligent, self-verifying, cross-host governance platform.
.super-dev/changes/v3-intelligence-upgrade/proposal.md:9:Current Super Dev enforces governance through CLAUDE.md rules + quality gate scoring. But:
.super-dev/changes/v3-intelligence-upgrade/proposal.md:20:- `super_dev/reviewers/spec_compliance.py` — requirement-to-code traceability matrix
.super-dev/changes/v3-intelligence-upgrade/proposal.md:21:- `super_dev/reviewers/architecture_drift.py` — spec vs. implementation import-graph drift detection
.super-dev/changes/v3-intelligence-upgrade/proposal.md:22:- `super_dev/reviewers/uiux_compliance.py` — icon/token/typography usage vs. UIUX spec
.super-dev/changes/v3-intelligence-upgrade/proposal.md:25:- `super_dev/hooks/hooks_runtime.py` — unified hook plugin interface and registry
.super-dev/changes/v3-intelligence-upgrade/proposal.md:26:- `super_dev/hooks/host_hooks_generator.py` — auto-generate host-specific hook configs (Claude Code, Kiro, etc.)
.super-dev/changes/v3-intelligence-upgrade/proposal.md:29:- `super_dev/memory/codified_context.py` — auto-evolving project memory across sessions
.super-dev/changes/v3-intelligence-upgrade/proposal.md:30:- `super_dev/memory/session_auto_brief.py` — automatic SESSION_BRIEF.md generation after each phase
.super-dev/changes/v3-intelligence-upgrade/proposal.md:33:- `super_dev/integrations/parity_verifier.py` — cross-host commands/skills consistency checker
.super-dev/changes/v3-intelligence-upgrade/proposal.md:36:- `super_dev/creators/test_generator.py` — generate acceptance tests and API contract tests from specs
.super-dev/changes/v3-intelligence-upgrade/proposal.md:39:- `super_dev/reviewers/feedback_collector.py` — post-delivery lessons → knowledge base evolution
.super-dev/changes/v3-intelligence-upgrade/proposal.md:43:- `super-dev compliance` — run spec compliance check
.super-dev/changes/v3-intelligence-upgrade/proposal.md:44:- `super-dev parity` — run multi-host parity check
.super-dev/changes/v3-intelligence-upgrade/proposal.md:45:- `super-dev hooks generate` — generate host hook configurations
.super-dev/changes/v3-intelligence-upgrade/proposal.md:46:- `super-dev context evolve` — evolve codified context from session history
.super-dev/changes/v3-intelligence-upgrade/proposal.md:47:- `super-dev testgen` — generate tests from spec artifacts
.super-dev/changes/v3-intelligence-upgrade/tasks.md:1:# Super Dev v3.0 Intelligence Upgrade — Tasks
.super-dev/changes/v3-intelligence-upgrade/tasks.md:5:### A1. Create `super_dev/reviewers/spec_compliance.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:12:### A2. Create `super_dev/reviewers/architecture_drift.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:18:### A3. Create `super_dev/reviewers/uiux_compliance.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:31:### B1. Create `super_dev/hooks/hooks_runtime.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:37:### B2. Create `super_dev/hooks/host_hooks_generator.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:44:### B3. Add `super-dev hooks generate` CLI command
.super-dev/changes/v3-intelligence-upgrade/tasks.md:50:### C1. Create `super_dev/memory/codified_context.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:51:- Parse session history from `.super-dev/workflow-history/` and `workflow-events.jsonl`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:53:- Write to `.super-dev/codified-context.md` (markdown sections: constraints, discoveries, gotchas, patterns)
.super-dev/changes/v3-intelligence-upgrade/tasks.md:57:### C2. Create `super_dev/memory/session_auto_brief.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:62:### C3. Add `super-dev context evolve` CLI command
.super-dev/changes/v3-intelligence-upgrade/tasks.md:66:### D1. Create `super_dev/integrations/parity_verifier.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:72:### D2. Add `super-dev parity` CLI command
.super-dev/changes/v3-intelligence-upgrade/tasks.md:76:### E1. Create `super_dev/creators/test_generator.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:82:### E2. Add `super-dev testgen` CLI command
.super-dev/changes/v3-intelligence-upgrade/tasks.md:86:### F1. Create `super_dev/reviewers/feedback_collector.py`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:90:- Write to `.super-dev/feedback-candidates.json`
.super-dev/changes/v3-intelligence-upgrade/tasks.md:92:### F2. Add `super-dev feedback` CLI command
.super-dev/changes/windows-test-foundation/proposal.md:73:- 生命周期所有者：Super Dev；
.super-dev/changes/windows-test-foundation/specs/windows-test-foundation/spec.md:5:为 Super Dev 建立安全、可重复、跨平台的测试基础。Windows 测试必须使用唯一临时用户目录，任何真实用户级接入位置的变化都必须被发现；历史失败与隔离后的当前结果分别保存。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:13:- 复用 `output/super-dev-2-6-reliability-{research,prd,architecture,uiux}.md` 中状态可信、证据失效、独立确认、旧项目兼容及不扩大授权的约束；历史发布批准不充当本次执行批准。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:27:当前 Orca 探测返回 `runtime_unavailable`，未启动或改动其安装；本宿主为唯一生产写入者，审查者只读。维护记录不激活第二工作流，不修改现有 `super-dev-dsh-desktop` 状态、确认或未提交改动。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:33:- .super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:34:- .super-dev/changes/workflow-reliability-regressions-2026-11-13/tasks.md
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:35:- .super-dev/changes/workflow-reliability-regressions-2026-11-13/validation.md
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:36:- super_dev/cli.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:37:- super_dev/cli_spec_mixin.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:38:- super_dev/creators/task_executor.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:39:- super_dev/orchestrator/engine.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:40:- super_dev/state_store.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:41:- super_dev/web/api.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:42:- super_dev/workflow_guard.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:43:- super_dev/workflow_stage_truth.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:44:- super_dev/workflow_state.py
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:62:2026-11-28 UI 集成追加贡献：本记录继续唯一认领 `super_dev/workflow_guard.py`、`super_dev/workflow_state.py`、`super_dev/orchestrator/engine.py`。UI 工作项在三文件中分别加入契约范围的原确认绑定、当前三结果/质量身份失效传播、QA 共享写入器接线；具体红绿证据记录在 `ui-review-evidence-boundary/adoption.md`，不另建主流程。本轮继续保留 `4129bae` 对单次运行取消前端预览门的修复、项目配置阈值和原确认权。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:64:2026-11-27 集成安全补充：实际复现了每次运行传 `frontend=none`、空值或空白来取消已保存前端范围的预览门绕过；三个直接调用反例和 `/api`、`/api/v1` 两个接口反例在修复前全部失败。现改为保存的项目配置与本次要求取前端验证范围的并集，单次运行只能增加而不能取消预览要求；已配置为非 UI 的项目及 SEEAI 原有豁免不变。原集成用例曾把此绕过当作合法行为，现改为验证入口在构造引擎、排队和改写状态前返回 409，并保留配置与状态字节不变的断言，没有删除覆盖。修复后工作流与边界回归 129 项通过，Ruff/Black 通过；另由真实 `super-dev web` 进程在隔离合成项目接收两种前缀的 POST，两者实际返回 409 和 `preview_confirmation`。缺陷复现与回归日志在 `preview-override-red/`、`preview-override-green/`。此项修复不改变用户确认权或新增确认阶段。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md:66:2026-11-27 分支集成复验：在 `ocx/branch-integration-2026-11-27` 从 `main`（`26b0cb6`）独立应用公开分支的工作流提交 `6728d28`，不带入未完成桌面验收的 DSH 适配；再取现存暂存栈的阈值增量，保留原暂存记录不弹出。新增阈值回归在修复前 5 项实际失败；修复后工作流、确认门、恢复和任务执行相关测试 178 项通过。通过真实已安装 `super-dev` 入口在隔离合成项目执行 7 个正反例，覆盖完整/不完整文档、确认后创建变更、文档改动使确认失效、缺失/失败运行报告不得确认预览；合成项目中的确认不是本仓库或真实产品的批准。Ruff、变更文件 Black、关键三模块 Mypy、贡献范围和只读技能同步检查通过，离线 wheel/sdist 构建通过。原始命令及日志位于 `output/branch-integration-2026-11-27/`。首次 CLI 冒烟脚本把初次创建的空 `state.lock` 误计为流程变动，核查仅此机械锁文件后修正脚本并重新运行；未忽略任何实际状态或确认文件。后续组合分支的完整回归与项目级门禁仍须另验，当前证据不放行发布。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/tasks.md:7:- 本目录仅记录本轮维护范围，不激活第二个工作流，不修改现有 `super-dev-dsh-desktop` 状态或确认。
.super-dev/changes/workflow-reliability-regressions-2026-11-13/validation.md:75:| `super_dev-2.6.0-py3-none-any.whl` | 1524897 | `0cce0f6e68f2330c393b9f916b5d4aa095adef20ec1d8ac7a0ad9419226698f8` |
.super-dev/changes/workflow-reliability-regressions-2026-11-13/validation.md:76:| `super_dev-2.6.0.tar.gz` | 1389736 | `497d1f6fc7cc9f746b93dbc29e04aaaffc5a80e984f0a89da21756433b5c5ac5` |
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:19:本机 `output/workspace-consolidation-2026-11-28-execution-plan.md` 与原始验证报告按本地治理保留；`ledger.json` 为生成的只读影子状态，不是确认。保留 `.super-dev/parking-lot.json`，不加到索引、不改忽略规则。正式确认、个人配置、运行账本、既有锚点和证据保全材料不进本批提交。Web、扩展清单及 DSH 仅只读回归。
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:23:- .super-dev/changes/workspace-consolidation-2026-11-28/adoption.md
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:24:- .super-dev/changes/workspace-consolidation-2026-11-28/change.yaml
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:25:- .super-dev/changes/workspace-consolidation-2026-11-28/checklist.md
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:26:- .super-dev/changes/workspace-consolidation-2026-11-28/plan.md
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:27:- .super-dev/changes/workspace-consolidation-2026-11-28/proposal.md
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:28:- .super-dev/changes/workspace-consolidation-2026-11-28/specs/workspace-consolidation-2026-11-28/spec.md
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:29:- .super-dev/changes/workspace-consolidation-2026-11-28/tasks.md
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:30:- super_dev/cli_governance_mixin.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:31:- super_dev/cli_parser_mixin.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:32:- super_dev/enforcement/debt_verification.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:33:- super_dev/enforcement/edit_debt.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:34:- super_dev/enforcement/hook_runner.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:35:- super_dev/enforcement/host_hooks.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:36:- super_dev/extensions/service.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:37:- super_dev/extensions/executor.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:38:- super_dev/extensions/pytest_receipt.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:39:- super_dev/orchestrator/standards_context.py
.super-dev/changes/workspace-consolidation-2026-11-28/adoption.md:40:- super_dev/reviewers/validation_rules.py
.super-dev/changes/workspace-consolidation-2026-11-28/plan.md:11:- 执行复用 `StructuredExecutor`、计划解析、固定解释器、目标隔离、总时限、完成/取消和本次报告核对逻辑。计划仍 `super-dev-2-6-reliability-final`（配置允许以实际所在项目为准）；不改正式清单的 `delivery` 触发、不写正式结果历史。已有项目权限不满足则不启动，不从外部材料结算。
.super-dev/changes/workspace-consolidation-2026-11-28/plan.md:13:- 不修改 `super-dev.yaml`、正式扩展清单、网站、Web API、DSH。原只读查询没有写/执行；原写入口鉴权和正式验证、预览/质量标准不变。CLI 非 UI 的适用性以真实 Core 输出为准。
CHANGELOG.md:23:- #40 补齐 DSH 安装入口，保持非交互终端默认 `all` 和检测到宿主默认全选（包括 Experimental）；Codex 与 Codex CLI 分别显示真实主入口 `/super-dev` 与 `$super-dev`，自然语言回退继续保留。
CHANGELOG.md:26:- 修复 `super-dev web` 的端口优先级：显式 `--port` 优先，其次读取 `SUPER_DEV_API_PORT`，最后回退到 7890。
CHANGELOG.md:51:- **2.7.1 已于 2026-12-06 通过 GitHub-only 正式发布**： [GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.1)，annotated tag 与 Release 均绑定合并提交 `d5eeceee6b9a9a61d3c82525afd7d790358479ce`。发布不代表已部署或全部 DSH 交互复核完成。
CHANGELOG.md:75:- **2.7.0 已于 2026-12-01 正式发布**：[GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.0)，标签绑定提交 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`。发布不代表已部署或 DSH 实机验收通过。
CHANGELOG.md:93:- 通过 `mixyoung/super-dev` 的 GitHub Release 正式发布 wheel、sdist 与 `SHA256SUMS.txt`，不上传 PyPI。
CHANGELOG.md:117:- 本版本仅通过 `mixyoung/super-dev` GitHub Release 发布 wheel、sdist 与校验和，不上传 PyPI，也不执行部署。详见 [2.5.1](docs/releases/2.5.1.md)。
CHANGELOG.md:121:本 fork 的 GitHub-only 发行版；保留宿主执行、Super Dev 治理的使用方式。完整说明见 [2.5.0](docs/releases/2.5.0.md)。
CHANGELOG.md:151:- 感谢 **staruhub** 提交并推动合入 [PR #10](https://github.com/shangyankeji/super-dev/pull/10)，本次版本的核心能力来自这次贡献。
CHANGELOG.md:174:- **Claude Code 不再安装 `super-dev-core` 别名**：统一为 `super-dev` 单一入口。升级后自动清理旧版残留（对用户无感）。
CHANGELOG.md:178:- **`super-dev update` 升级后自动迁移**：pip/uv 升级完成后自动调用新版 `super-dev migrate`，一步完成升级+迁移。
CHANGELOG.md:179:- **`super-dev` 无参数自动迁移旧版**：检测到项目配置版本低于当前 CLI 版本时自动迁移。
CHANGELOG.md:180:- **`super-dev migrate` 全宿主迁移**：重写为全宿主迁移引擎，自动检测所有已接入宿主并重建配置/Skill/slash/协议到最新版。
CHANGELOG.md:182:- **Roo Code**：IntegrationTarget 补齐 `.roo/commands/super-dev.md`。
CHANGELOG.md:183:- **OpenCode**：IntegrationTarget 补齐 `.opencode/commands/super-dev.md`。
CHANGELOG.md:184:- **Kilo Code**：补齐项目级 `.kilocode/skills/super-dev-core/SKILL.md` 和用户级 Skill surface。
CHANGELOG.md:190:- **SkillFrontmatter 默认 name**：从 `"super-dev-core"` 改为 `"super-dev"`。
CHANGELOG.md:191:- **所有 `skill_name="super-dev-core"` 硬编码**：全部改为 target-aware 或统一为 `"super-dev"`。
CHANGELOG.md:192:- **`install.sh` Skill 提示**：去除 `super-dev-core` 名称。
CHANGELOG.md:193:- **版本提示**：统一为 `super-dev update` 而非 `pip install -U`。
CHANGELOG.md:206:- `.super-dev/SESSION_BRIEF.md` 新增 `## 现实场景怎么做` 段落。
CHANGELOG.md:221:- Codex 三入口统一：App/Desktop `/super-dev`、CLI `$super-dev`、回退 `super-dev: 你的需求`。
CHANGELOG.md:227:- Codex 标记为 skill-first 模式（App/Desktop `/super-dev`、CLI `$super-dev`）。
CHANGELOG.md:229:- Onboard 完成页删除过期 `/super-dev init` 提示，改为真实宿主入口指导。
CHANGELOG.md:239:- `super-dev enforce install` — 自动为宿主配置 hooks（PreToolUse emoji 检查等）。
CHANGELOG.md:240:- `super-dev enforce validate` — 运行验证脚本，检查 emoji/import/color/route 合规性。
CHANGELOG.md:241:- `super-dev enforce status` — 查看当前执行层配置状态。
CHANGELOG.md:242:- `super-dev detect --auto` 时自动安装 enforcement hooks。
CHANGELOG.md:246:- `super-dev memory list` — 列出所有项目记忆。
CHANGELOG.md:247:- `super-dev memory show <name>` — 查看指定记忆内容。
CHANGELOG.md:248:- `super-dev memory forget <name>` — 删除指定记忆。
CHANGELOG.md:249:- `super-dev memory consolidate` — 触发 Dream 整合。
CHANGELOG.md:256:- `super-dev generate scaffold --frontend next` — Next.js App Router 项目脚手架（16 个文件）。
CHANGELOG.md:257:- `super-dev generate components` — UI 组件脚手架（Button/Card/Input/Modal/Nav/Layout）。
CHANGELOG.md:258:- `super-dev generate types` — 从架构文档生成共享 TypeScript 类型。
CHANGELOG.md:259:- `super-dev generate tailwind` — 从 UIUX 设计 tokens 生成 Tailwind 配置。
CHANGELOG.md:263:- `super-dev experts list` — 列出所有专家（内置 + 自定义）。
CHANGELOG.md:264:- `super-dev experts show <name>` — 查看专家定义。
CHANGELOG.md:266:- 用户可通过 `.super-dev/experts/*.md` 自定义专家。
CHANGELOG.md:271:- `super-dev hooks list` — 列出已配置的 hooks。
CHANGELOG.md:272:- `super-dev hooks test <event>` — 测试 hook 执行。
CHANGELOG.md:274:- 在 `super-dev.yaml` 中通过 YAML 配置，支持 Shell 和 Python 执行器。
CHANGELOG.md:278:- `super-dev compact list` — 列出各阶段的压缩摘要。
CHANGELOG.md:279:- `super-dev compact show` — 查看指定阶段的压缩内容。
CHANGELOG.md:288:- 新模块 `super_dev/rules/` — 支持 `.super-dev/rules/*.md` 条件规则。
CHANGELOG.md:295:- 项目模板：`super-dev init --template ecommerce/saas/dashboard/mobile/api/blog/miniapp`。
CHANGELOG.md:297:- Shell 补全：`super-dev completion bash/zsh/fish`。
CHANGELOG.md:299:- `super-dev feedback`：快速打开 GitHub Issues 反馈。
CHANGELOG.md:300:- `super-dev migrate`：2.2.0 → 2.3.0 一键迁移。
CHANGELOG.md:317:- `super-dev.yaml` 中 version 字段默认值变更为 2.3.0。
CHANGELOG.md:318:- 配置迁移：运行 `super-dev detect --auto` 以更新宿主集成配置。
CHANGELOG.md:324:- `super-dev` 无参数时显示欢迎信息而非内部状态。
CHANGELOG.md:325:- `super-dev status` 在初始化后显示"已初始化，等待开始"。
CHANGELOG.md:327:- 仓库地址修正为 `shangyankeji/super-dev`。
CHANGELOG.md:333:- `python3 -m compileall super_dev`：通过。
CHANGELOG.md:346:- 支持 Windows / 自定义安装路径发现逻辑，支持 `SUPER_DEV_HOST_PATH_<HOST>` 覆盖。
CHANGELOG.md:358:- `python3 -m compileall super_dev`：通过。
CONTRIBUTING.md:15:1. 本项目贡献面向 [mixyoung/super-dev](https://github.com/mixyoung/super-dev)，不要误投原作者仓库
CONTRIBUTING.md:77:请在本项目的 [GitHub Issues](https://github.com/mixyoung/super-dev/issues) 提交 Bug 或功能建议，包含复现步骤和环境信息。
README.md:13:[![CI / Actions](https://img.shields.io/badge/Actions-CI%20%26%20Watcher-brightgreen)](https://github.com/mixyoung/super-dev/actions)
README.md:27:- 最新已发布版本仍为 2.7.2：[历史发布说明](docs/releases/2.7.2.md) / [GitHub Release：v2.7.2](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)
README.md:28:- [流水线与巡检动态](https://github.com/mixyoung/super-dev/actions)
README.md:149:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
README.md:212:[交互原图](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.html) · [Archify 图源](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.archify.json)
README.md:220:[交互原图](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.html) · [Archify 图源](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.archify.json)
README.md:228:[交互原图](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.html) · [Archify 图源](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.archify.json)
README_EN.md:13:[![CI / Actions](https://img.shields.io/badge/Actions-CI%20%26%20Watcher-brightgreen)](https://github.com/mixyoung/super-dev/actions)
README_EN.md:27:- The latest published version remains 2.7.2: [historical release notes](docs/releases/2.7.2.md) / [GitHub Release: v2.7.2](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)
README_EN.md:28:- [CI and inspection runs](https://github.com/mixyoung/super-dev/actions)
README_EN.md:149:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
README_EN.md:212:[Interactive diagram](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.html) · [Archify source](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.archify.json)
README_EN.md:220:[Interactive diagram](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.html) · [Archify source](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.archify.json)
README_EN.md:228:[Interactive diagram](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.html) · [Archify source](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.archify.json)
docs/CONTRIBUTION_POLICY.md:3:> 版本：1.1；2026-11-27 维护者确认更新（原版 1.0 于 2026-09-06 用户确认）。适用于维护 `mixyoung/super-dev` 本身的开发者和模型。
docs/FORK_UPDATES.md:4:`mixyoung/super-dev` 的 GitHub 最新正式 Release，不再查询原版 PyPI。
docs/FUNDEV_EXTENSION_PLATFORM_PLAN.md:7:> 目标仓库：`mixyoung/super-dev`
docs/FUNDEV_EXTENSION_PLATFORM_PLAN.md:8:> 上游仓库：`shangyankeji/super-dev`
docs/FUNDEV_EXTENSION_PLATFORM_PLAN.md:124:origin=mixyoung/super-dev
docs/FUNDEV_EXTENSION_PLATFORM_PLAN.md:125:upstream=shangyankeji/super-dev
docs/INSTALL_OPTIONS.md:9:- 首页和默认安装口径统一以 `uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev` 为主；**该命令待发布**
docs/INSTALL_OPTIONS.md:23:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
docs/INSTALL_OPTIONS.md:39:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.6.0" fundev
docs/INSTALL_OPTIONS.md:110:1. 正式发布后执行 `uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev`（当前待发布）
docs/INSTALL_OPTIONS.md:124:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
docs/INSTALL_OPTIONS.md:132:git clone https://github.com/mixyoung/super-dev.git
docs/INSTALL_OPTIONS.md:203:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
docs/MIGRATION_3.0.md:5:Fundev 3.0.0 将原 `super-dev` / `Super Dev` 产品面一次性更名为 `fundev` / `Fundev`。这是一次破坏性改名，不提供旧命令别名、旧配置双读、旧环境变量回退、旧 Skill 别名或自动清理旧宿主文件。
docs/MIGRATION_3.0.md:11:| Python 发行包 `super-dev` | `fundev` | 安装、卸载和依赖记录均使用新发行名 |
docs/MIGRATION_3.0.md:12:| Python 模块 `super_dev` | `fundev` | 自有脚本中的 import 必须更新 |
docs/MIGRATION_3.0.md:13:| 命令 `super-dev` | `fundev` | 不创建旧命令别名 |
docs/MIGRATION_3.0.md:14:| 项目配置 `super-dev.yaml` | `fundev.yaml` | 由用户手工改名 |
docs/MIGRATION_3.0.md:15:| 当前状态目录 `.super-dev/` | `.fundev/` | 由用户手工迁移；本仓库历史回执例外见下文 |
docs/MIGRATION_3.0.md:16:| 环境变量 `SUPER_DEV_*` | `FUNDEV_*` | 只读取新前缀 |
docs/MIGRATION_3.0.md:17:| Skill `super-dev` | `fundev` | 宿主注册名和安装目录同步改变 |
docs/MIGRATION_3.0.md:18:| Skill `super-dev-seeai` | `fundev-seeai` | SEEAI 入口同步改变 |
docs/MIGRATION_3.0.md:19:| 请求头 `X-Super-Dev-Key` | `X-Fundev-Key` | Web API 客户端必须更新 |
docs/MIGRATION_3.0.md:20:| 请求头 `X-Super-Dev-Signature` | `X-Fundev-Signature` | 签名负载和密钥本身不因改名改变 |
docs/MIGRATION_3.0.md:21:| 宿主触发 `/super-dev`、`$super-dev`、`super-dev:`、`super-dev：` | `/fundev`、`$fundev`、`fundev:`、`fundev：` | 在宿主中使用新入口 |
docs/MIGRATION_3.0.md:23:第一方源码仓库仍是 `mixyoung/super-dev`，既有 GitHub、Pages、上游和第三方 URL 不因本次产品更名而改变。仓库 slug 的保留不表示运行时仍接受旧命令或配置。
docs/MIGRATION_3.0.md:28:2. 备份项目配置、`.super-dev/` 状态目录，以及需要保留的宿主自定义文件。
docs/MIGRATION_3.0.md:37:uv tool uninstall super-dev
docs/MIGRATION_3.0.md:43:python -m pip uninstall super-dev
docs/MIGRATION_3.0.md:49:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
docs/MIGRATION_3.0.md:58:正式发布版本应输出 `fundev 3.0.0`。3.0.0 不会安装 `super-dev` 可执行文件；如果本机其他环境仍存在旧命令，应由用户在对应旧环境中卸载，而不是由 Fundev 扫描或清理。
docs/MIGRATION_3.0.md:65:super-dev.yaml  ->  fundev.yaml
docs/MIGRATION_3.0.md:66:.super-dev/     ->  .fundev/
docs/MIGRATION_3.0.md:72:Rename-Item -LiteralPath "super-dev.yaml" -NewName "fundev.yaml"
docs/MIGRATION_3.0.md:73:Rename-Item -LiteralPath ".super-dev" -NewName ".fundev"
docs/MIGRATION_3.0.md:80:本仓库 tracked `.super-dev/changes/**` 是不可改写的历史 change 回执，目录名也保持不变。此类 checkout 不应把整个旧目录直接改名：
docs/MIGRATION_3.0.md:82:1. 保留 `.super-dev/changes/**` 原路径和原内容。
docs/MIGRATION_3.0.md:92:把所有当前使用的 `SUPER_DEV_*` 变量改为同后缀的 `FUNDEV_*`，包括：
docs/MIGRATION_3.0.md:99:例如 `SUPER_DEV_LANG` 对应 `FUNDEV_LANG`，`SUPER_DEV_API_KEY` 对应 `FUNDEV_API_KEY`。只更改变量名，不在迁移记录中暴露变量值。完成新变量配置后，由用户从不再使用的旧环境删除旧变量；运行时不会回退读取它们。
docs/MIGRATION_3.0.md:108:旧的 `super_dev` 模块路径不能用于 3.0.0。
docs/MIGRATION_3.0.md:117:.claude/skills/super-dev/          ->  .claude/skills/fundev/
docs/MIGRATION_3.0.md:118:.claude/skills/super-dev-seeai/    ->  .claude/skills/fundev-seeai/
docs/MIGRATION_3.0.md:119:.claude/commands/super-dev.md      ->  .claude/commands/fundev.md
docs/MIGRATION_3.0.md:120:.agents/skills/super-dev/          ->  .agents/skills/fundev/
docs/MIGRATION_3.0.md:121:.codex/skills/super-dev/           ->  .codex/skills/fundev/
docs/MIGRATION_3.0.md:137:官网当前浏览器存储键为 `fundevApiKey` 和 `fundev:github-stars`。旧 `superDevApiKey` 和 `super-dev:github-stars` 不做双读；用户如需重新设置密钥，应在当前页面重新输入。旧浏览器数据可由用户通过站点数据设置清除，不要把密钥复制到迁移报告。
docs/MIGRATION_3.0.md:151:- 不生成新的 `super-dev.yaml` 或 `.super-dev/` 当前状态；
docs/MIGRATION_3.0.md:155:- 本仓库 tracked `.super-dev/changes/**` 保持原样。
docs/NORMALIZATION_PRINCIPLE.md:3:> 版本：1.0；适用于维护 `mixyoung/super-dev` 本身的贡献者与模型。
docs/PUBLISHING.md:3:> 维护者专用。本 fork 只向 [`mixyoung/super-dev`](https://github.com/mixyoung/super-dev/releases) 发布 GitHub Release，不上传 PyPI 或 TestPyPI，不需要它们的凭据。
docs/PUBLISHING.md:34:当前已发布版本：[2.7.2（2026-12-09）](releases/2.7.2.md)，对应 [GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)。`v2.7.2` 已存在，不得为同步文档而重复发布、移动标签或替换附件。历史版本的说明和附件保持不变。
docs/QUICKSTART.md:28:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
docs/QUICKSTART.md:38:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.6.0" fundev
docs/RELEASE_RUNBOOK.md:7:- 本 fork 仅发布到 [`mixyoung/super-dev` 的 GitHub Release](https://github.com/mixyoung/super-dev/releases)。不向原作者 PyPI 包或 TestPyPI 上传，也不执行 PyPI yank。
docs/RENAME_MAP.md:15:- 另用大小写不敏感的 `super[-_ ]?dev|superdev` 扫描补漏；因此下表文件数会重叠，不能直接相加。
docs/RENAME_MAP.md:24:| `super-dev` | `fundev` | 7,792 | 6,376 | 520 | 发行名、CLI、路径、配置 | 是，仅适用阶段和非白名单区域 | 历史发布、历史 change、外部 URL 等见第 7 节 |
docs/RENAME_MAP.md:25:| `super_dev` | `fundev` | 2,390 | 2,219 | 380 | Python 模块、制品、标识符 | 是，仅适用阶段和非白名单区域 | 历史渲染器及固定旧提交路径除外 |
docs/RENAME_MAP.md:26:| `SUPER_DEV` | `FUNDEV` | 270 | 265 | 116 | 环境变量前缀、常量、标记 | 是，仅适用阶段和非白名单区域 | 历史条目除外 |
docs/RENAME_MAP.md:27:| `Super Dev` | `Fundev` | 1,456 | 1,413 | 353 | 品牌、文案、注释 | 是，仅适用阶段和非白名单区域 | 历史发布原文及第三方原文除外 |
docs/RENAME_MAP.md:28:| `superdev` | `fundev` | 129 | 128 | 69 | 紧凑标识符、示例域名、变量 | 是，仅适用阶段和非白名单区域 | 仅明确的外部内容例外 |
docs/RENAME_MAP.md:29:| `SuperDev` | `Fundev` | 348 | 348 | 43 | 类名、紧凑品牌 | 是，仅适用阶段和非白名单区域 | 历史渲染对照数据除外 |
docs/RENAME_MAP.md:30:| `SUPER DEV` | `FUNDEV` | 110 | 101 | 10 | 宿主托管块、全大写标题 | 是，仅适用阶段和非白名单区域 | 历史渲染对照数据除外 |
docs/RENAME_MAP.md:31:| `SUPERDEV` | `FUNDEV` | 45 | 45 | 1 | 模板占位符前缀 | 是 | 无 |
docs/RENAME_MAP.md:32:| `Super-Dev` | `Fundev` | 26 | 26 | 12 | HTTP 请求头等复合标识 | 是，历史条目除外 | 官网历史更新日志除外 |
docs/RENAME_MAP.md:33:| `superDev` | `fundev` | 2 | 2 | 1 | 浏览器存储键 | 是 | 无 |
docs/RENAME_MAP.md:38:- 旧名 tracked 路径共 **591** 个；其中 `super_dev/` 303 个、`.super-dev/changes/` 164 个、官网目录 77 个、插件目录 12 个、`.super-dev/` 其他路径 9 个，其余分布在宿主、脚本、文档、示例和测试路径。
docs/RENAME_MAP.md:40:- 拼接字符串专项检查只发现 Python 内建名 `super`（`super_dev/reviewers/test_integrity.py:88`），不是产品名，不得替换。
docs/RENAME_MAP.md:42:- 共提取到 46 个 `SUPER_DEV_...` 形式的环境变量/常量标识；其中也包含流程常量、同步结果标记和文档文件名，不全是进程环境变量，统一在第 2 阶段处理当前产品面。
docs/RENAME_MAP.md:48:| 区域 | 合集文件 | `super-dev` | `super_dev` | `SUPER_DEV` | `Super Dev` | `superdev` |
docs/RENAME_MAP.md:51:| `super_dev/` | 185 | 132 | 56 | 27 | 99 | 5 |
docs/RENAME_MAP.md:52:| `.super-dev/` | 108 | 88 | 47 | 15 | 49 | 3 |
docs/RENAME_MAP.md:55:| `super-dev-website/` | 30 | 15 | 0 | 1 | 24 | 0 |
docs/RENAME_MAP.md:75:| `.super-dev/changes/` | 101 个文本文件；164 个 tracked 路径 | 1,209 |
docs/RENAME_MAP.md:100:| P1-01 | `super_dev/`（303 个 tracked 路径） | `fundev/` | Python 包目录 | `git mv super_dev fundev` | 无 |
docs/RENAME_MAP.md:101:| P1-02 | `import super_dev...`、`from super_dev...` | `import fundev...`、`from fundev...` | 全库当前 Python import | 是，AST/明确字面目标 | 历史渲染器的 `git show` 路径不属于当前 import |
docs/RENAME_MAP.md:103:| P1-04 | `name = "super-dev"`（`pyproject.toml:6`） | `name = "fundev"` | 发行元数据 | 是，单字段 | 无 |
docs/RENAME_MAP.md:104:| P1-05 | `super-dev = "super_dev.cli:main"`（`pyproject.toml:108-109`） | `fundev = "fundev.cli:main"` | CLI entry point | 是，只保留这一项 | 不保留旧别名 |
docs/RENAME_MAP.md:105:| P1-06 | `include = ["super_dev*"]`（`pyproject.toml:111-113`） | `include = ["fundev*"]` | 包发现 | 是 | 无 |
docs/RENAME_MAP.md:106:| P1-07 | `pyproject.toml:115-120` 的 `super_dev` package-data 键 | 对应 `fundev` 键 | package-data | 是 | 无 |
docs/RENAME_MAP.md:108:| P1-09 | `SuperDevCLI` 及其他当前 Python `SuperDev*` 标识符 | `FundevCLI` 及对应 `Fundev*` | 类名/标识符 | 是，代码和当前测试 | 历史 fixture 中的模块名除外 |
docs/RENAME_MAP.md:120:| P2-01 | 根目录及示例中的 `super-dev.yaml` | `fundev.yaml` | 配置文件路径 | `git mv` + 当前代码引用替换 | 历史条目不变 |
docs/RENAME_MAP.md:121:| P2-02 | `.super-dev/` 当前状态目录 | `.fundev/` | 状态目录常量与生成路径 | 是，当前代码和当前测试 | 仅 `.super-dev/changes/**` 保留，见 W04 |
docs/RENAME_MAP.md:122:| P2-03 | 本仓库 `.super-dev/` 下非 changes 的 9 个 tracked 路径 | 对应 `.fundev/` 路径 | 仓库状态/说明文件 | 明确 `git mv` 清单 | changes 不移动 |
docs/RENAME_MAP.md:123:| P2-04 | 所有当前 `SUPER_DEV_*` 环境变量 | 同后缀 `FUNDEV_*` | 环境变量 | 是，仅当前代码、当前测试和配置模板 | 历史发布/change 条目不变 |
docs/RENAME_MAP.md:124:| P2-05 | `SUPER_DEV_FLOW_CONTRACT_V1`、`SUPER_DEV_SEEAI_FLOW_CONTRACT_V1` | `FUNDEV_FLOW_CONTRACT_V1`、`FUNDEV_SEEAI_FLOW_CONTRACT_V1` | 流程常量 | 是 | 历史渲染对照除外 |
docs/RENAME_MAP.md:125:| P2-06 | `super-dev` Skill；`super-dev-seeai` 补充 Skill | `fundev`；`fundev-seeai` | Skill 注册名与入口 | 是，当前宿主面 | 历史 renderer 输入名通过 fixture 映射 |
docs/RENAME_MAP.md:126:| P2-07 | `/super-dev`、`$super-dev`、`super-dev:`、`super-dev：` | `/fundev`、`$fundev`、`fundev:`、`fundev：` | 宿主触发词 | 是，当前模板和生成副本 | 历史发布原文除外 |
docs/RENAME_MAP.md:127:| P2-08 | 各宿主中的 `super-dev(.md)`、`super-dev-seeai(.md)`、同名 Skill 目录 | 对应 `fundev` 名称 | 宿主路径 | 明确 `git mv` 清单 | 无 |
docs/RENAME_MAP.md:128:| P2-09 | `plugins/super-dev-claude`、`plugins/super-dev-codex`、`plugins/super-dev-dsh` | `plugins/fundev-claude`、`plugins/fundev-codex`、`plugins/fundev-dsh` | 插件目录 | `git mv` | 无 |
docs/RENAME_MAP.md:129:| P2-10 | 插件注册名 `super-dev-claude/codex/dsh`、`super-dev-local` | `fundev-claude/codex/dsh`、`fundev-local` | 插件清单 | 是 | 上游 URL 保留 |
docs/RENAME_MAP.md:130:| P2-11 | `@local/super-dev-dsh`、`@local/super-dev-dsh-primary` | `@local/fundev-dsh`、`@local/fundev-dsh-primary` | DSH 包名 | 是，manifest 与 lock 同步 | 无 |
docs/RENAME_MAP.md:131:| P2-12 | `super_dev_status`（`plugins/super-dev-dsh/test/status.test.js:9`） | `fundev_status` | DSH 工具注册名 | 是，实现与断言同步 | 无 |
docs/RENAME_MAP.md:132:| P2-13 | `BEGIN/END SUPER DEV ...` 托管块 | `BEGIN/END FUNDEV ...` | 宿主标记 | 是，当前模板与当前宿主文件 | 历史渲染对照数据除外 |
docs/RENAME_MAP.md:133:| P2-14 | `X-Super-Dev-Key`、`X-Super-Dev-Signature` | `X-Fundev-Key`、`X-Fundev-Signature` | Web API 合同 | 是，实现、内置页面和测试同步 | 历史更新日志条目除外 |
docs/RENAME_MAP.md:134:| P2-15 | `superDevApiKey`、`super-dev:github-stars` | `fundevApiKey`、`fundev:github-stars` | 浏览器存储键 | 是，无双读 | 无 |
docs/RENAME_MAP.md:135:| P2-16 | `super-dev-browser-run/v1` | `fundev-browser-run/v1` | 证据格式值 | 是，生成器、模板、测试同步 | 已生成历史证据按 E06 |
docs/RENAME_MAP.md:136:| P2-17 | `__SUPERDEV_*__` 模板占位符 | `__FUNDEV_*__` | 代码生成模板 | 是 | 无 |
docs/RENAME_MAP.md:137:| P2-18 | 代码生成器中的 `com.superdev`、`.eslintrc.superdev.json` 等当前生成标识 | `com.fundev`、`.eslintrc.fundev.json` | 生成代码/配置 | 是，适用文件 | 第三方真实名称不扩大处理 |
docs/RENAME_MAP.md:144:当前历史加载器明确从旧提交读取 `super_dev/skills/skill_template.py`，并设置旧模块包名（`tests/support/frozen_skill_template.py:11-20`）。历史哈希断言也使用旧 Skill 名（`tests/unit/test_dsh_integration.py:335-365`、`tests/unit/test_dsh_primary_bridge.py:275-295`）。
docs/RENAME_MAP.md:160:| P3-01 | `scripts/sync_super_dev_skills.py` | `scripts/sync_fundev_skills.py` | 维护脚本路径 | `git mv` + 引用同步 | 无 |
docs/RENAME_MAP.md:161:| P3-02 | `scripts/validate-superdev.sh` | `scripts/validate-fundev.sh` | 验证脚本路径 | `git mv` + 生成器引用同步 | 无 |
docs/RENAME_MAP.md:162:| P3-03 | `docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md` | `docs/FUNDEV_EXTENSION_PLATFORM_PLAN.md` | 文档路径 | `git mv` + 引用同步 | 无 |
docs/RENAME_MAP.md:163:| P3-04 | `tests/unit/test_super_dev_skill_contracts.py` | `tests/unit/test_fundev_skill_contracts.py` | 测试路径 | `git mv` + 配置引用同步 | 无 |
docs/RENAME_MAP.md:164:| P3-05 | `super-dev-website/` | `fundev-website/` | 官网目录 | `git mv` | 外部 Pages URL 另按 W07 |
docs/RENAME_MAP.md:165:| P3-06 | `docs/assets/super-dev-logo.png` | `docs/assets/fundev-logo.png` | 品牌图片 | 路径可自动；图片需重新制作 | 图片内旧字样不能靠文本替换 |
docs/RENAME_MAP.md:166:| P3-07 | `docs/assets/superdev-community-qr.jpg` | `docs/assets/fundev-community-qr.jpg` | 社区图片 | 路径可自动；画面需重新制作 | 只改底部品牌字，二维码 payload 不变 |
docs/RENAME_MAP.md:167:| P3-08 | `super-dev-icon.svg` 及 SVG 注释 | `fundev-icon.svg`；注释改 Fundev | 官网静态资源 | 路径 `git mv`；文本自动 | 无 |
docs/RENAME_MAP.md:168:| P3-09 | `super-dev-website/public/demo.mp4` | `fundev-website/public/demo.mp4`，重新核对/录制旧 CLI 画面 | 演示媒体 | 否 | 二进制不可机械替换；抽帧工具当前未成功，发布前必须实际查看 |
docs/RENAME_MAP.md:170:| P3-11 | `super_dev-*.whl/.tar.gz`、`super_dev.egg-info` | `fundev-*.whl/.tar.gz`、`fundev.egg-info` | 发布制品检查 | 是，检查器与测试同步 | 已发布文件名只在历史说明保留 |
docs/RENAME_MAP.md:174:| P3-15 | README、README_EN、当前 docs、knowledge、charts、示例、前后端源码中的旧品牌/命令；知识示例中的 `@superdev.com` | Fundev / `fundev`；`@fundev.com` | 文档与示例 | 是，非白名单文本；引用逐处复核 | 历史发布、第三方原文和 URL 除外 |
docs/RENAME_MAP.md:176:| P3-17 | `super-dev-website` npm 包名及 lockfile 根记录 | `fundev-website` | 官网包元数据 | 半自动，用包管理器重建 lock | 第三方依赖名不变 |
docs/RENAME_MAP.md:182:迁移说明至少覆盖：卸载旧发行包；安装 Fundev 3.0.0；普通项目手工改名配置和状态目录；本仓库 checkout 保留 tracked `.super-dev/changes/`；手工更新环境变量、API 请求头和宿主集成；旧宿主文件由维护者/用户手工处理；没有兼容开关或自动双读。
docs/RENAME_MAP.md:188:| P4-01 | 主版本 `2.7.2`（`pyproject.toml:7`、`super_dev/__init__.py:9`、`super-dev.yaml:82`） | `3.0.0`，对应 Fundev 路径 | 主版本真源 | 是，仅当前版本字段 | 旧发布条目不变 |
docs/RENAME_MAP.md:195:| P4-08 | 新增 `.fundev/changes/fundev-3-0-rename/adoption.md` | 来源、取舍、逐文件范围、验证、未验证、回退 | 吸纳记录 | 否 | 不写入历史 `.super-dev/changes/` |
docs/RENAME_MAP.md:203:3. `fundev --version` 输出 `3.0.0`；隔离环境中没有 `fundev` 以外的本产品 CLI，也没有 `super-dev` entry point/可执行文件。
docs/RENAME_MAP.md:220:| W03 | 官网 `ChangelogPageContent.tsx` 既有 1.0.0–2.6.0 中英文条目（基线 `super-dev-website/components/pages/ChangelogPageContent.tsx:8-534`） | 原样；目录可改名，历史条目不替换 | 历史发布说明 | 否，按条目区间跳过 | 属于第 2.1 节的历史发布说明；不能豁免文件其他部分 |
docs/RENAME_MAP.md:221:| W04 | `.super-dev/changes/**` 全部 164 个 tracked 路径及内容 | 原样，目录名也不改；不新增本任务文件 | 历史 change 回执 | 否，整目录跳过 | 目标第 2.2 节 |
docs/RENAME_MAP.md:223:| W06 | `https://github.com/shangyankeji/super-dev` 及其深链；第三方原文/库名 | 原样 | 上游仓库/第三方内容 | 否，保护精确名称或 URL 区间 | 目标第 2.4 节 |
docs/RENAME_MAP.md:224:| W07 | 第一方外部位置：`mixyoung/super-dev` 仓库 slug、GitHub/API/SSH URL、`mixyoung.github.io/super-dev/`、`/super-dev` Pages base path，以及由其派生的 `repoName`/`SITE_BASE_PATH` 常量；`dev.super-dev.example.com`、`super-dev.example.com` | 保持外部位置；品牌文字改 Fundev | 外部链接/部署位置 | 否，保护精确 slug/URL/hostname/派生常量区间 | 目标第 2.4 节；本任务不改远端仓库或 Pages 设置 |
docs/RENAME_MAP.md:233:| f-string/字符串拼接 | 未发现产品名被拆成 `"super" + "dev"` 的候选；唯一 `super` 是 Python 内建名（`super_dev/reviewers/test_integrity.py:88`） | 不改内建名；最终再跑同项扫描 |
docs/WORKFLOW_GUIDE.md:209:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
docs/assets/architecture/module-topology.archify.json:10:      "url": "https://github.com/mixyoung/super-dev",
docs/assets/architecture/module-topology.html:5201:    <script id="archify-source-evidence-data" type="application/json">{"schemaVersion":1,"verified":true,"repository":{"url":"https://github.com/mixyoung/super-dev","revision":"6c4c7436334804f4e654eafe8fd77e8b291f7baa","shortRevision":"6c4c743","label":"mixyoung/super-dev","href":"https://github.com/mixyoung/super-dev/tree/6c4c7436334804f4e654eafe8fd77e8b291f7baa"},"referenceCount":26,"nodes":{"entrypoints":[{"path":"fundev/cli.py","line":92,"label":"FundevCLI","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/cli.py#L92"},{"path":"fundev/web/api.py","line":1,"label":"Web API","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/web/api.py#L1"}],"integrations":[{"path":"fundev/integrations/manager.py","line":31,"label":"IntegrationManager","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/integrations/manager.py#L31"},{"path":"fundev/host_adapters.py","line":1,"label":"Host adapters","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/host_adapters.py#L1"},{"path":"fundev/skills/manager.py","line":1,"label":"Skill manager","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/skills/manager.py#L1"}],"contracts":[{"path":"fundev/workflow_contract.py","line":354,"label":"Flow contract","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/workflow_contract.py#L354"},{"path":"fundev/workflow_stage_truth.py","line":9,"label":"Stage truth","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/workflow_stage_truth.py#L9"},{"path":"fundev/review_state.py","line":119,"label":"Review state","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/review_state.py#L119"}],"knowledge_experts":[{"path":"fundev/orchestrator/knowledge_pusher.py","line":27,"label":"KnowledgePusher","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/orchestrator/knowledge_pusher.py#L27"},{"path":"fundev/orchestrator/experts.py","line":23,"label":"Experts","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/orchestrator/experts.py#L23"},{"path":"fundev/orchestrator/overseer.py","line":1,"label":"Overseer","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/orchestrator/overseer.py#L1"}],"orchestrator":[{"path":"fundev/cli_pipeline_runtime_mixin.py","line":34,"label":"CLI pipeline","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/cli_pipeline_runtime_mixin.py#L34"},{"path":"fundev/orchestrator/engine.py","line":128,"label":"WorkflowEngine","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/orchestrator/engine.py#L128"},{"path":"fundev/work_item_identity.py","line":24,"label":"Work item","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/work_item_identity.py#L24"}],"creators":[{"path":"fundev/creators/document_generator.py","line":23,"label":"Documents","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/creators/document_generator.py#L23"},{"path":"fundev/creators/spec_builder.py","line":32,"label":"Spec","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/creators/spec_builder.py#L32"},{"path":"fundev/design/ui_intelligence.py","line":1,"label":"UI intelligence","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/design/ui_intelligence.py#L1"}],"reviewers":[{"path":"fundev/enforcement/pre_code_gate.py","line":1,"label":"Pre-code gate","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/enforcement/pre_code_gate.py#L1"},{"path":"fundev/reviewers/redteam.py","line":598,"label":"Red team","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/reviewers/redteam.py#L598"},{"path":"fundev/reviewers/quality_gate.py","line":432,"label":"Quality gate","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/reviewers/quality_gate.py#L432"}],"deployers":[{"path":"fundev/deployers/cicd.py","line":15,"label":"CI/CD","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/deployers/cicd.py#L15"},{"path":"fundev/deployers/delivery.py","line":46,"label":"Delivery","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/deployers/delivery.py#L46"},{"path":"fundev/deployers/rehearsal.py","line":14,"label":"Rehearsal","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/deployers/rehearsal.py#L14"}],"evidence_state":[{"path":"fundev/proof_pack.py","line":799,"label":"Proof pack","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/proof_pack.py#L799"},{"path":"fundev/release_readiness.py","line":500,"label":"Readiness","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/release_readiness.py#L500"},{"path":"fundev/workflow_state.py","line":841,"label":"Workflow state","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/workflow_state.py#L841"}]}}</script>
docs/assets/architecture/system-overview.archify.json:10:      "url": "https://github.com/mixyoung/super-dev",
docs/assets/architecture/system-overview.html:5201:    <script id="archify-source-evidence-data" type="application/json">{"schemaVersion":1,"verified":true,"repository":{"url":"https://github.com/mixyoung/super-dev","revision":"6c4c7436334804f4e654eafe8fd77e8b291f7baa","shortRevision":"6c4c743","label":"mixyoung/super-dev","href":"https://github.com/mixyoung/super-dev/tree/6c4c7436334804f4e654eafe8fd77e8b291f7baa"},"referenceCount":17,"nodes":{"integration":[{"path":"fundev/integrations/manager.py","line":31,"label":"IntegrationManager","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/integrations/manager.py#L31"},{"path":"fundev/host_registry.py","line":1,"label":"Host registry","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/host_registry.py#L1"}],"governance_inputs":[{"path":"fundev/workflow_contract.py","line":354,"label":"Nine-stage contract","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/workflow_contract.py#L354"},{"path":"fundev/orchestrator/knowledge_pusher.py","line":27,"label":"KnowledgePusher","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/orchestrator/knowledge_pusher.py#L27"},{"path":"fundev/workflow_stage_truth.py","line":84,"label":"Stage experts","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/workflow_stage_truth.py#L84"}],"orchestrator":[{"path":"fundev/cli_pipeline_runtime_mixin.py","line":34,"label":"Pipeline runtime","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/cli_pipeline_runtime_mixin.py#L34"},{"path":"fundev/orchestrator/engine.py","line":128,"label":"WorkflowEngine","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/orchestrator/engine.py#L128"},{"path":"fundev/work_item_identity.py","line":24,"label":"Work item identity","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/work_item_identity.py#L24"}],"creators":[{"path":"fundev/creators/document_generator.py","line":23,"label":"Documents","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/creators/document_generator.py#L23"},{"path":"fundev/creators/spec_builder.py","line":32,"label":"Spec","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/creators/spec_builder.py#L32"},{"path":"fundev/creators/implementation_builder.py","line":1,"label":"Implementation","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/creators/implementation_builder.py#L1"}],"verification":[{"path":"fundev/reviewers/quality_gate.py","line":432,"label":"QualityGateChecker","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/reviewers/quality_gate.py#L432"},{"path":"fundev/proof_pack.py","line":799,"label":"ProofPackBuilder","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/proof_pack.py#L799"},{"path":"fundev/release_readiness.py","line":500,"label":"Release readiness","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/release_readiness.py#L500"}],"artifacts":[{"path":"fundev/review_state.py","line":119,"label":"Review state","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/review_state.py#L119"},{"path":"fundev/workflow_state.py","line":841,"label":"Artifact detection","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/workflow_state.py#L841"},{"path":"fundev/deployers/delivery.py","line":46,"label":"DeliveryPackager","href":"https://github.com/mixyoung/super-dev/blob/6c4c7436334804f4e654eafe8fd77e8b291f7baa/fundev/deployers/delivery.py#L46"}]}}</script>
docs/references/README.md:6:> 🔍 **自动化巡检动态**：本知识库配置了 GitHub Actions 每周自动巡检流水线，在线报告与执行状态可直接在 [GitHub Actions 巡检动态](https://github.com/mixyoung/super-dev/actions) 实时查看。
docs/releases/2.2.0.md:1:# Super Dev v2.2.0
docs/releases/2.2.0.md:17:- 加强 Windows / 自定义安装路径发现逻辑，支持 `SUPER_DEV_HOST_PATH_<HOST>` 覆盖。
docs/releases/2.2.0.md:29:- `python3 -m compileall super_dev`：通过
docs/releases/2.2.0.md:33:- `super_dev-2.2.0-py3-none-any.whl`
docs/releases/2.2.0.md:34:- `super_dev-2.2.0.tar.gz`
docs/releases/2.3.0.md:1:# Super Dev v2.3.0
docs/releases/2.3.0.md:19:- `super-dev enforce install` — 自动为宿主配置 hooks（PreToolUse emoji 检查等）。
docs/releases/2.3.0.md:20:- `super-dev enforce validate` — 运行验证脚本，检查 emoji/import/color/route 合规性。
docs/releases/2.3.0.md:21:- `super-dev enforce status` — 查看当前执行层配置状态。
docs/releases/2.3.0.md:22:- `super-dev detect --auto` 时自动安装 enforcement hooks。
docs/releases/2.3.0.md:26:- `super-dev memory list` — 列出所有项目记忆。
docs/releases/2.3.0.md:27:- `super-dev memory show <name>` — 查看指定记忆内容。
docs/releases/2.3.0.md:28:- `super-dev memory forget <name>` — 删除指定记忆。
docs/releases/2.3.0.md:29:- `super-dev memory consolidate` — 触发 Dream 整合。
docs/releases/2.3.0.md:36:- `super-dev generate scaffold --frontend next` — Next.js App Router 项目脚手架（16 个文件）。
docs/releases/2.3.0.md:37:- `super-dev generate components` — UI 组件脚手架（Button/Card/Input/Modal/Nav/Layout）。
docs/releases/2.3.0.md:38:- `super-dev generate types` — 从架构文档生成共享 TypeScript 类型。
docs/releases/2.3.0.md:39:- `super-dev generate tailwind` — 从 UIUX 设计 tokens 生成 Tailwind 配置。
docs/releases/2.3.0.md:43:- `super-dev experts list` — 列出所有专家（内置 + 自定义）。
docs/releases/2.3.0.md:44:- `super-dev experts show <name>` — 查看专家定义。
docs/releases/2.3.0.md:46:- 用户可通过 `.super-dev/experts/*.md` 自定义专家。
docs/releases/2.3.0.md:51:- `super-dev hooks list` — 列出已配置的 hooks。
docs/releases/2.3.0.md:52:- `super-dev hooks test <event>` — 测试 hook 执行。
docs/releases/2.3.0.md:54:- 在 `super-dev.yaml` 中通过 YAML 配置，支持 Shell 和 Python 执行器。
docs/releases/2.3.0.md:116:- `super-dev status` 在空项目上显示"未开始"而非 failed。
docs/releases/2.3.0.md:117:- `super-dev setup claude-code` 顶层别名。
docs/releases/2.3.0.md:118:- `super-dev init` 自动检测并安装到宿主。
docs/releases/2.3.0.md:132:- **Pipeline 状态文件**: 每个阶段自动写入 `.super-dev/pipeline-state.json`，宿主可读取了解当前进度。
docs/releases/2.3.0.md:133:- **Pipeline 成本追踪**: 每阶段耗时/文件数自动记录到 `.super-dev/metrics/pipeline-cost.json`。
docs/releases/2.3.0.md:147:- 新模块 `super_dev/rules/` — 支持 `.super-dev/rules/*.md` 条件规则。
docs/releases/2.3.0.md:155:- **项目模板**: `super-dev init --template ecommerce/saas/dashboard/mobile/api/blog/miniapp`。
docs/releases/2.3.0.md:157:- **Shell 补全**: `super-dev completion bash/zsh/fish`。
docs/releases/2.3.0.md:159:- **`super-dev feedback`**: 快速打开 GitHub Issues 反馈。
docs/releases/2.3.0.md:160:- **`super-dev migrate`**: 2.2.0 → 2.3.0 一键迁移。
docs/releases/2.3.0.md:170:- `super-dev` 无参数时显示欢迎信息而非内部状态。
docs/releases/2.3.0.md:171:- `super-dev status` 在初始化后显示"已初始化，等待开始"。
docs/releases/2.3.0.md:172:- `super-dev setup claude-code` 顶层别名。
docs/releases/2.3.0.md:173:- `super-dev init` 无参数使用当前目录名。
docs/releases/2.3.0.md:185:- 仓库地址修正为 `shangyankeji/super-dev`。
docs/releases/2.3.0.md:190:- `super-dev.yaml` 中 version 字段默认值变更为 2.3.0。
docs/releases/2.3.0.md:191:- 配置迁移：运行 `super-dev detect --auto` 以更新宿主集成配置。
docs/releases/2.3.0.md:202:- `python3 -m compileall super_dev`：通过
docs/releases/2.3.0.md:206:- `super_dev-2.3.0-py3-none-any.whl`
docs/releases/2.3.0.md:207:- `super_dev-2.3.0.tar.gz`
docs/releases/2.3.1.md:1:# Super Dev v2.3.1
docs/releases/2.3.1.md:8:- Codex App/Desktop、Codex CLI、自然语言回退入口现在统一进入同一条 Super Dev 完整流程。
docs/releases/2.3.1.md:17:- 基础主面：项目 `AGENTS.md`、项目 `.agents/skills/super-dev`、`CODEX_HOME/AGENTS.md`、用户级 `~/.agents/skills/super-dev`
docs/releases/2.3.1.md:18:- 增强面：repo plugin marketplace 与 `plugins/super-dev-codex/.codex-plugin/plugin.json`
docs/releases/2.3.1.md:20:  - Codex App/Desktop：`/super-dev`
docs/releases/2.3.1.md:21:  - Codex CLI：`$super-dev`
docs/releases/2.3.1.md:22:  - 回退入口：`super-dev: 你的需求`
docs/releases/2.3.1.md:28:  - App/Desktop 用 `/super-dev`
docs/releases/2.3.1.md:29:  - CLI 用 `$super-dev`
docs/releases/2.3.1.md:31:- Onboard 完成页删除了过期的 `/super-dev init` 提示，改成基于当前宿主入口模型的真实指导。
docs/releases/2.3.1.md:41:- `super_dev-2.3.1-py3-none-any.whl`
docs/releases/2.3.1.md:42:- `super_dev-2.3.1.tar.gz`
docs/releases/2.3.2.md:1:# Super Dev v2.3.2
docs/releases/2.3.2.md:31:- `.super-dev/SESSION_BRIEF.md` 新增 `## 现实场景怎么做`，不再只给抽象状态。
docs/releases/2.3.2.md:65:- `super_dev-2.3.2-py3-none-any.whl`
docs/releases/2.3.2.md:66:- `super_dev-2.3.2.tar.gz`
docs/releases/2.3.3.md:9:- **Claude Code 不再安装 `super-dev-core` 别名**：之前 Claude Code 同时安装 `super-dev` 和 `super-dev-core` 两个技能，导致用户困惑、模型收到矛盾指令不按流水线操作。现在统一为 `super-dev` 单一入口。升级后自动清理旧版残留。
docs/releases/2.3.3.md:13:- **`super-dev update` 升级后自动迁移**：pip/uv 升级完成后自动调用新版 `super-dev migrate`，一步完成升级+迁移。
docs/releases/2.3.3.md:14:- **`super-dev` 无参数自动迁移旧版**：检测到项目配置版本低于当前 CLI 版本时自动迁移，用户无需手动操作。
docs/releases/2.3.3.md:15:- **`super-dev migrate` 全宿主迁移**：重写为全宿主迁移引擎，自动检测所有已接入宿主并重建配置/Skill/slash/协议到最新版。
docs/releases/2.3.3.md:20:- **Roo Code**：IntegrationTarget 补齐 `.roo/commands/super-dev.md`
docs/releases/2.3.3.md:21:- **OpenCode**：IntegrationTarget 补齐 `.opencode/commands/super-dev.md`
docs/releases/2.3.3.md:22:- **Kilo Code**：补齐项目级 `.kilocode/skills/super-dev-core/SKILL.md` 和用户级 Skill surface
docs/releases/2.3.3.md:28:- **SkillFrontmatter 默认 name**：从 `"super-dev-core"` 改为 `"super-dev"`
docs/releases/2.3.3.md:29:- **所有 `skill_name="super-dev-core"` 硬编码**：全部改为 target-aware 或统一为 `"super-dev"`
docs/releases/2.3.3.md:30:- **`install.sh` Skill 提示**：去除 `super-dev-core` 名称
docs/releases/2.3.3.md:31:- **版本提示**：统一为 `super-dev update`，不再要求手动重装
docs/releases/2.3.4.md:9:- 感谢 **staruhub** 提交并推动合入 [PR #10](https://github.com/shangyankeji/super-dev/pull/10)，本次版本的核心能力来自这次贡献。
docs/releases/2.3.7.md:9:- `super-dev onboard --host workbuddy` 自动安装 Skill 到 `~/.workbuddy/skills/super-dev/` 和 `~/.workbuddy/skills/super-dev-seeai/`
docs/releases/2.3.7.md:13:- `super-dev-seeai` 已存在时静默跳过，不需要 `--force`
docs/releases/2.3.7.md:16:### 全局清理 super-dev-core 残留
docs/releases/2.3.7.md:17:- `cleanup_all_legacy()` 扫描所有 `~/.**/skills/super-dev-core` 目录
docs/releases/2.3.7.md:19:- 每次运行 `super-dev` 时自动执行
docs/releases/2.3.7.md:24:- README 媒体路径指向 `super-dev-website/public/`
docs/releases/2.3.7.md:30:uv tool install --upgrade super-dev
docs/releases/2.3.7.md:32:super-dev update
docs/releases/2.3.7.md:36:- 清理旧版本残留（`__editable__.super_dev-*.pth`、`super_dev-*.dist-info`）
docs/releases/2.3.7.md:37:- 清理所有宿主下的 `super-dev-core` 目录
docs/releases/2.4.0.md:1:# Super Dev v2.4.0
docs/releases/2.4.0.md:9:目标不是继续堆内部治理能力，而是把 `Super Dev` 拉回一个更清晰、更强、更可发布的商业产品形态：
docs/releases/2.4.0.md:22:- `Super Dev` 负责图纸、节奏、审美、门禁、验收与交付标准
docs/releases/2.4.0.md:23:- `Super Dev` 不做模型平台，也不把“本地生成代码”当主卖点
docs/releases/2.4.0.md:32:  - `super-dev`
docs/releases/2.4.0.md:33:  - `super-dev update`
docs/releases/2.4.0.md:34:  - `super-dev uninstall`
docs/releases/2.4.0.md:36:  - `/super-dev <goal>`
docs/releases/2.4.0.md:37:  - `/super-dev-work <mode> <goal>`
docs/releases/2.4.0.md:38:  - `/super-dev-run <stage|resume|status|next>`
docs/releases/2.4.0.md:39:  - `/super-dev-review <target> <action>`
docs/releases/2.4.0.md:40:  - `/super-dev-seeai <goal>`
docs/releases/2.4.0.md:42:- `super-dev-core` 从现行代码、模板、技能、测试合同中清退，当前产品名统一只保留 `super-dev`。
docs/releases/2.4.0.md:94:- 首页 / Quick Start / 安装说明改成明确的 `uv tool install super-dev` 主口径。
docs/releases/2.4.0.md:114:- `super-dev uninstall` 现在支持：
docs/releases/2.4.0.md:115:  - `super-dev uninstall --dry-run`
docs/releases/2.4.0.md:116:  - `super-dev uninstall --dry-run --json`
docs/releases/2.4.0.md:181:- `super-dev-seeai` 的项目级补充面和用户级补充面都进入正式接入闭环。
docs/releases/2.4.0.md:205:> full-repo `mypy super_dev` 仍保留为 advisory 类型债审计项，不再作为当前 release blocker。
docs/releases/2.4.0.md:251:  - `super-dev`
docs/releases/2.4.0.md:252:  - `super-dev update`
docs/releases/2.4.0.md:253:  - `super-dev uninstall`
docs/releases/2.4.0.md:254:- 默认安装方式就是 `uv tool install super-dev`。
docs/releases/2.5.0.md:1:# Super Dev 2.5.0
docs/releases/2.5.0.md:3:发布日期：2026-09-07。发布仓库：mixyoung/super-dev；这是本 fork 的 GitHub 发行版，不是原作者的 PyPI 发布。
docs/releases/2.5.0.md:7:Super Dev 仍是宿主内的开发治理与知识工具。宿主负责模型、编辑和执行；标准九阶段、文档/预览确认、SEEAI 差异与原质量阈值保持。没有把它改造成 UpstreamKnowledge 式独立专用程序。
docs/releases/2.5.0.md:24:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.5.0" super-dev
docs/releases/2.5.0.md:25:super-dev --version
docs/releases/2.5.0.md:28:也可下载本 Release 的 wheel，用 `uv tool install --force ./super_dev-2.5.0-py3-none-any.whl` 安装。安装后照旧运行 `super-dev` 进行项目级接入，再回宿主使用对应 Skill。
docs/releases/2.5.0.md:30:不要运行 `pip install super-dev==2.5.0` 来获取此 fork：没有上传 PyPI。原 `super-dev update` 保留其更新来源逻辑，后续更新此 fork 时请明确指定新的 GitHub 标签或 wheel。
docs/releases/2.5.1.md:1:# Super Dev 2.5.1
docs/releases/2.5.1.md:30:本次发行创建 `v2.5.1` 标签，并在 `mixyoung/super-dev` GitHub Release 发布 wheel、sdist 与 `SHA256SUMS.txt`。不上传 PyPI，不执行部署；`released` 仅指本 fork 的 GitHub Release，不推导为已部署或已运营。
docs/releases/2.5.1.md:33:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.5.1" super-dev
docs/releases/2.6.0.md:1:# Super Dev 2.6.0
docs/releases/2.6.0.md:3:> 状态：已于 2026-09-18 通过 [`mixyoung/super-dev` GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.6.0) 正式发布；未上传 PyPI。
docs/releases/2.6.0.md:7:2.6.0 是可靠性收敛版本，不扩建新的 Agent 平台能力。目标是让 Super Dev 始终准确回答：当前工作项是什么、做到哪一步、针对哪版代码、哪些验证仍有效，以及是否真正发布。
docs/releases/2.6.0.md:31:- Release：`Super Dev 2.6.0`，非草稿、非预发布；
docs/releases/2.6.0.md:33:  - `super_dev-2.6.0-py3-none-any.whl`：`387012c4714c2f2673088c3cdd13b26912e6aa5dd6eab0ea6e5ab3bb142232ba`；
docs/releases/2.6.0.md:34:  - `super_dev-2.6.0.tar.gz`：`be23f818562601e3206e39c2715a73cdecfc255b22cd09c3abbf2a377ca4a822`；
docs/releases/2.6.0.md:42:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.6.0" super-dev
docs/releases/2.6.0.md:45:安装后重新打开终端并执行 `super-dev --version`，应显示 `super-dev 2.6.0`。
docs/releases/2.7.0.md:1:# Super Dev 2.7.0
docs/releases/2.7.0.md:3:> **状态：已发布（2026-12-01）。** [GitHub Release：v2.7.0](https://github.com/mixyoung/super-dev/releases/tag/v2.7.0) 已公开并设为最新稳定版本，标签绑定提交 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`。发布不代表已部署或完成 DSH 实机验收。
docs/releases/2.7.0.md:7:2.7.0 是宿主内治理、Web/UI 证据与开发验证的增量版本。宿主继续负责模型与实际执行，Super Dev 负责既有流程、确认门、确定性检查和审计材料；不增加独立模型入口或第二套主开发生命周期。
docs/releases/2.7.0.md:51:安装或升级可使用已发布的 [2.7.0 wheel](https://github.com/mixyoung/super-dev/releases/download/v2.7.0/super_dev-2.7.0-py3-none-any.whl)，或核验过的本 fork `v2.7.0` 标签。现有 2.6.0 Release 保持不变，不用新构建替换其附件。
docs/releases/2.7.0.md:54:uv tool install --force --from "https://github.com/mixyoung/super-dev/releases/download/v2.7.0/super_dev-2.7.0-py3-none-any.whl" super-dev
docs/releases/2.7.0.md:57:2.5.1 / 2.6.0 用户也可先运行 `super-dev update --check`，再运行 `super-dev update`；2.5.0 或更早版本需直接安装本 fork 的正式制品。默认只刷新已有、未自定义的项目接入面，用户级刷新仍须显式选择。详见[安装方式](../INSTALL_OPTIONS.md)与[更新边界](../FORK_UPDATES.md)。
docs/releases/2.7.0.md:61:本次按[发布作战手册](../RELEASE_RUNBOOK.md)收齐适用的发布准备结果。发布提交为 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`，其 Git 文件树与通过验证的 `04b1d6762cd8d9152b13676fd463f0e2a1cb45ca` 完全一致。公开依据见[合并请求 35](https://github.com/mixyoung/super-dev/pull/35)及[持续集成结果](https://github.com/mixyoung/super-dev/actions/runs/46522711786)。
docs/releases/2.7.0.md:82:| `super_dev-2.7.0-py3-none-any.whl` | `ac454645e384939ea9cc9135039af3932d9a7e9a12559e01702bad5a7329031a` |
docs/releases/2.7.0.md:83:| `super_dev-2.7.0.tar.gz` | `b31224958c83860f57fc1d442225aa280bb8e71ef2057089715b34ecabce757f` |
docs/releases/2.7.1.md:1:# Super Dev 2.7.1
docs/releases/2.7.1.md:3:> **状态：已发布（2026-12-06）。** [GitHub Release：v2.7.1](https://github.com/mixyoung/super-dev/releases/tag/v2.7.1) 已公开，annotated tag 与 Release 均绑定合并提交 `d5eeceee6b9a9a61d3c82525afd7d790358479ce`。发布不代表已完成部署或全部 DSH 交互复核。
docs/releases/2.7.1.md:7:2.7.1 是安全补丁版本：跟进本机最新 DSH 宿主的真实不兼容点，并关闭只读 Git 身份快照中的 textconv 与 fsmonitor 命令执行路径。宿主继续负责模型、工具与实际执行，Super Dev 保持既有工作项、确认门和证据边界，不增加新流程或独立模型入口。
docs/releases/2.7.1.md:34:- Python 支持范围保持 `>=3.10`，Super Dev 主要流程和宿主入口不变。
docs/releases/2.7.1.md:39:uv tool install --force --from "https://github.com/mixyoung/super-dev/releases/download/v2.7.1/super_dev-2.7.1-py3-none-any.whl" super-dev
docs/releases/2.7.1.md:44:- [PR #37](https://github.com/mixyoung/super-dev/pull/37) 的 14 项检查全部通过；合并后 origin/main 与已评审 `afcc441` 的树一致。
docs/releases/2.7.1.md:48:- 在合并提交上重新构建并绑定 wheel/sdist；隔离 venv 安装和 CLI 启动输出 `super-dev 2.7.1`。
docs/releases/2.7.1.md:50:- DSH 六点实机证据、状态边界及后续遮挡场景见 `.super-dev/changes/super-dev-dsh-desktop/adoption.md`。交互补复核与 computer-use 授权仍标为受阻，不据此宣称额外桌面能力通过。
docs/releases/2.7.1.md:57:| `super_dev-2.7.1-py3-none-any.whl` | `455e5a1c133ddff4e479991cd632785653a012b7034ac5e3858570a25f3497e7` |
docs/releases/2.7.1.md:58:| `super_dev-2.7.1.tar.gz` | `e900c12bfa31e4da3d85c2cd8739117a0661aeb72c0a6a28aefeacda7bda6109` |
docs/releases/2.7.2.md:1:# Super Dev 2.7.2
docs/releases/2.7.2.md:3:> **状态：已发布。** 2026-12-09 通过 [`mixyoung/super-dev` GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2) 正式发布；未上传 PyPI。标签、附件和摘要见文末“发布状态与制品”。
docs/releases/2.7.2.md:14:- Codex 的真实主入口为 `/super-dev`，Codex CLI 为 `$super-dev`；回退入口保留在既有入口变体中，不再混淆桌面端与 CLI。
docs/releases/2.7.2.md:17:- `super-dev web` 的端口顺序改为显式 `--port`、`SUPER_DEV_API_PORT`、默认值 7890。
docs/releases/2.7.2.md:37:uv tool install --force --from "https://github.com/mixyoung/super-dev/releases/download/v2.7.2/super_dev-2.7.2-py3-none-any.whl" super-dev
docs/releases/2.7.2.md:44:- 基线预检只用于验证隔离用户目录环境可用，不是 2.7.2 发布证据。版本提交、发布 PR 和合并后 main 的实际检查分别记录在 `.super-dev/changes/normalization-checks-2026-12-07/adoption.md`。
docs/releases/2.7.2.md:55:- Release：[`Super Dev 2.7.2`](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)，非草稿、非预发布；
docs/releases/2.7.2.md:60:| `super_dev-2.7.2-py3-none-any.whl` | `49b4a5a203e0cd41cd8f14c3405fe9d40e32e7d3847c91ab5722a29bf108c1e3` |
docs/releases/2.7.2.md:61:| `super_dev-2.7.2.tar.gz` | `8227e34480deb87516516eb677ba87990352919077b2d28a5404b2e2aca86df0` |
docs/releases/2.7.2.md:65:四个附件下载地址、Release 页面和标签页面均实测 HTTP 200；下载件与本地制品逐字节一致。发布后已用该 Release 的 wheel 在隔离临时工具目录执行实际安装，`super-dev --version` 输出 `super-dev 2.7.2`。发布不等于部署或全面验证。
docs/releases/3.0.0.md:45:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
fundev-website/components/layout/Footer.tsx:36:          { label: 'README', href: 'https://github.com/mixyoung/super-dev#readme', external: true },
fundev-website/components/layout/Footer.tsx:37:          { label: '发布', href: 'https://github.com/mixyoung/super-dev/releases', external: true },
fundev-website/components/layout/Footer.tsx:43:          { label: 'GitHub', href: 'https://github.com/mixyoung/super-dev', external: true },
fundev-website/components/layout/Footer.tsx:44:          { label: 'Issues', href: 'https://github.com/mixyoung/super-dev/issues', external: true },
fundev-website/components/layout/Footer.tsx:45:          { label: 'MIT 许可证', href: 'https://github.com/mixyoung/super-dev/blob/main/LICENSE', external: true },
fundev-website/components/layout/Footer.tsx:52:          { label: '贡献指南', href: 'https://github.com/mixyoung/super-dev/blob/main/CONTRIBUTING.md', external: true },
fundev-website/components/layout/Footer.tsx:76:          { label: 'README', href: 'https://github.com/mixyoung/super-dev#readme', external: true },
fundev-website/components/layout/Footer.tsx:77:          { label: 'Releases', href: 'https://github.com/mixyoung/super-dev/releases', external: true },
fundev-website/components/layout/Footer.tsx:83:          { label: 'GitHub', href: 'https://github.com/mixyoung/super-dev', external: true },
fundev-website/components/layout/Footer.tsx:84:          { label: 'Issues', href: 'https://github.com/mixyoung/super-dev/issues', external: true },
fundev-website/components/layout/Footer.tsx:85:          { label: 'MIT License', href: 'https://github.com/mixyoung/super-dev/blob/main/LICENSE', external: true },
fundev-website/components/layout/Footer.tsx:92:          { label: 'Contributing', href: 'https://github.com/mixyoung/super-dev/blob/main/CONTRIBUTING.md', external: true },
fundev-website/components/layout/Footer.tsx:124:              href="https://github.com/mixyoung/super-dev"
fundev-website/components/layout/Footer.tsx:172:              href="https://github.com/mixyoung/super-dev"
fundev-website/components/pages/ChangelogPageContent.tsx:83:        '公开产品面正式收回宿主优先模型：终端只保留 super-dev / super-dev update / super-dev uninstall，真正的 baseline、research、三文档、确认门、Spec、实现与交付都回到宿主里完成',
fundev-website/components/pages/ChangelogPageContent.tsx:88:        'super-dev-core 从现行代码、模板、技能和测试合同中清退，统一只保留 super-dev 产品名；总则默认优先写入当前项目，不再落到系统级 AGENTS.md',
fundev-website/components/pages/ChangelogPageContent.tsx:96:            '终端公开面收口到 super-dev / update / uninstall，真实开发主路径全部回宿主。',
fundev-website/components/pages/ChangelogPageContent.tsx:98:            '普通用户第一层只记住 /super-dev、/super-dev-seeai、继续当前流程、现在下一步是什么。',
fundev-website/components/pages/ChangelogPageContent.tsx:130:            'super-dev-core、OpenClaw 现行支持面、旧别名和残留技能层被清退。',
fundev-website/components/pages/ChangelogPageContent.tsx:141:      '修复补充 Skill（super-dev-seeai）重复安装报错：已存在时静默跳过，不再 --force 才能安装',
fundev-website/components/pages/ChangelogPageContent.tsx:149:      'super-dev update 升级后自动刷新所有已安装的宿主 Skills',
fundev-website/components/pages/ChangelogPageContent.tsx:172:      '旧版本残留自动修复：super-dev 和 super-dev update 检测到残留的 pth/dist-info/实体目录后自动清理，不再需要手动操作',
fundev-website/components/pages/ChangelogPageContent.tsx:194:      'Claude Code 统一为 super-dev 单一技能入口，消除重复旧技能别名导致流水线不被遵循的问题',
fundev-website/components/pages/ChangelogPageContent.tsx:195:      'super-dev update 升级后自动迁移所有宿主配置，super-dev 无参数入口自动检测旧版并迁移',
fundev-website/components/pages/ChangelogPageContent.tsx:200:      '版本提示统一为 super-dev update，install.sh Skill 提示去除旧技能别名名称',
fundev-website/components/pages/ChangelogPageContent.tsx:212:      'Codex 深度适配升级为 AGENTS.md + Skills + repo plugin 双层模型，App/Desktop 与 CLI 统一进入同一条 Super Dev 流程',
fundev-website/components/pages/ChangelogPageContent.tsx:221:      'Agent Teams 协作支持：多位 Super Dev 专家可并行工作',
fundev-website/components/pages/ChangelogPageContent.tsx:225:      'Enforcement 系统：super-dev enforce install/validate/status',
fundev-website/components/pages/ChangelogPageContent.tsx:230:      '命令路由：所有命令在宿主内输入，终端只需 uv tool install + super-dev',
fundev-website/components/pages/ChangelogPageContent.tsx:236:      '工作流恢复链重构：新增 super-dev resume，裸跑 super-dev 自动进入恢复路由，SESSION_BRIEF.md 和 workflow-state.json 成为统一恢复真源',
fundev-website/components/pages/ChangelogPageContent.tsx:239:      '宿主发现深度增强：PATH 检测 + 常见安装路径 + Windows App Paths + Windows shim + 自定义路径覆盖 SUPER_DEV_HOST_PATH_<HOST>',
fundev-website/components/pages/ChangelogPageContent.tsx:257:      'Web API 认证：X-Super-Dev-Key 环境变量控制',
fundev-website/components/pages/ChangelogPageContent.tsx:269:    { version: '2.1.5', date: '2026-03-26', type: 'patch' as const, changes: ['修复 Windows 下 uv tool upgrade 文件锁定问题（自动重试 + 清晰提示）', '新增 super-dev clean 命令（清理历史产物，支持 --keep/--all/--dry-run）', '6 人 Agent 团队全项目深度审查，修复 37 个 bug（含 3 个 P0 崩溃、12 个 P1 逻辑错误）', '修复 proof-pack rehearsal 状态始终为 ready 的问题', '修复 Sequelize/Jenkins/TypeORM 生成代码的语法错误', '新增路径遍历安全防护（specs delete/change 操作）', '质量评分计算从整数截断改为四舍五入', '官网新增案例展示页（20+ 个真实项目）', '官网更新日志补全全部 18 个历史版本（1.0.0 ~ 2.1.5）'] },
fundev-website/components/pages/ChangelogPageContent.tsx:270:    { version: '2.1.3', date: '2026-03-25', type: 'patch' as const, changes: ['OpenClaw 插件升级至 13 个 Tool（新增 deploy/analyze/doctor）', 'SKILL.md 全面重写至 481 行，完整覆盖 9 阶段执行指令、2 门禁交互模板、3 返工协议、resume 恢复智能', '修复 init 必填参数 name 缺失、quality --threshold 不存在、deploy --platform 应为 --cicd、pipeline --frontend 选项集错误等致命 CLI 映射问题', '新增 4 篇参考文档（commands/pipeline-stages/expert-roles/gate-interactions，共 883 行）', '补全 spec propose/scaffold 完整参数、domain 枚举（auth/content/saas）、review status 枚举（pending_review）', 'Skill 已发布至 ClawHub，用户可通过 clawhub install super-dev 安装'] },
fundev-website/components/pages/ChangelogPageContent.tsx:271:    { version: '2.1.2', date: '2026-03-24', type: 'major' as const, changes: ['新增 OpenClaw 原生插件（@super-dev/openclaw-plugin），通过 Plugin SDK 注册 13 个专用 Tool', '宿主矩阵扩展至 20 个统一接入宿主 + 1 个 OpenClaw 手动插件宿主', '修复 50+ 个 bug：delete_spec 删错目录、Prisma nullable 反转、TypeORM 语法错误、CLI console 崩溃等', '新增 backend/src/app.js 入口文件和 frontend/src/App.tsx 根组件', '补全 3 个缺失的后端路由（core/experience/operation）', '修复 7 个后端 repository 的 ID 覆盖漏洞和生成策略', '修复 HSL 色彩算法、asyncio 弃用 API、SQLAlchemy 迁移语法等'] },
fundev-website/components/pages/ChangelogPageContent.tsx:272:    { version: '2.1.1', date: '2026-03-21', type: 'major' as const, changes: ['新增直接命令模式：super-dev "需求描述" 一行启动完整流水线', '新增 Expert Agent 专家智能体系统，根据项目领域自动激活领域专家', '新增阶段跳转指令 super-dev run <stage_number>，支持跳过已完成阶段直接推进', '质量门禁新增 A11y 无障碍检查（WCAG 2.1 AA），确保交付产物的可访问性', '升级流水线引擎，优化阶段间状态传递与恢复机制'] },
fundev-website/components/pages/ChangelogPageContent.tsx:273:    { version: '2.1.1', date: '2026-03-20', type: 'patch' as const, changes: ['对外主推宿主矩阵收敛到 16 个热门宿主，减少实验宿主带来的不稳定预期', '新增显式 Bugfix Mode（super-dev fix），修复缺陷时走轻量补丁路径', '新增 Repo Map、Feature Checklist、Impact、Regression Guard、Dependency Graph，形成完整代码库理解与范围覆盖审计链路', '新增 Host Validation Center 能力：宿主前置条件诊断、运行时验收状态和交付就绪摘要', '新增 integrate harden、spec scaffold / quality、run --status / --phase / --jump / --confirm 等流程控制指令', '新增可直接输入的流程控制捷径：super-dev status、super-dev run research/prd/architecture/uiux/frontend/backend/quality、super-dev jump <stage>、super-dev confirm <phase>', '升级 Proof Pack 与 Release Readiness，加入 Scope Coverage，明确区分流程完成与范围完成'] },
fundev-website/components/pages/ChangelogPageContent.tsx:274:    { version: '2.1.0', date: '2026-03-21', type: 'major' as const, changes: ['10 专家 Agent 系统：PM/ARCHITECT/UI/UX/SECURITY/CODE/DBA/QA/DEVOPS/RCA，每位专家含完整画像、思维框架与质量标准', '20 宿主完美适配：新增 Copilot CLI/Kilo Code/Cline/Roo Code，修正 Cursor .mdc/Windsurf rules/Kiro steering 格式', '119 种配色方案（含暗色模式自动生成）+ 39 个组件库 + 17 种字体预设', '新增直接命令模式 super-dev "需求" 和阶段跳转 super-dev run 1-9'] },
fundev-website/components/pages/ChangelogPageContent.tsx:277:    { version: '2.0.10', date: '2026-03-11', type: 'patch' as const, changes: ['新增显式 bootstrap 初始化产物（.super-dev/WORKFLOW.md 与 output/*-bootstrap.md）', '新增宿主运行时真人验收命令 integrate validate 与状态记录', '新增 release proof-pack 交付证据包，并在 Web 管理台展示完整度、阻塞项与关键证据', '修复 analyzer 将 .venv / site-packages 误纳入项目分析的问题', '恢复 bugfix 轻量路径、澄清问题与默认时序图输出'] },
fundev-website/components/pages/ChangelogPageContent.tsx:366:        'The public product surface is now fully host-first: the terminal keeps only super-dev / super-dev update / super-dev uninstall, while baseline, research, the three core docs, approval gates, spec, implementation, and delivery all happen inside the host',
fundev-website/components/pages/ChangelogPageContent.tsx:371:        'super-dev-core was purged from current code, templates, skills, and active test contracts. The product name is now consistently super-dev, and rules default to project-level surfaces instead of silently writing into system-level AGENTS.md',
fundev-website/components/pages/ChangelogPageContent.tsx:381:            'The first-layer user path now centers on /super-dev, /super-dev-seeai, continue current workflow, and what next.',
fundev-website/components/pages/ChangelogPageContent.tsx:413:            'super-dev-core, OpenClaw current support, and old skill aliases were removed from the active product surface.',
fundev-website/components/pages/ChangelogPageContent.tsx:424:      'Fixed supplemental skill (super-dev-seeai) install collision: silently skip if exists, no --force required',
fundev-website/components/pages/ChangelogPageContent.tsx:432:      'super-dev update now auto-refreshes all installed host Skills after upgrade',
fundev-website/components/pages/ChangelogPageContent.tsx:455:      'Auto-fix stale installations: super-dev and super-dev update automatically clean leftover pth/dist-info/package dirs',
fundev-website/components/pages/ChangelogPageContent.tsx:475:      'Claude Code unified to a single super-dev skill entry, eliminating duplicate legacy skill aliases that caused pipeline non-compliance',
fundev-website/components/pages/ChangelogPageContent.tsx:476:      'super-dev update now auto-migrates all host configs after upgrade; super-dev (no args) auto-detects and migrates outdated projects',
fundev-website/components/pages/ChangelogPageContent.tsx:481:      'Version hint unified to super-dev update; install.sh skill prompt removed legacy alias naming',
fundev-website/components/pages/ChangelogPageContent.tsx:493:      'Codex deep adaptation upgraded to the official AGENTS.md + Skills + repo plugin dual-layer model, with App/Desktop and CLI converging into one Super Dev flow',
fundev-website/components/pages/ChangelogPageContent.tsx:506:      'Enforcement system: super-dev enforce install/validate/status',
fundev-website/components/pages/ChangelogPageContent.tsx:511:      'Command routing: all commands via /super-dev in host, terminal only for uv tool install + super-dev',
fundev-website/components/pages/ChangelogPageContent.tsx:517:      'Workflow recovery chain: new super-dev resume, bare super-dev auto-enters recovery route, SESSION_BRIEF.md as unified recovery source',
fundev-website/components/pages/ChangelogPageContent.tsx:520:      'Deep host discovery: PATH + common install paths + Windows App Paths + Windows shim + custom SUPER_DEV_HOST_PATH_<HOST>',
fundev-website/components/pages/ChangelogPageContent.tsx:538:      'Web API Authentication: X-Super-Dev-Key env var control',
fundev-website/components/pages/ChangelogPageContent.tsx:546:    { version: '2.1.5', date: '2026-03-26', type: 'patch' as const, changes: ['Fixed Windows uv tool upgrade file lock issue (auto-retry + clear guidance)', 'Added super-dev clean command (clean historical artifacts with --keep/--all/--dry-run)', '6-agent team deep audit: fixed 37 bugs (3 P0 crashes, 12 P1 logic errors)', 'Fixed proof-pack rehearsal status always showing ready', 'Fixed Sequelize/Jenkins/TypeORM generated code syntax errors', 'Added path traversal security protection for specs delete/change operations', 'Quality scoring changed from integer truncation to rounding', 'Added showcase page with 20+ real project cases', 'Changelog now includes all 18 historical versions (1.0.0 ~ 2.1.5)'] },
fundev-website/components/pages/ChangelogPageContent.tsx:547:    { version: '2.1.3', date: '2026-03-25', type: 'patch' as const, changes: ['OpenClaw plugin upgraded to 13 Tools (added deploy/analyze/doctor)', 'SKILL.md fully rewritten to 481 lines covering 9-stage execution instructions, 2 gate interaction templates, 3 rework protocols, and resume intelligence', 'Fixed critical CLI mapping bugs: init missing required name arg, quality --threshold nonexistent, deploy --platform should be --cicd, pipeline --frontend choices incorrect', 'Added 4 reference documents (commands/pipeline-stages/expert-roles/gate-interactions, 883 lines total)', 'Completed spec propose/scaffold params, domain enum (auth/content/saas), review status enum (pending_review)', 'Skill published to ClawHub, users can install via clawhub install super-dev'] },
fundev-website/components/pages/ChangelogPageContent.tsx:548:    { version: '2.1.2', date: '2026-03-24', type: 'major' as const, changes: ['Added OpenClaw native plugin (@super-dev/openclaw-plugin) with 13 registered tools via Plugin SDK', 'Expanded the host matrix to 20 unified integration hosts plus the separate OpenClaw plugin host', 'Fixed 50+ bugs: delete_spec wrong directory, Prisma nullable inverted, TypeORM syntax error, CLI console crash, etc.', 'Added missing backend/src/app.js entry and frontend/src/App.tsx root component', 'Added 3 missing backend routes (core/experience/operation)', 'Fixed ID override vulnerability and generation strategy in 7 backend repositories', 'Fixed HSL color algorithm, asyncio deprecated API, SQLAlchemy migration syntax, and more'] },
fundev-website/components/pages/ChangelogPageContent.tsx:549:    { version: '2.1.1', date: '2026-03-21', type: 'major' as const, changes: ['Added direct command mode: super-dev "requirement" launches the full pipeline in one line', 'Added Expert Agent system that auto-activates domain specialists based on project context', 'Added stage jump command super-dev run <stage_number> to skip completed stages and advance directly', 'Quality gate now includes A11y accessibility checks (WCAG 2.1 AA) to ensure deliverable accessibility', 'Upgraded pipeline engine with improved inter-stage state transfer and recovery'] },
fundev-website/components/pages/ChangelogPageContent.tsx:550:    { version: '2.1.1', date: '2026-03-20', type: 'patch' as const, changes: ['Focused the public host matrix on 16 primary hosts instead of advertising unstable lab adapters', 'Added explicit Bugfix Mode through super-dev fix so defect work follows a lightweight patch path', 'Added Repo Map, Feature Checklist, Impact, Regression Guard, and Dependency Graph as a complete codebase-intelligence and scope-audit chain', 'Added Host Validation Center capabilities for host prerequisites, runtime acceptance state, and delivery readiness summaries', 'Added workflow-control commands including integrate harden, spec scaffold / quality, and run --status / --phase / --jump / --confirm', 'Added direct workflow shortcuts: super-dev status, super-dev run research/prd/architecture/uiux/frontend/backend/quality, super-dev jump <stage>, and super-dev confirm <phase>', 'Upgraded Proof Pack and Release Readiness with Scope Coverage so pipeline completion is distinct from full scope completion'] },
fundev-website/components/pages/ChangelogPageContent.tsx:551:    { version: '2.1.0', date: '2026-03-21', type: 'major' as const, changes: ['10 Expert Agent system: PM/ARCHITECT/UI/UX/SECURITY/CODE/DBA/QA/DEVOPS/RCA with full profiles, thinking frameworks, and quality standards', '20 host adapters: added Copilot CLI/Kilo Code/Cline/Roo Code, fixed Cursor .mdc/Windsurf rules/Kiro steering formats', '119 color schemes (with dark mode auto-generation) + 39 component libraries + 17 font presets', 'Added direct command mode super-dev "requirement" and stage jump super-dev run 1-9'] },
fundev-website/components/pages/ChangelogPageContent.tsx:554:    { version: '2.0.10', date: '2026-03-11', type: 'patch' as const, changes: ['Added explicit bootstrap artifacts (.super-dev/WORKFLOW.md and output/*-bootstrap.md)', 'Added integrate validate for host runtime acceptance with persisted status', 'Added release proof-pack and surfaced completion, blockers, and key artifacts in the Web console', 'Fixed analyzer scope so .venv / site-packages are excluded from project analysis', 'Restored lightweight bugfix flow, clarification prompts, and default sequence diagrams'] },
fundev-website/components/pages/ChangelogPageContent.tsx:600:            <p className="text-text-muted mb-12">{copy.body}{' '}<a href="https://github.com/mixyoung/super-dev/blob/main/CHANGELOG.md" target="_blank" rel="noopener noreferrer" className="text-accent-blue hover:text-accent-blue-hover transition-colors">{copy.link}</a></p>
fundev-website/components/pages/DocsPageContent.tsx:125:    'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev\n\n# 打开安装引导\nfundev\n\n# Droid CLI / Claude Code / Codex 等宿主都在安装器中统一接入\n\n# 终端公开维护入口\nfundev update\nfundev uninstall',
fundev-website/components/pages/DocsPageContent.tsx:300:      code: 'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev\n\nfundev          # 进入宿主安装引导\nfundev update   # 更新到最新版\nfundev uninstall # 清理宿主注入面',
fundev-website/components/pages/DocsPageContent.tsx:370:    'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev\n\n# open the installer\nfundev\n\n# Droid CLI / Claude Code / Codex and other hosts are onboarded from the same installer\n\n# public terminal maintenance entrypoints\nfundev update\nfundev uninstall',
fundev-website/components/pages/DocsPageContent.tsx:545:      code: 'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev\n\nfundev           # open the host installer\nfundev update    # update to the latest version\nfundev uninstall # remove injected host surfaces',
fundev-website/components/pages/DocsPageContent.tsx:668:                <CopyCommand command='uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev' className="w-full" />
fundev-website/components/pages/DocsPageContent.tsx:671:                    code={`uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev\n\nfundev\nfundev update\nfundev uninstall`}
fundev-website/components/pages/ShowcasePageContent.tsx:183:              {'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev'}
fundev-website/components/sections/BottomCta.tsx:10:      '1. uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev',
fundev-website/components/sections/BottomCta.tsx:21:      '1. uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev',
fundev-website/components/sections/BottomCta.tsx:51:          <CopyCommand command='uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev' className="sm:w-auto" />
fundev-website/components/sections/BottomCta.tsx:57:          href="https://github.com/mixyoung/super-dev"
fundev-website/components/sections/CodeDemoSection.tsx:19:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
fundev-website/components/sections/CodeDemoSection.tsx:75:uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
fundev-website/components/sections/HeroSection.tsx:83:            <CopyCommand command='uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev' className="sm:w-auto" />
fundev-website/lib/constants.ts:91:    { type: 'input', text: 'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev' },
fundev-website/lib/constants.ts:114:    { type: 'input', text: 'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev' },
fundev-website/lib/github.ts:1:export const GITHUB_REPO_URL = 'https://github.com/mixyoung/super-dev';
fundev-website/lib/github.ts:2:export const GITHUB_API_REPO_URL = 'https://api.github.com/repos/mixyoung/super-dev';
fundev-website/lib/site-locale.ts:4:// 项目路径 /super-dev。若未来重新启用自定义域名（CNAME/CUSTOM_DOMAIN），需同步调整此处。
fundev-website/lib/site-locale.ts:6:export const SITE_BASE_PATH = isDevRuntime ? '' : '/super-dev';
fundev-website/lib/site-locale.ts:7:export const SITE_URL = 'https://mixyoung.github.io/super-dev/';
fundev-website/next.config.mjs:15:const repoName = 'super-dev';
fundev/cli_governance_mixin.py:655:        url = "https://github.com/mixyoung/super-dev/issues"
fundev/integrations/manager_content_mixin.py:561:                "url": "https://github.com/mixyoung/super-dev",
fundev/integrations/manager_content_mixin.py:563:            "homepage": "https://github.com/mixyoung/super-dev",
fundev/integrations/manager_content_mixin.py:564:            "repository": "https://github.com/mixyoung/super-dev",
fundev/integrations/manager_content_mixin.py:575:                "websiteURL": "https://github.com/mixyoung/super-dev",
fundev/integrations/manager_content_mixin.py:576:                "privacyPolicyURL": "https://github.com/mixyoung/super-dev/blob/main/README_EN.md",
fundev/integrations/manager_content_mixin.py:577:                "termsOfServiceURL": "https://github.com/mixyoung/super-dev/blob/main/README_EN.md",
fundev/integrations/manager_content_mixin.py:640:            "homepage": "https://github.com/mixyoung/super-dev",
fundev/integrations/manager_content_mixin.py:641:            "repository": "https://github.com/mixyoung/super-dev",
fundev/release_channel.py:20:REPOSITORY = "mixyoung/super-dev"
fundev/release_readiness.py:876:                    r'mixyoung/super-dev\.git@v\d+\.\d+\.\d+" fundev$',
install.sh:446:  error "3.0.0 待发布；正式发布后安装: uv tool install --force --from \"git+https://github.com/mixyoung/super-dev.git@v3.0.0\" fundev"
k8s/ingress.yaml:13:    - super-dev.example.com
k8s/ingress.yaml:16:  - host: super-dev.example.com
plugins/fundev-claude/.claude-plugin/plugin.json:9:  "homepage": "https://github.com/shangyankeji/super-dev",
plugins/fundev-claude/.claude-plugin/plugin.json:10:  "repository": "https://github.com/shangyankeji/super-dev",
plugins/fundev-codex/.codex-plugin/plugin.json:8:    "url": "https://github.com/shangyankeji/super-dev"
plugins/fundev-codex/.codex-plugin/plugin.json:10:  "homepage": "https://github.com/shangyankeji/super-dev",
plugins/fundev-codex/.codex-plugin/plugin.json:11:  "repository": "https://github.com/shangyankeji/super-dev",
plugins/fundev-codex/.codex-plugin/plugin.json:22:    "websiteURL": "https://github.com/shangyankeji/super-dev",
plugins/fundev-codex/.codex-plugin/plugin.json:23:    "privacyPolicyURL": "https://github.com/shangyankeji/super-dev/blob/main/README_EN.md",
plugins/fundev-codex/.codex-plugin/plugin.json:24:    "termsOfServiceURL": "https://github.com/shangyankeji/super-dev/blob/main/README_EN.md",
pyproject.toml:103:Homepage = "https://github.com/mixyoung/super-dev"
pyproject.toml:104:Documentation = "https://github.com/mixyoung/super-dev#readme"
pyproject.toml:105:Repository = "https://github.com/mixyoung/super-dev"
pyproject.toml:106:Issues = "https://github.com/mixyoung/super-dev/issues"
scripts/release.sh:9:RELEASE_GITHUB_REPO="mixyoung/super-dev"
scripts/release.sh:27:  --repository github           仅支持 mixyoung/super-dev 的 GitHub Release
scripts/release.sh:123:        https://github.com/mixyoung/super-dev|https://github.com/mixyoung/super-dev.git|git@github.com:mixyoung/super-dev.git) ;;
scripts/release.sh:124:        *) fail "origin 不是已授权的 mixyoung/super-dev，拒绝推送。" ;;
templates/.windsurfrules.template:176:- Fundev 文档: https://github.com/shangyankeji/super-dev
templates/README.md:193:- GitHub: https://github.com/mixyoung/super-dev
templates/README.md:194:- Issues: https://github.com/mixyoung/super-dev/issues
tests/fixtures/frozen_skill_template.py:13:        ["git", "show", f"{commit}:super_dev/skills/skill_template.py"],
tests/fixtures/frozen_skill_template.py:16:    name = "super_dev.skills._fixture_" + commit
tests/fixtures/frozen_skill_template.py:18:    module.__package__ = "super_dev.skills"
tests/fixtures/historical_imports.py:19:        "super_dev": "fundev",
tests/fixtures/historical_imports.py:20:        "super_dev.skills": "fundev/skills",
tests/fixtures/historical_imports.py:21:        "super_dev.integrations": "fundev/integrations",
tests/fixtures/historical_imports.py:33:        if name == "super_dev":
tests/fixtures/historical_imports.py:36:            "super_dev.skills": current_skills,
tests/fixtures/historical_imports.py:37:            "super_dev.integrations": current_integrations,
tests/fixtures/legacy_names.py:3:LEGACY_CLI_NAME = "super-dev"
tests/fixtures/legacy_names.py:4:LEGACY_CONFIG_FILENAME = "super-dev.yaml"
tests/fixtures/legacy_names.py:5:LEGACY_STATE_DIR = ".super-dev"
tests/fixtures/legacy_names.py:6:LEGACY_ENV_PREFIX = "SUPER_DEV_"
tests/fixtures/legacy_names.py:7:LEGACY_SKILL_NAME = "super-dev"
tests/fixtures/legacy_names.py:8:LEGACY_SEEAI_SKILL_NAME = "super-dev-seeai"
tests/fixtures/legacy_names.py:9:LEGACY_SKILL_ALIAS = "super-dev-core"
tests/fixtures/legacy_names.py:10:LEGACY_AGENT_FILENAME = "super-dev-core.md"
tests/fixtures/legacy_names.py:11:LEGACY_API_HEADER = "X-Super-Dev-Key"
tests/fixtures/legacy_names.py:12:LEGACY_SIGNATURE_HEADER = "X-Super-Dev-Signature"
tests/fixtures/legacy_names.py:13:LEGACY_STORAGE_KEY = "superDevApiKey"
tests/fixtures/legacy_names.py:14:LEGACY_BROWSER_RUN_FORMAT = "super-dev-browser-run/v1"
tests/fixtures/legacy_names.py:15:LEGACY_FLOW_CONTRACT = "SUPER_DEV_FLOW_CONTRACT_V1"
tests/fixtures/legacy_names.py:18:HISTORICAL_INTEGRATIONS_PACKAGE = "super_dev.integrations"
tests/fixtures/legacy_names.py:19:HISTORICAL_INTEGRATIONS_FIXTURE_MODULE = "super_dev.integrations._rework02_baseline_fixture"
tests/fixtures/legacy_names.py:21:    "content": "super_dev/integrations/manager_content_mixin.py",
tests/fixtures/legacy_names.py:22:    "catalog": "super_dev/integrations/catalog_mixin.py",
tests/fixtures/legacy_names.py:23:    "manager": "super_dev/integrations/manager.py",
tests/fixtures/legacy_names.py:24:    "manifest": "super_dev/integrations/install_manifest.py",
tests/fixtures/legacy_names.py:39:        ("FUNDEV_", "SUPER_DEV_"),
tests/fixtures/legacy_names.py:40:        ("FUNDEV", "SUPER DEV"),
tests/fixtures/legacy_names.py:41:        ("Fundev", "Super Dev"),
tests/fixtures/legacy_names.py:42:        ("fundev", "super-dev"),
tests/fixtures/legacy_names.py:57:        if not re.search(r"super[-_ ]?dev|superdev", value, re.I):
tests/fixtures/legacy_names.py:64:    for value in ("mixyoung/super-dev", "shangyankeji/super-dev"):
tests/fixtures/legacy_names.py:70:        ("SUPER_DEV", "FUNDEV"),
tests/fixtures/legacy_names.py:71:        ("SUPERDEV", "FUNDEV"),
tests/fixtures/legacy_names.py:72:        ("SUPER DEV", "FUNDEV"),
tests/fixtures/legacy_names.py:73:        ("super-dev", "fundev"),
tests/fixtures/legacy_names.py:74:        ("superDev", "fundev"),
tests/fixtures/legacy_names.py:75:        ("superdev", "fundev"),
tests/fixtures/legacy_names.py:76:        ("Super-Dev", "Fundev"),
tests/fixtures/legacy_names.py:77:        ("Super Dev", "Fundev"),
tests/fixtures/legacy_names.py:78:        ("SuperDev", "Fundev"),
tests/fixtures/legacy_names.py:79:        ("super_dev", "fundev"),
tests/integration/test_cli.py:4046:        assert "mixyoung/super-dev" in output
tests/support/run_update_acceptance.py:52:base = "https://github.com/mixyoung/super-dev/releases"
tests/unit/test_fork_update.py:137:    assert "mixyoung/super-dev" in stream.getvalue()
tests/unit/test_fork_update.py:350:            'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v2.5.0" fundev',
tests/unit/test_fork_update.py:355:            'uv tool install --force --from "git+https://github.com/another/super-dev.git@v2.5.0" fundev',
tests/unit/test_fork_update.py:359:            'uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@main" fundev',
tests/unit/test_release_observation.py:32:        repository="mixyoung/super-dev",
tests/unit/test_release_observation.py:34:        release_url="https://github.com/mixyoung/super-dev/releases/tag/v2.6.0",
tests/unit/test_release_observation.py:65:            repository="mixyoung/super-dev",
tests/unit/test_release_observation.py:67:            release_url="https://github.com/mixyoung/super-dev/releases/tag/v2.6.0",
tests/unit/test_release_script_routing.py:94:  remote) echo https://github.com/mixyoung/super-dev.git ;;
tests/unit/test_release_script_routing.py:193:    assert "mixyoung/super-dev" in result.stdout
tests/unit/test_release_script_routing.py:211:    assert gh_calls and all("--repo mixyoung/super-dev" in line for line in gh_calls)
````

### 远端与发布边界

- 本报告写入时，同一最终提交的 14 项远端 CI 尚未执行或尚未全部返回；必须在功能分支 PR 上实际核对 5 个 Core、2 个 Contribution、3 个 Quality、1 个 Security 和 3 个 Windows baseline，不能用本地结果代替。
- Archify 自带 browser-check 的第 3 阶段环境受阻仍保留；宿主浏览器实际渲染与看图不冒充该工具门禁通过。
- `npm ci` 仍报告 25 个第三方依赖漏洞（12 moderate、11 high、2 critical）；未运行 `npm audit fix`，未在重命名任务中升级依赖。
- 未执行真实 DSH 原生桌面场景；未打标签、未建 Release、未上传制品、未部署、未合并、未推 main、未强推或修改远端设置。正式发布与合并分别由维护者决定。

### Fundev 视觉收尾补充

- 视觉收尾批次包含 22 个文件：README 图片替代文本、官网分享图与图标、导航和页脚品牌图、控制台静态资源，以及 6 张架构图 PNG。新增 4 个图片文件均被当前源码引用。
- 官网 `npm run build`、`npm run lint`、`npm run type-check` 全部通过，静态生成 12 个页面。
- 宿主浏览器实际检查 1024×768 桌面视口与 375×812 移动视口：导航和页脚品牌图均成功加载，未发现破图或控制台错误；移动端横向溢出为 0。移动菜单打开时 `body` 滚动为 `hidden`，关闭后恢复 `visible`，菜单状态和 `aria-expanded` 同步。
- 页面图标元数据指向实际存在的 32×32 favicon 与 180×180 Apple 图标；Open Graph 和 Twitter 分享图均指向 1200×630 的 `logo.png`。
- 6 张架构图 PNG 和品牌图片均已实际传给视觉模型查看，未见破图或旧产品名。英文图的 `.mmd` 源文件未修改，其中既有数量指标不属于本次视觉收敛的重新审计范围，不伪称已校正。
- `tests/unit/test_release_version.py` 与 `tests/unit/test_reference_integration_regressions.py` 共 38 项通过（8.15 秒）。
- 重新构建的 wheel 与 sdist 均包含控制台 `index.html` 和新增 `fundev-icon.svg`，wheel 内两个文件与当前源码逐字节一致。wheel SHA-256 为 `e9af0e0f39aea72a744a99996e742762afab0fa2bb79c53e8da0431d31163c57`；sdist SHA-256 为 `9ddf0415cd3a0f0b73229049addb9c319298cd1448634f91c0cfd663c0960c81`。
- 此前 4539 项全量 pytest 结果绑定更名第 4 阶段源码；本批不改 Python 业务逻辑，不把它冒充新 HEAD 的全量结果。视觉收尾提交后的同一新 HEAD 仍须重新通过 14 项远端 CI。
