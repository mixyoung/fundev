# UI 验收取证：宿主记录格式 v1

源码规则、浏览器运行与交互、视觉评审是三份独立结果。只为适用的 UI 工作取证。以下是格式说明，不是已完成的证据；不得复制示例冒充实际执行。

## 运行之前

用本项目已安装的 Super Dev Python 包，在当前项目中创建 `UIReviewEvidence(project_dir, current_prefix)`，从 `capture_binding()` 取得工作项、当前代码版本和 UI/UX、UI 契约摘要。将这次快照传给实际浏览器和看图步骤；查看旧截图时不刷新这组字段。页面范围由已确认 `*-ui-contract.json` 的 `screen_recipes` 给定，使用各配方 `id` 和 `required_states`，包含默认态。设备范围由同一契约的 `verification_handoff.runtime_targets` 给定：每项含唯一 `device`、CSS 像素 `width`/`height`、`producer_kind` 和 `url_schemes`。例如 Web 的桌面和移动端分别填写实际确认的视口，不能仅换标签重复同一视口。契约字节纳入原有三文档确认绑定；增减页面、状态或设备后原确认失效，沿用原确认门，不新增审批阶段。旧契约缺少明确设备/视口时应补齐并确认，不自动猜测范围或把缺口改成不适用。

在宿主用获准的工具运行真实页面，按目标状态执行导航、交互，记录实际页面 URL、视口、错误及原图。项目原始记录与截图放在 `output/ui-review/<实际运行编号>/`。去除地址和日志里的凭据、个人信息；没有授权不要发送到其他服务。

## 浏览器记录

从宿主实际执行记录整理 `format: super-dev-browser-run/v1` 的 JSON。字段：

- `binding`：运行前的快照；`run_id`：实际浏览器运行编号；`observed_at`：含时区的 ISO 时间。
- `producer`：`kind`、`host`、`id`（实际工具标识）；若关联已有 Web 工作流，另填实际 `workflow_run_id`。Web 使用 `browser` 与 `http`/`https`；桌面可按确认契约使用 `browser` 或 `desktop_runtime`，以及 `file`/`app`/`tauri` 定位；React Native/Flutter 使用 `native_runtime` 与 `app`；小程序使用 `miniapp_runtime` 与 `miniapp`。仍沿用同一记录格式，不把原生平台免验收或冒充浏览器。
- `pages`：每项含唯一 `id`、契约 `screen`、`state`、实际 `url`、`observed_at`、可对照的宿主 `event_id`、`viewport: {device, width, height}`。`device` 与尺寸必须逐项匹配已确认的运行目标。截图的 `capture.device_scale_factor` 默认 1；其他缩放必须实录。全页图另填 `capture.full_page: true`、`content_width`/`content_height`（CSS 像素），实际图片尺寸必须与页面范围乘缩放一致。结构损坏、截图截断或无法对应视口的输入不算通过；结构校验不是审美判断。`file` 指向本次原始 PNG/JPEG，`loaded_files` 列出与浏览器实际加载内容可核对的项目内源文件或构建文件。所有文件引用均为 `{path, sha256}`，以项目相对正斜线路径和实际字节十六进制摘要记录；不要用当前文件摘要硬贴到未知远端页面上。
- `steps`：每页附实际 `navigation` 和 `interaction`，每步含 `kind`、`action`、`expected`、`observed` 和 `status`（`PASS` 或 `FAIL`）。实际失败可在未取得截图时单独记录；跳过的步骤不是失败，不得填作通过。

将已有记录路径交给 `UIReviewEvidence.record_host_result(RUNTIME, record_path)`。它写入 `output/<prefix>-frontend-runtime.json`，不操作浏览器。旧 `frontend-runtime` 布尔值及 `frontend-source-checks` 只能说明静态探测。

## 视觉评审记录

有视觉能力的宿主主模型实际接收图片时，生产者类型为 `host_model`；无视觉主模型可使用已获准的视觉工具，类型为 `vision_tool`。从宿主/工具只导出与此次调用相关的输入和响应记录。接收了路径、OCR 文本、像素指标而非图像时，不写成 `image`。

- 图片输入清单 `format: super-dev-host-image-input/v1`：`producer: {kind, host, id}`、`run_id`、`observed_at`、`input_event_id`（实际图片输入的事件）。`attachments` 逐图标明实际输入的 `screenshot_id`、`content_type: image`、`media_type` 和 `sha256`，并以 `event_id`、`input_event: {path, sha256}` 引用宿主实际输入事件摘录。摘录保留原事件 `tool_use_id`（或 `id`）、`type`（`tool_result`、`tool_input` 或 `image_message`）和原始 `content` 的图片块：`type: image`、`source: {type: base64, media_type, data}`。检查器比对图片块实际字节，不接受自报标记、文本编码串或只有路径的事件。仅保存相关图片块，去掉无关文本和敏感元数据。若经裁剪、遮盖或缩放，记录 `derivation` 和原图引用；当前完整视觉通过只接受可核对的原始输入。
- 视觉响应 `format: super-dev-image-review/v1`：同一执行者和 `run_id`，记录 `binding`、`observed_at`、`browser_run_id`、`input_record: {path, sha256}`、`response_record: {path, sha256}`、实际 `response_event_id` 及 `response_to`（输入事件清单中匹配的图片事件）。响应摘录须保留 `id`（或 `tool_use_id`）、`type`（`review_message`、`tool_use` 或 `tool_result`）、原 `timestamp` 和相关 `content`，不保留无关会话。`observations` 的每一项含 `screenshot_id`、`dimension`（`layout`、`hierarchy`、`readability`、`brand`）、`status`、`location`、`observation`、`requirement`；失败还须写 `impact`、`recommendation`。通过结论也写实际看见什么，不只填“已检查”。原始响应的 `content` 须包含同一结构化观察数组（也可为含 `observations` 的 JSON 对象或其 JSON 字符串）；归一化的 `observations` 必须与原始观察逐项相同。响应中的失败优先保留，字段缺失或汇总改写不能得到通过；自由文本没有可核对结构化对应时保留未验证，不扫描 PASS/FAIL 关键词冒充语义理解。

将视觉响应路径交给 `UIReviewEvidence.record_host_result(VISUAL, record_path)`，生成 `output/<prefix>-ui-visual-review.json`。源码检查器分开写 `output/<prefix>-ui-source-review.json`；既有 UI review 入口只汇总结果。可用 Python 常量 `RUNTIME`、`VISUAL` 和类 `UIReviewEvidence` 从 `super_dev.reviewers.ui_review_evidence` 导入。

缺少可保留的真实输入、响应对应不上、页面未覆盖或宿主无图片能力时，保留其他检查并说明未验证。若仅记录本次未验证原因，可在视觉响应里填 `blocked_reason`：`no_image_capability`、`image_transfer_failed`、`tool_unavailable`、`partial_vision` 或 `input_record_unavailable`，不要填伪造的输入或观察。JSON 的结构和摘要只能核对链路一致性，不能认证宿主日志签名，也不能证明模型内部如何理解图片。截屏和程序检查不是用户预览确认，两者不相互代替。
