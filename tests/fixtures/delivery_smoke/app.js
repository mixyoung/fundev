"use strict";
const screens = globalThis.DELIVERY_SMOKE_SCREENS || [{ id: "smoke", label: "交付链路测试" }];
const selected = new URLSearchParams(location.search).get("screen") || screens[0].id;
const screen = screens.find((item) => item.id === selected);
if (!screen) throw new Error("Unknown smoke screen");
document.getElementById("screen-title").textContent = screen.label;
for (const item of screens) {
  const link = document.createElement("a");
  link.href = "?screen=" + encodeURIComponent(item.id);
  link.textContent = item.label;
  document.getElementById("screens").appendChild(link);
}
const action = document.getElementById("action");
const result = document.getElementById("result");
const status = document.getElementById("status");
const selector = document.getElementById("fixture-state");
const messages = {
  normal: "就绪", loading: "正在加载", empty: "暂无内容", error: "操作失败",
  disabled: "操作已禁用", "success-feedback": "操作成功", success: "操作成功",
  "permission-limited": "权限不足"
};
function setState(state) {
  if (!(state in messages)) throw new Error("Unsupported smoke state");
  selector.value = state;
  result.dataset.state = state;
  result.setAttribute("aria-busy", String(state === "loading"));
  status.textContent = messages[state];
  action.disabled = state === "disabled" || state === "permission-limited";
  document.getElementById("error").hidden = state !== "error";
  document.getElementById("items").replaceChildren();
  if (state !== "empty") {
    const item = document.createElement("li");
    item.textContent = "测试内容";
    document.getElementById("items").appendChild(item);
  }
}
action.addEventListener("click", () => { status.textContent = "动作已完成"; });
selector.addEventListener("change", () => setState(selector.value));
document.getElementById("reset").addEventListener("click", () => setState("normal"));
setState("normal");
