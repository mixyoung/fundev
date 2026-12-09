# 归一性可执行检查与三项试点吸纳记录

## 问题与现有覆盖

归一性原则已登记术语、版本、生成物三类机械检查，但 `scripts/check_normalization.py` 原先不存在，也没有全库试跑、反向样例或试点工时。本 change 在独立分支实现三条低误报规则，并完成版本、宿主数量、术语词表三项小范围试点；不进入仓库内任何工作流，不合并 PR。

## 来源与适用条件

依据维护者在 2026-12-07 明确授权的可执行部分任务。`ocx/normalization-principle` 尚未合入，因此本分支从该分支的 `46934eb6a0a418ccd6dfd167f44005b0fa6f9911` 拉出，新 PR 以 `ocx/normalization-principle` 为基线并声明依赖。建议维护者依次处理 #40、#41、本 PR；本 change 不把新提交写回 #40 或 #41。

## 取舍与核心影响

只实现三条规则：术语、版本、生成物。术语扫描限定为文档、直接 CLI 输出字符串和明确的 TSX 文案字段，排除代码标识符、API/JSON 字段、测试断言及登记内容；版本核对 `pyproject.toml`、运行时和项目配置，并要求 Skill 模板继续从 `super_dev.__version__` 派生；生成物直接复用 `scripts/sync_super_dev_skills.py` 的 `collect_mismatches()`，不另写渲染或比较逻辑。

不加入“检测重复实现”类高误报规则，NRM-004 继续留给评审。脚本默认严格返回违规，提供 `--warn` 仅提示；三条规则全库均为 0 命中，但本分支不修改 CI，是否接入阻断由维护者另行决定。首批 10 条术语中只有 3 条由当前自动规则覆盖，其余 7 条明确保留评审覆盖。

试点避开 #40 已修改的 README、官网与安装指南，减少叠加冲突。版本试点修改 `AGENTS.md` 的当前版本表述；宿主数量和术语试点只修改 #41 已新增的原则文档，不做全库替换。

## 改动范围

- AGENTS.md
- docs/NORMALIZATION_PRINCIPLE.md
- scripts/check_normalization.py
- scripts/run_isolated_pytest.py
- tests/unit/test_normalization_checker.py
- .super-dev/changes/normalization-checks-2026-12-07/adoption.md
- .agents/skills/super-dev-seeai/SKILL.md
- .agents/skills/super-dev/SKILL.md
- .claude/skills/super-dev/SKILL.md
- CLAUDE.md
- plugins/super-dev-claude/skills/super-dev/SKILL.md
- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
- plugins/super-dev-codex/skills/super-dev/SKILL.md

## 验证与未验证

### 两个依赖 HEAD 与去重复核

按提交哈希调用 GitHub `check-runs`：`328b584b96fc9a9551fce0366bf252bea8423af3`（#40）与 `46934eb6a0a418ccd6dfd167f44005b0fa6f9911`（#41）各自 14 项均为 `completed / success`，没有以 PR 最新状态替代提交级结论。

`git grep` 与分支内容复核保持：#40 的 `CLAUDE.md` 归一性链接为 0，#41 为 1；#41 的三处落位是 `CLAUDE.md:9`、`docs/CONTRIBUTION_POLICY.md:38`、`docs/README.md:23`。本轮未再修改两边引用。

### 三条规则全库与反向样例

最终实际运行 `python scripts/check_normalization.py`：

```text
SUMMARY terms hits=0
SUMMARY version hits=0
SUMMARY generated hits=0
TOTAL hits=0 mode=strict
```

因此三条规则均为“已实现并全库零误报”，没有待启用的规则；但它们尚未接入 CI，不能写成已成为合并阻断。零命中时没有违规 `file:line` 可列，以上逐项计数就是最终全库结果。

反向样例位于 `tests/unit/test_normalization_checker.py`，分别在临时目录注入 `候选版本`、裸 `PASS`/`FAIL` 和“结果是 PASS”、运行时版本漂移、Skill 字节漂移，同时保留“不能用 PASS/FAIL 关键词推断”的非状态反例。临时目录由测试自动清理，没有修改真实版本或 Skill。与既有 `test_release_version.py` 合并运行，最终真实结果为 `11 passed in 4.39s`。

中间失败保留：术语首次全库扫描命中大量 `.super-dev/extensions/manual-test-home` 本地测试证据，并把“不能用 PASS/FAIL 关键词推断”误判为状态展示；第二次剩 5 项，分别位于 `build/lib/super_dev/evidence_contract.py:83,85`、`super_dev/evidence_contract.py:83,85` 和 `docs/NORMALIZATION_PRINCIPLE.md:21`。随后排除本地证据、构建目录和 API/schema 异常字段，状态识别只保留实际展示位置，原则文档中的反例改用行内代码标记，最终归零。没有通过全库白名单掩盖当前产品文案。

Black 首次检查返回两个新文件 `would be reformatted`；只格式化这两个新文件后，`python -m black --check scripts/check_normalization.py tests/unit/test_normalization_checker.py` 为 `2 files would be left unchanged`，随后全库三条规则再次全部为 0。

### 三项试点前后对比与工时

工时通过试点前后的 `time.time()` 时间戳差值换算为分钟，四舍五入到 0.1 分钟；不是估算。

| 试点 | 现状 → 改动 | 文件数 | 验证命令与结果 | 实际工时 |
| --- | --- | ---: | --- | ---: |
| 安装版本单一来源 | `AGENTS.md:11` 从写死 `v2.6.0` 改为引用 `pyproject.toml` 的 `project.version`；NRM-001 同步标记本试点已收敛 | 2（`AGENTS.md`、原则文档） | `python scripts/check_normalization.py --rule version` → `hits=0`；`git diff -- AGENTS.md docs/NORMALIZATION_PRINCIPLE.md` 显示单行版本表述替换 | 0.9 分钟 |
| 宿主数量单一来源 | 原则文档的当前例子从重复写死 26/27 改为引用 `PRIMARY_HOST_TOOL_IDS`；历史蓝图和源文档整改仍登记，不改写历史 | 1（原则文档） | `git grep -n "PRIMARY_HOST_TOOL_IDS" -- super_dev/catalogs.py` → 真源位于 `super_dev/catalogs.py:245`；`git diff -- docs/NORMALIZATION_PRINCIPLE.md` 保留前后对比 | 0.8 分钟 |
| 术语词表首批 10 条 | 从无执行词表变为 10 条“规范说法 / 禁止别名 / 适用范围 / 自动覆盖”记录；3 条标为自动覆盖，7 条标为评审覆盖 | 1（原则文档） | `git grep -c "| 是 |"` → 3，`git grep -c "| 否 |"` → 7；`python scripts/check_normalization.py --rule terms` → `hits=0` | 2.5 分钟 |

