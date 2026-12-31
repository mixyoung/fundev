# DSH 项目接入与工作项权限

## 问题与现有覆盖

基线 0bf46ce6286d48975e867a91bcffa9e3705d0838。DSH 插件曾从规则块、内置技能、协议残留或原会话目录推断强制管理。已复现普通项目误拦、子目录及跨项目文件目标漏拦、状态查询与执行不一致。旧测试甚至要求仅有内置技能时拒绝编辑。保留原生工具执行链、原生身份与 Core 阶段检查。

## 来源与适用条件

- 2026-12-31 用户在确认基线和三份文档的请求后回复“确认，继续实施”。适用 DSH-01 至 DSH-09，涵盖接入策略、任务权限、CLI 与已支持原生检查的宿主，不包括发版或修改个人配置档。
- [DSH 工具接口](https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/master/packages/core/tools/README.md)与[技能发现](https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/master/packages/skill/skill-filesystem/README.md)用于核对机制，实际组件验证限定 0.4.0-rc.1。本机 0.4.1-alpha.1 超过现有插件兼容声明。
- 项目约束来自贡献准则、职责归一原则、风险驱动测试与接口兼容指南。差量依据见 output/dsh-project-governance-baseline-audit.json 和同前缀四份文档。

## 取舍与核心影响

项目安装回执决定默认管理策略。原生插件负责收集目标和审批后复核，Python Core 负责判断任务与归属。无关目录不启动 Python，旧项目有项目级记录但未标模式时保留强制。明确的任务绑定独立保护，工作项版本冲突不得接管。保留两处人工确认、标准与冲刺差异及质量阈值。只读命令限制在受支持形式，无法审查独立终端或任意脚本的内部行为。对其他宿主保留原 Hook 协议，拒绝不支持的模式操作。

## 本轮增补决定

维护者随后明确要求完成 DSH 0.4.1 专项适配、独立复审和质量整改，再升级本机。授权包含本地受管安装的备份、替换与回退，不含远端发布、覆盖其他项目及修改 DSH 兼容豁免。5.5.1 是现有源码基线，本机使用该基线的本地构建，不能把它当作官方已发布制品。具体安装和最终复审结果以输出目录的实测记录为准。

本机 DSH 0.4.1-alpha.1 的桌面 asar 组件核对来源为 [DSH 0.4.1-alpha.1](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.1-alpha.1)。只增加这个精确版本，不推断其他预发布或稳定版本。独立复审发现项目边界、补丁解析、配置损坏、授权持续时间、旧核心配对和跨会话修订等缺口。按原门禁修正，保留原始失败和复测证据。明确绑定的专项验收以同一工作项已确认的四份文档和实际包版本为准。仍校验文件归属、摘要、版本、执行前后身份，项目级验证沿用原产品文档比对。没有修改 90 分门槛和独立性要求。

另核对两条静态审查误报。项目链接中的 governance 被识别为 Go，改为核对语言名边界，仍检出中文正文紧邻的 Go、Go 版本号与 Golang。插件正则的 exec 方法被当成动态代码执行，改用等效的字符串匹配。保持红队扫描规则和阈值不变。

## 本次正式版本

维护者明确要求提交、推送、发布新版，并让本机使用正式制品。依据版本规范，本次新增项目管理命令和工作项交接，保持原接入接口，选择 5.6.0。此前的同号本机构建、独立审查和质量评分仅记录原开发候选。5.6.0 以最终受保护主线提交的云端测试、预检、构建回执及实际发布结果为准。按既有渠道核对 GitHub、PyPI、npm 和官网；独立 npm 引导器维持自己的版本号。保留历史版本和用户配置，不覆盖旧标签。

2027-01-01 版本、公开安装文档、技能、DSH 清单、安装及贡献专项 137 项通过。另跑 15 项调度检查，验证未接入、强制和按需项目。正式发布前，以新包清单重新核验引用该清单的任务，保持原来确认文档与其他工作项不变。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .github/workflows/ci.yml
- CHANGELOG.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUALITY_GOVERNANCE.md
- docs/QUICKSTART.md
- docs/README.md
- docs/plugin-market/index.json
- docs/product/fundev-architecture.md
- docs/product/fundev-prd.md
- docs/releases/5.6.0.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/cli_governance_mixin.py
- fundev/cli_host_commands_mixin.py
- fundev/cli_parser_mixin.py
- fundev/dsh_operator.py
- fundev/enforcement/hook_runner.py
- fundev/enforcement/native_gate.py
- fundev/host_diagnostics.py
- fundev/integrations/dsh_plugin/docs/DETAIL.md
- fundev/integrations/dsh_plugin/index.js
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/dsh_plugin/policy.js
- fundev/integrations/dsh_plugin/setup.js
- fundev/integrations/dsh_plugin_bridge.py
- fundev/integrations/dsh_plugin_copy.py
- fundev/integrations/dsh_plugin_snapshot.py
- fundev/integrations/install_manifest.py
- fundev/integrations/manager.py
- fundev/project_policy.py
- fundev/reviewers/architecture_drift.py
- fundev/work_item_identity.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- scripts/verify_fundev_project.py
- tests/integration/dsh_native_scope.mjs
- tests/integration/dsh_write_gate.test.mjs
- tests/unit/test_architecture_drift_negation.py
- tests/unit/test_dsh_bundle_manifest.py
- tests/unit/test_dsh_project_policy.py
- tests/unit/test_quality_scope.py
- uv.lock

