# Fundev Web 控制台

从仓库根目录运行以下命令。前端构建使用 Node.js 22 和锁定的 npm 依赖。

```sh
npm --prefix fundev/web/frontend ci
npm --prefix fundev/web/frontend run lint
npm --prefix fundev/web/frontend test
npm --prefix fundev/web/frontend run build
python -m build
```

修改控制台源码后，同步跟踪 `fundev/web/frontend/dist/` 中的构建产物，包括新增和删除的带哈希文件。构建会生成 `THIRD-PARTY-LICENSES.txt`，该文件也随包提供。发布检查会验证 wheel 和源码包里的资源与这些文件一致。Python 打包读取现成产物，部署时只需安装 wheel 及其 Python 依赖。

安装后，在目标项目目录运行 `fundev web`，按终端显示的地址访问控制台。现有 Fundev 服务在 `/` 提供页面，在 `/assets/` 和 `/fundev-icon.svg` 提供包内静态资源，在 `/api/` 提供业务接口。浏览器加载界面只连接该服务，无需 Node.js、前端开发服务器或公网连接。
