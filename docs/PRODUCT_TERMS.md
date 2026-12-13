# Fundev 产品用语

**AI 开发驾驭工具 · AI Coding Harness**

**驾驭 AI 开发，让结果如你所愿**

用专业研发流水线，带你快乐地从产品构想走到软件交付。

Fundev 是一款帮助你驾驭 AI 开发的专业工具。

将软件工程方法、研发知识和质量验证融入你熟悉的 AI 编程工具，让 AI 沿着明确的研发流程推进，让你掌握关键决策并验收最终成果。

## 英文品牌文案

**Steer AI development. Build what you envisioned.**

Enjoy the journey from idea to delivery with a professional engineering workflow.

Fundev helps you guide AI as it builds your software. It brings engineering practices, technical guidance and quality checks into the coding tools you already use. You make the key decisions and review the results.

## 标准研发流程

用户看到的阶段顺序和中文标题以 [标准合同](../fundev/workflow_contract.py) 为准。引擎内部操作可以多于或少于九步。PRD、架构和 UI/UX 归入核心文档，分别完成不能代替核心文档确认。运行记录中的内部标识保留用于诊断。

| 阶段 | 中文 | English | 标识 |
| --- | --- | --- | --- |
| 01 | 需求研究 | Requirements research | `research` |
| 02 | 核心文档 | Core documents | `docs` |
| 03 | 核心文档确认 | Core document approval | `docs_confirm` |
| 04 | 开发规格与任务拆解 | Specification & tasks | `spec` |
| 05 | 前端实现与运行验证 | Frontend & runtime verification | `frontend` |
| 06 | 预览确认 | Preview approval | `preview_confirm` |
| 07 | 后端实现与联调 | Backend & integration | `backend` |
| 08 | 质量验证 | Quality verification | `quality` |
| 09 | 交付与发布 | Delivery & release | `delivery` |

标准 UI 项目在第 3 和第 6 阶段由用户确认。已有项目先核对基线，无 UI 项目按适用范围处理。JAM 冲刺模式（JAM sprint mode）采用独立的八阶段合同。

## 使用和验收

| 用语 | English | 含义 |
| --- | --- | --- |
| 专业研发指导 | Engineering guidance | 结合当前任务解释选项、影响和下一步 |
| AI 编程工具 / 宿主 | AI coding tool / host | 提供模型、上下文、工具调用与实际执行 |
| 工作项 | Work item | 一个有身份和进度记录的开发目标 |
| 用户确认 | Human approval | 用户对当前成果作出决定 |
| 阶段门禁 | Stage gate | 检查受管操作的继续条件 |
| 质量门禁 | Quality gate | 核对适用的质量规则和验证结果 |
| 验收证据 | Acceptance evidence | 当前成果对应的运行、测试与交付记录 |
| DSH 插件 | Fundev plugin for DeepSeek Harness | 按工作项和阶段约束受管工具调用 |
| 交付就绪 | Delivery ready | 满足了适用的交付要求，等待决定 |
| 正式发布 | Released | 发布渠道可核实该版本及制品 |
| 生产部署 | Deployed | 在目标环境完成独立部署验证 |

项目是否适合商业运行，仍需按业务、可靠性及运营要求验收。
