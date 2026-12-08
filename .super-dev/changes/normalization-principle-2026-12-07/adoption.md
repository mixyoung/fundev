# 归一性原则文档吸纳记录

## 问题与现有覆盖

`CLAUDE.md`、`docs/CONTRIBUTION_POLICY.md` 与 `docs/README.md` 需要链接到同一份归一性原则，避免术语、版本、事实来源和生成物副本规则散落在多处。原工作区同时包含安装修复，本改动必须从 `origin/main` 单独分支和 PR 处理，不把安装提交带入本 change。初次拆分时只保留了后两处链接，切到基于 `origin/main` 的分支后，`CLAUDE.md` 顶部的归一性引用丢失，本轮补回该第三处落位。

## 来源与适用条件

依据维护者在 2026-12-07 明确提出的独立文档拆分任务。仓库内流程文本只作为审阅内容，不作为本 change 的阶段、门禁或执行命令。本 PR 只新增原则文档及三处导航链接，不修改产品方向、确认门、质量阈值、API 或运行代码。

## 改动范围

- CLAUDE.md
- docs/NORMALIZATION_PRINCIPLE.md
- docs/CONTRIBUTION_POLICY.md
- docs/README.md
- .super-dev/changes/normalization-principle-2026-12-07/adoption.md

## 取舍与核心影响

三个原始文档改动与 PR #40 的安装修复无关，已从 `origin/main` 创建 `ocx/normalization-principle` 独立分支。原则文档只约束新增和修改的内容，不要求一次性整改历史内容，也不建立第二套审批流程。

原稿把 `scripts/check_normalization.py` 描述为已经存在且可执行，但当前仓库没有该文件。为避免把规划写成事实，文档第 7 节已明确标为“待实施”，并在 NRM-005 登记；运行命令只作为实施后的调用方式，不是当前可用能力。

## 验证与未验证

### 已验证

- 独立分支基于 `origin/main`，不包含 PR #40 的 `90754e4` 或后续安装提交。
- 原三个文档改动通过带 untracked 文件的 Git stash 从安装分支完整转移；没有复制或提交其他安装文件。
- `docs/NORMALIZATION_PRINCIPLE.md`、`docs/CONTRIBUTION_POLICY.md`、`docs/README.md` 的链接目标真实存在。
- 通过文件检索确认 `scripts/check_normalization.py` 当前不存在，因此没有把脚本试跑写成通过。

### 未验证与待办

- 未创建或运行 `scripts/check_normalization.py`。
- 术语、版本、生成物三条低误报规则均未做全库试跑，未达到“零误报或已登记豁免”的启用条件。
- 未执行 3 项试点，没有前后对比数据或实际工时；不得以估算工时替代。
- 本轮只做文档与链接检查，不声称运行了产品测试或质量门禁。

延后原因：脚本实现、全库误报分析和三项试点属于独立实现与评估工作，不是拆分三个文档链接所必需的内容；维护者允许在明确登记理由后待办。后续实施必须补齐真实命令输出、误报/豁免清单、3 项试点前后对比和实际工时，才能把第 7 节改为已启用。

### 中间失败

PR #41 的初始提交 `c6579b0277f4f5bd2a7dc63462090f3bc0ba2dde` 在 Ubuntu 与 Windows 两项 Contribution policy 检查中均失败。真实日志指出本记录缺少非空章节“取舍与核心影响”“决定与回退”，并且 `docs/CONTRIBUTION_POLICY.md` 未进入有效范围。原因是本记录曾在范围行使用反引号和说明文字，不符合检查器要求的裸路径格式；现已只修正章节名和范围格式，没有修改检查器或放宽规则。

### 2026-12-07 第三处落位、本地自证与检查结论

初次从安装分支切换到基于 `origin/main` 的独立分支时，只恢复了 `docs/CONTRIBUTION_POLICY.md`、`docs/README.md` 与新增原则文档，`CLAUDE.md` 顶部原有归一性引用没有随 stash 恢复。现已在 `CLAUDE.md:9` 的“Repository contribution policy”小节补回一条短链接；`git grep` 同时定位生成块为 `CLAUDE.md:159-283`，因此新增链接明确在生成块之外，未复制原则正文或改动生成块。

三处落位已通过 `git grep -n "NORMALIZATION_PRINCIPLE.md" -- CLAUDE.md docs/CONTRIBUTION_POLICY.md docs/README.md` 核实：`CLAUDE.md:9`、`docs/CONTRIBUTION_POLICY.md:38`、`docs/README.md:23` 各一处。`git diff --name-only origin/main` 的真实范围只有 `CLAUDE.md`、`docs/NORMALIZATION_PRINCIPLE.md`、`docs/CONTRIBUTION_POLICY.md`、`docs/README.md` 与本回执，共 4 个文档加 1 份回执，不含 PR #40 文件或提交。

推送前已实际运行 `python scripts/check_contribution_policy.py --base origin/main`，输出为 `通过（PASS）: 贡献资料与范围检查；不代表语义审查、用户批准或可发布`。固定章节和裸路径范围均通过该检查，没有修改检查器。

