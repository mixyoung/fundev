# 发布作战手册

维护者专用。发布准备、正式发布、部署是不同动作，分别需要相应授权。

## 发布目标与不可变边界

- GitHub 制品发布到 [`mixyoung/fundev` 的 GitHub Release](https://github.com/mixyoung/fundev/releases)。经维护者授权，Fundev 的独立制品可发布到 [PyPI 的 `fundev` 项目](https://pypi.org/project/fundev/)。原作者的 PyPI 项目及 TestPyPI 不属于本项目的发布目标。
- 新版本从干净、已经合入远端 `main` 的提交构建。标签、版本元数据、wheel、源码分发包、校验和与验证记录必须对应同一提交。
- 不覆盖已有标签、Release 或附件，不强推标签，不以管理员方式绕过主线保护。
- 项目旧开发任务的应用质量报告不能冒充包发布证据；本次包发布准备不得改写旧任务的确认状态。
- DSH 的适配等级见[宿主矩阵](HOST_MATRIX.md)。每次发布分别核对插件与核心版本、桌面会话运行情况和业务部署状态。
- npm 发布 `fundev-dsh` 成功后，核对 `npm view fundev-dsh@latest version engines.dsh` 与发布包一致。官网构建时运行 `python3 scripts/sync_dsh_market.py --write`，按 npm 发布清单更新插件发现索引，并回读校验线上文件。若 npm 晚于首次部署，按下文官网补发流程刷新。下次发版准备时运行同一命令并审阅 `docs/plugin-market/index.json` 的差异。每个正式版本沿用发布时的兼容范围。
- 未取得证据的既有必过项必须标为受阻（`BLOCKED`），不能靠改阈值、伪造回执或跳过检查放行。

## 发布前检查

运行、维护预检和发布均要求 Python 3.12 或更高版本。构建后检查 wheel 和源码包的 `Requires-Python`，并在最低版本上验证安装。

先确认版本号、版本说明、Git 状态和授权范围。所有检查均针对本次最终版本，不能直接复用其他提交的通过结果。

| 项目 | 要求 |
| --- | --- |
| 版本与说明 | 当前有效版本源一致；更新 CHANGELOG 和对应版本说明；未发布时明确写“待发布” |
| 归一性 | 正式预检中 `normalization` 必须以严格模式通过。检查术语、版本、技能模板副本与已登记的项目关系；在贡献审查中核对语义差异和例外，不用告警模式放行 |
| 源码与测试规范 | 生产代码和测试目录 Ruff，严格格式检查，发布类型门；完整 Mypy 结果单列 |
| 自动化测试 | 当前提交的 Ubuntu 完整 pytest、Windows 兼容性专项、核心协议和隔离升级验证 |
| 知识 | 知识库审计、知识门禁 |
| 交付链路 | `scripts/check_delivery_ready.py --smoke`，真实浏览器验证临时夹具后经过原预览门 |
| 宿主兼容 | 当前适用范围的兼容性结果；评分至少 80、至少一个 ready 宿主，沿用已配置的范围规则 |
| 安全 | 依赖漏洞审计；Bandit 中高危阻断检查，低级别提示如实保留 |
| 性能 | `tests/benchmark.py` 的原有阈值 |
| 制品 | wheel/sdist 构建、严格 Twine 检查、包资源完整性、隔离安装和适用的运行/升级检查 |
| 绑定 | `scripts/check_release_artifacts.py` 校验元数据、包内容、当前输入、提交和附件摘要 |

完整测试由 [GitHub Actions CI](https://github.com/mixyoung/fundev/actions/workflows/ci.yml) 的 Ubuntu 24.04 标准托管机执行，覆盖 Python 3.12、3.13、3.14 和 3.15。公开仓库的标准托管机计算时间[免费](https://docs.github.com/en/billing/concepts/product-billing/github-actions)。换用大型托管机或调整仓库可见性前要重新核对费用。

本地与云端 Windows 只运行专项。四个版本分别验证目录隔离、宿主安装和原生兼容性，保留独立升级验证。完整单元检查和重复全量模式在 Windows 会拒绝启动。

Windows Git Bash 发布预检通过 GitHub CLI 只读核对干净工作区 HEAD 对应的推送或手动 CI 结果，要求工作流、四组 Ubuntu 全量测试和四组 Windows 兼容性检查均已成功。可单独运行 `python scripts/check_cloud_tests.py`。结果缺失、跳过、超时、失败或无法查询时，预检报告失败，不回退到本机全量执行。PR 检查通过后仍须核对合并提交。

### 浏览器测试依赖

Playwright 仅是项目开发依赖，不进入普通用户的运行时依赖。浏览器缓存应使用项目或 CI 的临时目录，不安装到用户宿主中。

在项目虚拟环境安装开发依赖：

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

为当前终端设置绝对缓存路径：

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location) 'output/browser-cache'
```

下载测试用 Chromium：

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

Linux CI 还需 Playwright 的 Chromium 系统依赖；工作流使用 `playwright install --with-deps chromium`。缺少浏览器时应失败，不静默跳过。

交付冒烟只在自建临时项目中执行。它保留声明的页面/状态/视口矩阵，实际导航、交互、截图并核对加载资源；不会伪造图片理解或产品视觉验收。临时确认不写入调用者项目。每次证据保存在独立的 `output/release/delivery-smoke-<run-id>/` 目录，失败证据同样保留。

### 正式预检与本地调试

在确认 `bash` 指向实际 Git Bash（Windows）或系统 Bash（Linux），而不是 Windows 的 WSL 启动器之后，可运行完整预检：

```powershell
bash ./scripts/preflight.sh
```

该命令包含实际宿主探测和构建步骤；没有相应权限时不要启动，用原生命令完成获准项目并如实记录剩余阻断。不能将局部检查称为整份正式预检通过。

`--allow-dirty`、`--skip-preflight`、`--skip-benchmark` 和 `--skip-publish` 仅供本地调试或检查。发布脚本拒绝把这些参数与标签/Release 写入组合。发布脚本内部可先检查非打包项目，再紧接着完成实际构建、Twine 和制品绑定校验；该拆分不是免除打包检查。

## 入口行为与正式发布

- `scripts/release.sh` 默认仅准备和校验本地制品。
- `scripts/publish.sh` 是兼容别名，转交相同的 GitHub-only 入口；不再保留 PyPI 上传语义。
- `--repository` 只接受 `github`；其他值在执行工具或读取发布凭据前被拒绝。
- `--github-release` 必须同时指定 `--push-tag`，用于创建一个全新版本。普通路径拒绝复用现有标签。
- 外部写入前核对当前分支、远端主线、origin 目标、本地与远端标签及已有 Release；长时间验证之后再核对一次。
- 创建标签前和上传前再次验证构建回执、当前源码及附件摘要。检查失败就停止，不自动重试外部写入。
- 单独获准的 PyPI 发布也使用从远端 `main` 构建并验证的 wheel 和源码包。用 Twine 明确指定两份制品与 PyPI 的正式上传地址。上传后核对 PyPI 返回的版本、文件名和 SHA-256，再从公开索引隔离安装。

只有获得正式发布授权、准备结果已通过并确认新版本身份后，才使用以下形式。2.7.0 准备任务本身不授权执行此命令：

```powershell
bash ./scripts/release.sh --repository github --push-tag --github-release --notes-file docs/releases/2.7.0.md --yes
```

正式附件为：

- `fundev-<version>-py3-none-any.whl`
- `fundev-<version>.tar.gz`
- `SHA256SUMS.txt`
- `release-artifacts.json`：提交、版本、源码输入摘要及制品摘要的本地构建检查回执

回执是可复核记录，不是加密签名，也不能替代实际测试和发布授权。

## 发布后验证

1. 只读核对新标签实际提交、Release 状态、附件列表和校验值。
2. 在隔离环境使用该 Release 的 wheel 或本 fork 对应标签验证安装、CLI 及升级。
3. 对版本实际声明的宿主范围记录相应运行证据。没有执行的平台或模型仍标为未验证。
4. 正式 GitHub Release 发布后，检查 [Website Pages](https://github.com/mixyoung/fundev/actions/workflows/website-pages.yml) 的两次运行。标签触发的任务负责调度，`main` 上的任务负责构建、部署和线上核验。预发布版不触发部署。
5. 确认官网中英文首页、文档和更新日志共六页的在线内容与本次构建一致。另核对 GitHub About 与[产品用语](PRODUCT_TERMS.md)的中英文口号。交付记录分别列出版本、包、官网部署链接与核验结果，业务部署仍需单独授权。

### 官网补发

正式版本和 `main` 的项目版本必须一致。若已发布的版本没有启动部署，或网站内容修订合并后需要补发，在 Actions 的 Website Pages 页面选择 Run workflow 和 `main`，留空版本字段即可使用最新正式版。也可以执行以下命令。

```sh
gh workflow run website-pages.yml --repo mixyoung/fundev --ref main
```

检查新运行的部署和回读步骤。若仅回读失败，先排查缓存和版本差异。无需重建标签、重新上传安装包或修改 Pages 的分支保护。

## 部分失败与回退

- 若标签已推送但 Release 创建失败，先只读核对远端状态、标签提交和已验证的附件。普通脚本再次运行会因标签已存在而拒绝，这是保护行为。
- 由维护者单独授权后处理未完成的发布步骤，或采用新的版本号；不能盲目重发、移动标签或覆盖附件。
- 若 Release 已成功但本地事实记录失败，先核对实际发布状态，不重跑发布来修补本地记录。
- 已发布版本发生问题时，保留原制品和可追溯性，补充已知问题说明并发布新的修复版本。安装回退只使用经过核对的旧 GitHub 制品，并保留其兼容性/漏洞提示。
- PyPI 回退说明保留已发布文件和历史事实，修复通过新版本交付。
