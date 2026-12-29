# 宿主接入列表与项目配置

## 问题与现有覆盖

5.4.0 已能检查项目宿主，但未登记工具不在列表中。初始化界面复用了工作流的基础选项，无法选择已有项目使用的 React + Vite。应用场景和行业混在一起，保存时重写整份配置还会丢失其他工具的字段。

## 来源与适用条件

2026-12-28 至 29 日核对用户截图、已确认的项目配置与宿主目录方案、基线 d5621194 的配置管理器、CLI 和 Web 接口。参考 [VS Code 扩展管理](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace)、[Vite 模板](https://vite.dev/guide/) 和[国家统计局的行业分类说明](https://www.stats.gov.cn/zs/tjws/tjbz/202301/t20230101_1903769.html)。行业选择使用 GB/T 4754—2017 门类，限于项目背景，不推断合规义务。

## 取舍与核心影响

列表按标识关联目录和项目检查。已登记且文件齐全才显示已接入，读取失败显示未核对，避免误报。初始化保留完整技术目录与应用场景自定义值，执行仍受原模板集合约束。新增字段需要兼容性测试，保存会重新序列化 YAML，原有注释及排版可能改变。保持原流程、确认权、权限和质量阈值。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/host-directory-project-catalog/adoption.md
- .fundev/changes/host-directory-project-catalog/change.yaml
- .fundev/changes/host-directory-project-catalog/checklist.md
- .fundev/changes/host-directory-project-catalog/ledger.json
- .fundev/changes/host-directory-project-catalog/plan.md
- .fundev/changes/host-directory-project-catalog/proposal.md
- .fundev/changes/host-directory-project-catalog/specs/host-directory-project-catalog/spec.md
- .fundev/changes/host-directory-project-catalog/tasks.md
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/product/fundev-architecture.md
- docs/product/fundev-prd.md
- docs/releases/5.5.0.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/catalogs.py
- fundev/cli.py
- fundev/cli_analysis_mixin.py
- fundev/cli_parser_mixin.py
- fundev/config/manager.py
- fundev/config/schema_validator.py
- fundev/integrations/dsh_plugin/package.json
- fundev/web/api.py
- fundev/web/api_host_support.py
- fundev/web/frontend/dist/assets/AlertDialog-5Mtfz_cr.js
- fundev/web/frontend/dist/assets/AlertDialog-DT28KeAj.js
- fundev/web/frontend/dist/assets/Annotations-CPT0f9jX.js
- fundev/web/frontend/dist/assets/Annotations-udNgl-ZT.js
- fundev/web/frontend/dist/assets/BottomSheet-C_wKnDNw.js
- fundev/web/frontend/dist/assets/BottomSheet-Cm1-chlF.js
- fundev/web/frontend/dist/assets/CheckboxInput-D1Gtm35D.js
- fundev/web/frontend/dist/assets/CheckboxInput-zCL2QkV7.js
- fundev/web/frontend/dist/assets/Design-7GU8OWub.js
- fundev/web/frontend/dist/assets/Design-BGsYiVb1.js
- fundev/web/frontend/dist/assets/Documents-CXZ33J7r.js
- fundev/web/frontend/dist/assets/Documents-DNEyW2ZX.js
- fundev/web/frontend/dist/assets/EmptyState-eAOQeJG8.js
- fundev/web/frontend/dist/assets/EmptyState-uvO-j9ej.js
- fundev/web/frontend/dist/assets/Evidence-BqiBsyp0.js
- fundev/web/frontend/dist/assets/Evidence-CI6N001z.js
- fundev/web/frontend/dist/assets/Experts-DZB6oxrn.js
- fundev/web/frontend/dist/assets/Experts-Fp-b1n60.js
- fundev/web/frontend/dist/assets/History-CrYQknZG.js
- fundev/web/frontend/dist/assets/History-gbS2Mj3S.js
- fundev/web/frontend/dist/assets/ListItem-B2ovYzHy.js
- fundev/web/frontend/dist/assets/ListItem-B_08s2n2.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-DlfOq6Kg.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-ewi7KjQH.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-CyR6iiHg.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-KqDIxLVv.js
- fundev/web/frontend/dist/assets/MobileNav-Be8rFtRa.js
- fundev/web/frontend/dist/assets/MobileNav-Bi4F4jx0.js
- fundev/web/frontend/dist/assets/Parking-CQCppFaV.js
- fundev/web/frontend/dist/assets/Parking-K3bCQLib.js
- fundev/web/frontend/dist/assets/Preferences-D987gYqF.js
- fundev/web/frontend/dist/assets/Preferences-DUFVI9vc.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-0n7CKyJ5.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-Bl5fpgJS.js
- fundev/web/frontend/dist/assets/Reader-DLO2mqsG.js
- fundev/web/frontend/dist/assets/Reader-S_ocvTMa.js
- fundev/web/frontend/dist/assets/Review-CQTTvIi1.js
- fundev/web/frontend/dist/assets/Review-Cmtw_Stb.js
- fundev/web/frontend/dist/assets/RunControl-Cq-css2L.js
- fundev/web/frontend/dist/assets/RunControl-DjvXVJ1b.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-BcbY15Kz.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-DTFISKR6.js
- fundev/web/frontend/dist/assets/Selector-C6vLRvwB.js
- fundev/web/frontend/dist/assets/Selector-Cois660y.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-Bq60_iVK.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-D7kjgcVG.js
- fundev/web/frontend/dist/assets/Settings-Bu5Z7YS8.js
- fundev/web/frontend/dist/assets/Settings-C4vfTX6E.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-B65PWhAA.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-DSkEQPJd.js
- fundev/web/frontend/dist/assets/Table-CWoxQx-E.js
- fundev/web/frontend/dist/assets/Table-D3wXFclV.js
- fundev/web/frontend/dist/assets/TextArea-BVnjr-Xd.js
- fundev/web/frontend/dist/assets/TextArea-DfIGba8K.js
- fundev/web/frontend/dist/assets/ToastViewport-ezSmZx5i.js
- fundev/web/frontend/dist/assets/ToastViewport-nbKEfpNj.js
- fundev/web/frontend/dist/assets/Tools-CIdnBYLX.js
- fundev/web/frontend/dist/assets/Tools-CpvUHyXw.js
- fundev/web/frontend/dist/assets/boxHold-DDpSP4Pm.js
- fundev/web/frontend/dist/assets/boxHold-DU6JZuZo.js
- fundev/web/frontend/dist/assets/catalogView-DvDbD9rc.js
- fundev/web/frontend/dist/assets/cutText-1Yw92lnn.js
- fundev/web/frontend/dist/assets/cutText-BRGHCv1g.js
- fundev/web/frontend/dist/assets/index-BtUtPSbO.js
- fundev/web/frontend/dist/assets/index-By0s9Qkn.js
- fundev/web/frontend/dist/assets/index-stcEhjmF.css
- fundev/web/frontend/dist/assets/index-ysiy1t1o.css
- fundev/web/frontend/dist/assets/useAdaptivePresentation-BJgRSvt7.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-KOiuDR9u.js
- fundev/web/frontend/dist/assets/useIndicator-DDvcdI6U.js
- fundev/web/frontend/dist/assets/useIndicator-V46knKUI.js
- fundev/web/frontend/dist/assets/useScrollableArea-3Y5cRLkx.js
- fundev/web/frontend/dist/assets/useScrollableArea-DHWAIJq9.js
- fundev/web/frontend/dist/index.html
- fundev/web/frontend/src/Tools.tsx
- fundev/web/frontend/src/catalogView.ts
- fundev/web/frontend/src/components/HostRow.tsx
- fundev/web/frontend/src/components/ProjectContext.tsx
- fundev/web/frontend/src/pages/Settings.tsx
- fundev/web/frontend/src/style.css
- fundev/web/frontend/src/workflow.ts
- fundev/web/frontend/test/host-directory.test.ts
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_project_catalog.py
- uv.lock

## 验证与未验证

本地 Windows 上运行 npm run lint、npm test、npm run build 以及 tests/integration/test_project_catalog.py 和 Web 回归。版本准备前，26 项前端测试和 160 项 Web 回归通过。浏览器在临时项目验证行业和自定义场景写入、重新打开、缺失项、别名搜索和窄屏。只读项目没有写入操作，非法行业在保存前被拒绝。原始记录见 output/playwright/integration/result.json 与 output/catalog-web-final.xml。完整控制台旧脚本在基线和本批均报告设计审查页的回环链接。宿主接入文件就绪不能代替真人验收。以最终提交 CI 和独立制品检查为发布依据。本 PR 同步 5.5.0 的版本清单、安装文档、网站标签和插件，制品待发布，独立引导器版本不变。

## 决定与回退

维护者确认了需求、架构、体验及界面预览，并授权通过 PR 和 CI 合并。沿用目录单一来源，拒绝把项目可描述的技术自动当作工作流模板。回退时先保留项目配置和新增字段，按本批差异回退代码与配套静态资源，旧版本无法识别的目标需人工核对。
