# Fundev 部署配置

在仓库根目录运行以下本地检查。构建上下文始终为仓库根目录，Compose 中的相对卷路径指向根目录的 `output/` 和 `.fundev/`。

```sh
docker compose -f deploy/docker-compose.yml config --quiet
docker build -f deploy/Dockerfile -t fundev:local .
```

[环境变量示例](.env.example)和[部署变量示例](.env.deploy.example)只展示配置格式。使用实际环境单独提供的值。Kubernetes 清单位于 [k8s](k8s/)。

## CI 接入

GitHub Actions 保留在 [工作流目录](../.github/workflows/)。其他平台的配置集中在 [ci](ci/)，外部平台需要按项目设置指定路径。

| 平台 | 仓库相对路径 | 接入注意事项 |
| --- | --- | --- |
| Azure Pipelines | `deploy/ci/azure-pipelines.yml` | 创建或编辑管道时指定 YAML |
| Jenkins | `deploy/ci/Jenkinsfile` | 将任务的 Script Path 指向该文件 |
| GitLab | `deploy/ci/gitlab-ci.yml` | 在项目 CI 配置中指定配置文件路径 |
| Bitbucket | `deploy/ci/bitbucket-pipelines.yml` | 作为参考配置保留。使用默认发现的镜像库需另行提供根目录入口 |

这些配置需要按实际环境设置镜像仓库、服务连接及发布权限。部署前单独验证，示例工程测试不能代替核心或控制台测试。
