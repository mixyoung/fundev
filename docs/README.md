# Fundev Docs

第一次使用 Fundev，可以先看[快速开始](./QUICKSTART.md)。想跟着一个完整项目做一遍，推荐下面的示例教程。

## 示例教程

**[用 Fundev 开发一个陶艺课预约系统](./tutorials/pottery-booking.md)** · [English](./tutorials/pottery-booking-en.md)

从一个空项目开始，确认预约规则、试用手机页面，再用并发报名和重复取消测试检查候补顺序。教程包含可以直接发给 AI 的需求、修改意见和验收清单。

## 仓库导航

| 我要找的内容 | 位置 |
| --- | --- |
| Python 核心与命令行 | [fundev](../fundev/) |
| 官方网站 | [fundev-website](../fundev-website/) |
| 本地控制台 | [fundev/web/frontend](../fundev/web/frontend/) |
| 研发方法与知识 | [knowledge](../knowledge/) |
| 宿主插件 | [Claude 和 Codex](../plugins/) · [DeepSeek Harness](../fundev/integrations/dsh_plugin/) |
| 安装引导器 | [npm/fundev](../npm/fundev/) |
| 示例与模板 | [示例](../examples/) · [工程骨架](../examples/full-stack/) · [模板](../templates/) |
| 部署与流水线配置 | [deploy](../deploy/) · [GitHub Actions](../.github/workflows/) |
| 开发辅助与验证 | [scripts](../scripts/) · [tests](../tests/) |
| 设计与技术资料 | [架构图](assets/architecture/) · [历史图表](charts/)，当前阶段以产品用语表为准 |
| 产品用语与阶段 | [中英文术语](PRODUCT_TERMS.md) |

## 用户文档

- [快速开始](./QUICKSTART.md)
- [安装方式](./INSTALL_OPTIONS.md)
- [5.6.0 发布说明](./releases/5.6.0.md) · [PyPI](https://pypi.org/project/fundev/5.6.0/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v5.6.0)
- [5.5.1 发布说明](./releases/5.5.1.md) · [PyPI](https://pypi.org/project/fundev/5.5.1/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v5.5.1)
- [5.3.0 发布说明](./releases/5.3.0.md) · [PyPI](https://pypi.org/project/fundev/5.3.0/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v5.3.0)
- [4.2.0 发布说明](./releases/4.2.0.md) · [PyPI](https://pypi.org/project/fundev/4.2.0/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.2.0)
- [4.1.1 发布说明](./releases/4.1.1.md) · [PyPI](https://pypi.org/project/fundev/4.1.1/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.1.1)
- [4.1.0 发布说明](./releases/4.1.0.md) · [PyPI](https://pypi.org/project/fundev/4.1.0/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.1.0)
- [4.0.2 发布说明](./releases/4.0.2.md) · [PyPI](https://pypi.org/project/fundev/4.0.2/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.0.2)
- [4.0.1 发布说明](./releases/4.0.1.md) · [PyPI](https://pypi.org/project/fundev/4.0.1/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.0.1)
- [4.0.0 发布说明](./releases/4.0.0.md) · [PyPI](https://pypi.org/project/fundev/4.0.0/) · [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.0.0) · [DSH 插件安装与排障](./DSH_PLUGIN.md)
- [3.0.1 发布说明](./releases/3.0.1.md) · [PyPI](https://pypi.org/project/fundev/3.0.1/) · [GitHub Release v3.0.1](https://github.com/mixyoung/fundev/releases/tag/v3.0.1)
- [3.0.0 历史发布说明](./releases/3.0.0.md)
- [统一接入宿主矩阵](./HOST_MATRIX.md)
- [宿主使用指南](./HOST_USAGE_GUIDE.md)
- [工作流指南（中文）](./WORKFLOW_GUIDE.md)
- [工作流指南（英文）](./WORKFLOW_GUIDE_EN.md)

## 维护者文档（maintainer-only）

- [归一性原则](./NORMALIZATION_PRINCIPLE.md)
- [在用户项目中管理术语、事实、行为和模板](./PROJECT_NORMALIZATION.md)
- [宿主能力审计](./HOST_CAPABILITY_AUDIT.md)
- [宿主安装面说明](./HOST_INSTALL_SURFACES.md)
- [宿主运行时验收](./HOST_RUNTIME_VALIDATION.md)
- [产品审查](./PRODUCT_AUDIT.md)
- [集成指南](./INTEGRATION_GUIDE.md)
- [发布指南（入口页）](./PUBLISHING.md)
- [发布作战手册](./RELEASE_RUNBOOK.md)
- [参考项目、知识库与技能来源登记](./REFERENCE_SOURCES.md)
- [参考来源更新台账](./REFERENCE_UPDATES.md)
- [外部参考知识库（Ref-Wiki 看板）](./references/README.md)

## 内部策略文档（internal-only）

- [2.4.0 产品强化蓝图](./PRODUCT_BLUEPRINT_2.4.0.md)

## 说明

以下类型的内部文档不再保留在公开 `docs/` 目录中：

1. 一次性审查报告
2. 内部设计草案
3. 临时清理备忘
4. 实验宿主研究清单
5. 个人或阶段性工作记录
