# Fundev 项目质量核对

质量检查解释本次检查对象及其证据，发布就绪还需要确认记录、适用的运行验证和发布材料。两者独立判定。当前口径为 `scope-v2`。

## 读报告

在项目根运行 `fundev quality`，或在本地控制台的「交付与审查」中点击「查看质量报告」。Web 仅按当前项目读取报告，不会自动执行外部工具。右侧趋势展示最近 30 次同项目、工作项和口径的记录。没有当前证据、版本已变化或报告无法核对时，不能把历史得分当作当前通过。

每项扣分为该项未得分乘以其权重，再除以所有参与计分项的权重总和。界面四舍五入，门禁使用原始值。必须达到项目既定分数线，必检项也不能失败或受阻。只检索到知识、自愿评审意见和不适用项不参与得分。缺少必须的验证资料仍会阻断。项目已有的配置、任务和测试只覆盖各自所声明的范围。

- Python 构建清单、包结构、已有源码或其他项目清单都可标识存量项目。命令行工具还会查找其脚本指向的包中是否有独立的 Web、服务和宿主插件。
- 优先采用正式绑定的工作项。无绑定的项目级检查不能从多个历史工作项中按时间挑选任务。检查明细中的未验证不能解读成已完成。
- 文档按目标、职责、操作、可观察结果、异常条件和恢复等维度检查。重复空话、堆叠标题不能代替正文。正文匹配仅为静态检查，不能替代用户评审。
- 需求可用行内代码引用源码中的定义，例如 `src/service.py#load_report`。一条需求写出多个入口时，全部定位才能算完整静态匹配。测试代码与说明文档不能替代实现。定位成功还需要真实用例核验行为。

## 在 Fundev 仓库复验

在隔离的干净工作区使用开发依赖和 Chromium。正式项目资料在 [产品需求](product/fundev-prd.md)、[架构](product/fundev-architecture.md)、[使用体验](product/fundev-uiux.md)和[调研](product/fundev-research.md)维护。生成的副本有差异时，工具保留已有文件并要求先检查差异。

```powershell
python scripts/verify_fundev_project.py --prepare
npm --prefix fundev/web/frontend run lint
npm --prefix fundev/web/frontend test
npm --prefix fundev/web/frontend run build
python scripts/verify_fundev_project.py --verify
fundev quality --type redteam
fundev release readiness --verbose
fundev quality
```

完成前验证通过后，质量检查才能使用该版本的测试证据。再次执行发布就绪检查会重新验证。执行上述命令不代表获得发布权限。重新构建、修改代码或更换工作目录后，原来的版本绑定可能失效。

## 已绑定的工作项

确认文档并绑定正式工作项后，使用 `python scripts/verify_fundev_project.py --verify --change-id quality-governance` 验证本次变更。其他工作项须使用各自已绑定的标识。项目级检查仍要求与正式产品文档一致。专项检查在运行前后复核指定工作项、已确认的调研与三份核心文档的文件归属、摘要及产品版本，不会用全产品文档覆盖专项内容。指定其他标识、漏传当前标识或文件发生变化时停止。项目级报告保留在原处。

## 复合项目的证据

检查从 `output/quality-evidence/<目标前缀>/` 读取组件 XML 和清单。按实际组成部分分别保留 cli、api、web、plugins 的 JUnit 报告，不能用同一条通过状态替代所有组件。清单包含目标、分组用例、执行结论及由现有证据身份工具绑定的输入文件与代码版本。参考[仓库验证脚本](../scripts/verify_fundev_project.py)中真实执行与绑定的顺序，业务项目按自身技术栈接入。读取报告时不会运行清单里的命令。

本仓库的组件脚本记录执行命令、用例名字、时间、原始日志、浏览器截图和组件测试覆盖率。组件抽样覆盖率保存在 `component-coverage.xml`，不能替代全项目的 `coverage.xml`。真正的外部宿主真人操作、整体覆盖率与交付确认需要另行核实。
