# 设计与体验工作区及控制台易用性修复

## 问题与现有覆盖

基线 d6b4f400。维护者在本机桌面项目中发现文档导航跳回概览、执行任务默认全选、专家详情缺失、未决事项长文竖排、项目接入信息难查。上一轮已修复这些入口，本轮明确要求按已讨论的八个参考对象分批实现独立分组、合并和发布新版，npm 暂不发布。已有九阶段、设计参考与设计数据、文档绑定、批注和浏览器证据均复用。

## 来源与适用条件

2026-12-27 核对，均为功能和资料结构参考。未引入外部服务、模型调用、外部模板包或第三方安装要求。

- [UMA Studio](https://www.umacode.cn/getting-started#design-setup) 的页面用途、用户、设计简报及快照与运行分离。用于有界面的项目。
- [OpenDesign](https://github.com/nexu-io/open-design/blob/main/docs/design-systems.md) 的说明与样式变量配套组织，用于导入、导出和交接。
- [Google Stitch](https://github.com/google-labs-code/design.md) 的 DESIGN.md 结构，用于交换可识别的语义字段。
- [DTCG](https://www.designtokens.org/tr/2025.10/format/) 的颜色、尺寸与引用。实现受限子集，对循环、缺失引用或异常值拒绝导入。
- [Figma Code Connect](https://developers.figma.com/docs/code-connect/) 的设计与代码对应，用显式组件和可选设计链接建立本地映射。
- [Storybook](https://storybook.js.org/docs/ai/reference/manifests) 的组件清单，读取现有项目产物和用例，不执行项目代码。
- [v0](https://v0.app/docs/design-systems-2) 的依赖、组件与现有惯例优先，显示包名、声明版本和源码定位。
- [Claude Design](https://www.anthropic.com/news/claude-design-anthropic-labs) 的局部调节、评论和交接。基于本地截图与人工复查实现。

## 取舍与核心影响

第一批用 Astryx、Lucide 与现有主题呈现参考及 A/B 对比。适配度不足的候选明确标记，示例状态不计作真实项目验证。第二批根据当前项目文件和工作项生成核对清单，要求授权及显式应用，保留原文、原组件库与图标库，变更内容交由既有审批绑定重新判定。第三批区分本地源码声明、已有运行证据和版本化批注，人工复查不改审批。非界面项目不强制选择。未增加阶段或改变质量阈值。版本同步只更新生成副本中的版本号。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/design-experience-console/adoption.md
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/5.3.0.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/integrations/dsh_plugin/package.json
- fundev/web/api.py
- fundev/web/design_catalog.py
- fundev/web/design_changes.py
- fundev/web/design_exchange.py
- fundev/web/frontend/README.md
- fundev/web/frontend/dist/assets/AlertDialog-BZJCoWo2.js
- fundev/web/frontend/dist/assets/AlertDialog-n_tlKLQJ.js
- fundev/web/frontend/dist/assets/Annotations-Cdr-fzUU.js
- fundev/web/frontend/dist/assets/Annotations-lKJXcF6C.js
- fundev/web/frontend/dist/assets/BottomSheet--CiRlyAC.js
- fundev/web/frontend/dist/assets/BottomSheet-CKvXlcfZ.js
- fundev/web/frontend/dist/assets/CheckboxInput-DAn_eRIi.js
- fundev/web/frontend/dist/assets/CheckboxInput-m0mgEA-P.js
- fundev/web/frontend/dist/assets/Design-BepzTP0M.css
- fundev/web/frontend/dist/assets/Design-DJO6Rofc.js
- fundev/web/frontend/dist/assets/Documents-CHz86UFu.js
- fundev/web/frontend/dist/assets/EmptyState-AqATOFJu.js
- fundev/web/frontend/dist/assets/EmptyState-cN4jzB6y.js
- fundev/web/frontend/dist/assets/Evidence-BbqbzPYn.js
- fundev/web/frontend/dist/assets/Evidence-CkeSP2Wz.js
- fundev/web/frontend/dist/assets/Experts-B8du1O0n.js
- fundev/web/frontend/dist/assets/Experts-BDDm2Zq-.js
- fundev/web/frontend/dist/assets/History-BNr4y1G6.js
- fundev/web/frontend/dist/assets/History-D8rHQvZg.js
- fundev/web/frontend/dist/assets/ListItem-CXJizeqB.js
- fundev/web/frontend/dist/assets/ListItem-bA-ocGkm.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-BwZd3F5N.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-pkxrUAa6.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-C957U4KH.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-swz-ZdDr.js
- fundev/web/frontend/dist/assets/MobileNav-2KGICxl1.js
- fundev/web/frontend/dist/assets/MobileNav-Dr2q_ANk.js
- fundev/web/frontend/dist/assets/Parking-Ct4HOETJ.js
- fundev/web/frontend/dist/assets/Parking-yYYnFgZS.js
- fundev/web/frontend/dist/assets/Preferences-BuKu0whp.js
- fundev/web/frontend/dist/assets/Preferences-CrPtAV9o.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-Bg07-DOR.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-Bi8Ei4yK.js
- fundev/web/frontend/dist/assets/Reader-BHsI3wCm.js
- fundev/web/frontend/dist/assets/Reader-DuUNWLB2.js
- fundev/web/frontend/dist/assets/Review-u155Hvq0.js
- fundev/web/frontend/dist/assets/Review-zMHMcvkL.js
- fundev/web/frontend/dist/assets/RunControl-B-r3ddQ_.js
- fundev/web/frontend/dist/assets/RunControl-Bheu653i.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-CN7DjkyH.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-_DLJ6dyc.js
- fundev/web/frontend/dist/assets/Selector-DDQo-udi.js
- fundev/web/frontend/dist/assets/Selector-IOddcoSc.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-BEr6RATU.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-DnLz0eOd.js
- fundev/web/frontend/dist/assets/Settings-BBdcy3Ai.js
- fundev/web/frontend/dist/assets/Settings-CDAEsUql.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-BTIoFiwG.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-CvjJ0M60.js
- fundev/web/frontend/dist/assets/Table-BZdDaaL-.js
- fundev/web/frontend/dist/assets/Table-DY6g63y0.js
- fundev/web/frontend/dist/assets/TextArea-D3pIJg3T.js
- fundev/web/frontend/dist/assets/TextArea-jt_9zu4P.js
- fundev/web/frontend/dist/assets/ToastViewport-DUOACZC1.js
- fundev/web/frontend/dist/assets/ToastViewport-a7IetLdR.js
- fundev/web/frontend/dist/assets/Tools-BZNJBoEt.js
- fundev/web/frontend/dist/assets/Tools-C8IEXUZy.js
- fundev/web/frontend/dist/assets/boxHold-7ECXFegk.js
- fundev/web/frontend/dist/assets/boxHold-rRyO13mf.js
- fundev/web/frontend/dist/assets/cutText-BggJ443-.js
- fundev/web/frontend/dist/assets/cutText-CkXx6-CD.js
- fundev/web/frontend/dist/assets/icons-intl-CTT9rzQq.js
- fundev/web/frontend/dist/assets/icons-intl-E0NyDc7o.js
- fundev/web/frontend/dist/assets/index-BAX8pqmd.js
- fundev/web/frontend/dist/assets/index-BsQ-46Lk.css
- fundev/web/frontend/dist/assets/index-C2Bw5xMw.css
- fundev/web/frontend/dist/assets/index-Dwg-V0gz.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-CeAXzIfk.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-Cea9Bz2t.js
- fundev/web/frontend/dist/assets/useIndicator-Df6laXgi.js
- fundev/web/frontend/dist/assets/useIndicator-HCfJiprl.js
- fundev/web/frontend/dist/assets/useScrollableArea-BJlZyMb4.js
- fundev/web/frontend/dist/assets/useScrollableArea-CqviB7TI.js
- fundev/web/frontend/dist/index.html
- fundev/web/frontend/src/RunControl.tsx
- fundev/web/frontend/src/Tools.tsx
- fundev/web/frontend/src/api.ts
- fundev/web/frontend/src/design/Design.tsx
- fundev/web/frontend/src/design/Exchange.tsx
- fundev/web/frontend/src/design/Preview.tsx
- fundev/web/frontend/src/design/Review.tsx
- fundev/web/frontend/src/design/design.css
- fundev/web/frontend/src/design/model.ts
- fundev/web/frontend/src/layouts/Workspace.tsx
- fundev/web/frontend/src/layouts/navigation.ts
- fundev/web/frontend/src/pages/Annotations.tsx
- fundev/web/frontend/src/pages/Documents.tsx
- fundev/web/frontend/src/pages/Experts.tsx
- fundev/web/frontend/src/pages/History.tsx
- fundev/web/frontend/src/pages/Parking.tsx
- fundev/web/frontend/src/pages/Settings.tsx
- fundev/web/frontend/src/style.css
- fundev/web/frontend/src/workflow.ts
- fundev/web/frontend/test/design.test.ts
- fundev/web/frontend/test/workflow.test.ts
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_design_workspace.py
- tests/integration/test_web_console_guidance.py
- uv.lock

## 验证与未验证

对照初始控制台和维护者的七张截图，在 Chromium 的桌面与窄屏验证。真实项目只读，写入限隔离副本。控制台后端和前端测试覆盖任务归属、接入范围、非界面项目、无写入预览、未授权操作、设计交换、组件变动、回退、越界与截图复查。用真实组件声明、隔离项目和本地浏览器试验，未接入第三方账户，未将同名匹配认定为真实渲染。用户级接入和业务应用部署不在本次范围。完整云端回归与包发布预检以对应提交的实际结果为准。

## 决定与回退

按本轮明确要求采用三批功能。提交分离控制台修复、只读设计、应用回退、组件与复查及发版同步。项目内可回退最近一次尚未被再次修改的设计修订；产品回退可安装上一公开版本或整体撤销本 PR，保留用户文档与独立修改。没有把合并或发布状态提前记录为通过。
