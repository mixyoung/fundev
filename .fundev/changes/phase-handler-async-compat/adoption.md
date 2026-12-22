# 阶段处理器兼容性与结果等待

## 问题与现有覆盖

基线 12b6afae 的引擎依赖即将移除的协程判断接口。原调度在同步包装器和异步可调用实例两个用例中返回未等待的协程，可能让阶段提前进入验收。原有验收、超时和确认机制继续使用。

## 来源与适用条件

2026-12-22 核对 [Python 3.16 移除清单](https://docs.python.org/3.16/whatsnew/3.16.html#removed)、[inspect 文档](https://docs.python.org/3.15/library/inspect.html#inspect.iscoroutinefunction) 和 [pytest 警告过滤](https://docs.pytest.org/en/stable/how-to/capture-warnings.html)。仅对阶段处理器使用新判断。针对 Fundev 自身调用旧接口的弃用警告提高为测试错误，第三方告警保持原策略。

## 取舍与核心影响

原生异步处理器与异步可调用对象在当前事件循环执行，同步处理器沿用线程池。对本次调用返回的可等待结果继续等待，保留原异常、质量判断与阶段检查点顺序。不会强停已运行的线程。整体异步重构仅做影响分析，不改变权限、工作流状态合同或正式测试矩阵。

## 改动范围

- .github/workflows/python-preview.yml
- docs/reviews/async-workflow-refactor.md
- fundev/orchestrator/engine.py
- pyproject.toml
- tests/unit/test_phase_handler_dispatch.py

## 验证与未验证

首次 3.16.0a3 探测中，pytest-asyncio 1.5.0 在测试初始化时调用已移除的 get_event_loop_policy。将本批 19 项专项统一为标准库 asyncio.run 驱动，保留原有断言。正式矩阵仍使用项目完整开发依赖。此项探测不代表第三方测试插件已兼容 3.16。

修改前六类处理器对照中两类失败。Windows Python 3.13 隔离运行调度、工作流、可靠性及集成边界 165 项通过。Python 3.14 最小依赖环境的 19 项专项通过。正式全量由 Ubuntu 验证，3.16 独立工作流仅验证调度和验收顺序，不推定整套产品与所有依赖兼容。

## 决定与回退

维护者授权实施方案 B，测试通过后合并，不发新版。退回时需保留受支持的公开判断接口，单独核查依赖异步结果的自定义处理器。3.16 探测与正式版本验证相互独立。
