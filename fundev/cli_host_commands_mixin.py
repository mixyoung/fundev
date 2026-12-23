"""Host onboarding, maintenance and cleanup commands."""

import argparse
import contextlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from rich.panel import Panel

from . import __version__
from .catalogs import (
    PRIMARY_HOST_TOOL_IDS,
)
from .config import ConfigManager, get_config_manager
from .integrations.install_manifest import record_install_manifest
from .terminal import output_mode_label, output_mode_reason
from .workflow_state import (
    load_framework_playbook_summary,
)


class CliHostCommandsMixin:
    def _cmd_onboard(self, args) -> int:
        """首次接入向导：宿主选择 + 集成 + skill + slash"""
        from .integrations import IntegrationManager
        from .skills import SkillManager

        if not self._ensure_host_support_matrix():
            return 1
        include_user_surfaces = self._include_user_surfaces(args)
        if self._is_manual_install_host(getattr(args, "host", None)):
            return int(
                self._print_manual_install_host_guidance(
                    target=str(args.host), command_name="onboard"
                )
            )

        project_dir = Path.cwd()
        integration_manager = IntegrationManager(project_dir)
        if project_dir.resolve() == integration_manager.user_directories.home:
            self.console.print("当前目录是用户主目录。请进入项目根目录后再运行 fundev。")
            return 1
        skill_manager = SkillManager(project_dir)
        detail = bool(getattr(args, "detail", False))

        available_targets = self._public_host_targets(integration_manager=integration_manager)
        targets: list[str]
        detected_meta: dict[str, list[str]] = {}

        if args.host:
            targets = [args.host]
        elif args.all:
            targets = available_targets
        elif args.auto:
            targets, detected_meta = self._detect_host_targets(available_targets=available_targets)
            if not targets:
                self.console.print("[red]未检测到可用宿主，请改用 --host 指定或使用 --all[/red]")
                self.console.print(f"[dim]{self._custom_host_path_override_hint()}[/dim]")
                return 1
            self.console.print(
                f"[cyan]自动检测到 {len(targets)} 个宿主：{', '.join(self._host_label(target) for target in targets)}[/cyan]"
            )
            for target in targets:
                reasons = ", ".join(
                    self._format_detection_reason(item) for item in detected_meta.get(target, [])
                )
                if reasons:
                    self.console.print(f"[dim]  - {self._host_label(target)}: {reasons}[/dim]")
        else:
            try:
                targets = self._resolve_onboard_targets(
                    available_targets=available_targets,
                    host=args.host,
                    all_targets=bool(args.all),
                    non_interactive=bool(args.yes),
                )
            except ValueError as exc:
                self.console.print(f"[red]{exc}[/red]")
                return 1

        if not targets:
            self.console.print("[red]未选择任何宿主工具[/red]")
            return 1

        if getattr(args, "stable_only", False):
            stable_targets = []
            for t in targets:
                profile = integration_manager.get_adapter_profile(t)
                cert = profile.certification_label.lower()
                if cert.startswith("certified") or cert.startswith("compatible"):
                    stable_targets.append(t)
            if not stable_targets:
                self.console.print("[yellow]未找到 Certified 或 Compatible 级别的宿主[/yellow]")
                return 1
            skipped = set(targets) - set(stable_targets)
            if skipped:
                self.console.print(
                    f"[dim]跳过 Experimental 宿主: {', '.join(self._host_label(target) for target in sorted(skipped))}[/dim]"
                )
            targets = stable_targets

        setattr(args, "_selected_targets", list(targets))
        if getattr(args, "with_user_skills", False):
            try:
                skill_manager.install_user_builtins(targets, check_only=True)
            except (ValueError, OSError) as exc:
                self.console.print(f"用户技能预检失败，项目保持不变。{exc}", markup=False)
                return 1

        self.console.print("")
        from rich.panel import Panel
        from rich.rule import Rule

        self.console.print(
            Panel(
                f"[bold cyan]Fundev Onboard[/bold cyan]\n\n"
                f"  [dim]项目[/dim]      {project_dir.name}\n"
                f"  [dim]目标宿主[/dim]  {len(targets)} 个\n"
                f"  [dim]版本[/dim]      {__version__}",
                border_style="cyan",
                expand=True,
                padding=(1, 2),
            )
        )
        self.console.print("")
        has_error = False
        target_results: list[dict[str, Any]] = []
        for idx, target in enumerate(targets, 1):
            protocol = integration_manager._protocol_profile(target=target)
            protocol_summary = protocol.get("summary", "") if isinstance(protocol, dict) else ""
            self.console.print(
                Rule(
                    f"[bold cyan] {idx}/{len(targets)} [/bold cyan] [bold]{self._host_label(target)}[/bold]  [dim]{protocol_summary}[/dim]",
                    style="dim cyan",
                )
            )
            self.console.print("")

            profile = integration_manager.get_adapter_profile(target)
            manifest_paths: list[str] = []
            has_project_surface = False
            has_global_surface = False
            has_runtime_surface = False
            target_errors: list[str] = []

            if getattr(args, "dry_run", False):
                surfaces = integration_manager.collect_managed_surface_paths(
                    target=target,
                    include_user_surfaces=include_user_surfaces,
                )
                self.console.print("  [dim]将写入以下文件:[/dim]")
                for key, path in surfaces.items():
                    exists = path.exists()
                    status = "[dim]已存在[/dim]" if exists else "[cyan]新建[/cyan]"
                    self.console.print(f"    {status} {path}")
                self.console.print("")
                continue

            # Check whether this host has integration files to write
            target_config = integration_manager.TARGETS.get(target)
            has_integrate_files = bool(target_config and target_config.files)

            if not args.skip_integrate and has_integrate_files:
                try:
                    written_files = integration_manager.setup(target=target, force=args.force)
                    integrate_written_count = len(written_files)
                    if target == "zcode":
                        self.console.print(
                            "  ZCode 工作区钩子已配置，请在设置 → 钩子中审核并信任，再新建会话或使用 /reload。"
                        )
                    if target == "workbuddy":
                        self.console.print(
                            "  WorkBuddy 项目钩子已配置，请在当前授权目录新建任务并核对执行结果。"
                        )
                    if target in {"codex", "codex-cli"}:
                        self.console.print(
                            "  Codex 项目 Hook 已配置。请在设置 → Hooks 或 CLI /hooks 中审核并信任后再使用。"
                        )
                    if written_files:
                        has_project_surface = True
                        manifest_paths.extend(str(item) for item in written_files)
                    if written_files:
                        if detail:
                            for item in written_files:
                                self.console.print(
                                    f"  [green]✓[/green] 集成规则: {item}",
                                    soft_wrap=True,
                                )
                        else:
                            self.console.print(
                                f"  [green]✓[/green] 集成规则: {integrate_written_count} 项"
                            )
                    else:
                        self.console.print("  [dim]- 集成规则已存在（可加 --force 覆盖）[/dim]")
                    if include_user_surfaces:
                        global_protocol = integration_manager.setup_global_protocol(
                            target=target, force=args.force
                        )
                        if global_protocol is not None:
                            has_global_surface = True
                            manifest_paths.append(str(global_protocol))
                            if detail:
                                self.console.print(
                                    f"  [green]✓[/green] 宿主协议: {global_protocol}",
                                    soft_wrap=True,
                                )
                            else:
                                self.console.print("  [green]✓[/green] 宿主协议: 已写入")
                        global_agent_surfaces = integration_manager.setup_global_agent_surfaces(
                            target=target,
                            force=args.force,
                        )
                        if global_agent_surfaces:
                            has_global_surface = True
                            manifest_paths.extend(str(item) for item in global_agent_surfaces)
                            if detail:
                                for item in global_agent_surfaces:
                                    self.console.print(
                                        f"  [green]✓[/green] 用户级 Agent 面: {item}",
                                        soft_wrap=True,
                                    )
                            else:
                                self.console.print(
                                    f"  [green]✓[/green] 用户级 Agent 面: {len(global_agent_surfaces)} 项"
                                )
                except Exception as exc:
                    has_error = True
                    target_errors.append(f"integrate: {exc}")
                    self.console.print(f"  [yellow]⚠[/yellow] 集成规则写入失败: {exc}")
            elif not args.skip_integrate and not has_integrate_files:
                self.console.print("  [dim]- 该宿主无项目级集成文件，跳过集成规则[/dim]")
                # Still attempt global protocol even for hosts without project files
                try:
                    if include_user_surfaces:
                        global_protocol = integration_manager.setup_global_protocol(
                            target=target, force=args.force
                        )
                        if global_protocol is not None:
                            has_global_surface = True
                            manifest_paths.append(str(global_protocol))
                            if detail:
                                self.console.print(
                                    f"  [green]✓[/green] 宿主协议: {global_protocol}",
                                    soft_wrap=True,
                                )
                            else:
                                self.console.print("  [green]✓[/green] 宿主协议: 已写入")
                        global_agent_surfaces = integration_manager.setup_global_agent_surfaces(
                            target=target,
                            force=args.force,
                        )
                        if global_agent_surfaces:
                            has_global_surface = True
                            manifest_paths.extend(str(item) for item in global_agent_surfaces)
                            if detail:
                                for item in global_agent_surfaces:
                                    self.console.print(
                                        f"  [green]✓[/green] 用户级 Agent 面: {item}",
                                        soft_wrap=True,
                                    )
                            else:
                                self.console.print(
                                    f"  [green]✓[/green] 用户级 Agent 面: {len(global_agent_surfaces)} 项"
                                )
                except Exception as exc:
                    target_errors.append(f"global integrate: {exc}")
                    self.console.print(f"  [yellow]⚠[/yellow] 宿主协议写入失败: {exc}")

            if (
                include_user_surfaces
                and not args.skip_skill
                and IntegrationManager.requires_skill(target)
            ):
                try:
                    if not skill_manager.skill_surface_available(target):
                        self.console.print(
                            "  [dim]- 未检测到官方或兼容 Skill 目录，已跳过宿主级 Skill 安装[/dim]"
                        )
                    else:
                        target_skill_name = SkillManager.default_skill_name(target)
                        installed = set(skill_manager.list_installed(target))
                        if target_skill_name in installed and not args.force:
                            self.console.print(
                                f"  [dim]- Skill 已存在: {target_skill_name}（可加 --force 重装）[/dim]"
                            )
                        else:
                            install_result = skill_manager.install(
                                source="fundev",
                                target=target,
                                name=target_skill_name,
                                force=args.force,
                            )
                            manifest_paths.append(str(install_result.path))
                            has_global_surface = True
                            if detail:
                                self.console.print(
                                    f"  [green]✓[/green] Skill: {install_result.path}",
                                    soft_wrap=True,
                                )
                            else:
                                self.console.print("  [green]✓[/green] Skill: 已安装")
                except Exception as exc:
                    has_error = True
                    target_errors.append(f"skill: {exc}")
                    self.console.print(f"  [red]✗[/red] Skill 安装失败: {exc}")
            elif not args.skip_skill and not args.skip_integrate:
                project_skill = integration_manager.project_skill_path(target)
                if project_skill and project_skill.is_file():
                    self.console.print("  [dim]项目级 Skill 已就绪[/dim]")

            if not args.skip_slash:
                try:
                    if integration_manager.supports_command_files(target):
                        slash_file = integration_manager.setup_slash_command(
                            target=target,
                            force=args.force,
                        )
                        if slash_file is None:
                            self.console.print(
                                "  [dim]- /fundev 映射已存在（可加 --force 覆盖）[/dim]"
                            )
                        else:
                            has_project_surface = True
                            manifest_paths.append(str(slash_file))
                            if detail:
                                self.console.print(
                                    f"  [green]✓[/green] /fundev 映射: {slash_file}",
                                    soft_wrap=True,
                                )
                            else:
                                self.console.print("  [green]✓[/green] /fundev 映射: 已写入")
                        if include_user_surfaces:
                            global_slash_file = integration_manager.setup_global_slash_command(
                                target=target,
                                force=args.force,
                            )
                            if global_slash_file is None:
                                self.console.print(
                                    "  [dim]- 全局 /fundev 映射已存在（可加 --force 覆盖）[/dim]"
                                )
                            elif (
                                slash_file is None
                                or global_slash_file.resolve() != slash_file.resolve()
                            ):
                                has_global_surface = True
                                manifest_paths.append(str(global_slash_file))
                                if detail:
                                    self.console.print(
                                        f"  [green]✓[/green] 全局 /fundev 映射: {global_slash_file}",
                                        soft_wrap=True,
                                    )
                                else:
                                    self.console.print(
                                        "  [green]✓[/green] 全局 /fundev 映射: 已写入"
                                    )
                        jam_slash_file = integration_manager.setup_jam_slash_command(
                            target=target,
                            force=args.force,
                        )
                        if jam_slash_file is None:
                            self.console.print(
                                "  [dim]- /fundev-jam 映射已存在（可加 --force 覆盖）[/dim]"
                            )
                        else:
                            has_project_surface = True
                            manifest_paths.append(str(jam_slash_file))
                            if detail:
                                self.console.print(
                                    f"  [green]✓[/green] /fundev-jam 映射: {jam_slash_file}",
                                    soft_wrap=True,
                                )
                            else:
                                self.console.print("  [green]✓[/green] /fundev-jam 映射: 已写入")
                        if include_user_surfaces:
                            global_jam_slash_file = (
                                integration_manager.setup_global_jam_slash_command(
                                    target=target,
                                    force=args.force,
                                )
                            )
                            if global_jam_slash_file is None:
                                self.console.print(
                                    "  [dim]- 全局 /fundev-jam 映射已存在（可加 --force 覆盖）[/dim]"
                                )
                            elif (
                                jam_slash_file is None
                                or global_jam_slash_file.resolve() != jam_slash_file.resolve()
                            ):
                                has_global_surface = True
                                manifest_paths.append(str(global_jam_slash_file))
                                if detail:
                                    self.console.print(
                                        f"  [green]✓[/green] 全局 /fundev-jam 映射: {global_jam_slash_file}",
                                        soft_wrap=True,
                                    )
                                else:
                                    self.console.print(
                                        "  [green]✓[/green] 全局 /fundev-jam 映射: 已写入"
                                    )
                    else:
                        self.console.print(
                            "  [dim]- 宿主使用原生技能菜单，已跳过自定义命令文件[/dim]"
                            if target in {"deepseek-harness", "antigravity-cli", "vscode-copilot"}
                            else "  [dim]- 该宿主不支持 /fundev 或 /fundev-jam，已跳过 slash 映射[/dim]"
                        )
                except Exception as exc:
                    has_error = True
                    target_errors.append(f"slash: {exc}")
                    self.console.print(f"  [red]✗[/red] slash 映射失败: {exc}")

            self.console.print(f"  [cyan]主入口[/cyan]: {profile.primary_entry}")
            if profile.requires_restart_after_onboard:
                self.console.print("  [yellow]注意[/yellow]: 接入完成后需要重启宿主")
            if detail:
                for step in profile.post_onboard_steps:
                    self.console.print(f"  [dim]- {step}[/dim]")
            elif profile.post_onboard_steps:
                self.console.print(f"  [dim]- {profile.post_onboard_steps[0]}[/dim]")

            def inspect_contract() -> list[str]:
                return self._collect_onboard_contract_failures(
                    integration_manager=integration_manager,
                    target=target,
                    skill_name=args.skill_name,
                    skip_skill=bool(args.skip_skill),
                    skip_integrate=bool(args.skip_integrate),
                    skip_slash=bool(args.skip_slash),
                    include_user_surfaces=include_user_surfaces,
                )

            contract_failures = inspect_contract()
            # A protected file or failed write must not trigger a second, forced install.
            if contract_failures and not (args.force or target_errors or args.skip_integrate):
                try:
                    refreshed = self._refresh_onboard_contract_surfaces(
                        integration_manager=integration_manager,
                        skill_manager=skill_manager,
                        target=target,
                        skill_name=args.skill_name,
                        skip_skill=bool(args.skip_skill),
                        skip_slash=bool(args.skip_slash),
                        include_user_surfaces=include_user_surfaces,
                    )
                except (OSError, ValueError) as exc:
                    target_errors.append(f"refresh: {exc}")
                    self.console.print(f"  自动刷新失败: {exc}", markup=False)
                else:
                    contract_failures = inspect_contract()
                    if refreshed and not contract_failures:
                        self.console.print(
                            f"  [yellow]![/yellow] 检测到旧版接入文件，已自动刷新: {', '.join(refreshed)}"
                        )
            auto_repair_actions: dict[str, str] = {}
            if not target_errors:
                auto_repair_actions = self._auto_repair_onboard_target(
                    project_dir=project_dir,
                    target=target,
                    skill_name=args.skill_name,
                    check_integrate=not args.skip_integrate,
                    check_skill=not args.skip_skill,
                    check_slash=not args.skip_slash,
                    include_user_surfaces=include_user_surfaces,
                )
            if auto_repair_actions:
                contract_failures = inspect_contract()
                action_text = ", ".join(f"{k}={v}" for k, v in auto_repair_actions.items())
                if contract_failures or any(
                    v.startswith("failed") for v in auto_repair_actions.values()
                ):
                    target_errors.append(f"repair: {action_text}")
                    self.console.print(f"  自动修复失败: {action_text}", markup=False)
                else:
                    self.console.print(
                        f"  [yellow]![/yellow] 检测到安装残留，已自动修复: {action_text}"
                    )
            if contract_failures:
                target_errors.extend(contract_failures)
                self.console.print("  [red]✗[/red] 宿主契约校验失败:")
                for failure in contract_failures[:6]:
                    self.console.print(f"  - {failure}", markup=False)
            if target_errors:
                has_error = True
            else:
                self.console.print("  [green]✓[/green] 宿主契约校验通过")
                if not manifest_paths or (
                    target
                    in (
                        SkillManager.OWNED_SKILL_HOSTS
                        | {
                            "codex",
                            "codex-cli",
                            "antigravity",
                            "antigravity-cli",
                            "vscode-copilot",
                            "copilot-cli",
                        }
                    )
                ):
                    managed_surfaces = integration_manager.collect_managed_surface_paths(
                        target=target,
                        skill_name=args.skill_name,
                        include_user_surfaces=include_user_surfaces,
                    )
                    for surface_key, surface_path in managed_surfaces.items():
                        if surface_path.exists():
                            manifest_paths.append(str(surface_path))
                            if surface_key.startswith(("project:", "project-slash:")):
                                has_project_surface = True
                            else:
                                has_global_surface = True
                if target in {"workbuddy", "zcode"}:
                    from .enforcement.host_hooks import HostHooksConfigurator

                    has_runtime_surface = (
                        str(HostHooksConfigurator(project_dir).settings_path(target))
                        in manifest_paths
                    )
                if target == "claude-code" and any(
                    Path(path)
                    .as_posix()
                    .endswith((".claude/settings.local.json", ".claude/settings.json"))
                    for path in manifest_paths
                ):
                    has_runtime_surface = True
                try:
                    record_install_manifest(
                        project_dir,
                        host=target,
                        family=integration_manager.host_family(target),
                        scopes={
                            "project": has_project_surface,
                            "global": has_global_surface,
                            "runtime": has_runtime_surface,
                        },
                        paths=manifest_paths,
                    )
                except Exception as exc:
                    has_error = True
                    target_errors.append(f"manifest: {exc}")
                    self.console.print(f"  保存安装清单失败: {exc}", markup=False)
            target_results.append(
                {
                    "target": target,
                    "manifest_paths": sorted(set(manifest_paths)),
                    "contract_failures": contract_failures,
                    "auto_repair_actions": auto_repair_actions,
                    "errors": target_errors,
                }
            )

        self.console.print("")
        if args.dry_run:
            self.console.print(
                Panel(
                    "[bold cyan]Dry Run 完成[/bold cyan]\n\n"
                    "  以上为预览，未实际写入任何文件\n"
                    "  去掉 --dry-run 参数执行实际安装",
                    border_style="cyan",
                    expand=True,
                    padding=(1, 2),
                )
            )
            return 0

        combined = bool(getattr(args, "with_user_skills", False))
        if combined and not has_error:
            try:
                paths = skill_manager.install_user_builtins(targets)
                self.console.print(f"已核对 {len(paths)} 个用户技能文件，用户规则与命令保持不变。")
            except (ValueError, OSError) as exc:
                has_error = True
                self.console.print(f"项目已接入，用户技能写入失败。{exc}", markup=False)
        smoke_report_paths = self._write_onboard_smoke_report(
            include_user_skills=combined,
            project_dir=project_dir,
            integration_manager=integration_manager,
            include_user_surfaces=include_user_surfaces,
            target_results=target_results,
            status="partial" if has_error else "ok",
        )
        setattr(args, "_smoke_report_paths", smoke_report_paths)
        if has_error:
            self.console.print(
                Panel(
                    "[bold red]Onboard 完成（部分失败）[/bold red]\n\n"
                    "  先不要继续开发，也先不要回宿主里试错。\n"
                    "  请先核对上述错误，涉及用户原文时请先恢复，再运行 [cyan]fundev doctor --host <host> --detail[/cyan]\n"
                    "  需要看完整落点时再加 [cyan]--detail[/cyan]",
                    border_style="red",
                    expand=True,
                    padding=(1, 2),
                )
            )
            self.console.print(
                f"[dim]接入冒烟验证指南: {smoke_report_paths.get('markdown', '')}[/dim]"
            )
            return 1

        next_steps = self._build_onboard_next_steps(targets=targets)
        steps_text = "\n".join(f"  [green]>[/green] {line}" for line in next_steps)
        resume_lines = (
            self._build_session_resume_card_lines(project_dir=project_dir, target=targets[0])
            if targets
            else []
        )
        resume_text = ""
        if resume_lines:
            resume_text = "\n\n[bold]如果你是在继续已有流程:[/bold]\n\n" + "\n".join(
                f"  [cyan]>[/cyan] {line}" for line in resume_lines
            )
        self.console.print(
            Panel(
                f"[bold green]Onboard 完成[/bold green]\n\n"
                f"[bold]终端到此为止，真正开发回到宿主里。[/bold]\n\n"
                f"[bold]接下来这样用:[/bold]\n\n{steps_text}{resume_text}\n\n"
                f"[dim]冒烟验证指南: {smoke_report_paths.get('markdown', '')}[/dim]\n"
                "[dim]提示: 先看冒烟验证指南中的框架重点、必验场景和交付证据，"
                "再复制第一句。[/dim]\n"
                f"[dim]只有没进入 research -> 三文档 -> 等待确认，才回终端运行 doctor。[/dim]",
                border_style="green",
                expand=True,
                padding=(1, 2),
            )
        )
        self.console.print(f"[dim]接入冒烟验证指南: {smoke_report_paths.get('markdown', '')}[/dim]")
        return 0

    def _collect_onboard_contract_failures(
        self,
        *,
        integration_manager,
        target: str,
        skill_name: str,
        skip_skill: bool,
        include_user_surfaces: bool,
        skip_integrate: bool = False,
        skip_slash: bool = False,
    ) -> list[str]:
        contract_surfaces = integration_manager.collect_managed_surface_paths(
            target=target,
            skill_name=skill_name,
            include_user_surfaces=include_user_surfaces,
        )
        surface_classification = integration_manager.managed_surface_classification(
            target=target,
            skill_name=skill_name,
        )
        contract_failures: list[str] = []
        for surface_key, surface_path in contract_surfaces.items():
            if not surface_classification.get(surface_key, {}).get("required"):
                continue
            if surface_key.startswith("skill:"):
                if skip_skill:
                    continue
            elif surface_key.startswith(("project-slash:", "global-slash:")):
                if skip_slash:
                    continue
            elif skip_integrate:
                continue
            try:
                content = surface_path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                contract_failures.append(str(surface_path))
                continue
            if integration_manager.audit_surface_contract(
                target, surface_key, surface_path, content
            ):
                contract_failures.append(str(surface_path))
        return contract_failures

    def _refresh_onboard_contract_surfaces(
        self,
        *,
        integration_manager,
        skill_manager,
        target: str,
        skill_name: str,
        skip_skill: bool,
        include_user_surfaces: bool,
        skip_slash: bool = False,
    ) -> list[str]:
        from .integrations import IntegrationManager

        refreshed: list[str] = []
        integration_manager.setup(target=target, force=True)
        refreshed.append("integrate")
        if include_user_surfaces:
            integration_manager.setup_global_protocol(target=target, force=True)
            if integration_manager.setup_global_agent_surfaces(target=target, force=True):
                refreshed.append("user-agents")
            refreshed.append("user-surfaces")

        if not skip_slash and integration_manager.supports_command_files(target):
            integration_manager.setup_slash_command(target=target, force=True)
            refreshed.append("slash")
            if include_user_surfaces:
                integration_manager.setup_global_slash_command(target=target, force=True)
                refreshed.append("user-slash")

        if (
            include_user_surfaces
            and not skip_skill
            and IntegrationManager.requires_skill(target)
            and skill_manager.skill_surface_available(target)
        ):
            skill_manager.install(
                source="fundev",
                target=target,
                name=skill_name,
                force=True,
            )
            refreshed.append("skill")

        return refreshed

    def _auto_repair_onboard_target(
        self,
        *,
        project_dir: Path,
        target: str,
        skill_name: str,
        check_integrate: bool,
        check_skill: bool,
        check_slash: bool,
        include_user_surfaces: bool,
    ) -> dict[str, str]:
        report = self._collect_host_diagnostics(
            project_dir=project_dir,
            targets=[target],
            skill_name=skill_name,
            check_integrate=check_integrate,
            check_skill=check_skill,
            check_slash=check_slash,
        )
        host_report = (report.get("hosts", {}) or {}).get(target, {})
        if not isinstance(host_report, dict) or bool(host_report.get("ready", False)):
            return {}

        repair_actions = self._repair_host_diagnostics(
            project_dir=project_dir,
            report=report,
            skill_name=skill_name,
            force=True,
            check_integrate=check_integrate,
            check_skill=check_skill,
            check_slash=check_slash,
            include_user_surfaces=include_user_surfaces,
        )
        return repair_actions.get(target, {}) if isinstance(repair_actions, dict) else {}

    def _cmd_doctor(self, args) -> int:
        """Check only the requested hosts, and report the result after any repair."""
        from .cli_doctor import render_doctor_summary
        from .host_doctor import doctor_candidates, empty_project_card, resolve_doctor_targets
        from .integrations import IntegrationManager
        from .review_state import load_workflow_state

        detail = bool(getattr(args, "detail", False))
        interactive = (
            not args.json
            and not getattr(args, "quiet", False)
            and getattr(self.console, "is_terminal", False)
        )
        progress = (
            self.console.status("正在读取项目接入配置...", spinner="line")
            if interactive
            else contextlib.nullcontext()
        )
        with progress as status:
            if not self._ensure_host_support_matrix():
                return 1

            project_dir = Path.cwd()
            manager = IntegrationManager(project_dir)
            available = self._public_host_targets(integration_manager=manager)
            # A full PATH scan is expensive on Windows. Project checks only need
            # it when explicitly requested, or for the detailed inventory.
            if args.auto or detail or args.json:
                if status:
                    status.update("正在检测本机可用宿主...")
                detected, meta = self._detect_host_targets(available_targets=available)
            else:
                detected, meta = [], {}
            targets, scope = resolve_doctor_targets(
                project_dir,
                host=args.host,
                auto=args.auto,
                all_hosts=args.all,
                available=available,
                detected=detected,
            )
            checks = {
                "check_integrate": not args.skip_integrate,
                "check_skill": not args.skip_skill,
                "check_slash": not args.skip_slash,
            }

            def inspect_hosts() -> dict[str, Any]:
                result: dict[str, Any] = self._collect_host_diagnostics(
                    project_dir=project_dir, targets=targets, skill_name=args.skill_name, **checks
                )
                return result

            if status:
                status.update(f"正在检查 {len(targets)} 个宿主的接入文件、技能和命令...")
            report = inspect_hosts()
            fix = getattr(args, "fix", False) and not report["overall_ready"]
            if targets and (args.repair or fix):
                if status:
                    status.update("正在修复所选宿主的接入配置...")
                actions = self._repair_host_diagnostics(
                    project_dir=project_dir,
                    report=report,
                    skill_name=args.skill_name,
                    force=bool(args.force),
                    include_user_surfaces=self._include_user_surfaces(args),
                    **checks,
                )
                if status:
                    status.update("正在复查修复结果...")
                report = inspect_hosts()
                report["repair_actions"] = actions

            if status:
                status.update("正在汇总诊断结果...")
            compatibility = self._build_compatibility_summary(
                report=report, targets=targets, **checks
            )
            if not targets:
                report["overall_ready"] = False
                compatibility.update(overall_score=None, flow_consistency_score=None)
            report.update(
                target_scope=scope,
                selected_targets=targets,
                detected_hosts=detected,
                detection_details_pretty=self._explain_detection_details(meta),
                compatibility=compatibility,
                runtime_install_health=self._collect_runtime_install_health(),
            )
            if "deepseek-harness" in targets:
                from .integrations.dsh_plugin_copy import diagnose

                report["dsh_plugin"] = diagnose(project_dir)

            state = load_workflow_state(project_dir) or {}
            visible, preferred = doctor_candidates(
                targets, detected, report["hosts"], str(state.get("preferred_host", ""))
            )
            if detail or args.json:
                if not targets and scope != "auto":
                    card = empty_project_card()
                else:
                    card = self._build_detected_host_decision_card(
                        project_dir=project_dir,
                        integration_manager=manager,
                        detected_targets=visible,
                        detected_meta={key: meta.get(key, []) for key in visible},
                        preferred_targets=preferred if scope not in {"auto", "all"} else None,
                        persist_brief=False,
                    )
                report["decision_card"] = card
                report["workflow_context"] = card.get("workflow_context", {})
                report["primary_repair_action"] = self._build_primary_repair_action(
                    report=report, targets=targets, decision_card=card
                )
                report["runtime_governance_summary"] = (
                    self._build_runtime_governance_summary(project_dir=project_dir, targets=targets)
                    if targets
                    else {}
                )
                report["compliance_governance_summary"] = (
                    self._build_compliance_governance_summary(project_dir=project_dir)
                    if targets
                    else {}
                )

        if args.json:
            sys.stdout.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        else:
            render_doctor_summary(
                self.console,
                report,
                project=project_dir,
                state=state,
                recommended=preferred[0] if preferred else "",
                detail=detail,
            )
            if detail and targets:
                self._print_doctor_detail(report, manager)
        return 0 if report["overall_ready"] else 1

    def _print_doctor_detail(self, report: dict[str, Any], manager: Any) -> None:
        """Keep per-host advice and full workflow context out of the default view."""
        self.console.print()
        self.console.print(f"项目目录  {Path.cwd()}", markup=False)
        self.console.print(f"终端输出  {output_mode_label()} ({output_mode_reason()})")
        self._print_runtime_install_health(report["runtime_install_health"])
        compatibility = report["compatibility"]
        self.console.print(
            f"流程一致性  {compatibility['flow_consistency_score']:.2f}/100 "
            f"({compatibility['flow_consistent_hosts']}/{compatibility['total_hosts']})"
        )
        labels = [
            manager.get_adapter_profile(t).certification_label for t in report["selected_targets"]
        ]
        self.console.print(
            "认证分布  " + " / ".join(f"{k} {labels.count(k)}" for k in dict.fromkeys(labels))
        )
        plugin = report.get("dsh_plugin")
        if plugin:
            self.console.print(
                "DSH 可选插件  "
                + "  ".join(
                    f"{label} {'正常' if plugin[key] else '未就绪'}"
                    for key, label in (
                        ("copy_ok", "副本"),
                        ("config_ok", "配置"),
                        ("registered", "登记"),
                    )
                )
            )
            for error in plugin["errors"]:
                self.console.print(error, markup=False)
        for title, key in (
            ("运行治理提示", "runtime_governance_summary"),
            ("合规治理提示", "compliance_governance_summary"),
        ):
            summary = report.get(key) or {}
            if summary.get("summary"):
                self.console.print()
                self.console.print(title, style="bold yellow")
                self.console.print(summary["summary"], markup=False)
                if summary.get("next_actions"):
                    self.console.print(f"建议先做: {summary['next_actions'][0]}", markup=False)

        card = report["decision_card"]
        resume = card.get("session_resume_card") or {}
        if resume.get("enabled"):
            self.console.print()
            self.console.print("如果你是在继续已有流程", style="bold cyan")
            self.console.print(card["first_action"], markup=False)
            for line in resume.get("lines", []):
                self.console.print(line, markup=False)

        for target, host in report["hosts"].items():
            self.console.print()
            label = self._host_label(target)
            self.console.rule(f"{label}  {'已就绪' if host['ready'] else '需要处理'}")
            for suggestion in host.get("suggestions", []):
                self.console.print(suggestion, markup=False)
            for path in host.get("checks", {}).get("integrate", {}).get("files", []):
                self.console.print(f"  {path}", markup=False)
            if target in report.get("repair_actions", {}):
                for item, result in report["repair_actions"][target].items():
                    self.console.print(f"  {item}  {result}", markup=False)
            self._print_host_usage_guidance(integration_manager=manager, target=target, indent="  ")

    def _cmd_setup(self, args) -> int:
        """一步接入：onboard + doctor"""
        # 支持 `fundev setup claude-code` 位置参数
        target = getattr(args, "target", None)
        if target and not getattr(args, "host", None):
            args.host = target
        if self._is_manual_install_host(getattr(args, "host", None)):
            return int(
                self._print_manual_install_host_guidance(
                    target=str(args.host), command_name="setup"
                )
            )
        setup_all = bool(args.all or (bool(args.yes) and not args.host and not args.auto))
        onboard_args = argparse.Namespace(
            with_user_skills=bool(getattr(args, "with_user_skills", False)),
            host=args.host,
            all=setup_all,
            auto=bool(args.auto and not args.host and not args.all),
            skill_name=args.skill_name,
            skip_integrate=bool(args.skip_integrate),
            skip_skill=bool(args.skip_skill),
            skip_slash=bool(args.skip_slash),
            with_user_surfaces=bool(getattr(args, "with_user_surfaces", False)),
            yes=bool(args.yes),
            force=bool(args.force),
            dry_run=False,
            stable_only=False,
            detail=bool(getattr(args, "detail", False)),
        )
        onboard_result = self._cmd_onboard(onboard_args)
        if onboard_result != 0:
            return onboard_result
        onboard_smoke_report_paths = getattr(onboard_args, "_smoke_report_paths", None)
        if isinstance(onboard_smoke_report_paths, dict) and onboard_smoke_report_paths:
            setattr(args, "_smoke_report_paths", onboard_smoke_report_paths)

        selected_targets = getattr(onboard_args, "_selected_targets", None)
        if getattr(args, "_plugin_install", False) and (
            "deepseek-harness" in (selected_targets or [args.host])
        ):
            from .integrations.dsh_plugin_copy import enable_desktop, prepare_plugin

            requested = args.with_dsh_plugin
            enable = args.enable_dsh_plugin
            if not requested and not args.yes and sys.stdin.isatty():
                from rich.prompt import Confirm

                enable = Confirm.ask(
                    "已启动过并完全退出 DSH 桌面端？同时准备并启用 desktop 插件"
                    "（调用 dsh plugin，可能联网）",
                    default=False,
                )
                requested = enable
            if requested:
                try:
                    directory, settings = prepare_plugin(Path.cwd(), desktop=enable)
                except (ValueError, OSError) as exc:
                    self.console.print(f"DSH 插件安装受阻 {exc}", markup=False)
                    return 1
                self.console.print(f"DSH 插件目录 {directory}", markup=False, soft_wrap=True)
                self.console.print(f"Python 配置 {settings}", markup=False, soft_wrap=True)
                if enable:
                    try:
                        enable_desktop(directory, Path.cwd())
                    except (ValueError, OSError) as exc:
                        self.console.print(f"DSH 桌面启用未完成。{exc}", markup=False)
                        return 1
                    self.console.print(
                        "desktop 已登记同版 fundev-dsh 并选中加载。"
                        "重新打开 DSH，在新会话调用 fundev_status 验证。"
                    )
                else:
                    self.console.print(
                        "在 DSH 的插件管理中选择本地组合包，选取上面的插件目录，"
                        "启用 fundev-dsh 并重启 DSH，然后调用 fundev_status。"
                    )

        if args.skip_doctor:
            return 0

        if isinstance(selected_targets, list) and selected_targets:
            final_code = 0
            for target in selected_targets:
                doctor_args = argparse.Namespace(
                    host=target,
                    all=False,
                    auto=False,
                    skill_name=args.skill_name,
                    skip_integrate=bool(args.skip_integrate),
                    skip_skill=bool(args.skip_skill),
                    skip_slash=bool(args.skip_slash),
                    with_user_surfaces=bool(getattr(args, "with_user_surfaces", False)),
                    json=False,
                    repair=True,
                    force=bool(args.force),
                    detail=bool(getattr(args, "detail", False)),
                )
                result = self._cmd_doctor(doctor_args)
                if result != 0:
                    final_code = result
            return final_code

        doctor_args = argparse.Namespace(
            host=args.host,
            all=setup_all,
            auto=bool(args.auto and not args.host and not args.all),
            skill_name=args.skill_name,
            skip_integrate=bool(args.skip_integrate),
            skip_skill=bool(args.skip_skill),
            skip_slash=bool(args.skip_slash),
            with_user_surfaces=bool(getattr(args, "with_user_surfaces", False)),
            json=False,
            repair=True,
            force=bool(args.force),
            detail=bool(getattr(args, "detail", False)),
        )
        return int(self._cmd_doctor(doctor_args))

    def _install_user_skills_only(self, args) -> int:
        from .integrations import IntegrationManager
        from .skills import SkillManager
        from .user_directories import UserDirectoryContext

        if (
            args.no_skill
            or args.skill_name != "fundev"
            or args.with_dsh_plugin
            or args.enable_dsh_plugin
            or args.with_user_surfaces
        ):
            self.console.print("仅用户技能模式只支持内置技能，不能同时安装插件或其他配置。")
            return 1
        directories = UserDirectoryContext.current()
        skills = SkillManager(directories.home, directories)
        available = self._public_host_targets(
            integration_manager=IntegrationManager(directories.home, directories)
        )
        if args.host:
            targets = [args.host]
        elif args.all:
            targets = available
        elif args.auto or args.yes:
            targets, _ = self._detect_host_targets(available_targets=available)
        else:
            try:
                targets = self._resolve_onboard_targets(
                    available_targets=available,
                    host=None,
                    all_targets=False,
                    non_interactive=False,
                    user_only=True,
                )
            except ValueError as exc:
                self.console.print(str(exc), markup=False)
                return 1
        if not targets:
            self.console.print("未选择可安装的宿主，未写入文件。")
            return 1
        try:
            paths = skills.install_user_builtins(targets)
        except (ValueError, OSError) as exc:
            self.console.print(f"用户级技能安装受阻：{exc}", markup=False)
            return 1
        for path in paths:
            self.console.print(str(path), markup=False, soft_wrap=True)
        self.console.print("用户级技能已就绪。项目、规则与钩子保持不变。")
        return 0

    def _cmd_install(self, args) -> int:
        """面向 PyPI 用户的一键安装入口"""
        enable = bool(getattr(args, "enable_dsh_plugin", False))
        with_plugin = enable or bool(getattr(args, "with_dsh_plugin", False))
        if with_plugin and args.host != "deepseek-harness":
            self.console.print(
                "--with-dsh-plugin 或 --enable-dsh-plugin 需要 --host deepseek-harness"
            )
            return 1
        args.with_dsh_plugin = with_plugin
        args.enable_dsh_plugin = enable
        args.with_user_surfaces = bool(getattr(args, "with_user_surfaces", False))
        only = bool(getattr(args, "user_skills_only", False))
        both = bool(getattr(args, "with_user_skills", False))
        if both and (args.no_skill or args.skip_integrate or args.skill_name != "fundev"):
            self.console.print("项目及用户技能模式需安装内置技能和项目接入文件。")
            return 1
        if (
            not any(
                (
                    only,
                    both,
                    args.with_user_surfaces,
                    args.host,
                    args.all,
                    args.auto,
                    args.yes,
                    args.no_skill,
                    args.skip_integrate,
                    args.skip_slash,
                )
            )
            and sys.stdin.isatty()
            and sys.stdout.isatty()
        ):
            self.console.print(
                "选择安装范围\n  1 仅当前项目（默认）\n  2 仅用户级技能（跨项目，不写规则和钩子）\n  3 当前项目及用户级技能"
            )
            try:
                choice = input("范围 [1/2/3]，输入 q 取消：").strip() or "1"
            except EOFError:
                return 1
            if choice not in {"1", "2", "3"}:
                self.console.print("已取消安装。")
                return 1
            only = choice == "2"
            both = choice == "3"
        if only:
            return self._install_user_skills_only(args)
        if args.yes and not args.host and not args.all:
            args.auto = True
        args.with_user_skills = both
        self._render_install_intro(args=args)
        if self._is_manual_install_host(getattr(args, "host", None)):
            return int(
                self._print_manual_install_host_guidance(
                    target=str(args.host), command_name="install"
                )
            )
        setup_args = argparse.Namespace(
            _plugin_install=True,
            with_user_skills=both,
            with_dsh_plugin=with_plugin,
            enable_dsh_plugin=enable,
            host=args.host,
            all=bool(args.all),
            auto=bool(args.auto),
            skill_name=args.skill_name,
            skip_integrate=bool(args.skip_integrate),
            skip_skill=bool(args.no_skill),
            skip_slash=bool(args.skip_slash),
            with_user_surfaces=bool(getattr(args, "with_user_surfaces", False)),
            skip_doctor=bool(args.skip_doctor),
            force=bool(args.force),
            yes=bool(args.yes),
        )
        return int(self._cmd_setup(setup_args))

    def _cmd_uninstall(self, args) -> int:
        """面向 PyPI 用户的一键卸载入口。"""
        from .integrations import IntegrationManager
        from .integrations.manager import PartialIntegrationRemovalError
        from .skills import SkillManager

        if not self._ensure_host_support_matrix():
            return 1

        project_dir = Path.cwd()
        integration_manager = IntegrationManager(project_dir)
        skill_manager = SkillManager(project_dir)
        dry_run = bool(getattr(args, "dry_run", False))
        available_targets = self._public_host_targets(integration_manager=integration_manager)

        if getattr(args, "host", None):
            targets = [args.host]
        elif getattr(args, "all", False):
            targets = available_targets
        elif getattr(args, "auto", False):
            detected_targets, _ = self._detect_host_targets(available_targets=available_targets)
            targets = self._deduplicate_host_family(detected_targets)
        else:
            try:
                targets = self._resolve_onboard_targets(
                    available_targets=available_targets,
                    host=getattr(args, "host", None),
                    all_targets=bool(getattr(args, "all", False)),
                    non_interactive=bool(getattr(args, "yes", False)),
                )
            except ValueError as exc:
                self.console.print(f"[red]{exc}[/red]")
                return 1

        if not targets:
            message = "未检测到可清理的宿主，请改用 --host 指定或使用 --all。"
            if getattr(args, "json", False):
                sys.stdout.write(
                    json.dumps(
                        {
                            "status": "error",
                            "reason": "no-host-detected",
                            "message": message,
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n"
                )
            else:
                self.console.print(f"[yellow]{message}[/yellow]")
            return 1

        cleaned_targets: list[dict[str, Any]] = []
        for target in targets:
            preview = self._collect_uninstall_target_preview(
                integration_manager=integration_manager,
                skill_manager=skill_manager,
                target=target,
            )
            cleanup_skill_names = (
                skill_manager.scoped_user_skill_cleanup_names(target)
                if target in SkillManager.OWNED_SKILL_HOSTS
                else skill_manager.managed_builtin_skill_names(target)
            )
            removed_paths: list[str] = []
            removed_skills: list[str] = []
            removed_skill_paths: list[str] = []
            removed_legacy_skill_aliases: list[str] = []
            removed_legacy_skill_paths: list[str] = []
            errors: list[str] = []

            if target == "deepseek-harness" and getattr(args, "host", None) == target:
                from .integrations.dsh_plugin_copy import diagnose, remove

                plugin = diagnose()
                paths = [plugin["path"], plugin["config_path"]]
                existing = [path for path in paths if Path(path).exists()]
                preview["planned_surface_paths"].extend(existing)
                if existing and not dry_run:
                    try:
                        removed_paths.extend(str(path) for path in remove())
                    except (ValueError, OSError) as exc:
                        errors.append(str(exc))

            if not dry_run and not errors:
                try:
                    removed = integration_manager.remove(target=target)
                    removed_paths.extend(str(item) for item in removed)
                except PartialIntegrationRemovalError as exc:
                    removed_paths.extend(str(item) for item in exc.removed_paths)
                    errors.append(f"surface cleanup failed: {exc}")
                except Exception as exc:
                    errors.append(f"surface cleanup failed: {exc}")

                if skill_manager.skill_surface_available(target):
                    for skill_name in cleanup_skill_names:
                        if any(
                            path in integration_manager._other_managed_paths(target)
                            for directory in skill_manager.managed_skill_cleanup_paths(
                                target, skill_name
                            )
                            for path in (directory, directory / "SKILL.md")
                        ):
                            continue
                        existing_paths = self._stringify_existing_paths(
                            skill_manager.managed_skill_cleanup_paths(target, skill_name)
                        )
                        try:
                            skill_manager.uninstall(skill_name, target)
                            removed_skills.append(skill_name)
                            removed_skill_paths.extend(existing_paths)
                        except FileNotFoundError:
                            continue
                        except Exception as exc:
                            errors.append(f"skill {skill_name} cleanup failed: {exc}")

            target_payload = {
                "target": target,
                "planned_surface_paths": preview["planned_surface_paths"],
                "planned_skill_names": preview["planned_skill_names"],
                "planned_skill_paths": preview["planned_skill_paths"],
                "planned_legacy_skill_aliases": preview["planned_legacy_skill_aliases"],
                "planned_legacy_skill_paths": preview["planned_legacy_skill_paths"],
                "missing_surface_paths": preview["missing_surface_paths"],
                "removed_paths": sorted(set(removed_paths)),
                "removed_skills": removed_skills,
                "removed_skill_paths": sorted(set(removed_skill_paths)),
                "removed_legacy_skill_aliases": removed_legacy_skill_aliases,
                "removed_legacy_skill_paths": sorted(set(removed_legacy_skill_paths)),
                "errors": errors,
            }
            cleaned_targets.append(target_payload)

        removed_path_count = sum(
            len(item["planned_surface_paths"] if dry_run else item["removed_paths"])
            for item in cleaned_targets
        )
        removed_skill_count = sum(
            len(item["planned_skill_names"] if dry_run else item["removed_skills"])
            for item in cleaned_targets
        )
        legacy_skill_count = sum(
            len(
                item["planned_legacy_skill_aliases"]
                if dry_run
                else item["removed_legacy_skill_aliases"]
            )
            for item in cleaned_targets
        )
        error_count = sum(len(item["errors"]) for item in cleaned_targets)
        payload = {
            "status": "preview" if dry_run else ("ok" if error_count == 0 else "partial"),
            "dry_run": dry_run,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "targets": cleaned_targets,
            "removed_path_count": removed_path_count,
            "removed_skill_count": removed_skill_count,
            "removed_legacy_skill_count": legacy_skill_count,
            "error_count": error_count,
            "summary": (
                (
                    f"预演 {len(cleaned_targets)} 个宿主，"
                    f"将清理 {removed_path_count} 个接入面路径，"
                    f"{removed_skill_count} 个技能目录，"
                    f"{legacy_skill_count} 个旧技能别名"
                )
                if dry_run
                else (
                    f"已处理 {len(cleaned_targets)} 个宿主，"
                    f"清理 {removed_path_count} 个接入面路径，"
                    f"{removed_skill_count} 个技能目录，"
                    f"{legacy_skill_count} 个旧技能别名"
                )
            ),
        }
        report_files = self._write_cleanup_report(project_dir=project_dir, payload=payload)
        payload["report_files"] = report_files
        payload["report_path"] = report_files["json"]
        Path(report_files["json"]).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        if getattr(args, "json", False):
            sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
            return 0 if error_count == 0 else 1

        style = "green" if error_count == 0 else "yellow"
        self.console.print(f"[{style}]✓ {payload['summary']}[/{style}]")
        for item in cleaned_targets:
            self.console.print(f"  - {self._host_label(item['target'])}")
            surface_count = len(item["planned_surface_paths"] if dry_run else item["removed_paths"])
            skill_names = item["planned_skill_names"] if dry_run else item["removed_skills"]
            legacy_names = (
                item["planned_legacy_skill_aliases"]
                if dry_run
                else item["removed_legacy_skill_aliases"]
            )
            if surface_count:
                self.console.print(
                    f"    {'将清理' if dry_run else '清理'}接入面: {surface_count} 项"
                )
            if skill_names:
                self.console.print(
                    f"    {'将清理' if dry_run else '清理'} Skill: {', '.join(skill_names)}"
                )
            if legacy_names:
                self.console.print(
                    f"    {'将清理' if dry_run else '清理'}旧技能别名: {', '.join(legacy_names)}"
                )
            if item["errors"]:
                for error in item["errors"]:
                    self.console.print(f"    [yellow]⚠ {error}[/yellow]")
        self.console.print(f"[dim]Cleanup report: {report_files['json']}[/dim]")
        self.console.print(f"[dim]Cleanup summary: {report_files['markdown']}[/dim]")
        self.console.print("")
        if dry_run:
            self.console.print(
                Panel(
                    "[bold cyan]卸载预演完成[/bold cyan]\n\n"
                    "  这次只是预演，不会删除任何接入面。\n"
                    "  先看 cleanup report，再决定是否真的清理。",
                    border_style="cyan",
                    expand=True,
                    padding=(1, 2),
                )
            )
        elif error_count == 0:
            self.console.print(
                Panel(
                    "[bold green]卸载完成[/bold green]\n\n"
                    "  当前项目里的 Fundev 接入面已经清理完成。\n"
                    "  如果之后还要继续用，回到项目目录重新运行 `fundev` 即可。",
                    border_style="green",
                    expand=True,
                    padding=(1, 2),
                )
            )
        else:
            self.console.print(
                Panel(
                    "[bold yellow]卸载完成（部分异常）[/bold yellow]\n\n"
                    "  大部分接入面已处理，但还有少量清理异常。\n"
                    "  先看 cleanup report；如果要继续排查，再运行 `fundev uninstall --dry-run` 对照核查。",
                    border_style="yellow",
                    expand=True,
                    padding=(1, 2),
                )
            )
        return 0 if error_count == 0 else 1

    def _cmd_start(self, args) -> int:
        """面向非技术用户的起步入口：自动选宿主、接入并输出最短试用路径。"""
        from .integrations import IntegrationManager

        if not self._ensure_host_support_matrix():
            return 1
        if self._is_manual_install_host(getattr(args, "host", None)):
            return int(
                self._print_manual_install_host_guidance(
                    target=str(args.host), command_name="start"
                )
            )

        project_dir = Path.cwd()
        integration_manager = IntegrationManager(project_dir)
        available_targets = self._public_host_targets(integration_manager=integration_manager)
        detected_targets, detected_meta = self._detect_host_targets(
            available_targets=available_targets
        )
        detected_targets = self._deduplicate_host_family(detected_targets)

        target = args.host
        selection_reason = "manual"
        if not target:
            if detected_targets:
                target = self._select_best_start_host(
                    integration_manager=integration_manager,
                    targets=detected_targets,
                )
                selection_reason = "auto-detected"
            else:
                decision_card = self._build_no_host_decision_card(
                    integration_manager=integration_manager
                )
                payload = {
                    "status": "error",
                    "reason": "no-host-detected",
                    "message": "未检测到可用宿主，请先安装受支持宿主后重试。",
                    "path_override_hint": decision_card["path_override_hint"],
                    "recommended_hosts": decision_card["recommended_hosts"],
                    "decision_card": decision_card,
                }
                if args.json:
                    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
                else:
                    self.console.print("[red]未检测到可用宿主[/red]")
                    self.console.print(f"[dim]{decision_card['summary']}[/dim]")
                    for line in decision_card["lines"]:
                        self.console.print(f"[dim]- {line}[/dim]")
                    self.console.print("[cyan]优先建议安装这些宿主:[/cyan]")
                    for host in decision_card["recommended_hosts"]:
                        self.console.print(f"  - {host['name']} [{host['certification_label']}]")
                return 1

        usage = self._build_host_usage_profile(
            integration_manager=integration_manager,
            target=target,
        )
        framework_playbook = load_framework_playbook_summary(project_dir)
        onboard_smoke_report_paths: dict[str, Any] = {}

        onboard_performed = False
        if not bool(args.skip_onboard):
            setup_args = argparse.Namespace(
                host=target,
                all=False,
                auto=False,
                skill_name="fundev",
                skip_integrate=False,
                skip_skill=False,
                skip_slash=False,
                with_user_surfaces=bool(getattr(args, "with_user_surfaces", False)),
                skip_doctor=False,
                yes=True,
                force=bool(args.force),
            )
            if args.json:
                with contextlib.redirect_stdout(io.StringIO()):
                    onboard_result = self._cmd_setup(setup_args)
            else:
                onboard_result = self._cmd_setup(setup_args)
            onboard_performed = True
            if onboard_result != 0:
                return onboard_result
            if isinstance(getattr(setup_args, "_smoke_report_paths", {}), dict):
                onboard_smoke_report_paths = dict(getattr(setup_args, "_smoke_report_paths", {}))

        profile_saved = False
        profile_save_error = ""
        if not bool(args.no_save_profile):
            try:
                ConfigManager(project_dir).update(
                    host_profile_targets=[target],
                    host_profile_enforce_selected=True,
                )
                profile_saved = True
            except Exception as exc:
                profile_save_error = str(exc)

        session_hint = self._build_workflow_session_hint(project_dir=project_dir, target=target)
        session_resume_card = self._build_session_resume_card(
            project_dir=project_dir, target=target
        )
        decision_card = self._build_detected_host_decision_card(
            project_dir=project_dir,
            integration_manager=integration_manager,
            detected_targets=detected_targets,
            detected_meta=detected_meta,
            preferred_targets=[target],
        )
        quick_start = self._build_host_quick_start_text(
            host_profile=usage,
            host_id=target,
            host_name=self._host_label(target),
            idea=args.idea,
            session_hint=session_hint,
            framework_playbook=framework_playbook,
        )
        payload = {
            "status": "success",
            "project_dir": str(project_dir),
            "selected_host": target,
            "selected_host_name": self._host_label(target),
            "selection_reason": selection_reason,
            "detected_hosts": detected_targets,
            "detection_details": detected_meta,
            "detection_details_pretty": self._explain_detection_details(detected_meta),
            "onboard_performed": onboard_performed,
            "profile_saved": profile_saved,
            "profile_save_error": profile_save_error,
            "usage_profile": usage,
            "selected_host_experience": (
                dict(usage.get("experience_profile", {}))
                if isinstance(usage.get("experience_profile", {}), dict)
                else {}
            ),
            "selected_host_post_onboard_self_check": (
                list(decision_card.get("selected_host_post_onboard_self_check", []))
                if isinstance(
                    decision_card.get("selected_host_post_onboard_self_check", []),
                    list,
                )
                else []
            ),
            "selected_host_start_playbook": (
                list(decision_card.get("selected_host_start_playbook", []))
                if isinstance(decision_card.get("selected_host_start_playbook", []), list)
                else []
            ),
            "selected_host_standard_flow_first_prompt": str(
                decision_card.get("selected_host_standard_flow_first_prompt", "")
            ).strip(),
            "selected_host_competition_flow_first_prompt": str(
                decision_card.get("selected_host_competition_flow_first_prompt", "")
            ).strip(),
            "selected_host_resume_guidance": (
                list(decision_card.get("selected_host_resume_guidance", []))
                if isinstance(decision_card.get("selected_host_resume_guidance", []), list)
                else []
            ),
            "selected_host_injection_closure": (
                dict(decision_card.get("selected_host_injection_closure", {}))
                if isinstance(decision_card.get("selected_host_injection_closure", {}), dict)
                else {}
            ),
            "selected_host_ready_for_standard_flow": bool(
                decision_card.get("selected_host_ready_for_standard_flow", False)
            ),
            "selected_host_ready_for_competition_flow": bool(
                decision_card.get("selected_host_ready_for_competition_flow", False)
            ),
            "selected_host_standard_flow_label": str(
                decision_card.get("selected_host_standard_flow_label", "")
            ).strip(),
            "selected_host_competition_flow_label": str(
                decision_card.get("selected_host_competition_flow_label", "")
            ).strip(),
            "selected_host_official_workflow_checks": (
                list(decision_card.get("selected_host_official_workflow_checks", []))
                if isinstance(
                    decision_card.get("selected_host_official_workflow_checks", []),
                    list,
                )
                else []
            ),
            "selected_host_repair_playbook": str(
                decision_card.get("selected_host_repair_playbook", "")
            ).strip(),
            "selected_host_adaptation": (
                dict(usage.get("adaptation_contract", {}))
                if isinstance(usage.get("adaptation_contract", {}), dict)
                else {}
            ),
            "selected_host_framework_playbook": framework_playbook,
            "session_mode": session_hint.get("session_mode", "fresh_start"),
            "continue_prompt": session_hint.get("continue_prompt", ""),
            "recommended_workflow_command": session_hint.get("recommended_workflow_command", ""),
            "workflow_reason": session_hint.get("workflow_reason", ""),
            "workflow_context": (
                dict(decision_card.get("workflow_context", {}))
                if isinstance(decision_card.get("workflow_context", {}), dict)
                else {}
            ),
            "session_resume_card": session_resume_card,
            "decision_card": decision_card,
            "runtime_install_health": self._collect_runtime_install_health(),
            "recommended_trigger": self._build_host_trigger_example(target=target, idea=args.idea),
            "quick_start": quick_start,
            "onboard_smoke_report_paths": onboard_smoke_report_paths,
        }

        if args.json:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
            return 0

        profile = integration_manager.get_adapter_profile(target)
        self.console.print("[cyan]Fundev Start[/cyan]")
        self.console.print(f"[cyan]已选择宿主[/cyan]: {self._host_label(target)}")
        self.console.print(f"[cyan]适配等级[/cyan] {profile.certification_label}")
        experience = payload.get("selected_host_experience", {})
        if isinstance(experience, dict) and experience:
            self.console.print(
                f"[cyan]宿主画像[/cyan]: {experience.get('label', '-')} / "
                f"{experience.get('best_for', '-')}"
            )
            native_resume = experience.get("native_resume", [])
            if isinstance(native_resume, list) and native_resume:
                self.console.print(
                    f"[dim]推荐恢复: {' / '.join(str(item) for item in native_resume[:2])}[/dim]"
                )
        if isinstance(framework_playbook, dict) and framework_playbook:
            self.console.print(
                f"[cyan]框架指导重点[/cyan]: {framework_playbook.get('framework', '-')}"
            )
            validation_surfaces = framework_playbook.get("validation_surfaces", [])
            if isinstance(validation_surfaces, list) and validation_surfaces:
                self.console.print(
                    "[dim]必验场景: "
                    + "；".join(str(item) for item in validation_surfaces[:4])
                    + "[/dim]"
                )
        standard_prompt = str(payload.get("selected_host_standard_flow_first_prompt", "")).strip()
        competition_prompt = str(
            payload.get("selected_host_competition_flow_first_prompt", "")
        ).strip()
        if standard_prompt:
            self.console.print(f"[cyan]标准流第一句[/cyan]: {standard_prompt}")
        if competition_prompt:
            self.console.print(f"[cyan]比赛流第一句[/cyan]: {competition_prompt}")
        if selection_reason == "auto-detected":
            reasons = ", ".join(detected_meta.get(target, []))
            if reasons:
                self.console.print(f"[dim]自动选择依据: {reasons}[/dim]")
        if decision_card.get("scenario") == "multi-host-detected":
            self.console.print(f"[cyan]{decision_card.get('title', '已检测到宿主')}[/cyan]")
            self.console.print(f"[dim]{decision_card.get('summary', '')}[/dim]")
            for line in decision_card.get("lines", []):
                self.console.print(f"[dim]- {line}[/dim]")
        self.console.print(f"[dim]{profile.certification_reason}[/dim]")
        if profile_saved:
            self.console.print("[green]✓[/green] 已写入宿主画像到 fundev.yaml")
        elif profile_save_error:
            self.console.print(f"[yellow]宿主画像写入失败: {profile_save_error}[/yellow]")
        self.console.print("")
        onboard_report_paths = payload.get("onboard_smoke_report_paths", {})
        if isinstance(onboard_report_paths, dict) and onboard_report_paths.get("markdown"):
            self.console.print(f"[dim]接入冒烟验证指南: {onboard_report_paths['markdown']}[/dim]")
        self.console.print(quick_start)
        return 0

    def _cmd_detect(self, args) -> int:
        """宿主探测 + 接入兼容性评分"""
        from .integrations import IntegrationManager

        if not self._ensure_host_support_matrix():
            return 1

        project_dir = Path.cwd()
        integration_manager = IntegrationManager(project_dir)
        if self._is_manual_install_host(getattr(args, "host", None)):
            targets = [str(args.host)]
            available_targets = targets
        else:
            available_targets = self._public_host_targets(integration_manager=integration_manager)
        detected_targets, detected_meta = self._detect_host_targets(
            available_targets=available_targets
        )

        if args.host:
            targets = [args.host]
        elif args.all:
            targets = available_targets
        else:
            targets = detected_targets

        report = self._collect_host_diagnostics(
            project_dir=project_dir,
            targets=targets,
            skill_name=args.skill_name,
            check_integrate=not args.skip_integrate,
            check_skill=not args.skip_skill,
            check_slash=not args.skip_slash,
        )
        compatibility = self._build_compatibility_summary(
            report=report,
            targets=targets,
            check_integrate=not args.skip_integrate,
            check_skill=not args.skip_skill,
            check_slash=not args.skip_slash,
        )

        payload: dict[str, Any] = {
            "project_dir": str(project_dir),
            "detected_hosts": detected_targets,
            "detection_details": detected_meta,
            "detection_details_pretty": self._explain_detection_details(detected_meta),
            "selected_targets": targets,
            "decision_card": self._build_detected_host_decision_card(
                project_dir=project_dir,
                integration_manager=integration_manager,
                detected_targets=detected_targets,
                detected_meta=detected_meta,
                preferred_targets=targets if args.host else None,
            ),
            "report": report,
            "compatibility": compatibility,
            "session_resume_cards": {
                target: self._build_session_resume_card(project_dir=project_dir, target=target)
                for target in targets
            },
            "usage_profiles": {
                target: self._build_host_usage_profile(
                    integration_manager=integration_manager,
                    target=target,
                )
                for target in targets
            },
        }
        payload["adaptation_contracts"] = {
            target: dict(usage.get("adaptation_contract", {}))
            for target, usage in payload["usage_profiles"].items()
            if isinstance(usage, dict) and isinstance(usage.get("adaptation_contract", {}), dict)
        }
        payload["experience_profiles"] = {
            target: dict(usage.get("experience_profile", {}))
            for target, usage in payload["usage_profiles"].items()
            if isinstance(usage, dict) and isinstance(usage.get("experience_profile", {}), dict)
        }
        selected_host = str(payload["decision_card"].get("selected_host", "")).strip()
        payload["selected_host_adaptation"] = (
            dict(payload["adaptation_contracts"].get(selected_host, {}))
            if selected_host in payload["adaptation_contracts"]
            else {}
        )
        payload["selected_host_experience"] = (
            dict(payload["experience_profiles"].get(selected_host, {}))
            if selected_host in payload["experience_profiles"]
            else {}
        )
        payload["selected_host_post_onboard_self_check"] = (
            list(payload["decision_card"].get("selected_host_post_onboard_self_check", []))
            if isinstance(
                payload["decision_card"].get("selected_host_post_onboard_self_check", []),
                list,
            )
            else []
        )
        payload["selected_host_start_playbook"] = (
            list(payload["decision_card"].get("selected_host_start_playbook", []))
            if isinstance(payload["decision_card"].get("selected_host_start_playbook", []), list)
            else []
        )
        payload["selected_host_standard_flow_first_prompt"] = str(
            payload["decision_card"].get("selected_host_standard_flow_first_prompt", "")
        ).strip()
        payload["selected_host_competition_flow_first_prompt"] = str(
            payload["decision_card"].get("selected_host_competition_flow_first_prompt", "")
        ).strip()
        payload["selected_host_resume_guidance"] = (
            list(payload["decision_card"].get("selected_host_resume_guidance", []))
            if isinstance(payload["decision_card"].get("selected_host_resume_guidance", []), list)
            else []
        )
        payload["selected_host_injection_closure"] = (
            dict(payload["decision_card"].get("selected_host_injection_closure", {}))
            if isinstance(payload["decision_card"].get("selected_host_injection_closure", {}), dict)
            else {}
        )
        payload["selected_host_ready_for_standard_flow"] = bool(
            payload["decision_card"].get("selected_host_ready_for_standard_flow", False)
        )
        payload["selected_host_ready_for_competition_flow"] = bool(
            payload["decision_card"].get("selected_host_ready_for_competition_flow", False)
        )
        payload["selected_host_standard_flow_label"] = str(
            payload["decision_card"].get("selected_host_standard_flow_label", "")
        ).strip()
        payload["selected_host_competition_flow_label"] = str(
            payload["decision_card"].get("selected_host_competition_flow_label", "")
        ).strip()
        payload["selected_host_official_workflow_checks"] = (
            list(payload["decision_card"].get("selected_host_official_workflow_checks", []))
            if isinstance(
                payload["decision_card"].get("selected_host_official_workflow_checks", []),
                list,
            )
            else []
        )
        payload["selected_host_repair_playbook"] = str(
            payload["decision_card"].get("selected_host_repair_playbook", "")
        ).strip()
        payload["workflow_context"] = (
            dict(payload["decision_card"].get("workflow_context", {}))
            if isinstance(payload["decision_card"].get("workflow_context", {}), dict)
            else {}
        )
        if not bool(args.no_save):
            report_files = self._write_host_compatibility_report(
                project_dir=project_dir, payload=payload
            )
            payload["report_files"] = {name: str(path) for name, path in report_files.items()}

        if bool(args.save_profile):
            try:
                config_manager = ConfigManager(project_dir)
                config_manager.update(
                    host_profile_targets=targets,
                    host_profile_enforce_selected=True,
                )
                payload["host_profile_updated"] = True
            except Exception as exc:
                payload["host_profile_updated"] = False
                payload["host_profile_update_error"] = str(exc)

        if args.json:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
            return 0

        self.console.print("[cyan]Fundev Host Detect[/cyan]")
        self.console.print(f"[dim]项目目录: {project_dir}[/dim]")
        if detected_targets:
            self.console.print(
                f"[cyan]自动检测到 {len(detected_targets)} 个宿主：{', '.join(self._host_label(target) for target in detected_targets)}[/cyan]"
            )
            for target in detected_targets:
                reasons = ", ".join(
                    self._format_detection_reason(item) for item in detected_meta.get(target, [])
                )
                if reasons:
                    self.console.print(f"[dim]  - {self._host_label(target)}: {reasons}[/dim]")
        else:
            self.console.print("[yellow]未检测到宿主（可用 --all 查看全部兼容评分）[/yellow]")
        decision_card = payload.get("decision_card", {})
        if isinstance(decision_card, dict) and decision_card.get("lines"):
            self.console.print("")
            self.console.print(f"[cyan]{decision_card.get('title', '宿主决策')}[/cyan]")
            self.console.print(f"[dim]{decision_card.get('summary', '')}[/dim]")
            for line in decision_card.get("lines", []):
                self.console.print(f"[dim]- {line}[/dim]")

        self.console.print("")
        self.console.print(
            f"[cyan]兼容性评分: {compatibility['overall_score']:.2f}/100 "
            f"(ready {compatibility['ready_hosts']}/{compatibility['total_hosts']})[/cyan]"
        )
        self.console.print(
            f"[cyan]流程一致性: {compatibility.get('flow_consistency_score', 0):.2f}/100 "
            f"({compatibility.get('flow_consistent_hosts', 0)}/{compatibility.get('total_hosts', 0)})[/cyan]"
        )
        for target in targets:
            host_compat = compatibility["hosts"].get(target, {})
            score = host_compat.get("score", 0.0)
            ready = bool(host_compat.get("ready", False))
            badge = "[green]ready[/green]" if ready else "[yellow]not-ready[/yellow]"
            self.console.print(f"  - {self._host_label(target)}: {score:.2f}/100 {badge}")
        if targets:
            guidance_target = self._select_best_start_host(
                integration_manager=integration_manager,
                targets=targets,
            )
            resume_card = self._build_session_resume_card(
                project_dir=project_dir, target=guidance_target
            )
            if bool(resume_card.get("enabled", False)):
                self.console.print("")
                self.console.print("[cyan]如果你是在继续已有流程[/cyan]")
                for line in resume_card.get("lines", []):
                    self.console.print(f"[dim]- {line}[/dim]")
            self._print_host_usage_guidance(
                integration_manager=integration_manager,
                target=guidance_target,
                indent="    ",
            )
        if not bool(args.no_save):
            saved_report_files = payload.get("report_files", {})
            if isinstance(saved_report_files, dict):
                json_file = saved_report_files.get("json")
                md_file = saved_report_files.get("markdown")
                if isinstance(json_file, str) and isinstance(md_file, str):
                    self.console.print(f"[dim]报告: {md_file}[/dim]")
                    self.console.print(f"[dim]数据: {json_file}[/dim]")
        if bool(args.save_profile):
            if bool(payload.get("host_profile_updated", False)):
                self.console.print(
                    "[green]✓[/green] 已更新宿主画像: host_profile_targets + host_profile_enforce_selected"
                )
            else:
                err = payload.get("host_profile_update_error", "")
                self.console.print(f"[yellow]宿主画像更新失败: {err}[/yellow]")

        # --auto: 检测完成后自动安装 skill + rules + hooks 到检测到的主要宿主
        if getattr(args, "auto", False) and detected_targets:
            auto_install_targets = [t for t in detected_targets if t in PRIMARY_HOST_TOOL_IDS]
            if not auto_install_targets:
                auto_install_targets = detected_targets[:3]
            self.console.print("")
            self.console.print("[cyan]自动安装到检测到的宿主...[/cyan]")
            for target in auto_install_targets:
                try:
                    written = integration_manager.setup(target=target, force=True)
                    if written:
                        self.console.print(
                            f"  [green]✓[/green] {self._host_label(target)}: "
                            f"已写入 {len(written)} 个文件"
                        )
                except Exception as exc:
                    self.console.print(f"  [yellow]⚠[/yellow] {self._host_label(target)}: {exc}")
            self.console.print("[green]自动安装完成[/green]")

        return 0

    def _cmd_clean(self, args) -> int:
        """清理历史产物文件"""
        project_dir = Path.cwd()
        output_dir = project_dir / get_config_manager(project_dir).config.output_dir

        if not output_dir.exists():
            self.console.print("[yellow]output/ 目录不存在，无需清理[/yellow]")
            return 0

        # 收集所有产物文件（按修改时间排序）
        artifact_extensions = {".md", ".json", ".html", ".css", ".js", ".tar.gz", ".zip"}
        all_files: list[Path] = []
        for f in output_dir.rglob("*"):
            if f.is_file() and (f.suffix in artifact_extensions or ".tar" in f.name):
                all_files.append(f)

        if not all_files:
            self.console.print("[green]output/ 目录已是干净状态[/green]")
            return 0

        all_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)

        if args.all:
            files_to_delete = all_files
        else:
            # 按项目名分组，每组保留最近 keep 个文件
            import re as _re
            from collections import defaultdict

            # 已知的产物后缀模式
            artifact_suffixes = [
                "-prd",
                "-architecture",
                "-uiux",
                "-research",
                "-execution-plan",
                "-frontend-blueprint",
                "-redteam",
                "-quality-gate",
                "-code-review",
                "-ai-prompt",
                "-release-readiness",
                "-pipeline-metrics",
                "-ui-review",
                "-proof-pack",
                "-contract-report",
                "-knowledge-bundle",
                "-frontend-runtime",
                "-repo-map",
                "-dependency-graph",
                "-feature-checklist",
                "-resume-audit",
                "-rehearsal-report",
            ]

            groups: dict[str, list[Path]] = defaultdict(list)
            for f in all_files:
                name = f.stem
                matched = False
                for suffix in artifact_suffixes:
                    if name.endswith(suffix):
                        name = name[: -len(suffix)]
                        matched = True
                        break
                if not matched:
                    # 尝试正则提取（处理未知后缀）
                    m = _re.match(r"^(.+?)(?:-[a-z]+-[a-z]+)$", name)
                    if m:
                        name = m.group(1)
                groups[name].append(f)

            files_to_delete = []
            for _group_name, group_files in groups.items():
                group_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
                keep_count = args.keep
                if len(group_files) > keep_count:
                    files_to_delete.extend(group_files[keep_count:])

        if not files_to_delete:
            self.console.print(f"[green]无需清理（当前保留最近 {args.keep} 次运行的产物）[/green]")
            return 0

        self.console.print(f"[cyan]将清理 {len(files_to_delete)} 个文件：[/cyan]")
        for f in files_to_delete[:20]:
            try:
                rel: Path | str = f.relative_to(project_dir)
            except ValueError:
                rel = f.name
            self.console.print(f"  [dim]{rel}[/dim]")
        if len(files_to_delete) > 20:
            self.console.print(f"  [dim]... 及其他 {len(files_to_delete) - 20} 个文件[/dim]")

        if args.dry_run:
            self.console.print("[yellow]当前是预演（--dry-run），未实际删除[/yellow]")
            return 0

        deleted = 0
        for f in files_to_delete:
            try:
                f.unlink()
                deleted += 1
            except OSError:
                pass

        # 清理空目录
        for d in sorted(output_dir.rglob("*"), reverse=True):
            if d.is_dir() and not any(d.iterdir()):
                try:
                    d.rmdir()
                except OSError:
                    pass

        self.console.print(f"[green]已清理 {deleted} 个文件[/green]")
        return 0

    def _cmd_update(self, args) -> int:
        from .update_runtime import run_update

        return run_update(args, self.console)
