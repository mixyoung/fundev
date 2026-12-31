"""CLI mixin for governance commands: enforce and generate."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from . import __version__

try:
    from rich.table import Table

    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


class CliGovernanceMixin:
    """Mixin that adds enforce and generate subcommands."""

    # ------------------------------------------------------------------
    # enforce commands
    # ------------------------------------------------------------------

    def _cmd_enforce(self, args: Any) -> int:
        """Route enforce subcommands: install / validate / status."""
        action = getattr(args, "enforce_action", None)
        host = getattr(args, "host", "")
        if action in {"mode", "disable", "handoff", "cancel"} or (
            action == "status" and host in ("dsh", "deepseek-harness")
        ):
            return self._project_enforcement(args)
        if action == "install":
            return self._cmd_enforce_install(args)
        if action == "validate":
            return self._cmd_enforce_validate(args)
        if action == "status":
            return self._cmd_enforce_status(args)
        if action == "check-debt":
            return self._cmd_enforce_check_debt(args)
        if action == "verify-debt":
            return self._cmd_enforce_verify_debt(args)
        self.console.print(
            "[yellow]请指定 enforce 子命令: install / validate / status / mode / disable / handoff / cancel / check-debt / verify-debt[/yellow]"
        )
        return 1

    def _project_enforcement(self, args: Any) -> int:
        from .dsh_operator import operate
        from .enforcement.host_hooks import HostHooksConfigurator
        from .integrations.dsh_plugin_copy import diagnose
        from .project_policy import DSH, change_mode, describe_policy, policy_text, project_root

        host = DSH if args.host == "dsh" else args.host
        action = args.enforce_action
        result: dict[str, Any] = {"host": host}
        try:
            root = project_root(Path.cwd(), host)
            result["project"] = str(root)
            if host != DSH and (
                host not in HostHooksConfigurator.NATIVE_HOSTS
                or not HostHooksConfigurator(root).get_status(host).get("hooks_installed")
            ):
                raise ValueError("当前宿主没有可核验的原生 Hook 配置，无法切换项目管理模式。")
            if action in ("handoff", "cancel"):
                if host != DSH:
                    raise ValueError("工作项交接与取消只适用于 DSH。")
                result.update(
                    operate(
                        root,
                        action,
                        args.item,
                        args.revision,
                        request=getattr(args, "request", ""),
                        confirm=args.confirm,
                    )
                )
            elif action == "status":
                result["plugin"] = {
                    k: v
                    for k, v in diagnose(root).items()
                    if k
                    in (
                        "registered",
                        "desktop_enabled",
                        "runtime_status",
                        "config_ok",
                        "required_dsh",
                    )
                }
            else:
                mode = "off" if action == "disable" else args.mode.replace("-", "_")
                result.update(change_mode(root, host, mode))
            result.update(describe_policy(root, host))
        except (OSError, ValueError, RuntimeError) as exc:
            result["error"] = str(exc)
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        elif "error" in result:
            self.console.print(str(result["error"]), markup=False)
        else:
            self.console.print(f"项目 {result['project']}  宿主 {host}", markup=False)
            if "operation" in result:
                self.console.print(
                    f"工作项 {result['item']}  修订 {result['revision']}  阶段 {result['stage']}  原会话 {result['from_session']}  目标 {result.get('to_session','取消任务，保留记录')}",
                    markup=False,
                )
                self.console.print(
                    "操作已完成。"
                    if result["confirmed"]
                    else "仅预览。核对项目与任务后，原命令加 --confirm 才会执行。"
                )
            if "previous_mode" in result:
                self.console.print(
                    "设置未变化。"
                    if result["previous_mode"] == result["mode"]
                    else f"原设置 {result['previous_mode']} → {result['mode']}"
                )
            self.console.print(policy_text(result), markup=False)
            if "plugin" in result:
                self.console.print(
                    "插件登记"
                    + ("已找到" if result["plugin"].get("registered") else "未找到")
                    + "，当前桌面运行情况尚未核验。"
                )
        return int("error" in result or result.get("reason") == "recovery")

    def _cmd_enforce_install(self, args: Any) -> int:
        """Install enforcement hooks, validation script, and pre-code checklist."""
        try:
            from .enforcement import HostHooksConfigurator
        except Exception as exc:
            self.console.print(f"[red]加载 enforcement 模块失败: {exc}[/red]")
            return 1

        project_dir = Path.cwd()
        host = getattr(args, "host", "claude-code")
        frontend = getattr(args, "frontend", "")
        backend = getattr(args, "backend", "")
        icon_library = getattr(args, "icon_library", "lucide")

        configurator = HostHooksConfigurator(project_dir)
        results: list[str] = []

        # 1. Install hooks
        try:
            settings_path = configurator.install_hooks(host=host)
            results.append(f"Hooks 已安装 -> {settings_path.relative_to(project_dir)}")
        except Exception as exc:
            self.console.print(f"[red]Hooks 安装失败: {exc}[/red]")
            return 1
        if host in {"codex", "codex-cli"}:
            results.append("在 Codex 设置 → Hooks 或 CLI /hooks 中审核并信任后生效。")

        # 2. Generate validation script
        try:
            from .enforcement.validation import ValidationScriptGenerator

            gen = ValidationScriptGenerator()
            script_path = gen.generate(project_dir, frontend=frontend, icon_library=icon_library)
            results.append(f"验证脚本 -> {script_path.relative_to(project_dir)}")
        except Exception as exc:
            self.console.print(f"[red]验证脚本生成失败: {exc}[/red]")

        # 3. Generate pre-code checklist
        try:
            checklist_path = configurator.generate_pre_code_checklist(
                frontend=frontend, backend=backend
            )
            results.append(f"编码前清单 -> {checklist_path.relative_to(project_dir)}")
        except Exception as exc:
            self.console.print(f"[red]编码前清单生成失败: {exc}[/red]")

        if results:
            self.console.print("[green]Enforcement 安装完成:[/green]")
            for r in results:
                self.console.print(f"  {r}")
        else:
            self.console.print("[red]未安装任何 enforcement 组件。[/red]")
            return 1

        return 0

    def _cmd_enforce_validate(self, _args: Any) -> int:
        """Run the validation script."""
        from .utils.shell import resolve_bash

        project_dir = Path.cwd()
        script_path = project_dir / "scripts" / "validate-fundev.sh"
        if not script_path.exists():
            self.console.print(
                "[yellow]未找到验证脚本。" "请先运行 'fundev enforce install'。[/yellow]"
            )
            return 1

        try:
            result = subprocess.run(
                [resolve_bash(), str(script_path)],
                cwd=str(project_dir),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            if result.stdout:
                self.console.print(result.stdout.rstrip())
            if result.stderr:
                self.console.print(f"[dim]{result.stderr.rstrip()}[/dim]")
            return result.returncode
        except subprocess.TimeoutExpired:
            self.console.print("[red]验证脚本执行超时。[/red]")
            return 1
        except Exception as exc:
            self.console.print(f"[red]验证脚本执行失败: {exc}[/red]")
            return 1

    def _cmd_enforce_status(self, _args: Any) -> int:
        """Show enforcement status."""
        try:
            from .enforcement import HostHooksConfigurator
        except Exception as exc:
            self.console.print(f"[red]加载 enforcement 模块失败: {exc}[/red]")
            return 1

        project_dir = Path.cwd()
        configurator = HostHooksConfigurator(project_dir)
        status = configurator.get_status(host=getattr(_args, "host", "claude-code"))
        if (project_dir / ".fundev/install-manifest.json").is_file():
            from .project_policy import describe_policy

            policy = describe_policy(project_dir, getattr(_args, "host", "claude-code"))
            if policy["source"] == "project":
                status["project_policy"] = policy
        if getattr(_args, "json", False):
            print(json.dumps(status, ensure_ascii=False))
            return int("error" in status)

        if RICH_AVAILABLE:
            table = Table(title=f"Enforcement Status · {status['host']}")
            table.add_column("Component", style="cyan")
            table.add_column("Status")
            for key, val in status.items():
                if key == "host":
                    continue
                label = key.replace("_", " ").title()
                if isinstance(val, bool):
                    indicator = "[green]Configured[/green]" if val else "[red]Not installed[/red]"
                else:
                    indicator = str(val)
                table.add_row(label, indicator)
            self.console.print(table)
        else:
            self.console.print(f"宿主: {status.get('host', '未知')}")
            for key, val in status.items():
                if key == "host":
                    continue
                label = key.replace("_", " ").title()
                indicator = (
                    ("Configured" if val else "Not installed")
                    if isinstance(val, bool)
                    else str(val)
                )
                self.console.print(f"  {label}: {indicator}")

        # Also check pre-code gate completion
        try:
            from .enforcement.pre_code_gate import PreCodeGate

            gate = PreCodeGate()
            complete, incomplete = gate.check_completion(project_dir)
            if (project_dir / ".fundev" / "PRE_CODE_CHECKLIST.md").exists():
                if complete:
                    self.console.print("\n[green]Pre-code checklist: ALL COMPLETE[/green]")
                else:
                    self.console.print(
                        f"\n[yellow]Pre-code checklist: "
                        f"{len(incomplete)} item(s) remaining[/yellow]"
                    )
                    for item in incomplete[:5]:
                        self.console.print(f"  - {item}")
        except Exception:
            pass

        return 0

    def _cmd_enforce_verify_debt(self, args: Any) -> int:
        """Explicitly run the project's fixed development verification plan."""
        import signal
        from threading import Event, current_thread, main_thread

        from .enforcement.debt_verification import DebtVerificationService
        from .extensions.models import ExtensionStatus, PytestVerificationPlan

        as_json = bool(getattr(args, "json", False))

        def describe_plan(plan: PytestVerificationPlan) -> None:
            if not as_json:
                self.console.print(
                    f"限定验证计划：{plan.plan_id} | 范围：{' '.join(plan.args)} | "
                    f"总时限：{plan.timeout_seconds} 秒\n"
                    "仅清除有明确覆盖依据且版本仍匹配的待验证项，不代替正式质量或交付验收。",
                    markup=False,
                )

        cancel_event = Event()
        handle_sigint = current_thread() is main_thread()
        previous_handler = signal.getsignal(signal.SIGINT)

        def request_cancel(_signum: int, _frame: Any) -> None:
            cancel_event.set()

        if handle_sigint:
            signal.signal(signal.SIGINT, request_cancel)
        try:
            outcome = DebtVerificationService(Path.cwd()).run(
                cancel_event=cancel_event, on_started=describe_plan
            )
        finally:
            if handle_sigint:
                signal.signal(signal.SIGINT, previous_handler)
        if as_json:
            self.console.print(
                json.dumps(outcome.to_dict(), ensure_ascii=False, indent=2),
                markup=False,
                soft_wrap=True,
            )
        else:
            labels = {
                ExtensionStatus.PASS: "通过（PASS）",
                ExtensionStatus.FAIL: "失败（FAIL）",
                ExtensionStatus.BLOCKED: "受阻（BLOCKED）",
            }
            self.console.print(
                f"限定验证：{labels[outcome.status]}\n{outcome.message}", markup=False
            )
            test_label = labels[outcome.test_status] if outcome.test_status else "未执行"
            self.console.print(f"实际测试结果：{test_label}", markup=False)
            if outcome.cleared_files is None or outcome.pending_files is None:
                self.console.print("无法确认当前账本结果，请只读查看待验证项。", markup=False)
            else:
                self.console.print(
                    f"本次清除：{len(outcome.cleared_files)} 项；待验证：{len(outcome.pending_files)} 项。",
                    markup=False,
                )
                for path in outcome.pending_files[:10]:
                    self.console.print(f"  - {path}", markup=False)
            if outcome.report:
                self.console.print(f"本次开发测试记录：{outcome.report}", markup=False)
        return 0 if outcome.status == ExtensionStatus.PASS else 1

    def _cmd_enforce_check_debt(self, args: Any) -> int:
        """Inspect edit debt; command descriptions cannot clear verification records."""
        from .enforcement.edit_debt import EditDebtTracker

        project_dir = Path.cwd()
        tracker = EditDebtTracker(project_dir)
        cleared = bool(getattr(args, "clear_verified", False))
        if cleared:
            message = "受阻（BLOCKED）：命令说明或普通工具通知不能清除记录；请在当前阶段和权限允许时显式运行限定验证，不能手工宣称已验证。"
            self.console.print(
                (
                    json.dumps({"cleared": False, "error": message}, ensure_ascii=False)
                    if getattr(args, "json", False)
                    else message
                ),
                markup=False,
                soft_wrap=bool(getattr(args, "json", False)),
            )
            return 1
        state = tracker.load()
        decision = tracker.evaluate_policy()
        payload = {
            "cleared": cleared,
            "state": state.to_dict(),
            "policy": decision,
        }
        if getattr(args, "json", False):
            self.console.print(
                json.dumps(payload, ensure_ascii=False, indent=2), markup=False, soft_wrap=True
            )
        else:
            if cleared:
                self.console.print("[green]已清零编辑债务账本。[/green]")
            self.console.print(
                f"待验证文件数: {len(state.pending_files)} | 自上次验证后编辑步数: {state.edits_since_verify}"
            )
            for item in state.pending_files[:10]:
                self.console.print(f"  - {item}")
            self.console.print(f"策略评估: {decision['message']}")

        if (
            getattr(args, "strict", False) and (state.pending_files or state.integrity_error)
        ) or not decision["allowed"]:
            return 1
        return 0

    def _cmd_session(self, args: Any) -> int:
        """Route session subcommands: reorient / pin-objective."""
        from .session.brief import (
            build_compact_reorient_card,
            load_primary_objective,
            pin_primary_objective,
        )

        project_dir = Path.cwd()
        action = getattr(args, "session_action", None)
        if action == "handoff":
            from .session.handoff import NOTES, save_handoff

            try:
                path = save_handoff(
                    project_dir, args.trigger, **{key: getattr(args, key) for key in NOTES}
                )
            except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
                self.console.print(f"交接保存失败，{exc}", markup=False)
                return 1
            self.console.print(f"交接已更新 {path.relative_to(project_dir)}", markup=False)
            return 0
        if action == "reorient":
            max_tokens = max(120, int(getattr(args, "max_tokens", 800) or 800))
            from .communication import CORE, builtin_case

            topic = getattr(args, "topic", None)
            card = build_compact_reorient_card(project_dir, max_tokens=max_tokens)
            if topic:
                example = CORE + "\n\n" + builtin_case(topic)
                # Preserve the whole example, including its exceptions, or omit it.
                from .session.brief import _estimate_tokens

                if _estimate_tokens(card + "\n\n" + example) <= max_tokens:
                    card += "\n\n" + example
                else:
                    error = "预算不足以同时保留恢复信息和完整案例，请增大 --max-tokens。"
                    if getattr(args, "json", False):
                        print(
                            json.dumps(
                                {"error": error, "max_tokens": max_tokens}, ensure_ascii=False
                            )
                        )
                    else:
                        self.console.print(error, markup=False)
                    return 1
            anchor = load_primary_objective(project_dir)
            if getattr(args, "json", False):
                payload = {
                    "max_tokens": max_tokens,
                    "primary_objective": anchor.to_dict() if anchor else None,
                    "card": card,
                }
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                self.console.print(card, markup=False)
            return 0

        if action == "pin-objective":
            objective = str(getattr(args, "objective", "") or "").strip()
            if not objective:
                existing = load_primary_objective(project_dir)
                if getattr(args, "json", False):
                    self.console.print(
                        json.dumps(
                            existing.to_dict() if existing else {"pinned": False},
                            ensure_ascii=False,
                            indent=2,
                        ),
                        markup=False,
                    )
                elif existing:
                    self.console.print(f"已锁定主目标: {existing.objective}", markup=False)
                else:
                    self.console.print("[yellow]尚未锁定主目标；请传入 objective 参数。[/yellow]")
                return 0
            from .artifact_utils import resolve_work_item_identity

            identity = resolve_work_item_identity(project_dir)
            anchor, updated = pin_primary_objective(
                project_dir,
                objective,
                work_item_id=identity.work_item_id if identity.valid else "",
                change_id=identity.active_change_id if identity.valid else "",
                constraints=list(getattr(args, "constraint", []) or []),
                force=bool(getattr(args, "force", False)),
            )
            if getattr(args, "json", False):
                self.console.print(
                    json.dumps(
                        {"updated": updated, "anchor": anchor.to_dict()},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    markup=False,
                )
            elif updated:
                self.console.print(
                    f"[green]已锁定不可变主目标:[/green] {anchor.objective}", markup=False
                )
            else:
                self.console.print(
                    f"[yellow]主目标已不可变锁定（如需覆盖请使用 --force）:[/yellow] {anchor.objective}",
                    markup=False,
                )
            return 0

        self.console.print("[yellow]请指定 session 子命令: reorient / pin-objective[/yellow]")
        return 1

    def _cmd_memory(self, args: Any) -> int:
        """Route memory subcommands: list / propose / approve / reject / recall."""
        import re

        from .memory.store import MemoryEntry, MemoryStore, format_untrusted_recall

        project_dir = Path.cwd()
        store = MemoryStore(project_dir / ".fundev" / "memory")
        action = getattr(args, "memory_action", None)

        if action == "list":
            if getattr(args, "proposals", False):
                items = store.list_proposals(status=getattr(args, "status", "proposed"))
            else:
                items = store.list_all()
            payload = [
                {
                    "name": item.name,
                    "description": item.description,
                    "type": item.type,
                    "status": item.status,
                    "kind": item.kind,
                    "filename": item.filename,
                }
                for item in items
            ]
            if getattr(args, "json", False):
                self.console.print(json.dumps(payload, ensure_ascii=False, indent=2), markup=False)
            else:
                for row in payload:
                    self.console.print(
                        f"- [{row['status']}/{row['type']}] {row['filename']}: {row['description']}",
                        markup=False,
                    )
                if not payload:
                    self.console.print("暂无记忆条目。")
            return 0

        if action == "propose":
            slug = re.sub(r"[^\w]+", "_", args.name.lower()).strip("_")[:80] or "proposal"
            entry = MemoryEntry(
                name=args.name,
                description=args.description,
                type=args.type,
                filename=f"{slug}.md",
                content=args.content,
                status="proposed",
            )
            path = store.propose(entry)
            if getattr(args, "json", False):
                self.console.print(
                    json.dumps(
                        {"proposed": True, "filename": entry.filename, "path": str(path)},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    markup=False,
                )
            else:
                self.console.print(f"[green]已提交记忆提案:[/green] {path}", markup=False)
            return 0

        if action == "approve":
            approved = store.approve_proposal(args.filename)
            if approved is None:
                self.console.print(f"[red]未找到提案: {args.filename}[/red]", markup=False)
                return 1
            if getattr(args, "json", False):
                self.console.print(
                    json.dumps(
                        {"approved": True, "filename": approved.filename, "name": approved.name},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    markup=False,
                )
            else:
                self.console.print(
                    f"[green]已批准记忆提案:[/green] {approved.filename}", markup=False
                )
            return 0

        if action == "reject":
            rejected = store.reject_proposal(args.filename, reason=getattr(args, "reason", ""))
            if rejected is None:
                self.console.print(f"[red]未找到提案: {args.filename}[/red]", markup=False)
                return 1
            if getattr(args, "json", False):
                self.console.print(
                    json.dumps(
                        {"rejected": True, "filename": rejected.filename},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    markup=False,
                )
            else:
                self.console.print(
                    f"[yellow]已拒绝记忆提案:[/yellow] {rejected.filename}", markup=False
                )
            return 0

        if action == "recall":
            entries = store.list_all()[: max(1, int(getattr(args, "limit", 8) or 8))]
            wrapped = format_untrusted_recall(entries)
            if getattr(args, "json", False):
                self.console.print(
                    json.dumps(
                        {"count": len(entries), "wrapped_context": wrapped},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    markup=False,
                )
            else:
                self.console.print(wrapped or "暂无已批准历史记忆。", markup=False)
            return 0

        self.console.print(
            "[yellow]请指定 memory 子命令: list / propose / approve / reject / recall[/yellow]"
        )
        return 1

    # ------------------------------------------------------------------
    # generate commands
    # ------------------------------------------------------------------

    def _cmd_generate(self, args: Any) -> int:
        """Route generate subcommands."""
        action = getattr(args, "generate_action", None)
        if action == "scaffold":
            return self._cmd_generate_scaffold(args)
        if action == "components":
            return self._cmd_generate_components(args)
        if action == "types":
            return self._cmd_generate_types(args)
        if action == "tailwind":
            return self._cmd_generate_tailwind(args)
        self.console.print(
            "[yellow]请指定 generate 子命令: scaffold / components / types / tailwind[/yellow]"
        )
        return 1

    def _cmd_generate_scaffold(self, args: Any) -> int:
        """Generate internal implementation reference files."""
        frontend = getattr(args, "frontend", "next")

        if frontend != "next":
            self.console.print(
                f"[yellow]前端框架 '{frontend}' 的内部实施参考模板暂未支持 (coming soon)[/yellow]"
            )
            return 1

        from .creators.nextjs_scaffold import NextjsScaffoldGenerator

        project_dir = Path.cwd()
        project_name = getattr(args, "name", "") or project_dir.name

        try:
            generator = NextjsScaffoldGenerator.for_project(project_dir)
            files = generator.generate(project_dir, project_name)
        except (ValueError, OSError) as error:
            self.console.print(f"[red]Next.js 参考模板生成失败：{error}[/red]")
            return 1

        self.console.print(f"[green]Next.js 内部实施参考模板已生成 ({len(files)} files):[/green]")
        for f in files:
            try:
                rel = f.relative_to(project_dir)
            except ValueError:
                rel = f
            self.console.print(f"  {rel}")

        return 0

    def _cmd_generate_components(self, _args: Any) -> int:
        """Generate internal UI component reference files from UIUX spec."""
        try:
            from .creators.component_scaffold import ComponentScaffoldGenerator

            project_dir = Path.cwd()
            generator = ComponentScaffoldGenerator()
            written = generator.generate_for_project(project_dir)

            if not written:
                self.console.print(
                    "[yellow]未生成组件参考文件（请确认 frontend 为 React 系框架）[/yellow]"
                )
                return 1

            self.console.print(f"[green]组件实施参考已生成 ({len(written)} files):[/green]")
            for f in written:
                try:
                    rel = f.relative_to(project_dir)
                except ValueError:
                    rel = f
                self.console.print(f"  {rel}")
            return 0
        except Exception as exc:
            self.console.print(f"[red]组件参考生成失败: {exc}[/red]")
            return 1

    def _cmd_generate_types(self, _args: Any) -> int:
        """Generate shared TypeScript types from architecture doc."""
        try:
            from .creators.api_contract import APIContractGenerator

            project_dir = Path.cwd()
            generator = APIContractGenerator()
            written = generator.generate_for_project(project_dir)

            if not written:
                self.console.print("[yellow]未生成类型文件[/yellow]")
                return 1

            self.console.print(f"[green]API 类型已生成 ({len(written)} files):[/green]")
            for f in written:
                try:
                    rel = f.relative_to(project_dir)
                except ValueError:
                    rel = f
                self.console.print(f"  {rel}")
            return 0
        except Exception as exc:
            self.console.print(f"[red]类型生成失败: {exc}[/red]")
            return 1

    def _cmd_generate_tailwind(self, _args: Any) -> int:
        """Generate tailwind.config.ts from UIUX spec."""
        try:
            from .creators.component_scaffold import ComponentScaffoldGenerator

            project_dir = Path.cwd()
            generator = ComponentScaffoldGenerator()
            files = generator.generate_all(project_dir)

            if "tailwind.config.ts" not in files:
                self.console.print(
                    "[yellow]未生成 tailwind 配置（请确认 frontend 为 React 系框架）[/yellow]"
                )
                return 1

            output_path = project_dir / "output" / "components" / "tailwind.config.ts"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(files["tailwind.config.ts"], encoding="utf-8")

            try:
                rel = output_path.relative_to(project_dir)
            except ValueError:
                rel = output_path
            self.console.print(f"[green]Tailwind 配置已生成:[/green] {rel}")
            return 0
        except Exception as exc:
            self.console.print(f"[red]Tailwind 配置生成失败: {exc}[/red]")
            return 1

    # ------------------------------------------------------------------
    # completion 命令
    # ------------------------------------------------------------------

    def _cmd_completion(self, args: Any) -> int:
        """输出 shell 补全脚本。"""
        shell = getattr(args, "shell", None)
        if not shell:
            self.console.print("[yellow]请指定 shell 类型: bash / zsh / fish[/yellow]")
            return 1

        from .completion import (
            generate_bash_completion,
            generate_fish_completion,
            generate_zsh_completion,
        )

        generators = {
            "bash": generate_bash_completion,
            "zsh": generate_zsh_completion,
            "fish": generate_fish_completion,
        }
        gen = generators.get(shell)
        if gen is None:
            self.console.print(f"[red]不支持的 shell 类型: {shell}[/red]")
            return 1

        print(gen())  # noqa: T201 — 直接 print 以便 eval 捕获
        return 0

    # ------------------------------------------------------------------
    # feedback 命令
    # ------------------------------------------------------------------

    def _cmd_feedback(self, _args: Any) -> int:
        """打开 GitHub Issues 页面。"""
        url = "https://github.com/mixyoung/fundev/issues"
        try:
            import webbrowser

            webbrowser.open(url)
            self.console.print(f"[green]已在浏览器中打开反馈页面:[/green] {url}")
        except Exception:
            self.console.print(f"请在浏览器中打开: {url}")
        return 0

    # ------------------------------------------------------------------
    # migrate 命令
    # ------------------------------------------------------------------

    def _cmd_migrate(self, _args: Any) -> int:
        """执行项目迁移（2.2.0+ 到当前工具版本）。"""
        from .migrate import migrate_project

        project_dir = Path.cwd()
        self.console.print(f"[cyan]正在执行 2.2.0+ → {__version__} 迁移...[/cyan]\n")

        changes = migrate_project(project_dir)

        if not changes:
            self.console.print("[green]项目已是最新状态，无需迁移。[/green]")
            return 0

        self.console.print(f"[green]迁移完成，共 {len(changes)} 项变更:[/green]")
        for change in changes:
            self.console.print(f"  - {change}")
        return 0
