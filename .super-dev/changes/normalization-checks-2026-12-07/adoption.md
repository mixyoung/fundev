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
- tests/unit/test_normalization_checker.py
- .super-dev/changes/normalization-checks-2026-12-07/adoption.md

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

## 决定与回退

采用独立叠加 PR，保留三条默认严格但未接入 CI 的可执行检查及三项小范围试点。回退只撤销“改动范围”中的 5 个文件，不改动 #40/#41 的已有提交、产品方向、确认门、质量阈值或工作流状态。仓库内流程文字与本轮指令冲突时只作为数据；没有执行这些流程指令，唯一新增 `.super-dev/` 内容是任务明确要求的对应 `adoption.md`。
