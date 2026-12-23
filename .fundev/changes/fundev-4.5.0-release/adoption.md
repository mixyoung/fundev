# Fundev 4.5.0 工作流取消与恢复

## 问题与现有覆盖

上次改动已修复协程判断与等待，仍存在整批重试、在线程完成前退出、候选文件提前覆盖正式产物以及跨进程取消不可见等风险。用户要求分批实施方案 C，合并检查通过的同一 PR 后发布。

## 来源与适用条件

依据现有工作流评估、故障注入结果和 [Python 异步任务文档](https://docs.python.org/3/library/asyncio-task.html)。仅调整工作流运行时、受管写入、相关工具链和发布资料。测试客户端迁移遵循 [Starlette 测试接口](https://www.starlette.io/testclient/)，HTTPX2 限于 Python 3.11 及以上开发环境。

## 取舍与核心影响

以现有项目锁、工作项和版本校验为基础。工作线程必须协作收尾，文件恢复只撤销与写入摘要匹配的未提交改动。保留宿主权限、确认权、阶段顺序和质量要求，保留 Python 3.10 安装能力。未引入后台服务或自动确认。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .github/workflows/cd.yml
- .github/workflows/ci.yml
- .github/workflows/python-preview.yml
- .github/workflows/reference-watch.yml
- .github/workflows/website-pages.yml
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/4.5.0.md
- docs/reviews/async-workflow-refactor.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/atomic_io.py
- fundev/cli.py
- fundev/cli_pipeline_runtime_mixin.py
- fundev/cli_workflow_runtime_mixin.py
- fundev/creators/prompt_generator.py
- fundev/deployers/cicd.py
- fundev/deployers/delivery.py
- fundev/hooks/manager.py
- fundev/integrations/dsh_plugin/package.json
- fundev/orchestrator/engine.py
- fundev/orchestrator/experts.py
- fundev/orchestrator/governance.py
- fundev/orchestrator/knowledge_pusher.py
- fundev/orchestrator/phase_runtime.py
- fundev/orchestrator/plan_executor.py
- fundev/orchestrator/publication.py
- fundev/review_state.py
- fundev/reviewers/ui_review_evidence.py
- fundev/reviewers/ui_review_output.py
- fundev/session_checkpoint.py
- fundev/state_store.py
- fundev/web/api.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/unit/test_cicd_generator.py
- tests/unit/test_expert_dispatcher.py
- tests/unit/test_phase_handler_dispatch.py
- tests/unit/test_phase_publication.py
- tests/unit/test_source_inventory.py
- tests/unit/test_workflow_runtime_boundaries.py
- uv.lock

## 验证与未验证

本地仅执行专项。显式指定测试事件循环作用域。按警告追查 SQLite 连接，历史权重查询改为在排序线程内打开并关闭，验证实际排序。首次云端 Windows 交付冒烟暴露 8.3 短路径误判，补充原生别名和目录穿越回归。故障注入覆盖中断、冲突、重复通知与写入失败。Web 与 CLI 覆盖排队及执行中取消、子进程收尾、恢复和确认。锁定测试依赖后，70 项工作流相关测试在弃用警告视为错误时通过。全量与平台结果以对应提交的 GitHub Actions 为准。预览解释器仅覆盖调度和提交恢复。外部服务无法保证撤销，未验证任意第三方处理器能主动退出。

## 决定与回退

依次提交并行生成、阶段预算、受管提交与跨入口生命周期，再单独更新兼容性工具和版本。回退前停止派发、恢复在途清单并备份项目状态。旧版本不能恢复新增清单。已发布的版本通过后续修订修复，不覆盖原制品。
