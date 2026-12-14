"""Terminal presentation of a completed doctor check."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from rich.cells import cell_len
from rich.text import Text

from .catalogs import host_display_name
from .host_experience_profile import build_host_standard_first_prompt
from .workflow_state import build_host_action_prompt

_SCOPE = {
    "manifest": "项目接入清单",
    "profile": "项目宿主配置",
    "host": "指定宿主",
    "auto": "本机自动检测",
    "all": "全部常规宿主",
    "unconfigured": "当前项目",
}
_MISSING = {
    "integrate": "缺少接入文件",
    "skill": "缺少项目技能",
    "slash": "缺少命令映射",
    "contract": "接入文件内容不符合要求",
    "dsh_skill_content": "项目技能缺失或内容与当前模板不一致",
    "competition_project_surfaces": "缺少冲刺模式配置",
}


def _problem(host: dict[str, Any]) -> str:
    reasons = []
    for key in host.get("missing", []):
        if key == "dsh_skill_content":
            check = host["checks"][key]
            expected = check.get("expected_version")
            old = sorted(set(check.get("versions", {}).values()) - {expected})
            if old and expected:
                reasons.append(f"项目技能版本 {'、'.join(old)}，当前 CLI 版本 {expected}")
                continue
        reasons.append(_MISSING.get(key, key))
    return "、".join(reasons) or "请查看详细检查结果"


def _ready_rows(targets: list[str], width: int) -> list[str]:
    """Wrap at host boundaries so a name like Claude Code stays together."""
    rows: list[str] = []
    line = ""
    for target in targets:
        label = host_display_name(target)
        if line and cell_len(f"{line}、{label}") > width:
            rows.append(line)
            line = ""
        line = f"{line}、{label}" if line else label
    if line:
        rows.append(line)
    return rows


def render_doctor_summary(
    console: Any,
    report: dict[str, Any],
    *,
    project: Path,
    state: dict[str, Any],
    recommended: str,
    detail: bool,
) -> None:
    """Show one verdict and one next step. Keep full prompts in the detailed report."""
    scope = report["target_scope"]
    hosts = report["hosts"]
    ready = [key for key, item in hosts.items() if item["ready"]]
    failed = [key for key, item in hosts.items() if not item["ready"]]
    detected = report["detected_hosts"]
    console.print(Text(f"Fundev Doctor   {project.name or project}", style="bold cyan"))
    if not hosts:
        if scope == "auto":
            console.print("未检测到可用宿主。请检查安装路径，或用 --host 指定宿主。")
        elif scope == "unconfigured":
            console.print("当前项目尚未选择宿主。请在项目根目录运行 fundev 并选择编程工具。")
        else:
            console.print("项目记录中没有可识别的宿主，请核对接入清单和 fundev.yaml。")
        console.print("本次未检查或修复任何宿主。可用 fundev doctor --all 查看全部常规宿主。")
        return

    score = report["compatibility"]["overall_score"]
    label = f"需处理 {len(failed)} 个宿主" if failed else "接入检查通过"
    console.print(
        Text(
            f"{label}   {len(ready)}/{len(hosts)} 就绪   兼容性评分 {score:.2f}/100",
            style="bold yellow" if failed else "bold green",
        )
    )
    console.print(f"检查范围  {_SCOPE[scope]}（{len(hosts)} 个）")
    if scope == "auto" or detail:
        excluded = len(set(detected) - set(hosts))
        note = f"，其中 {excluded} 个不在本次范围内，不计入评分" if excluded else ""
        console.print(f"本机检测  发现 {len(detected)} 个宿主{note}")
    if ready:
        console.print()
        console.print("已就绪", style="bold green")
        for line in _ready_rows(ready, max(1, console.width - 2)):
            console.print(Text("  " + line))
    if "repair_actions" in report:
        count = len(report["repair_actions"])
        console.print(f"修复已运行，涉及 {count} 个宿主。以上为复查结果。")

    if failed:
        console.print()
        console.print("需要处理", style="bold yellow")
        shown = failed if detail else failed[:5]
        for target in shown:
            console.print(Text(f"  {host_display_name(target)}  ·  {_problem(hosts[target])}"))
        if len(shown) < len(failed):
            console.print(f"  另有 {len(failed) - len(shown)} 个，请加 --detail 查看。")

    if not report["runtime_install_health"].get("healthy", False):
        console.print()
        console.print("运行环境需要检查", style="bold yellow")
        console.print("请确认 fundev 命令和当前 Python 来自同一环境。二者可以安装在不同磁盘。")

    plugin = report.get("dsh_plugin")
    if plugin and not detail:
        configured = plugin.get("version") or plugin.get("registered") or plugin.get("config_ok")
        if plugin.get("errors") or (
            configured and not all(plugin[k] for k in ("copy_ok", "config_ok", "registered"))
        ):
            console.print()
            console.print("DSH 可选插件配置不完整，可加 --detail 查看。", style="yellow")

    if not detail:
        console.print()
        console.print("下一步", style="bold cyan")
        if failed:
            target = failed[0]
            if "repair_actions" in report:
                console.print("  请先查看仍未通过的检查项和文件路径。")
                option = "--detail"
            else:
                console.print(f"  如需修复 {host_display_name(target)}，请在终端运行")
                option = "--repair"
            console.print(Text(f"  fundev doctor --host {target} {option}", style="bold"))
        if recommended in ready and (not failed or state.get("preferred_host") == recommended):
            if failed:
                console.print()
                console.print("其他已就绪宿主", style="bold cyan")
            host = host_display_name(recommended)
            status = state.get("status")
            if status and status not in {"not_initialized", "completed", "delivered"}:
                step = " ".join(str(state.get("current_step_label") or status).split())
                console.print(Text(f"  当前进度  {step[:48]}"))
                prompt = build_host_action_prompt(
                    target=recommended,
                    action_text="继续当前流程",
                    flow_variant=str(state.get("flow_variant") or "standard"),
                )["action"]
            else:
                prompt = build_host_standard_first_prompt(recommended)
            console.print(Text(f"  在 {host} 的项目会话中输入"))
            console.print(Text(f"  {prompt}", style="bold"))
        console.print()
        option = {"auto": " --auto", "all": " --all"}.get(scope, "")
        if scope == "host":
            option = f" --host {next(iter(hosts))}"
        console.print(f"查看检查详情  fundev doctor{option} --detail", style="dim")
        if scope in {"profile", "manifest"}:
            console.print("检查全部常规宿主  fundev doctor --all", style="dim")