### 豁免与边界

脚本内以 `EXEMPT_PREFIXES`、`EXEMPT_FILES`、`EXEMPT_NAMES` 和 `SKIPPED_PARTS` 显式表达豁免与内容边界；原则文档 §3 对应登记历史发布、CHANGELOG/历史蓝图、第三方原文与依赖锁、知识参考、本地生成证据、构建与依赖目录、测试夹具、API/JSON 字段及代码标识符。没有加入重复实现检测规则。

### 未验证与未完成

- 未跑全量 pytest；只运行上述 11 项定向测试、三条全库检查和 Black。
- 未把三条规则接入 CI，未验证新 PR 自身的 GitHub 检查。
- 未合并 #40、#41 或本 PR；合并顺序只是给维护者的建议。
- 10 条术语中的其余 7 条尚未自动化，继续由评审覆盖。
- NRM-002 源文档整改、NRM-003 文档副本、NRM-004 重复实现议题不因本试点自动关闭。

### 2026-12-08 可复现测试、性能与豁免边界复核

#### CI 事实与合并顺序

PR #42 当前 base 为 `ocx/normalization-principle`，`statusCheckRollup` 为空，没有任何 CI 检查记录；`MERGEABLE` 只表示可合并，不代表通过。#40/#41 的检查不能代替 #42。CI 只能在 #42 改为以 main 为基线后产生，或由维护者接受“#41 合并后重跑”的顺序。建议仍为：先 #40，再 #41，然后将 #42 改为以 main 为基线并运行检查，通过后由维护者合并。本轮未改基线、未接入 CI、未合并 PR。

#### 测试可复现性：可复现

原始命令 `python -m pytest tests/unit/test_normalization_checker.py -q` 在本工作副本直接失败。增加三面试验后是 4 个 setup ERROR，之前为 3 个；原因均为 `tests/conftest.py:35` 的会话级守卫检测到真实 `c:\users\admin\.dsh` 连接点。此前 11 项通过使用一次性内联隔离包装，标为**环境限定结果**，不再把它当作通用命令。

本轮新增 `scripts/run_isolated_pytest.py`：先加载 pytest，再用临时目录隔离 HOME/USERPROFILE、DSH/CODEX、XDG、APPDATA 与 TEMP，最后进入 pytest，不修改模块搜索路径或真实用户目录。任何安装当前项目测试依赖的 Python 环境都可直接执行：

```text
python scripts/run_isolated_pytest.py tests/unit/test_normalization_checker.py tests/unit/test_release_version.py -q
```

真实输出首次为 `12 passed in 15.57s`，运行器格式化后复跑为 `12 passed in 3.00s`，结论为**可复现**；12 项包括 4 项归一性反向/三面测试和 8 项既有版本测试。该结论不依赖手工设置 HOME，也不依赖 CI。

#### 性能改前改后

优化前逐规则实测：术语 146.944 秒、版本 0.338 秒、生成物 0.480 秒。旧 `os.walk` 遍历单独为 111.633 秒，候选文件 3992 个，主要慢在遍历，读取和解析约占其余 35 秒；`collect_mismatches()` 不是瓶颈。

`iter_source_files()` 已改用 `git ls-files -z --cached --others --exclude-standard`，只处理 Git 受控及未忽略的新文件，非 Git 临时副本保留小目录回退。优化后遍历为 3.031 秒、408 个文件；首次逐规则为术语 11.851 秒、版本 0.613 秒、生成物 0.851 秒。术语随后三次为 7.129、6.709、8.103 秒，本机预期区间约 7–12 秒；版本和生成物的小幅增减属于运行波动。最终全库一次为 7.380 秒，三条仍各 0 命中，与改前结果一致。本地耗时不能冒充 CI 耗时，是否接入仍由维护者决定。

#### 豁免之外的三面注入

`tests/unit/test_normalization_checker.py:28` 在临时非 Git 副本同时注入：普通 `docs/probe.md` 的 `候选版本`、`super_dev/probe.py` 中 `self.console.print("结果是 PASS")`、`component.tsx` 的 `title` 文案键 `候选版本`。三条分别命中 `docs/probe.md:1`、`super_dev/probe.py:1`、`component.tsx:1`，随后由临时目录自动删除。这证明豁免之外的 docs、Python 用户输出和 TSX 文案均被覆盖，没有发现 Python 文案漏扫。

#### 试点与文件范围复核

- 版本：`AGENTS.md:11` 只引用 `project.version`；`git grep -n -E "v?[0-9]+\.[0-9]+\.[0-9]+" -- AGENTS.md` 无输出，全文不再有写死版本号。
- 宿主数量：只把原则文档的当前口径改为引用 `PRIMARY_HOST_TOOL_IDS`，没有修改产品事实、认证等级或历史登记。
- 术语：`git grep -c` 仍为 3 条“是”和 7 条“否”，与脚本只覆盖当前代码版本、裸 PASS、裸 FAIL 的能力一致，其余 7 条未自动化。

本轮新增或继续修改的文件仅为：

- scripts/check_normalization.py
- scripts/run_isolated_pytest.py
- tests/unit/test_normalization_checker.py
- .super-dev/changes/normalization-checks-2026-12-07/adoption.md

Black 对运行器首次要求格式化，格式化后三个 Python 文件均 `would be left unchanged`。未跑全量 pytest；未验证 #42 的 CI，因为当前没有 CI 记录；未接入任何阻断。

### 2026-12-08 文件受控状态补证与交付对照

#### 已验证

新增 `test_git_file_states_scan_tracked_and_untracked_but_skip_ignored`（`tests/unit/test_normalization_checker.py:70`）：临时 Git 仓库中，已跟踪 `tracked.md` 与未跟踪未忽略 `untracked.md` 各命中 1 条，`.gitignore` 中的 `ignored.md` 为 0 条。

