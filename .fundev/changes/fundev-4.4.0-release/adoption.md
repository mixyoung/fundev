# Fundev 4.4.0 设计与知识检索改进

## 问题与现有覆盖

基线 2aa17323 的推荐、文档和样式分别选择颜色，八条中文需求中七条出现冲突。折线图无障碍说明错读为库名。对账后台检索偏向代码评审，部分不可解析颜色被标为通过。

## 来源与适用条件

2026-12-19 核对 [DTCG](https://www.designtokens.org/faq/)、[WCAG 2.2](https://www.w3.org/TR/WCAG22/)、[中文排版需求草案](https://www.w3.org/TR/2026/DNOTE-clreq-20260703/)、[DESIGN.md](https://github.com/google-labs-code/design.md)、[Impeccable](https://github.com/pbakaus/impeccable) 与 [Carbon](https://www.carbondesignsystem.com/building-blocks/core/components/ai-label/guidelines)。技术版本及适用场景见各主题文档。设计建议仅在涉及相应页面任务时使用，外部资料不提供执行权限。

## 取舍与核心影响

保留原创候选与已有品牌决定，统一设计值的推导并检查新版合同中的矛盾。工作台显示操作依据和恢复路径，阅读页与画布不强加营销区。未知颜色交由运行验证，静态分数不推定合规。未引入外部运行框架或新增审批阶段，旧版模板路径保留。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/4.4.0.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/cli_governance_mixin.py
- fundev/creators/document_delivery_content_mixin.py
- fundev/creators/document_generator.py
- fundev/creators/document_generator_content_mixin.py
- fundev/creators/document_ui_content_mixin.py
- fundev/creators/frontend_builder.py
- fundev/creators/implementation_project_templates_mixin.py
- fundev/creators/nextjs_scaffold.py
- fundev/creators/prompt_generator.py
- fundev/creators/requirement_parser.py
- fundev/data/design/animations.csv
- fundev/data/design/chart_types.csv
- fundev/data/design/colors.csv
- fundev/data/design/components.csv
- fundev/data/design/landing_patterns.csv
- fundev/data/design/layouts.csv
- fundev/data/design/styles.csv
- fundev/data/design/tech_patterns.csv
- fundev/data/design/tech_performance.csv
- fundev/data/design/tech_practices.csv
- fundev/data/design/tech_stacks.csv
- fundev/data/design/ux_guidelines.csv
- fundev/deployers/cicd.py
- fundev/design/brief.py
- fundev/design/charts.py
- fundev/design/contrast.py
- fundev/design/decisions.py
- fundev/design/engine.py
- fundev/design/generator.py
- fundev/design/ui_intelligence.py
- fundev/design/ux_guide.py
- fundev/experts/builtin/UI.md
- fundev/experts/builtin/UX.md
- fundev/experts/playbooks/devops_playbook.md
- fundev/experts/playbooks/ui_playbook.md
- fundev/experts/playbooks/ux_playbook.md
- fundev/experts/toolkit.py
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/dsh_plugin_bridge.py
- fundev/orchestrator/experts.py
- fundev/orchestrator/knowledge.py
- fundev/reviewers/ui_review.py
- fundev/reviewers/ui_review_execution_mixin.py
- install.sh
- knowledge/backend/01-standards/nestjs-complete.md
- knowledge/cloud-native/04-antipatterns/container-antipatterns.md
- knowledge/design/01-standards/ui-design-system-complete.md
- knowledge/design/01-standards/workspace-and-ai-interaction.md
- knowledge/design/02-playbooks/art-direction-and-critique.md
- knowledge/design/02-playbooks/design-handoff-playbook.md
- knowledge/design/02-playbooks/design-review-playbook.md
- knowledge/design/03-checklists/design-review-checklist.md
- knowledge/design/06-glossary/design-glossary.md
- knowledge/design/ui-full-lifecycle-cross-platform-playbook.md
- knowledge/development/03-checklists/release-readiness-checklist.md
- knowledge/development/03-checklists/security-review-checklist.md
- knowledge/development/04-antipatterns/cicd-antipatterns.md
- knowledge/development/04-antipatterns/frontend-antipatterns.md
- knowledge/development/06-glossary/full-stack-glossary.md
- knowledge/development/11-ui-excellence/ui-aesthetic-system.md
- knowledge/development/11-ui-excellence/ui-engineering-excellence.md
- knowledge/devops/01-standards/docker-complete.md
- knowledge/devops/02-playbooks/docker-production-playbook.md
- knowledge/frontend/01-standards/accessibility-complete.md
- knowledge/frontend/01-standards/design-tokens-complete.md
- knowledge/frontend/01-standards/nextjs-complete.md
- knowledge/frontend/01-standards/web-performance-complete.md
- knowledge/frontend/02-playbooks/frontend-performance-playbook.md
- knowledge/frontend/02-playbooks/performance-optimization-playbook.md
- knowledge/frontend/03-checklists/component-quality-checklist.md
- knowledge/frontend/03-checklists/frontend-launch-checklist.md
- knowledge/security/01-standards/owasp-top10-complete.md
- knowledge/security/01-standards/web-security-checklist.md
- knowledge/security/container-security.md
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/unit/test_design_decisions.py
- uv.lock

## 验证与未验证

第二轮 Linux 全量测试发现内置 UI、UX 专家与后备定义存在差异。同步后备定义的设计取舍、无障碍版本和失败恢复指导，保留原一致性断言。

PR #73 首次 CI 使用 mypy 2.5.0，在 DSH 修订范围计算处将文档后缀推断为固定长度元组。补充可变长度字符串元组标注，保留原有分支与文件范围，复核三组 Python 版本的类型检查。

Windows Python 3.13 隔离用户目录的设计、文档、检索与交付等定向测试共 602 项通过，类型修正后另复测 156 项。八条中文需求复测主色一致，纯后端请求不优先选择设计领域。新增回归见 tests/unit/test_design_decisions.py。完整矩阵以本次 GitHub Actions 结果为准，未进行跨模型审美评测及 Next.js 完整构建。

## 决定与回退

维护者要求推进前五批并发布新版，范围限于对应实现、测试及 4.4.0 发布资料。保留原主流程和确认权。出现回归可回退本次合并差异，用户可按需使用上一版独立制品。
