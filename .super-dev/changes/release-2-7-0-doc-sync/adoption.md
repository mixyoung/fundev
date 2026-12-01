# 2.7.0 发布后文档同步记录

## 问题与现有覆盖

2.7.0 已正式发布，但 README、安装说明和发布入口仍显示 2.6.0 或“2.7.0 待发布”。用户在获知这一后续项后明确回复“授权处理后续工作”。本批仅同步这些活跃文档，不重做发布准备，不激活历史 Super Dev/DSH 工作流。

## 来源与适用条件

依据为本仓库公开的 [v2.7.0 Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.0)：发布时间 `2026-12-01T00:17:51Z`，标签对应提交 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`。发布准备和发布后验收均已有实际回执，公开附件、生产更新渠道及隔离安装已核验。

仅将已确认发布事实用于当前版本说明、默认安装和升级入口。不将历史版本、固定旧版本的复现/回滚示例、旧验证记录或 DSH 实机验收改成当前版本事实。

## 取舍与核心影响

纯文档维护，不修改产品代码、依赖、Skill 模板、主流程、确认权、质量阈值或测试预期。`CLAUDE.md` 仅更新生成规则区块之外的版本概览，因此按受控文件要求记录本批范围。

默认安装仍使用已发布 GitHub 标签；保留安装说明中明确标注的历史 2.6.0 回滚示例、README_EN 的 2.4.0 历史能力段及 CHANGELOG 旧版本记录。用户图片、图片引用与展示参数保持原样。同步文档不会移动 `v2.7.0` 或替换发布附件；主线后续文档提交不改变发行版本的来源。

## 改动范围

- .super-dev/changes/release-2-7-0-doc-sync/adoption.md
- README.md
- README_EN.md
- CHANGELOG.md
- CLAUDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/releases/2.7.0.md

## 验证与未验证

本批基线为 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`。检查当前版本与链接、完整差异范围、历史段和图片引用保全、生产源码/依赖/模板未变，以及原发布标签、附件和真实工作项状态未被改写。

本地实际检查：

- `python scripts/check_contribution_policy.py --base 8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc` 通过；`python scripts/sync_super_dev_skills.py` 报告仓库副本一致，没有执行同步写入。
- 在隔离用户目录运行版本和贡献规则回归：`pytest tests/unit/test_release_version.py tests/unit/test_contribution_policy.py -q`，39 项通过，输入摘要不变。原始回执在 `output/release-2.7.0/post-release-doc-regressions/`。
- 生产/测试目录 Ruff 通过；按原 CI 范围的 `black super_dev/ --check --quiet` 通过。
- 本批文档专用只读检查通过：范围限定为列出的8个文件，8份图片字节一致、18处图片引用/展示参数不变，旧 CHANGELOG、英文2.4.0历史段及2.6.0回滚示例保留；新增相对链接存在，发布标签/附件身份和真实工作项状态不变。回执在 `output/release-2.7.0/post-release-docs/`。

额外将 Black 扩展到整个测试目录时，两份未改动文件 `tests/unit/test_check_reference_updates.py`、`tests/unit/test_redteam.py` 报告既有格式差异；已核对与本批基线一致。该额外检查不计为通过，未修改测试文件或缩小原 CI 范围。完整远端 CI 以本 PR 的实际检查为准，不用旧发布 PR 的结果代替本批检查。

没有重新构建或替换已发布附件，没有执行部署、全局安装、DSH/真实模型/虚拟机测试。

## 决定与回退

按用户对发布后文档后续项的明确授权采用此纯编辑同步；不是新的产品或架构决定。通过受保护的文档 PR 合入，不直接推送主线。若需撤回，只回退本批文档提交；不删除或移动已发布标签、覆盖 Release 附件或改写旧 DSH 工作项。