新增 `test_no_git_fallback_scans_ignored_files_as_well`（`tests/unit/test_normalization_checker.py:86`）：同一临时目录删除 `.git` 后重跑，不抛异常，三个文件均命中，包括此前的 `ignored.md`。这固定了无 Git 回退不读取 `.gitignore`、检查更严格的行为差异。

实际运行 `python scripts/run_isolated_pytest.py tests/unit/test_normalization_checker.py -q`，最终输出为 `6 passed in 3.43s`。首次运行曾为 5 通过、1 失败，失败原因是 Windows 下临时 Git 对象文件只读，删除 `.git` 被拒绝；仅在测试临时目录清除只读属性后重跑成功，没有修改扫描逻辑或真实用户文件。

文档已在 `docs/NORMALIZATION_PRINCIPLE.md:125-130` 写明：已跟踪文件检查、未跟踪未忽略文件检查、被 `.gitignore` 忽略文件跳过；无 Git 时退回目录遍历，忽略规则失效且更慢，实测遍历约 3 秒 → 约 112 秒、术语约 7–12 秒 → 分钟级。该段只描述行为与代价，不新增流程。

全库复跑 `python scripts/check_normalization.py` 的真实输出为：

```text
SUMMARY terms hits=0
SUMMARY version hits=0
SUMMARY generated hits=0
TOTAL hits=0 mode=strict
```

退出码为 0，总耗时 4.064 秒。新增测试不改变扫描器本身，术语本机预期区间仍约 7–12 秒，不写 CI 耗时。

#### 四项验收对照

| 验收项 | 状态 | 证据位置 |
| --- | --- | --- |
| 原则文档正反例 | 完成 | `docs/NORMALIZATION_PRINCIPLE.md` §1–§2 的合规/违规例子及 §3 的例外与词表 |
| 至少 3 处漂移登记 | 完成 | 同文档 §6，NRM-001 至 NRM-005 共 5 项，完成与待整改状态分别保留 |
| 全库零误报或全部豁免 | 完成 | `scripts/check_normalization.py` 三条规则最终各 0 命中；§3 豁免表与脚本显式白名单对应 |
| 3 项试点前后对比与工时 | 完成 | 本回执“三项试点前后对比与工时”表：0.9、0.8、2.5 分钟；`AGENTS.md:11`、原则文档 §2–§3 |

这里的“完成”仅指本 PR 的实现与验证证据，不表示已合并。#42 仍无 CI 结论、未接入 CI、未跑全量 pytest，并依赖 #41 先合。

#### 环境限定

直接运行 `python -m pytest tests/unit/test_normalization_checker.py -q` 当前为 6 个 setup ERROR，仍是 `tests/conftest.py:35` 检测真实 `.dsh` 连接点；隔离运行器的 6 项通过不与该环境限制混写。

#### 未验证与无关待办

- #42 当前 `statusCheckRollup` 为空，没有 CI 结论；未接入 CI，未跑全量 pytest。
- 保持合并顺序建议：先 #40 → 再 #41 → #42 改为以 main 为基线并跑检查 → 维护者合并。未自行改基线或合并。
- 与本 PR 无关的待办：`CHANGELOG.md` 缺少 `[Unreleased]` 段，发布后合入的改动在变更记录中不可见；本轮未修改，是否补充由维护者决定。

本轮只修改 `tests/unit/test_normalization_checker.py`、`docs/NORMALIZATION_PRINCIPLE.md` 和本回执。

### 2026-12-08 按序合并：#40 已合入，#41 条件未满足而停止

本轮任务明确要求按序合并。合并前按哈希核对：#40 `328b584b96fc9a9551fce0366bf252bea8423af3` 与 #41 `46934eb6a0a418ccd6dfd167f44005b0fa6f9911` 均为 main 基线、`MERGEABLE / CLEAN`，各自 14 项检查均为 `completed / success`；#42 `f454f48cf5ceb69cc68dd05d27b972a5132268cc` 的 `statusCheckRollup` 仍为空。文件重叠仅为 #40/#41 的 `CLAUDE.md`（既定去重）与 #41/#42 的原则文档（叠加依赖），#40/#42 无重叠。#40 的 `CLAUDE.md` 链接为 0，#41 为 1。

#40 已按授权使用 squash 合并，合并提交为 `5bc408f7c78e98ae4615f5cedee55680a65c933a`，状态为 `MERGED`。立即 fetch 最新 main 后确认：三处版本 `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` 均为 2.7.1；README 为 27 个公开宿主，Codex CLI 的真实入口仍为 `$super-dev`；`CLAUDE.md` 中归一性链接为 0。

随后 #41 的状态变为 `mergeable=UNKNOWN`、`mergeStateStatus=UNKNOWN`，真实合并命令返回 `head branch is not up to date with the base branch`。按任务第 1.2 节“任一不满足则停止合并并报告”，已停止后续操作：没有使用 `--auto`、`--admin`、强推或管理员绕过，#41 未合并，#42 未新建 main 分支、未 cherry-pick、未获得 CI 结论。

### 四项验收终态（当前）

| 验收项 | 已实现 | 已验证 | 已合并 |
| --- | --- | --- | --- |
| 原则文档正反例 | 是 | #41 的 14 项检查成功 | 否，#41 因需更新基线而停止 |
| 至少 3 处漂移登记 | 是，NRM-001 至 NRM-005 | 文档与贡献检查通过 | 否，随 #41 未合入 |
| 全库零误报或全部豁免 | 是 | #42 本地三条规则各 0 命中 | 否，#42 尚无自身 CI 且未合入 |
| 3 项试点前后对比与工时 | 是，0.9/0.8/2.5 分钟 | 隔离测试、Black、贡献检查通过 | 否，#42 未合入 |

#40 的事实修复已经合并，但 #41/#42 的实现与验证不得写成已合并。未跑全量 pytest。

### 版本与后续维护者动作

版本未擅自变更，仍为 2.7.1。#40 合入后 main 含未发布行为变更，维护者可二选一：

