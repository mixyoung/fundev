# DeepSeek Harness 0.4 预发布版适配

## 问题与现有覆盖

维护者要求直接基于 main 完成 DSH 专项适配。基线 f679cf1925e5a6eea3162166a19a9f0d99ebd8c4 的插件声明只允许 `>=0.2.2 <0.3.0`。本机 12 月 27 日的安装记录显示 DSH 0.4.0-alpha.2 拒绝 fundev-dsh 5.2.0。用 0.4.0-rc.1 的官方检查器对基线 5.5.0 复测，同样出现未豁免的 engines.dsh 冲突。原测试固定了旧字符串。此前插件发现索引最高只列出 4.0.2。

## 来源与适用条件

2026-12-29 核对 [DSH 0.4.0-rc.1](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.0-rc.1)、[版本判定源码](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/packages/boot/app-boot/src/plugin-compatibility.ts#L45-L54)、Windows 桌面包同版的 workingDirectory、tools、commands 服务和 [npm 发布清单](https://registry.npmjs.org/fundev-dsh)。只适用于 DSH 原生工具及本机项目。其他宿主、PTC 内部写入和远端执行主机不获得任何新授权。

## 取舍与核心影响

保留历史范围，增加 0.4.0-alpha.1 至 0.4.0-rc.1。终端安装从插件清单读取范围，按已知上下界预检，其他表达式交给 DSH 判定。不设置版本豁免。预检仅在主动启用桌面插件时调用宿主。只读诊断区分登记、选中加载和运行验证。已发布版本的索引按 npm 原始声明生成。

会话切换本地目录时同时检查原始目录和当前目录。已绑定的本地工作项不能转给另一执行主机。DSH 的工具审批返回后复查目录和主机。保留既有 Core 绑定、九阶段、两处人工确认与冲刺模式，未更改评分或授权来源。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/dsh-04-compatibility/adoption.md
- .github/workflows/ci.yml
- .github/workflows/website-pages.yml
- CHANGELOG.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/RELEASE_RUNBOOK.md
- docs/plugin-market/index.json
- docs/product/fundev-architecture.md
- docs/product/fundev-prd.md
- docs/releases/5.5.1.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/cli_host_commands_mixin.py
- fundev/integrations/catalog_mixin.py
- fundev/integrations/dsh_plugin/docs/DETAIL.md
- fundev/integrations/dsh_plugin/index.js
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/dsh_plugin/setup.js
- fundev/integrations/dsh_plugin_copy.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- scripts/sync_dsh_market.py
- tests/integration/dsh_native_scope.mjs
- tests/integration/dsh_setup.test.mjs
- tests/unit/test_dsh_bundle_manifest.py
- tests/unit/test_dsh_plugin_copy.py
- uv.lock

## 验证与未验证

Windows，Python 3.14.3、Node 25.8.1，隔离 HOME、USERPROFILE、DSH_HOME 和临时目录。首次测试有 10 个临时 Git 仓库无法初始化，原因为继承的 GIT_CONFIG_COUNT 缺少对应值。仅在测试进程将其设为 0 后重跑。

- `pytest tests/unit/test_dsh*.py tests/unit/test_version_naming.py tests/unit/test_public_release_docs.py tests/unit/test_ci_test_routing.py tests/unit/test_contribution_policy.py -q` 共 512 项通过。
- `node --test tests/integration/dsh_*.test.mjs` 24 项通过，Windows 跳过 1 项 POSIX 符号链接测试。
- `node --test tests/integration/dsh_native_scope.mjs` 使用独立解释器、临时项目和从桌面包提取的 DSH 0.4.0-rc.1 组件，17 项通过。另用 npm 的 alpha.1、alpha.2、alpha.3 和 rc.1 逐版执行 `--test-name-pattern="DSH "`，验证清单判定和工具调度。实际使用 Cordis、命令注册、原生工具注册、提示和工具调度服务，智能体、会话投影、文件工具及人工决定为测试输入。原有 0.3.0-rc.5 仍可通过版本检查，0.3.0、0.4.0-rc.2 和 0.4.0 未放行。
- `uv build --wheel` 与 `npm pack --ignore-scripts` 的 9 个插件文件逐字节一致。将本地 wheel 装入独立环境，使用桌面包的 runDesktopCli 和随包 pnpm 11.28.5 在临时 desktop 配置档执行安装。doctor 的 copy_ok、config_ok、registered、desktop_enabled 均为真，runtime_status 仍为 unverified。加载该副本后，fundev_status 返回 standard、jam、rules 均为 valid，未绑定工作项的写入被拒绝。
- `python scripts/sync_dsh_market.py` 核对 11 个 npm 正式版本。DSH 0.4.0-rc.1 的 parseMarketIndex 成功解析索引，最高版本为已发布的 5.5.0，保留其发布时的旧范围。归一性专项、技能同步、Ruff、Black 和变更模块类型检查通过。

未运行真实模型回合、用户桌面会话重启验收、其他平台全量 CI 或线上发布。没有变更用户的插件、解释器配置与既有工作流记录。

## 决定与回退

维护者确认以 5.5.1 发布本次修复并升级本机，按要求从 main 快进已有 mixyoung/reference-updates，保留该分支，经受保护的主线 PR 合入。发布准备同步版本、安装文档和宿主技能。官网构建按 npm 实际登记生成索引，校验发布后的内容。上列验证为适配阶段记录，正式发布需在最终主线重新预检。不得覆盖旧版包和标签。需要回退时撤回本批差异，保留用户配置和其他工作项，旧版插件仍会被 DSH 0.4 拒绝。
