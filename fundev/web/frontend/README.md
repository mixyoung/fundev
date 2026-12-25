# Fundev Web 控制台

从仓库根目录运行以下命令。前端构建使用 Node.js 22（验证组合为 22.24.0 和 npm 11.11.0）和锁定的 npm 依赖。

```sh
npm --prefix fundev/web/frontend ci
npm --prefix fundev/web/frontend run lint
npm --prefix fundev/web/frontend run typecheck
npm --prefix fundev/web/frontend test
npm --prefix fundev/web/frontend run build
python -m build
```

修改控制台源码后，同步跟踪 `fundev/web/frontend/dist/` 中的构建产物，包括新增和删除的带哈希文件。构建会生成 `THIRD-PARTY-LICENSES.txt`，该文件也随包提供。发布检查会验证 wheel 和源码包里的资源与这些文件一致。Python 打包读取现成产物，部署时只需安装 wheel 及其 Python 依赖。

安装后，在目标项目目录运行 `fundev web`，按终端显示的地址访问控制台。现有 Fundev 服务在 `/` 提供页面，在 `/assets/` 和 `/fundev-icon.svg` 提供包内静态资源，在 `/api/` 提供业务接口。浏览器加载界面只连接该服务，无需 Node.js、前端开发服务器或公网连接。

## 第一次使用

1. 在项目目录的交互终端启动 `fundev web`。默认只监听本机。打开终端给出的一次性授权链接，五分钟内有效，请勿转发。当前标签页刷新后仍可使用。链接已用过时，请返回已授权的标签页，或重启服务获取新链接。
2. 直接打开普通地址可以查看进度。如果启动前指定了 `FUNDEV_API_KEY`，请在右上角「设置 → API 密钥」填写同一密钥。此密钥只用于控制台操作。远程监听或非交互启动时不会生成本机授权链接，未配置密钥时仅能读取公开状态。
3. 在「工作流概览」查看当前待办。点击阶段查看说明、核对材料。已有项目可以复制继续指令，在同一项目的开发工具中发送。即使「运行历史」为空，也可以看到项目记录的进度。
4. 「执行工作流」会发起一条新运行。七项执行任务与概览的九个项目阶段用途不同。阶段和审批检查通过后，只写回本次改动的语言偏好和检查要求。人工确认仍须单独完成。
5. 「交付与审查」先显示当前目标的历史报告名称和时间。点击「开始检查」后依次核对项目和证据，期间可取消。取消会停止后续步骤，已在运行的文件扫描在下一个取消检查点退出。历史报告不代表当前检查结果。

若显示「响应超时」，可重试读取状态。提交结果不明时先核对记录，避免重复写入。调整「项目配置」中的质量分数不会修复连接或授权问题。

## 维护本地界面

入口为 src/main.tsx，外壳与导航位于 src/layouts，专业交互与页面位于 src/pages、src/components、src/annotations.ts 和各业务模块。src/theme/tokens.css 按字体、重置、组件、Neutral、业务层的顺序加载样式。public/color-mode.js 只在首屏读取本地外观，保持与 React 的同名偏好兼容。保留浏览器的同源策略。

升级时一起核对核心组件和主题的精确版本、React 与 StyleX 同行依赖、Lucide 的唯一实例以及中文消息。按公开子路径引入，验证对话框、键盘和明暗模式。包自带的 Figtree 字体、许可与动态模块必须进入离线核查。字标和图标来自仓库内已确认的 Fundev 资产，运行时不得跨目录读取。

## 许可来源

Vite 会核对补充许可原文和版本。Core 与 Neutral 的 MIT 文本取自 [Astryx v0.7.33](https://raw.githubusercontent.com/meta/astryx/v0.7.33/LICENSE)，保存于 licenses/astryx.txt。StyleX 0.19.2 对应 [发布提交的许可](https://raw.githubusercontent.com/facebook/stylex/d7e6174c5384c64b87bc5fde1f57eedd7c11c5aa/LICENSE)，保存于 licenses/stylex.txt。主题内的 fonts/figtree.LICENSE.txt 随构建读取。升级时复核上游内容，按 LF 文本核对 SHA-256 后更新精确匹配。缺文件或摘要不匹配应停止构建。

## 测试隔离

在合成项目、独立用户目录和浏览器上下文中检查写入、取消与审批，使用临时测试授权。运行列表和项目证据的归属不同，不能把同一目录的打包文件当作历史运行独占的材料。浏览器报告不保存授权头和密钥。人工预览、真实安装和断网检查分别保留证据。