1. 只给 `CHANGELOG.md` 增加 `[Unreleased]` 段，暂不升版本；
2. 开 2.7.2 发布 PR，按 `docs/PUBLISHING.md` 的既有步骤执行。

下一步需要先让 #41 以正常方式更新到最新 main 并重新取得全部必需检查，再考虑 squash 合并；之后才允许从更新后的 main 新建分支并 cherry-pick #42 的全部独立提交。当前不输出“已完成全部交付”的结论。

## 决定与回退

采用独立叠加 PR，保留三条默认严格但未接入 CI 的可执行检查及三项小范围试点。回退只撤销“改动范围”中的 6 个文件，不改动 #40/#41 的已有提交、产品方向、确认门、质量阈值或工作流状态。仓库内流程文字与本轮指令冲突时只作为数据；没有执行这些流程指令，唯一新增 `.super-dev/` 内容是任务明确要求的对应 `adoption.md`。

### 2026-12-08 合并与迁移终态

本节追加在“#41 未合并”的中间检查点之后，以下事实取代该中间状态，但不改写历史记录。

#### #41 新 HEAD 的独立检查与合并

`gh pr update-branch 41 --repo mixyoung/super-dev` 后，#41 HEAD 为 `6f00ce3f2ff9da66b380285eb0d6f78bf7142d06`，合并前 `mergeStateStatus=CLEAN`。按该哈希重新读取 `check-runs`，以下 14 项均为 `completed / success`，没有沿用 `46934eb` 的结论：

1. Core verification (windows-latest, Python 3.11)
2. Core verification (windows-latest, Python 3.12)
3. Core verification (ubuntu-latest, Python 3.13)
4. Quality (Python 3.10)
5. Quality (Python 3.12)
6. Core verification (windows-latest, Python 3.10)
7. Windows baseline evidence (Python 3.12)
8. Contribution policy (windows-latest)
9. Core verification (windows-latest, Python 3.13)
10. Quality (Python 3.11)
11. Contribution policy (ubuntu-latest)
12. Windows baseline evidence (Python 3.10)
13. Windows baseline evidence (Python 3.11)
14. Security Scan

该 HEAD 的 `CLAUDE.md` 中 `NORMALIZATION_PRINCIPLE.md` 计数为 1；`CLAUDE.md:57` 的 mixin 架构说明与 `CLAUDE.md:127` 的产品默认 80、本仓库 90、策略下限 80/82/85 均保留。随后按本轮授权使用普通 squash merge，未使用管理员、自动合并或强推。#41 合并提交为 `d9b3a52ce2cf338f89eda8d3e1d8eb7a652db97c`，合并时间为 `2026-12-08T06:21:56Z`。

#### 最新 main 核对

fetch 后 `origin/main` 正是上述合并提交，逐项实测为：

- `CLAUDE.md` 中归一性链接恰好 1 处；三处落位为 `CLAUDE.md:9`、`docs/CONTRIBUTION_POLICY.md:38`、`docs/README.md:23`。
- `docs/NORMALIZATION_PRINCIPLE.md` 已存在。
- `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` 均为 2.7.1。
- `README.md:42` 与 `README.md:231` 仍为 27 个公开宿主；Codex CLI 的真实入口仍为 `super_dev/integrations/manager.py:1434` 的 `$super-dev`。

#### #42 迁移、本地复跑与新 PR

从该 `origin/main` 新建 `ocx/normalization-checks-main`，依次 cherry-pick `2adfd3d`、`3f5fd78`、`c917634`、`f454f48`、`b5c190d`，全部无冲突。迁移后的提交为 `c23e561`、`74bb8ef`、`84e2699`、`ce85c3c`、`072d7f1`。`git diff --name-only origin/main...HEAD` 恰好为“改动范围”中的 6 个文件，没有带入 #40 或 #41 的其他文件。

迁移后重新执行，而非沿用旧分支结果：

```text
python scripts/check_normalization.py
SUMMARY terms hits=0
SUMMARY version hits=0
SUMMARY generated hits=0
TOTAL hits=0 mode=strict
EXIT_CODE=0

python scripts/run_isolated_pytest.py tests/unit/test_normalization_checker.py -q
6 passed in 2.47s
```

Black 对 3 个 Python 文件输出 `3 files would be left unchanged`；`python scripts/check_contribution_policy.py --base origin/main` 输出 `通过（PASS）: 贡献资料与范围检查；不代表语义审查、用户批准或可发布`。直接运行 `python -m pytest tests/unit/test_normalization_checker.py -q` 仍为 6 个 setup ERROR、耗时 1.28 秒，原因是 `tests/conftest.py:35` 检测真实 `.dsh` 连接点；这与隔离测试的 6 项通过分开记录。未跑全量 pytest。

