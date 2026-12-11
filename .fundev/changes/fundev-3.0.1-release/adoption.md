# Fundev 3.0.1 发布元数据同步

## 问题与现有覆盖

GitHub 上的 `3.0.0` 已发布。本地通过安装态验收的 React 控制台需要独立的版本标识，以便 PyPI 制品与实际源码对应。

## 来源与适用条件

版本来自维护者确认的 `3.0.1`。宿主技能副本使用 `scripts/sync_fundev_skills.py` 的渲染结果核对。GitHub 历史版本见仓库公开发行记录。

## 取舍与核心影响

发布版本同步覆盖 Python 元数据、运行时、默认配置、依赖锁和宿主接入元数据。宿主职责、主流程和人工确认语义沿用存量合同。

## 改动范围

- .agents/skills/fundev/SKILL.md
- .agents/skills/fundev-jam/SKILL.md
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-claude/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-codex/.codex-plugin/plugin.json
- fundev.yaml
- fundev/__init__.py
- pyproject.toml
- uv.lock

## 验证与未验证

通过现有技能同步检查核对派生副本，以版本测试交叉检查 Python 运行时、配置和锁文件。正式制品的安装证据和发布事实以最终构建及公开索引为准。

## 决定与回退

维护者已选定 React 控制台作为 PyPI 的 `3.0.1` 首发内容。回退发布准备时可以还原本批版本元数据。已经公开的制品按版本留存，后续修复另发新版本。
