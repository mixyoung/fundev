# Fundev 4.0.2

## 问题与现有覆盖

README、首页、产品词表及分享摘要需要一致呈现当前品牌层级。

## 来源与适用条件

2026-12-13 所有者确认的标题与产品介绍。适用于中英文公开入口，基线为 d4c5fcf3。

## 取舍与核心影响

主标题后直接展示正文，保留主标题、标识和操作入口。Python 核心与 DSH 插件配套版本为 4.0.2。引导器保持 0.0.2。技能文件只更新版本，不改变开发阶段、批准条件或权限。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- CHANGELOG.md
- README.md
- README_EN.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PRODUCT_TERMS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/plugin-market/index.json
- docs/releases/4.0.1.md
- docs/releases/4.0.2.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/components/sections/HeroSection.module.css
- fundev-website/components/sections/HeroSection.tsx
- fundev-website/lib/constants.ts
- fundev-website/lib/site-metadata.ts
- fundev.yaml
- fundev/__init__.py
- fundev/integrations/dsh_plugin/package.json
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/unit/test_public_release_docs.py
- uv.lock

## 验证与未验证

中英文页面标题、正文、元数据与文档对应关系已检查，52 项本地定向测试通过。历史包及历史标签未修改。公开渠道和宿主运行效果需独立核对。

## 决定与回退

所有者授权发布本补丁。可在源代码中单独回退展示调整，安装时配对使用同版 Python 核心和 DSH 插件，保留历史发行文件。
