# Fundev 5.1.0 控制台与版本同步

## 问题与现有覆盖

5.0.0 已有 React 工作台，但仅支持浅色，运行结果与项目材料容易混读，文档读取依赖浏览器完整接收归档。在本机 Windows Chrome 和 Edge 上，普通附件请求复现了空响应。原接口支持完整字节范围，适合在前端修正。

## 来源与适用条件

基准为 v5.0.0 对应的 e7ebfa74。2026-12-24 核对 [Astryx 0.7.33](https://github.com/meta/astryx/releases/tag/v0.7.33)、[React 19](https://react.dev/blog/2024/04/25/react-19-upgrade-guide)、[Range 语义](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Range) 和本仓库 FastAPI 的归档响应。选用预编译组件和 Neutral、本地字体与已有品牌资源。许可来源及校验见控制台 README 和构建插件。

## 取舍与核心影响

保持同源 API、审批权、部署与质量规则不变。选择本地组件、按需页面与加载范围内分组，承担比旧版更大的静态体积。文档与下载共享完整性检查，避免空 ZIP 或截断数据进入阅读器。宿主清单与仓库 Skill 只同步版本，DSH 插件与核心同版，独立引导器不改版。新样式不用于项目生成器或官网。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/fundev-console-astryx/adoption.md
- .fundev/changes/fundev-console-astryx/change.yaml
- .fundev/changes/fundev-console-astryx/checklist.md
- .fundev/changes/fundev-console-astryx/ledger.json
- .fundev/changes/fundev-console-astryx/plan.md
- .fundev/changes/fundev-console-astryx/proposal.md
- .fundev/changes/fundev-console-astryx/specs/fundev-console-astryx/spec.md
- .fundev/changes/fundev-console-astryx/tasks.md
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/5.1.0.md
- docs/WORKFLOW_GUIDE.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/integrations/dsh_plugin/package.json
- fundev/web/frontend/dist/assets/AlertDialog-D6Z5gftl.js
- fundev/web/frontend/dist/assets/Annotations-CJ9y5ro3.js
- fundev/web/frontend/dist/assets/Annotations-yKw0ugQ5.css
- fundev/web/frontend/dist/assets/BottomSheet-B7JylcfL.js
- fundev/web/frontend/dist/assets/boxHold-CqnEyVkX.js
- fundev/web/frontend/dist/assets/characters-B8hIo8qY.js
- fundev/web/frontend/dist/assets/CheckboxInput-DJqnjFUU.js
- fundev/web/frontend/dist/assets/cutText-CfTa6Sk3.js
- fundev/web/frontend/dist/assets/EmptyState-_xfEPh1w.js
- fundev/web/frontend/dist/assets/Evidence-LkdRge1p.js
- fundev/web/frontend/dist/assets/Experts-XM2KlkBf.js
- fundev/web/frontend/dist/assets/figtree-latin-400-normal-g7Dtegnw.woff2
- fundev/web/frontend/dist/assets/figtree-latin-500-normal-BWnGEVsr.woff2
- fundev/web/frontend/dist/assets/figtree-latin-600-normal-Cv_xCTDl.woff2
- fundev/web/frontend/dist/assets/figtree-latin-700-normal-th6qEP7c.woff2
- fundev/web/frontend/dist/assets/figtree-latin-ext-400-normal-CXAzuTZb.woff2
- fundev/web/frontend/dist/assets/figtree-latin-ext-500-normal-Du0rIuHj.woff2
- fundev/web/frontend/dist/assets/figtree-latin-ext-600-normal-DJlfifZj.woff2
- fundev/web/frontend/dist/assets/figtree-latin-ext-700-normal-CS4sQkGV.woff2
- fundev/web/frontend/dist/assets/History-DBTrfEZu.js
- fundev/web/frontend/dist/assets/icons-intl-E0NyDc7o.js
- fundev/web/frontend/dist/assets/index-Bbw14mO6.css
- fundev/web/frontend/dist/assets/index-CztcbSZ4.js
- fundev/web/frontend/dist/assets/index-DR_55hRe.css
- fundev/web/frontend/dist/assets/index-ZyD16Ahf.js
- fundev/web/frontend/dist/assets/interaction-DybUdC_b.js
- fundev/web/frontend/dist/assets/ListItem-CMixY7dv.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-DGjW1pcS.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-Cx2nGcuI.js
- fundev/web/frontend/dist/assets/MobileNav-DJBwjlWi.js
- fundev/web/frontend/dist/assets/Parking-CPcfylXF.js
- fundev/web/frontend/dist/assets/Preferences-CeC56wP1.js
- fundev/web/frontend/dist/assets/presentationHold-xeyiv9mB.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-BJJmKhjo.js
- fundev/web/frontend/dist/assets/react-runtime-DYU_VxPp.js
- fundev/web/frontend/dist/assets/Reader-BnfgElZ5.js
- fundev/web/frontend/dist/assets/Review-DuV5Apq4.js
- fundev/web/frontend/dist/assets/RunControl-CCu5dQjd.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-B66b62c8.js
- fundev/web/frontend/dist/assets/Selector-bSB6oL_H.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-CJtuXKse.js
- fundev/web/frontend/dist/assets/Settings-CF0E2Xrn.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-99qs7ibf.js
- fundev/web/frontend/dist/assets/Table-aFHP3-kR.js
- fundev/web/frontend/dist/assets/TextArea-C1RIn7uN.js
- fundev/web/frontend/dist/assets/ToastViewport-B8YKDrta.js
- fundev/web/frontend/dist/assets/Tools-B6wM4rUD.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-CFP8vDg5.js
- fundev/web/frontend/dist/assets/useIndicator-DGxrfSNV.js
- fundev/web/frontend/dist/assets/useScrollableArea-DYMx85ye.js
- fundev/web/frontend/dist/color-mode.js
- fundev/web/frontend/dist/fundev-icon.svg
- fundev/web/frontend/dist/fundev-lockup.png
- fundev/web/frontend/dist/index.html
- fundev/web/frontend/dist/THIRD-PARTY-LICENSES.txt
- fundev/web/frontend/index.html
- fundev/web/frontend/licenses/astryx.txt
- fundev/web/frontend/licenses/stylex.txt
- fundev/web/frontend/package-lock.json
- fundev/web/frontend/package.json
- fundev/web/frontend/public/color-mode.js
- fundev/web/frontend/public/fundev-icon.svg
- fundev/web/frontend/public/fundev-lockup.png
- fundev/web/frontend/README.md
- fundev/web/frontend/src/annotations.ts
- fundev/web/frontend/src/api.ts
- fundev/web/frontend/src/common.tsx
- fundev/web/frontend/src/components/Boundary.tsx
- fundev/web/frontend/src/components/HostDetails.tsx
- fundev/web/frontend/src/document.tsx
- fundev/web/frontend/src/Evidence.tsx
- fundev/web/frontend/src/gates.ts
- fundev/web/frontend/src/layouts/loadView.tsx
- fundev/web/frontend/src/layouts/navigation.ts
- fundev/web/frontend/src/layouts/Preferences.tsx
- fundev/web/frontend/src/layouts/Workspace.tsx
- fundev/web/frontend/src/main.tsx
- fundev/web/frontend/src/pages/Annotations.tsx
- fundev/web/frontend/src/pages/Experts.tsx
- fundev/web/frontend/src/pages/History.tsx
- fundev/web/frontend/src/pages/Overview.tsx
- fundev/web/frontend/src/pages/Parking.tsx
- fundev/web/frontend/src/pages/Reader.tsx
- fundev/web/frontend/src/pages/Settings.tsx
- fundev/web/frontend/src/resources.ts
- fundev/web/frontend/src/Review.tsx
- fundev/web/frontend/src/RunControl.tsx
- fundev/web/frontend/src/style.css
- fundev/web/frontend/src/theme/tokens.css
- fundev/web/frontend/src/Tools.css
- fundev/web/frontend/src/Tools.tsx
- fundev/web/frontend/src/workflow.ts
- fundev/web/frontend/test/archive.test.ts
- fundev/web/frontend/test/console.test.ts
- fundev/web/frontend/vite.config.ts
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_web_api.py
- tests/unit/test_parking_lot.py
- uv.lock

## 验证与未验证

Windows 上以 5.0.0 为起点实测。原版、新版修正前，Chrome 与 Edge 普通 ZIP 请求均收到 204。修正后 Chrome、Edge 和 Chromium 在隔离安装环境中均以完整 206 阅读和下载，并比对包内文档。单元测试另覆盖有完整内容的 200、空内容、截断、错误类型和权限拒绝。前端检查通过，前端测试 14 项通过，定向 Python 回归 235 项通过。版本同步后 77 项版本、公开文档与贡献检查通过。未把浏览器语义检查称为完整读屏认证。最终提交的云端检查、正式制品、发布和官网回读各自以真实结果为准。

首次 Ubuntu 检查在四个解释器版本均复现原测试只扫描首页脚本的问题。改为从真实入口解析未决事项的按需导入，通过 FastAPI 读取对应文件，检查脚本类型、接口路径与原操作文案。保留首页导航和交付命令断言。

## 决定与回退

维护者确认文档修订、预览及基于 5.0.0 的 5.1.0 发布范围，合并与发布以前置检查通过为条件。不得用历史结果替代当前提交。回退时一并恢复控制台源码、锁文件、许可和同版本构建产物。保留既有正式标签与附件。用户可改用上一已验证版本，不更改业务项目资料。