## 验证与未验证

本轮通过本机 app.asar 提取并逐文件校验运行组件。未改版的清单在实际兼容检查中遭拒绝，修改后 0.4.1-alpha.1 通过，未使用豁免。只读复审由独立上下文执行，首次暴露的嵌套项目、补丁缩进和主目录展开均加入回归。随后补齐 Git 工作树反向指针、授权复核、只读回合结束、已有解释器下的接入确认和过期修订验证。组件脚本区分项目与绑定工作项，不放宽项目级验证。

0.4.1 环境复测位于 output/dsh-project-governance/dsh041。final.xml 有 656 项通过，finalnode.log 有 51 项通过、1 项 POSIX 用例在 Windows 跳过。gates.xml 是其中 15 项调度用例的额外复跑。combined.xml 只作格式归一和任务证据关联。11 项任务逐项核验，变更的 18 个 Python 文件通过静态类型检查。新轮包与 npm 包内 10 个插件文件和源码一致。隔离环境以旧包接入、新包更新、显式切换、再安装、停用和原包回退完成验证。独立复审定稿、综合质量及本机切换另存结果；没有使用历史复审替代当前验证。

下列为首批验证基线。

Windows，Python 3.14.3，Node 25.8.1。安装隔离于测试目录，使用受支持的 DSH 0.4.0-rc.1 真实命令和工具组件，脚本模拟会话。正例包括普通项目写入、按需释放、有效交接；反例包括跨目录修改强制项目、旧会话、审批失效、组合命令与并发交接。回归原始记录保存在 output/dsh-project-governance/ 下。Python 轮包与 npm 包已构建，关键文件和工作区逐字节一致。未做真实桌面交互、线上部署、发布或全量 Ubuntu 回归。

定向回归使用 python -m pytest -o addopts="" 和 node --test。regression.xml 记录 601 项通过，runtime.log 记录 45 项通过、1 项 POSIX 符号链接测试在 Windows 跳过。单独复跑 10 项工具调用检查得到 dispatch.xml；只将这份 Node 报告的平铺用例包入标准 testsuite，与原 Python 用例一起组成 combined.xml，保留原始数据，不重复计数。9 个任务由 Core 的 verify_task 校验并关联实现文件，复核无未通过项。另核对 Ruff、Black、mypy、严格归一性、技能同步与 Spec 校验。

早期测试暴露旧文档确认记录会卡住后续任务，已按工作项隔离并验证新任务重新进入草稿阶段。隔离解释器缺依赖和 Git 测试进程环境差异已在测试环境内处理。未改用户级设置。版本沿用本地开发基线 5.5.1，变更记录列在未发布部分，不能用这些本地制品替换正式版。

审查中间版 a470dd5e 的结果不沿用至后续修改。静态误报修正后重新运行测试，approved.xml 记录 662 项通过，native-final.log 记录 DSH 0.4.1-alpha.1 组件与 Node 51 项通过，跳过 1 项 POSIX 专项。dispatch-final.xml 中 15 项为同一批调度用例复跑。核验全部 20 个 Python 文件的 Ruff、Black、mypy，严格归一性与技能同步通过。组件、完成前验证、最终指纹复审与安装按实际结果另存。

独立复审对 aec7d04b 提出一项低风险缓存兼容问题。技术名边界变化后，同一项目输入不能沿用第三版检查结果。将架构漂移规则修订号从 3 递增至 4，加入旧报告失效与只读复算用例。最终复审和综合质量只接受重新绑定后的指纹。

## 决定与回退

按用户确认的三份设计实施。旧回执读取不做迁移，模式更改由用户明确选择。回退前先核对工作项并停止新操作，保留项目清单及状态历史，成对还原 Core 与插件版本。仅在无活动任务时按项目和宿主恢复原模式。旧版会重新应用文件标记规则，不应当作修复成功。
