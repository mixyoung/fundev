# Fundev Web 工作流概览、本机授权与审查响应修复

## 问题与现有覆盖

用户在已有桌面项目启动 Web 后看到阶段未读取、健康请求超时及运行请求 401。2026-12-25 本机 5.1.0 进程采样显示证据包生成在事件循环线程内执行源码遍历和清单复核。三文档已确认，项目可从宿主摘要识别前四项已完成，Web 运行数为零。旧页面只从运行摘要构建阶段列表，进入审查页还会自动触发两次评估。

## 来源与适用条件

依据用户本轮“对 Fundev Web 做一次系统性修复”及前述故障诊断，基线为 5dc0818c。沿用项目已有的九阶段摘要、文档绑定、Astryx Neutral 组件与令牌、Figtree、Lucide、顶部导航和两栏概览。本批未引入外部知识或新工作流。用户随后明确要求在该项目验证、修复重大问题、收敛分支、提交、推送及发新版。依据 docs/VERSIONING.md 选择新增兼容能力的 5.2.0，npm 引导器不变。Windows 现场仅执行只读检查，写入与交互测试在隔离项目进行。

## 取舍与核心影响

普通地址继续只读。未设置显式密钥的交互式本机 CLI 通过五分钟内单次有效的链接交换当前标签页的授权，写入仍需原有授权头。显式密钥优先，非本机监听不提供快捷授权。授权不会自动执行、确认或重放操作。项目概览不构造虚拟运行，历史记录读取不写回。报告仅展示当前目标的历史元数据，按需检查不执行测试或持久化，取消在扫描检查点生效。

共享源码清单只在同级存在 Cargo.toml、target 内有 Cargo 标准缓存标记且自身不含 Cargo.toml 时剪枝。普通同名目录和未识别标记继续检查，复核清单变化仍会阻断。此优化影响使用该清单的其他入口。保持人工确认、质量阈值与交付证据判定。新版继续在审批门通过后才运行。拒绝启动时不再写回语言和门禁设置，未变更的运行参数也不保存。前端静态资源不消耗 API 请求额度，健康探测与业务请求分别限流，不变更业务接口限额。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/web-console-recovery/adoption.md
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/5.2.0.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/cli.py
- fundev/integrations/dsh_plugin/package.json
- fundev/reviewers/source_inventory.py
- fundev/web/api.py
- fundev/web/frontend/README.md
- fundev/web/frontend/dist/assets/AlertDialog-D6Z5gftl.js
- fundev/web/frontend/dist/assets/AlertDialog-n_tlKLQJ.js
- fundev/web/frontend/dist/assets/Annotations-CJ9y5ro3.js
- fundev/web/frontend/dist/assets/Annotations-lKJXcF6C.js
- fundev/web/frontend/dist/assets/BottomSheet--CiRlyAC.js
- fundev/web/frontend/dist/assets/BottomSheet-B7JylcfL.js
- fundev/web/frontend/dist/assets/CheckboxInput-DAn_eRIi.js
- fundev/web/frontend/dist/assets/CheckboxInput-DJqnjFUU.js
- fundev/web/frontend/dist/assets/EmptyState-AqATOFJu.js
- fundev/web/frontend/dist/assets/EmptyState-_xfEPh1w.js
- fundev/web/frontend/dist/assets/Evidence-CkeSP2Wz.js
- fundev/web/frontend/dist/assets/Evidence-LkdRge1p.js
- fundev/web/frontend/dist/assets/Experts-B8du1O0n.js
- fundev/web/frontend/dist/assets/Experts-XM2KlkBf.js
- fundev/web/frontend/dist/assets/History-BNr4y1G6.js
- fundev/web/frontend/dist/assets/History-DBTrfEZu.js
- fundev/web/frontend/dist/assets/ListItem-CMixY7dv.js
- fundev/web/frontend/dist/assets/ListItem-bA-ocGkm.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-DGjW1pcS.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-pkxrUAa6.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-C957U4KH.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-Cx2nGcuI.js
- fundev/web/frontend/dist/assets/MobileNav-DJBwjlWi.js
- fundev/web/frontend/dist/assets/MobileNav-Dr2q_ANk.js
- fundev/web/frontend/dist/assets/Parking-CPcfylXF.js
- fundev/web/frontend/dist/assets/Parking-Ct4HOETJ.js
- fundev/web/frontend/dist/assets/Preferences-CeC56wP1.js
- fundev/web/frontend/dist/assets/Preferences-CrPtAV9o.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-BJJmKhjo.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-Bi8Ei4yK.js
- fundev/web/frontend/dist/assets/Reader-BnfgElZ5.js
- fundev/web/frontend/dist/assets/Reader-DuUNWLB2.js
- fundev/web/frontend/dist/assets/Review-DuV5Apq4.js
- fundev/web/frontend/dist/assets/Review-u155Hvq0.js
- fundev/web/frontend/dist/assets/RunControl-B-r3ddQ_.js
- fundev/web/frontend/dist/assets/RunControl-CCu5dQjd.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-B66b62c8.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-_DLJ6dyc.js
- fundev/web/frontend/dist/assets/Selector-IOddcoSc.js
- fundev/web/frontend/dist/assets/Selector-bSB6oL_H.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-BEr6RATU.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-CJtuXKse.js
- fundev/web/frontend/dist/assets/Settings-CDAEsUql.js
- fundev/web/frontend/dist/assets/Settings-CF0E2Xrn.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-99qs7ibf.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-BTIoFiwG.js
- fundev/web/frontend/dist/assets/Table-BZdDaaL-.js
- fundev/web/frontend/dist/assets/Table-aFHP3-kR.js
- fundev/web/frontend/dist/assets/TextArea-C1RIn7uN.js
- fundev/web/frontend/dist/assets/TextArea-jt_9zu4P.js
- fundev/web/frontend/dist/assets/ToastViewport-B8YKDrta.js
- fundev/web/frontend/dist/assets/ToastViewport-a7IetLdR.js
- fundev/web/frontend/dist/assets/Tools-B6wM4rUD.js
- fundev/web/frontend/dist/assets/Tools-C8IEXUZy.js
- fundev/web/frontend/dist/assets/boxHold-7ECXFegk.js
- fundev/web/frontend/dist/assets/boxHold-CqnEyVkX.js
- fundev/web/frontend/dist/assets/cutText-CfTa6Sk3.js
- fundev/web/frontend/dist/assets/cutText-CkXx6-CD.js
- fundev/web/frontend/dist/assets/index-BAX8pqmd.js
- fundev/web/frontend/dist/assets/index-Bbw14mO6.css
- fundev/web/frontend/dist/assets/index-C2Bw5xMw.css
- fundev/web/frontend/dist/assets/index-ZyD16Ahf.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-CFP8vDg5.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-Cea9Bz2t.js
- fundev/web/frontend/dist/assets/useIndicator-DGxrfSNV.js
- fundev/web/frontend/dist/assets/useIndicator-HCfJiprl.js
- fundev/web/frontend/dist/assets/useScrollableArea-BJlZyMb4.js
- fundev/web/frontend/dist/assets/useScrollableArea-DYMx85ye.js
- fundev/web/frontend/dist/index.html
- fundev/web/frontend/src/Evidence.tsx
- fundev/web/frontend/src/Review.tsx
- fundev/web/frontend/src/RunControl.tsx
- fundev/web/frontend/src/api.ts
- fundev/web/frontend/src/common.tsx
- fundev/web/frontend/src/layouts/Preferences.tsx
- fundev/web/frontend/src/layouts/Workspace.tsx
- fundev/web/frontend/src/main.tsx
- fundev/web/frontend/src/pages/History.tsx
- fundev/web/frontend/src/pages/Overview.tsx
- fundev/web/frontend/src/pages/Reader.tsx
- fundev/web/frontend/src/pages/Settings.tsx
- fundev/web/frontend/src/style.css
- fundev/web/frontend/src/workflow.ts
- fundev/web/frontend/test/workflow.test.ts
- fundev/web/inspection.py
- fundev/web/local_session.py
- fundev/web/rate_limit.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_web_console_recovery.py
- tests/unit/test_source_inventory.py
- uv.lock

