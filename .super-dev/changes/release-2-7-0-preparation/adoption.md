# 2.7.0 发布准备维护记录

## 问题与现有覆盖

用户的本轮 Goal 已明确批准：以 `23ddc4d19897d370c322879ecb9da2b7fe1af98c` 主线为起点，准备 2.7.0、统一 GitHub Release-only、修复交付冒烟和旧制品覆盖问题，验证后通过受保护 PR 合入。该授权不包含正式发布、标签写入、部署或 DSH/真实模型/虚拟机测试。

2026-11-30 的本地发布审查已经证明：已有 CI 通过不能替代包发布预检；离线交付冒烟缺少真实浏览器证据，维护脚本仍有 PyPI 路径和覆盖同名 Release 附件的分支，当前版本仍是已经发布过的 2.6.0。

这是独立的仓库维护批次，不启用 Super Dev 工作流，不切换当前 DSH 工作项，也不借用旧任务的确认或质量记录。

## 来源与适用条件

- 当前用户 Goal、项目贡献准则与发布手册中的 GitHub-only、不覆盖历史制品、固定版本验证规则。
- `scripts/check_delivery_ready.py`、发布脚本及实际失败回执，而非历史报告中的成功摘要。
- 官方 Playwright Python 文档：https://playwright.dev/python/docs/library 、https://playwright.dev/python/docs/test-assertions 。本地实际开发测试版本为 1.65.2；只用于隔离的维护冒烟，不进入普通运行时依赖。
- uv 单包更新文档：https://docs.astral.sh/uv/concepts/projects/sync/ 。锁定解析发现 `primp 1.2.2` 被上游撤回，原因为并行客户端初始化死锁；只选择未撤回的相邻补丁 1.2.3，没有同时升级其他运行时依赖的主版本。

浏览器夹具只适用于包维护检查；它不是用户业务实现，不提供视觉模型评审，也不是 DSH 实机或全宿主认证证据。正式宿主兼容要求仍按原有适用范围处理。

## 取舍与核心影响

- 不改变主流程、确认权、生产质量阈值或证据有效性规则。真实浏览器运行前冻结输入，执行后使用原 `UIReviewEvidence` 导入；不能把捕获时点移到运行后以掩盖变化。
- 临时夹具保留生成契约的全部页面、状态与视口矩阵，实际执行导航、鼠标/键盘交互、状态检查和截图，核对实际网络响应与源文件字节。失败或浏览器不可用不会确认预览。
- 原冒烟本来只检查交付打包链路，其临时质量排除说明保持显式；它不被提升为产品质量通过。没有修改真实项目的策略或确认。
- 浏览器用户目录移到临时项目之外，避免 Windows 输入法等运行日志进入源码摘要；不为此放宽源码身份排除规则。
- 发布入口默认只准备本地制品。PyPI/TestPyPI 直接拒绝；已有标签/Release、调试跳过参数、非远端主线提交均阻断外部写入。
- 同时核对包元数据、声明成员、当前源文件、提交、构建回执与附件摘要；拒绝包中夹带未声明或本地文件。不把普通回执宣称为密码学签名。独立只读复核发现关键元数据仍可能错配，新增反例后将依赖、Python 约束、可选组和命令入口与 pyproject.toml 对照；条件标记只做语法结构比较，不执行为代码。
- 本轮实际第三方审计命中 8 个已安装包的漏洞记录，按给定修复版本提高 anyio、certifi、urllib3、setuptools、black、msgpack 和审计缓存锁的下限。filelock 安全版要求 Python 3.11，故只在 3.11+ 维护环境安装审计工具；产品 3.10 运行与原测试矩阵不变，不使用漏洞忽略列表。Pillow 仅是额外本地检验工具，修复当前项目虚拟环境版本，不加入产品依赖。
- 旧 requirements.lock 与当前声明不一致，已同步到受检直接依赖及安全约束，移除不再由本产品使用的旧依赖项；Dockerfile 补齐原漏复制的 README/LICENSE 构建输入。没有启动 Docker、虚拟机或部署，不能据此宣称容器运行已验证。
- 活跃版本统一从运行时版本引用，项目元数据及锁文件同步到 2.7.0。生成副本仅在仓库内更新，不安装到用户宿主。历史迁移识别、旧版说明和独立插件协议不批量替换。
- 修正 Windows 测试定位 Git Bash 的方法，避免整组测试被错误跳过。CI 加入实际浏览器依赖与直接冒烟证据，并让已有格式标准真正阻断；没有缩小测试范围、提高单项测试时限或降低业务性能阈值。

## 改动范围

- .super-dev/changes/release-2-7-0-preparation/adoption.md
- .agents/skills/super-dev/SKILL.md
- .agents/skills/super-dev-seeai/SKILL.md
- .claude/skills/super-dev/SKILL.md
- .dsh/skills/super-dev/SKILL.md
- .dsh/skills/super-dev-seeai/SKILL.md
- plugins/super-dev-claude/skills/super-dev/SKILL.md
- plugins/super-dev-codex/skills/super-dev/SKILL.md
- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
- .github/workflows/ci.yml
- CHANGELOG.md
- CLAUDE.md
- CONTRIBUTING.md
- Dockerfile
- requirements.lock
- docs/PUBLISHING.md
- docs/RELEASE_RUNBOOK.md
- docs/releases/2.7.0.md
- pyproject.toml
- uv.lock
- super-dev.yaml
- super_dev/__init__.py
- super_dev/cli.py
- super_dev/branding.py
- super_dev/cli_governance_mixin.py
- super_dev/cli_parser_mixin.py
- super_dev/config/manager.py
- super_dev/creators/document_generator.py
- super_dev/deployers/delivery.py
- super_dev/skills/skill_template.py
- scripts/check_delivery_ready.py
- scripts/delivery_smoke_browser.py
- scripts/check_release_artifacts.py
- scripts/release.sh
- scripts/publish.sh
- tests/fixtures/delivery_smoke/index.html
- tests/fixtures/delivery_smoke/styles.css
- tests/fixtures/delivery_smoke/app.js
- tests/unit/test_delivery_browser_smoke.py
- tests/unit/test_release_artifact_binding.py
- tests/unit/test_release_script_routing.py
- tests/unit/test_release_version.py
- tests/support/skill_version_comparison.py
- tests/unit/test_skill_version_comparison.py
- tests/unit/test_offline_version_notifications.py
- tests/unit/test_dsh_integration.py
- tests/unit/test_dsh_primary_bridge.py