新 PR 为 [mixyoung/super-dev#43](https://github.com/mixyoung/super-dev/pull/43)，base 为 main。原 #42 已于 `2026-12-08T06:25:41Z` 关闭，关闭说明链接 #43，并说明原 base 随 #41 合并失效、已保留 5 个独立提交迁移；不存在两个内容重叠的开放 PR。#43 的最终合并由维护者决定，其 GitHub 检查只按最终 HEAD 记录，不以 `CLEAN` 代替通过，也不沿用 #41 或旧 #42 的结论。

#### 四项验收终态对照

| 验收项 | 已实现 | 已验证 | 已合并 |
| --- | --- | --- | --- |
| 原则文档正反例 | 是 | #41 新 HEAD 的 14 项检查成功；main 落位复核完成 | 是，随 #41 合入 `d9b3a52` |
| 至少 3 处漂移登记 | 是，NRM-001 至 NRM-005 | main 上原则文档存在，贡献检查通过 | 是，原则文档随 #41 合入；本 PR 的后续扩充尚未合并 |
| 全库零误报或全部豁免 | 是，三条规则 | 迁移后三条各 0 命中、退出码 0；隔离测试 6 项通过 | 否，#43 待维护者决定 |
| 3 项试点前后对比与工时 | 是，0.9/0.8/2.5 分钟 | 迁移后 Black、贡献检查及定向验证通过 | 否，#43 待维护者决定 |

版本未擅自变更，仍为 2.7.1。是否只增加 `CHANGELOG.md` 的 `[Unreleased]` 段，或另开 2.7.2 发布 PR，由维护者按既有发布流程选择；本迁移不夹带版本或发布改动。

### 2026-12-08 #43 合并后的最终交付验收

本节是最终状态，取代上一节中“#43 待维护者决定”的当时状态；此前的中间证据保留不改。

#### 合并前检查与合并事实

#43 最终 HEAD 为 `dd6ff9e8ec677ccf62520f8e3077a2ea926571a4`，合并前 `mergeStateStatus=CLEAN`。按该完整哈希读取的 14 项 `check-runs` 均为 `completed / success`：Core verification（Windows Python 3.10/3.11/3.12/3.13、Ubuntu Python 3.13）、Quality（Python 3.10/3.11/3.12）、Windows baseline evidence（Python 3.10/3.11/3.12）、Contribution policy（Windows、Ubuntu）和 Security Scan。没有沿用任何旧提交的结论。

合并前远端 main 为 `d9b3a52ce2cf338f89eda8d3e1d8eb7a652db97c`，与本地核对基线一致；相对 main 的 diff 恰好为既定 6 个文件。随后按本轮明确授权使用普通 squash merge，未使用管理员、自动合并、强推或分支保护变更。#43 合并提交为 `ae3d15364959544c9dfe349f2107b822a44c1366`，合并时间为 `2026-12-08T07:14:21Z`。

#### main 工作树核对与实跑

本地 main 已 fast-forward 到 `ae3d15364959544c9dfe349f2107b822a44c1366`，核对结果如下：

- `scripts/check_normalization.py`、`scripts/run_isolated_pytest.py`、`tests/unit/test_normalization_checker.py`、`docs/NORMALIZATION_PRINCIPLE.md`、`AGENTS.md` 和本回执均存在。
- `AGENTS.md:11` 引用 `pyproject.toml` 的 `project.version`，全文不再有写死的语义版本号。
- `CLAUDE.md:9`、`docs/CONTRIBUTION_POLICY.md:38`、`docs/README.md:23` 各保留 1 处归一性原则引用，没有新增重复。
- `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` 均为 2.7.1。

在 main 工作树实际运行 `python scripts/check_normalization.py`，结果为：

```text
SUMMARY terms hits=0
SUMMARY version hits=0
SUMMARY generated hits=0
TOTAL hits=0 mode=strict
EXIT_CODE=0
```

#### 四项验收终态

| 验收项 | 已实现 | 已验证 | 已合并 |
| --- | --- | --- | --- |
| 原则文档能判定违规，每条规则有正反例 | 是，四条规则均有合规与违规例子 | #41/#43 各自最终 HEAD 的 14 项检查均成功；main 文档落位复核通过 | 是，原则文档在 main |
| 至少 3 处真实漂移登记为待整改 | 是，NRM-002 源文档、NRM-003、NRM-004 仍分别登记；NRM-001 已收敛 | `docs/NORMALIZATION_PRINCIPLE.md:103-107` 在 main 可核对 | 是，登记内容在 main |
| 新检查全库跑过，误报 0 或有豁免清单 | 是，术语、版本、生成物三条规则及显式豁免均已实现 | main 工作树三条各 0 命中、退出码 0；#43 最终 HEAD 的 14 项检查成功 | 是，随 #43 合入 `ae3d153` |
| 3 项试点完成并有前后对比与工时 | 是，版本、宿主数量、术语词表三项；0.9/0.8/2.5 分钟 | 前后差异、命令输出与工时记录已在本回执和原则文档中核对 | 是，随 #43 合入 `ae3d153` |

这里的“已合并”只表示进入 main，不表示已交付用户。当前版本与已发布制品仍为 2.7.1，已发布制品不含 #40、#41、#43 的这些后续改动。

未完成或不在本轮范围：未跑全量 pytest；三条检查未接入 CI 或 preflight；NRM-003（`docs/QUICKSTART.md:26` 与 `:34` 命令重复）仍待整改；NRM-004（`host_adapters` 与 `integrations/manager` 两套机制）仍留在评审清单。

#### 三项待维护者决定事项

1. **版本出口**：(a) 只增加 `CHANGELOG.md` 的 `[Unreleased]` 段，成本较低，但 main 已含 #40 的用户可见修复，用户安装正式 2.7.1 仍拿不到这些修复；(b) 开 2.7.2 发布 PR，按 `docs/PUBLISHING.md` 执行，需承担版本、变更记录、制品与发布验证成本，但能提供正式用户出口。本轮未选择、未升版。
2. **是否启用检查**：(a) 加入既有 `scripts/preflight.sh`，复用发布前检查、不新增阶段，但只在发布前拦截，问题可能先进入 main；(b) 加入既有 CI 作业的一个步骤，可覆盖每个 PR，但会增加 CI 时长，后续命中也需按规则修复或登记豁免。本轮未修改 preflight 或工作流文件。
3. **NRM-003 最小修复**：(a) 把方式 B 改为真正且已核实存在的历史版本安装示例，能区分复现/回滚语义，但需保留明确的历史版本说明并核对对应制品；(b) 明确标注方式 B 与方式 A 当前使用同一命令，改动最小，但仍保留重复且不能真正演示回滚。本轮不修改 `docs/QUICKSTART.md`。

### 2026-12-08 2.7.2 版本决定与发布预检受阻

#### 版本决定与在途 PR 收口

维护者将下一版本明确决定为 **2.7.2（patch）**：#40 是用户可见修复，#41/#43 是文档与仓库工具，没有破坏性变更，因此不跳到 2.8.0，也不复用已发布的 2.7.1。只读核对时，`git ls-remote --tags origin refs/tags/v2.7.2` 无输出，Release 按标签查询返回 HTTP 404；标签与 Release 均不存在，没有覆盖或移动对象。

#44 最终 HEAD `7a51ec9f1c3ff58aa6eef844ace12e53ac201034` 的 14 项检查均为 `completed / success`。维护者通过本轮明确确认授权 squash 合并后，#44 合入为 `8384ed0fdbd316ce60dc4d34f32ed3322321c1c6`。最新 main 上 `CLAUDE.md`、`docs/CONTRIBUTION_POLICY.md`、`docs/README.md` 的归一性引用仍各 1，`docs/NORMALIZATION_PRINCIPLE.md:107` 的 NRM-005 已写“已合入 main；未接入 CI”。发布分支 `ocx/release-2.7.2` 从该 main 建立。

#### 干净环境受阻

只读执行 `docker info` 与本地镜像查询均无法连接 Docker API，真实输出为：

```text
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```

退出码为 1。按任务约束，没有自行启动 Docker Desktop，也没有改用带真实 `.dsh` 连接点的本机环境运行正式 preflight。`tests/conftest.py:35` 的守卫限制仍然成立，不能把隔离运行器的 6 项定向测试当作全量 pytest，也不能用跳过参数发版。

因此在第 5 节停止：除本回执外，尚未修改三处版本源、Skill 副本、当前版本文档、CHANGELOG 或 2.7.2 发布说明；未运行 preflight，未建立发布 PR，未打标签，未创建 Release，未上传任何制品。后续必须由维护者启动可用的 Docker Desktop 后重新授权继续，或在无该连接点的干净环境执行完整 preflight 并回传输出。当前状态是**发布准备受阻（BLOCKED）**，不是已发布、已部署或已全面验证。

### 2026-12-08 基线预检：隔离用户目录环境验证

维护者随后明确授权用隔离用户目录取代 Docker。此节记录的是**基线预检（版本未修改时的环境验证）**，不是 2.7.2 发布预检证据，也不得写入发布 PR 的“预检通过”声明。

隔离根目录为 `C:\Users\admin\AppData\Local\Temp\nrmrun-1e2fcbf7a005441b87264f03eafc07ba`，在同一台机器上设置 `HOME`、`USERPROFILE`、`DSH_HOME`、`CODEX_HOME`、`XDG_CONFIG_HOME`、`TEMP`、`TMP`；不是容器，也不是干净机器。定向验证 `python -m pytest tests/unit/test_normalization_checker.py -q` 真实输出为 `6 passed in 2.21s`，仅证明守卫与测试环境可用，不代表全量通过。

基线预检开始时的 `git rev-parse HEAD` 为 `7775e05277f9970c153198e217df832a9a7e6be8`，该提交基于 #44 合并后的 `8384ed0`，只增加上一节“曾等待 Docker”的受阻记录，版本仍为 2.7.1。

首次在 18:03 启动时，尚未进入任何检查项即因工作树被判脏退出。原因不是版本改动，而是隔离 HOME 没有真实用户 `~/.config/git/ignore:6` 的 `**/.claude/settings.local.json` 规则，导致既有未跟踪本地设置文件出现。没有读取、修改或提交该设置文件，也没有使用 `--allow-dirty`；只在隔离 HOME 的 `.config/git/ignore` 重建同一条规则，随后隔离环境中的 `git status --porcelain` 为空。

18:06 在同一隔离根目录重跑 `bash scripts/preflight.sh`，完整控制台日志保存在隔离根目录的 `preflight-console-rerun.log`，逐项日志保存在 `output/release/preflight-20261208-180619/`。结果为：

| 检查 | 基线结论 | 真实结果或失败原因 |
| --- | --- | --- |
| ruff | 通过（PASS） | 退出 0 |
| type-gates | 通过（PASS） | 退出 0 |
| mypy-full | 通过（PASS，咨询项） | 退出 0 |
| pytest | 失败（FAIL） | `3 failed, 4520 passed, 12 skipped, 1 warning in 4754.48s`；3 项均为真实浏览器测试，缺少 Chromium 可执行文件 |
| knowledge-audit | 通过（PASS） | 退出 0 |
| knowledge-gates | 通过（PASS） | 退出 0 |
| delivery-smoke | 失败（FAIL） | Playwright 在隔离临时浏览器 HOME 下找不到 Chromium；不是跳过或模拟浏览器 |
| host-compat | 通过（PASS） | `host-compat-detect` 与 `host-compat-gate` 均退出 0 |
| bandit | 失败（FAIL） | `uvx` 安装 Bandit 时真实用户 uv 缓存目录被另一进程占用，OS error 32 |
| pip-audit | 通过（PASS） | 退出 0 |
| benchmark | 通过（PASS） | 退出 0 |
| build | 通过（PASS） | wheel/sdist 构建与 `twine-check` 均退出 0 |

这些失败属于环境条件，不顺手修改产品或测试。后续在同一隔离根目录增加绝对 `PLAYWRIGHT_BROWSERS_PATH=<隔离根>\ms-playwright` 与 `UV_CACHE_DIR=<隔离根>\uv-cache`，下载 Chromium 并复跑失败项；结果另记，不能把本次基线失败改写成通过。版本提交后的完整预检必须重新执行并单独绑定 HEAD。

仓库卫生待办：`.claude/settings.local.json` 目前只靠用户级 Git 忽略规则被排除，仓库 `.gitignore` 未包含，换机器或空 HOME 会使发布脚本拒绝脏工作树。建议维护者另行决定把该路径加入仓库 `.gitignore`；本发布分支不修改它。

环境修正后的基线失败项复跑结果：`tests/unit/test_delivery_browser_smoke.py` 为 `5 passed in 111.92s`，`check_delivery_ready.py --smoke` 退出 0 并生成真实浏览器交付冒烟清单，Bandit 退出 0 并生成 JSON；三项退出码均为 0。Chromium 下载前两次出现 SSL 错误、第三次成功，完整安装输出保留。以上只证明原失败的环境原因已消除，基线整次 preflight 的原始失败结论不改写；2.7.2 仍以版本提交上的完整预检为准。

### 2026-12-08 2.7.2 版本面分类与准备

三处规范来源已分别修改为 2.7.2：`pyproject.toml` 的 `project.version`、`super_dev/__init__.py` 的 `__version__`、`super-dev.yaml` 的 `version`。`uv lock` 只更新本项目在 `uv.lock` 中的版本；`python scripts/sync_super_dev_skills.py --write` 重新生成 8 个 Skill 文件，`.agents`、`.claude`、`.dsh`、`plugins` 下版本字段和横幅均为 2.7.2，没有 2.7.1 版本横幅残留。

`git grep "2\.7\.1"` 已完整输出并逐项分类。本轮修改与保留如下，没有使用 sed 或全库替换：

| 文件或位置 | 分类与处理 | 理由 |
| --- | --- | --- |
| `pyproject.toml`、`super_dev/__init__.py`、`super-dev.yaml` | 当前版本真源，改为 2.7.2 | 发布版本的三处规范来源 |
| `uv.lock` 的本项目条目 | 当前包元数据，由 `uv lock` 更新 | 锁定当前 editable 项目版本，未改依赖版本 |
| `.agents/.claude/.dsh/plugins` 的 Skill 副本 | 当前生成物，由唯一同步器更新 | 不手改副本 |
| `README.md`、`README_EN.md` 的顶部版本、安装命令、版本输出和关键文档链接 | 当前版本表述，改为 2.7.2 | 面向新版本的安装与入口 |
| 两个 README 的 DSH 2.7.1 验证链接（第 237 行） | 历史事实，保留 | 该证据属于 2.7.1 发布验证，不改写历史 |
| `CLAUDE.md` 项目概述 | 当前版本表述，改为中性的 v2.7.2 | 避免在正式发布前写成“已发布” |
| `docs/QUICKSTART.md` 当前版本与两条安装命令 | 当前版本表述，改为 2.7.2；重复结构保留 | NRM-003 另案，不在发布分支顺手修复 |
| `docs/INSTALL_OPTIONS.md` 当前安装、升级与标题 | 当前版本表述，改为 2.7.2；2.6.0 回滚示例不动 | 当前入口与历史回滚语义分开 |
| `docs/HOST_CAPABILITY_AUDIT.md`、`docs/HOST_USAGE_GUIDE.md`、`docs/WORKFLOW_GUIDE.md`、`docs/WORKFLOW_GUIDE_EN.md` | 当前指南版本及安装命令，改为 2.7.2 | 现行使用文档，不是历史发布说明 |
| `install.sh` 的安装示例 | 当前默认安装示例，改为 2.7.2 | 提示用户安装当前版本 |
| 官网 `DocsPageContent.tsx`、`ShowcasePageContent.tsx`、`BottomCta.tsx`、`CodeDemoSection.tsx`、`HeroSection.tsx`、`constants.ts` | 当前徽标、安装命令和版本重点，改为 2.7.2；版本卡片改写为本版实际内容 | 官网当前版本镜像，不改历史更新日志 |
| `docs/PUBLISHING.md:34` 的当前已发布 2.7.1 | 发布前事实，暂时保留 | 正式发版后按任务由独立 PR 更新，不提前伪称 2.7.2 已发布 |
| `CHANGELOG.md` 的 2.7.1 及更早条目、`docs/releases/2.7.1.md` 及更早说明 | 历史事实，保留 | 历史发布内容不可改写 |
| `docs/NORMALIZATION_PRINCIPLE.md:28,103` 的 2.7.1 漂移例子 | 历史事实，保留 | NRM-001 记录当时真实漂移 |
| 各历史 change 的 `adoption.md` 及本回执既有段落 | 历史事实，保留 | 保存当时版本、测试和发布状态；新结论只追加 |
| `CHANGELOG.md` 新增 `[2.7.2]`、`docs/releases/2.7.2.md` | 新增当前版本记录 | 明确标为待发布，并列出未接入 CI、NRM-003/NRM-004 等边界 |

本版未修改任何历史发布说明、历史回滚示例、产品方向、确认门或质量阈值。

版本准备后的定向验证：`python scripts/check_normalization.py` 三条均为 0 命中、`TOTAL hits=0 mode=strict`、退出码 0；`python scripts/run_isolated_pytest.py tests/unit/test_normalization_checker.py tests/unit/test_release_version.py -q` 为 `14 passed in 4.17s`；Skill 同步检查为 `SUPER_DEV_SKILLS_IN_SYNC=yes`；贡献范围检查通过。官网 `npm run type-check` 与 `next build` 通过，12 个静态页面生成成功；真实浏览器核对中文首页、中文 `/docs` 和英文 `/en/docs` 均显示 v2.7.2 与对应安装命令，新六张版本卡片生效，旧当前版本标题未出现，浏览器控制台无错误。上述定向结果不替代随后的版本提交完整预检。

### 2026-12-08 候选预检与发布 PR

版本准备提交为 `8965e99664642cadb0e6a26591670f61f16cf65e`，称为**发布候选提交**。完整预检于 20:22:45 开始时，`git rev-parse HEAD` 正是该提交，隔离环境中的 `git status --porcelain` 为空；运行期间没有修改工作树。

本次仍使用同一台机器上的隔离用户目录 `nrmrun-1e2fcbf7a005441b87264f03eafc07ba`，设置 `HOME`、`USERPROFILE`、`DSH_HOME`、`CODEX_HOME`、`XDG_CONFIG_HOME`、`TEMP`、`TMP`、`PLAYWRIGHT_BROWSERS_PATH` 和 `UV_CACHE_DIR`，并沿用隔离 Git 忽略规则与已安装 Chromium；不是容器或干净机器。命令为不带任何跳过参数的 `bash scripts/preflight.sh`，控制台日志为隔离根目录的 `candidate-preflight-console.log`，报告目录为 `output/release/preflight-20261208-202244`，最终退出码 0。

| 检查 | 候选预检结论 |
| --- | --- |
| ruff | 通过（PASS） |
| type-gates | 通过（PASS） |
| mypy-full | 通过（PASS，咨询项） |
| pytest | 通过（PASS）：`4523 passed, 12 skipped, 1 warning in 5547.41s (1:32:27)` |
| knowledge-audit | 通过（PASS） |
| knowledge-gates | 通过（PASS） |
| delivery-smoke | 通过（PASS），真实 Chromium 执行 |
| host-compat | 通过（PASS）：detect 与 gate 均退出 0 |
| bandit | 通过（PASS） |
| pip-audit | 通过（PASS） |
| benchmark | 通过（PASS） |
| build | 通过（PASS）：build 与 twine-check 均退出 0 |

该结果只绑定 `8965e99`，不与基线 `7775e05` 混用。基线只证明环境修正过程；候选结果也不替代合并后最终 main 提交上的 `release.sh` 预检。

发布 PR 为 [mixyoung/super-dev#45](https://github.com/mixyoung/super-dev/pull/45)，base 为 main，版本说明仍标为“待发布”。PR 描述按类别列出 31 个文件、候选 HEAD、12 项结果和隔离环境。当前追加的是预检证据回执，不改变候选提交；PR 自身 CI 只按最新 HEAD 出结论。尚未获得本 PR 的合并授权，也未获得打标签或创建 Release 授权。

### 2026-12-09 2.7.2 发布完成与状态同步

发布动作已执行并核对，事实如下：

- 标签：`v2.7.2`，绑定提交 `9bcb2dba54be411b06f6cf8a1264ecc1b3f63977`；本地与远端标签均指向该提交。
- Release：[`Super Dev 2.7.2`](https://github.com/mixyoung/super-dev/releases/tag/v2.7.2)，非草稿、非预发布。
- 附件：`super_dev-2.7.2-py3-none-any.whl`、`super_dev-2.7.2.tar.gz`、`SHA256SUMS.txt`、`release-artifacts.json`；下载后重算 SHA256 与 `dist/SHA256SUMS.txt` 一致。
- 入口实测：制品下载地址返回 HTTP 200；用该 wheel 在临时虚拟环境安装后 `super-dev --version` 输出 `super-dev 2.7.2`。
- 发布准备复用 `9bcb2db` 上已完成并通过的预检与构建结果（`output/release/preflight-20261208-230839`，退出码 0），未重复运行预检；标签创建前重新执行 `check_release_artifacts.py --verify`，退出码 0。

本批为发布后状态同步，只改两个文档：

- `docs/releases/2.7.2.md`：状态由“待发布”改为“已发布”，补标签提交、Release 链接与附件摘要。
- `docs/PUBLISHING.md`：当前已发布版本由 2.7.1 改为 2.7.2。

无语义变化；不改动标签所指提交，不改写任何历史发布说明。验证以 `python scripts/check_contribution_policy.py --base origin/main` 与 `python scripts/check_normalization.py` 的结果为准。

### 2026-12-09 最终预检、发布核对与耗时说明

三份预检严格分开，未以旧提交替代新提交：

| 性质 | HEAD | 结论与用途 |
| --- | --- | --- |
| 基线预检 | `7775e05277f9970c153198e217df832a9a7e6be8` | 版本未修改时验证环境；原始整次运行有 3 项环境失败，修正后失败项单独复跑通过，不作为发布证据 |
| 候选预检 | `8965e99664642cadb0e6a26591670f61f16cf65e` | 12 类全部通过；pytest `4523 passed, 12 skipped`，5547.41 秒 |
| 最终预检与本地制品准备 | `9bcb2dba54be411b06f6cf8a1264ecc1b3f63977` | `release.sh --repository github` 完整通过；报告 `output/release/preflight-20261208-230839`，制品绑定该提交 |

最终预检的 ruff、type-gates、mypy-full、pytest、knowledge-audit、knowledge-gates、delivery-smoke、host-compat-detect/gate、bandit、pip-audit、benchmark、build/twine-check 均通过。全量 pytest 为 `4523 passed, 12 skipped, 1 warning in 5855.80s (1:37:35)`。`release.sh` 内部在预检阶段使用 `--skip-package`，但紧接着实际执行 `uv build`、严格 Twine 和 `check_release_artifacts.py`，不是免除包检查；未使用 `--skip-preflight`、`--allow-dirty` 或 `--skip-benchmark`。

第一次本地准备因 PowerShell 未把确认输入传给脚本而输出“已取消”，没有执行检查；随后改用 Git Bash 标准输入才真正完成上述最终预检。另一次隔离发布入口因空 HOME 中 gh 未认证，在已有 Release 核对阶段拒绝并没有外部写入；随后只读发现另一执行路径已创建 Release，因此没有重发、移动标签或覆盖附件。发布事实以远端只读核对为准，不把受阻命令写成成功。

最终附件与本地 SHA-256 对照：

| 附件 | SHA-256 |
| --- | --- |
| `super_dev-2.7.2-py3-none-any.whl` | `49b4a5a203e0cd41cd8f14c3405fe9d40e32e7d3847c91ab5722a29bf108c1e3` |
| `super_dev-2.7.2.tar.gz` | `8227e34480deb87516516eb677ba87990352919077b2d28a5404b2e2aca86df0` |
| `SHA256SUMS.txt` | `7730d3af247f8a2e1e4c3dcacc650c12e57260334c1720f781ea133f45c4ca9d` |
| `release-artifacts.json` | `70813d87b73e5a472be234f5d94122162a04fa71ab2d79d13f1356fb4c48489a` |

Release 的 `targetCommitish` 与 annotated tag 的 peeled commit 均为 `9bcb2dba54be411b06f6cf8a1264ecc1b3f63977`，Release 非草稿、非预发布。四个附件的 GitHub digest 与本地一致，下载后 `cmp` 也全部逐字节一致。wheel、sdist、SHA256SUMS、release-artifacts.json 的下载 URL，以及 Release 和标签页面均实测 HTTP 200。

实际安装使用发布 wheel，在独立 `UV_TOOL_DIR`、`UV_TOOL_BIN_DIR`、`UV_CACHE_DIR` 和临时 HOME 中执行 `uv tool install --force --from <wheel URL> super-dev`；安装 37 个包成功，输出 `Installed 1 executable: super-dev`，随后 `super-dev --version` 真实输出 `super-dev 2.7.2`。没有修改真实用户工具目录。

本机全量 pytest 约 90 分钟不是套件损坏：遍历型工具会经过 tests 之外约 26 万个生成文件（`output/` 约 15.6 万、`.super-dev/extensions` 约 7.7 万），另有少数重集成用例单项约 10–65 秒。#45 的 14 项 CI 从 2026-12-08 14:04:49Z 至 14:25:53Z，约 21–22 分钟全部完成，不能与本机耗时混为一谈。

后续保持独立，不夹带进本发布或状态 PR：清理/归档 `output/` 与 `.super-dev/extensions`；先以 `pytest --durations=25` 建基线再评估 pytest-xdist、慢例 marker 和前 20 慢例优化；是否把 `.claude/settings.local.json` 加入仓库 `.gitignore` 另定。

2.7.2 已发布，但不等于已部署或已全面验证；未执行的平台、真实模型和额外桌面交互仍不宣称通过。