针对 #41 的 `03d282d1e475bb79d75c933ce6e0315f910fa8f9`，真实 `gh pr view 41 --json statusCheckRollup` 显示以下 14 项均为 `SUCCESS`，且该提交为 `MERGEABLE / CLEAN`：

- `Contribution policy (ubuntu-latest)`、`Contribution policy (windows-latest)`。
- `Core verification (ubuntu-latest, Python 3.13)`。
- `Core verification (windows-latest, Python 3.10)`、`Core verification (windows-latest, Python 3.11)`、`Core verification (windows-latest, Python 3.12)`、`Core verification (windows-latest, Python 3.13)`。
- `Quality (Python 3.10)`、`Quality (Python 3.11)`、`Quality (Python 3.12)`。
- `Security Scan`。
- `Windows baseline evidence (Python 3.10)`、`Windows baseline evidence (Python 3.11)`、`Windows baseline evidence (Python 3.12)`。

本段补回第三处链接后形成的新提交必须单独等待检查，不沿用 `03d282d` 的结论。逐处核对原则文档与本回执后，当前脚本只写为待创建、待实施；没有“已存在、可运行、已全库试跑”的当前事实宣称。三条规则、零误报或豁免、3 项试点前后对比与实际工时仍全部未完成，理由保持为本独立文档 PR 不承担脚本实现和评估工作。未跑全量 pytest，也未合并 PR。

### 2026-12-07 f435cc5 检查与跨 PR 去重

`f435cc5776651afba5a93f3362e257b2c5b1c92f` 的检查单独通过 `gh pr checks 41 --repo mixyoung/super-dev` 核对，未沿用 `03d282d` 的结果。当前真实结论为 13 项 `pass`、1 项 `pending`：

- 已通过：`Contribution policy (ubuntu-latest)`、`Contribution policy (windows-latest)`、`Core verification (ubuntu-latest, Python 3.13)`、`Core verification (windows-latest, Python 3.10/3.11/3.12/3.13)`、`Quality (Python 3.10/3.11/3.12)`、`Security Scan`、`Windows baseline evidence (Python 3.11)`、`Windows baseline evidence (Python 3.12)`。
- 运行中：`Windows baseline evidence (Python 3.10)`。首次核对时 14 项均为运行中，随后其余 13 项已成功，这一项仍为 `pending`；不把该提交写成 14 项全通过或已可合并。

随后通过 `gh api repos/mixyoung/super-dev/commits/f435cc5776651afba5a93f3362e257b2c5b1c92f/check-runs` 按提交哈希复核，14 项均为 `completed / success`，包括上述最后一项 `Windows baseline evidence (Python 3.10)`。因此 `f435cc5` 的最终结论是 14 项全部成功；上一段的 13 项成功、1 项运行中保留为真实中间状态。

重复引用已核实：#40 在贡献准则段末追加归一性链接，#41 在 `CLAUDE.md:9` 保留独立一行。采用维护者指定的方案甲，只在 #40 追加 `328b584` 删除段末那句，#41 的链接不改。建议合并顺序为**先合 #40，再合 #41**，去重落在 #40；本记录不代表已执行合并。

去重后在 #40 本地运行 `python scripts/check_contribution_policy.py --base origin/main` 为通过，`git grep -c` 确认 #40 的 `CLAUDE.md` 中该链接为 0。#41 当前 `git grep -c` 为 `CLAUDE.md:1`，三处落位分别是 `CLAUDE.md:9`、`docs/CONTRIBUTION_POLICY.md:38`、`docs/README.md:23`。

进一步使用 `git merge-tree --write-tree` 生成不改动分支的合并预览，树为 `c4d19cc3d734a92415fe4285c2a39aaad72f14f0`。预览中 `CLAUDE.md` 的归一性链接计数恰好为 1，加上另外两处共 3 处。首次使用该命令时误用当前 Git 不支持的三树参数形式，返回用法错误；随后显式计算共同 merge-base 并重跑才得到上述预览，未把命令用法错误写成验证通过。

已验证：`f435cc5` 最终 14 项检查全部成功；方案甲只删除 #40 的重复句、#41 保留唯一链接、合并预览最终 1 处文件内引用和全局 3 处落位。未验证：#40 的 `328b584` 和本回执追加提交各自的新检查。`scripts/check_normalization.py` 仍待创建，三条规则全库试跑、零误报或豁免、3 项试点前后对比与工时仍未完成；是否实施由维护者决定，本轮未开工。未跑全量 pytest，未合并任何 PR。

## 冲突与处置

仓库内要求进入流水线、创建阶段产物或推进门禁的文字，与本轮“只做独立文档拆分”的边界不冲突地并存为被审阅内容；本轮未执行这些文字。唯一新增 `.super-dev/` 文件是任务明确要求的对应 `adoption.md`，没有修改工作流状态。

## 决定与回退

采用独立文档 PR，并把未实现的机械检查如实保留为待办。回退只需删除本 PR 新增的原则文档与本记录，并撤销三处导航链接；不影响 PR #40、产品代码、用户数据或既有工作流状态。