## 验证与未验证

证据目录为 `output/release-2.7.0/`，仅是本地维护回执，不更新产品实际流程状态。

- `delivery-smoke-red/`：原交付冒烟失败复现，退出 1，输入摘要不变。
- `release-routing-red/`：最初 15 项因 Git Bash 路径问题跳过，没有计为通过；修正路径后 `release-routing-red-executed/` 得到 8 失败、7 通过。
- `release-routing-green/`：首轮发布安全实现 32 项通过，包含不调用真实发布工具的反例与正常准备路径。
- `delivery-browser-first/`、`delivery-browser-second/` 保留初次浏览器回调问题和运行日志污染临时源码摘要的失败；`delivery-browser-isolated/` 的 7 项实际浏览器/保护回归通过。
- `artifact-members-red/`：三个非声明制品成员反例先失败；后续修复不通过删除断言来接受夹带内容。
- 独立只读复核发现元数据绑定缺口；`artifact-metadata-red/` 四个依赖/Python 约束/命令入口反例全部失败，修复后 `artifact-metadata-green/` 的 20 项相关回归通过。
- 当前 2.7.0 与安全修复依赖的组合：`release-270-final-targeted/` 73 项通过，输入摘要不变；`final-types/` 覆盖 255 个产品/发布脚本文件且无类型问题。严格 Black、生产及测试目录 Ruff、贡献范围和仓库 Skill 同步检查通过。
- 原依赖审计失败记录保留在 `dependency-audit/`。修复后同时覆盖本地全部第三方包及跨平台锁文件，共 101 个不同包/版本组合，零已知漏洞记录、零第三方跳过；没有向公共漏洞查询发送本地项目标识，也没有使用漏洞忽略列表。
- 按现有项目画像仅检查 claude-code，原有四类接入检查全开，实际文件兼容评分 100、ready 1；只读保护确认没有网络、宿主/模型进程或接入文件修改。这是结构性兼容证据，不是实际模型会话或 DSH 验收。
- 阶段性绿色结果不作为修改后代码的完整发布验证。全量、最终提交上的构建/安装升级和 Windows/Linux CI 仍须收齐；旧的 provisional 制品在依赖下限变化后不得作为最终包。
- 提交后自动安全复核指出生成的 setup.cfg 未核对内容。`generated-setup-config-red/` 三个反例复现；现仅允许生成的空 tag_build/tag_date=0，受跟踪配置则逐字节匹配源文件。`generated-setup-config-green/` 65 项发布/制品/版本回归通过，包含正常配置兼容和被篡改配置拒绝。
- 核对 GitHub 官方上下文可用性后，CI 作业级浏览器路径改用 github.workspace，避免在不支持 runner 上下文的位置阻止工作流启动；对应回归保留。
- 首轮完整 CI（57afc54）中，三个 Linux 全量任务均为 4362 通过/5 失败/30 跳过，三个 Windows 完整单元任务均为 3800 通过/5 失败/2 跳过，安全快照无变化。五个失败全部是当前模板被要求仍输出 2.6.0；历史渲染器与原始哈希自身通过。保留所有历史代码、大小、哈希和正文比较，仅在当前版本已正确输出的前提下，允许两个精确发布元数据位置在比较时映射为历史版本，并增加正文篡改/版本错误反例；`historical-version-comparison/` 21 通过。没有用当前模板生产旧安装夹具。
- 本机额外 Python 3.13 整组单元运行达到 1800 秒上限，证据不完整；没有计为通过，也没有改变原 CI 的时限或覆盖范围。后续若使用本地分组，必须明确其口径并核对完整收集集合。
- 后续 CI 的独立 Linux 冒烟在预览确认后检测到版本变化。本地诊断确认临时用户目录位于源码范围，且包含运行时版本缓存；`offline-cache-boundary-red/` 复现 3 个离线命令仍查询版本的反例及用户目录位于源码内的反例。维护冒烟改为独立的临时用户目录，离线 CLI 只关闭非必要的联网更新提示；真实浏览器、输入摘要和预览门不放宽。原始浏览器记录补充贡献文件摘要，测试制品保留不含凭据的隐藏状态以便诊断。`offline-cache-boundary-green/` 11 项通过，包括浏览器完成后继续写入用户缓存仍保持运行证据有效，原源码变更失效反例仍保留。
- 当前尚未执行正式发布、部署、DSH 实机或真实模型测试。无法在授权内取得的必要宿主证据必须保留为受阻，不能使用合成输入替代。

## 决定与回退

采用以上范围，依据是当前用户明确提交的 2.7.0 Goal，而非旧任务时间或其他执行者的判断。实际发布仍需单独授权。

若本批无法满足既有准入，停止发布准备的通过声明；保留失败回执并继续处理已授权修复。回退以本批提交为单位恢复维护实现，不移动已有标签、编辑 Release、覆盖旧附件或撤销用户原图。原工作项状态、参考线、stash、冻结原件和本地账本不在删除范围。