## 验证与未验证

- Windows、Python 3.14、锁定依赖。隔离用户目录后，pytest 定向运行 test_find_available_port、test_web_api_write_boundaries、test_web_api_proof_pack_target_binding、test_web_api、test_source_inventory、test_contribution_policy 共 235 通过、1 跳过。调整后补跑控制台、缓存剪枝、端口及宿主运行状态等 16 项，全部通过，部分与前者重叠。
- Node 25.8.1，npm ci、lint、test（15 项）、build 通过。隔离项目的 Chromium 验证了四项完成、第五项待办、无 Web 运行时的文档预览、授权链接清除和刷新、390 像素布局、手动审查与取消。审查时一次健康请求用时 29 毫秒，退出后活动检查为零。截图存于本地 output/playwright/。独立 wheel 安装后首页和摘要可用，真实终端可签发链接。
- 桌面项目源码清单只读对照，按规格检查原排除规则候选 73,325 个，识别 Cargo 缓存后为 639 个。未对其执行审查、写入或启动运行。未进行跨平台全量回归。
- fundev enforce validate 未识别仓库源码目录并跳过，不能作为通过证据。fundev quality 重跑 55.5/100，低于 90，报告见 output/fundev-quality-gate.md，版本一致性、核心文档和完成前验证证据未通过。专项验证不代表发布验收。

- 5.2.0 发布前补测。真实项目只读浏览器运行没有发起业务写入，三个文档和九项阶段均可打开。隔离副本复现审批返回 409 且配置仍被改写，修复后原始字节不变、未建运行。无效阶段 400 也覆盖。审查过程中采集多次健康请求，两个评估均返回 200。运行历史切换曾因静态文件和健康探测与业务请求共用额度而报 429，增加限流分组回归。版本与公开文档检查、Ruff、发布类型检查均以本批实际结果及对应 CI 为准。未将本地项目质量报告当作包发布预检。

- 端到端复测中隔离副本完整审查用时 182.7 秒，同期 161 次健康请求最慢 179 毫秒。默认请求限额下可回读配置和未决事项、退回和重新确认夹具文档、完成离线需求研究、从历史返回项目，未再出现 429。浏览器无脚本错误，结束后活动检查为零。
- PR 首轮 Ubuntu 测试发现 UI 审查同步化影响两处直接异步调用。保留异步函数入口，使用工作线程读取。两个原失败用例连同版本、文档、控制台回归共 59 项通过，未修改原测试与验收条件。最终矩阵以新提交的远端结果为准。

## 决定与回退

按用户要求在 ocx/web-console-recovery 独立工作区实现，待远端检查和发布预检。保留原全局安装与示例项目。停用独立安装即可切回原有命令。源码回退限于本批差异，前端源码与对应的哈希构建产物需同时恢复，保留其他改动。
