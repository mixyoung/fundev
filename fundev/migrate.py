"""版本迁移工具。"""

from __future__ import annotations

from pathlib import Path

import yaml

from . import __version__
from .integrations import IntegrationManager
from .integrations.install_manifest import load_install_manifest, record_install_manifest


def _detect_onboarded_hosts(project_dir: Path) -> list[str]:
    """检测项目中已经接入过的宿主。"""
    mgr = IntegrationManager(project_dir=project_dir)
    manifest = load_install_manifest(project_dir)
    manifest_targets = manifest.get("targets", {})
    if isinstance(manifest_targets, dict) and manifest_targets:
        resolved: list[str] = []
        for raw_target, item in manifest_targets.items():
            if not isinstance(item, dict):
                continue
            target = str(item.get("host", "")).strip() or str(raw_target).strip()
            if target in mgr.TARGETS and target not in resolved:
                resolved.append(target)
        if resolved:
            return resolved

    families: dict[str, list[str]] = {}
    for target_name in mgr.TARGETS:
        markers = IntegrationManager.target_detection_markers(target_name)
        if not markers:
            continue
        if any((project_dir / marker).exists() for marker in markers):
            family = IntegrationManager.host_family(target_name)
            families.setdefault(family, []).append(target_name)

    detected: list[str] = []
    for family, candidates in families.items():
        preferred = IntegrationManager.preferred_target_for_family(family, candidates)
        if preferred in mgr.TARGETS and preferred not in detected:
            detected.append(preferred)
    return detected


def migrate_project(project_dir: Path) -> list[str]:
    """将旧版项目迁移到当前版本。

    自动检测已接入的宿主，重新生成所有配置文件和 Skill。
    返回变更描述列表。
    """
    changes: list[str] = []

    # 1. 更新 fundev.yaml 版本号
    config_path = project_dir / "fundev.yaml"
    if config_path.exists():
        try:
            text = config_path.read_text(encoding="utf-8")
            data = yaml.safe_load(text) or {}
            old_version = data.get("version", "")
            if old_version != __version__:
                data["version"] = __version__
                config_path.write_text(
                    yaml.dump(data, allow_unicode=True, default_flow_style=False),
                    encoding="utf-8",
                )
                changes.append(f"fundev.yaml 版本号 {old_version} -> {__version__}")
        except Exception as exc:
            changes.append(f"fundev.yaml 更新失败: {exc}")

    # 2. 检测所有已接入宿主并重新生成配置
    detected_hosts = _detect_onboarded_hosts(project_dir)

    if detected_hosts:
        from .skills.manager import SkillManager

        mgr = IntegrationManager(project_dir=project_dir)
        sm = SkillManager(project_dir=project_dir)
        previous = load_install_manifest(project_dir)["targets"]

        for target in detected_hosts:
            try:
                written = mgr.setup(target=target, force=True)
                if written:
                    changes.append(f"已重新生成 {target} 集成配置")
            except Exception as exc:
                changes.append(f"{target} 集成配置更新失败: {exc}")
                continue

            # Migration may run automatically. Preserve known user entries without
            # creating or overwriting files shared by other projects.
            try:
                if mgr.supports_command_files(target):
                    mgr.setup_slash_command(target=target, force=True)
                    mgr.setup_jam_slash_command(target=target, force=True)
                project_paths = {
                    str(path)
                    for path in mgr.collect_managed_surface_paths(
                        target, include_user_surfaces=False
                    ).values()
                    if path.exists()
                }
                project_paths.update(str(path) for path in written)
                entry = previous.get(target, {})
                user_paths: set[str] = set()
                if isinstance(entry, dict) and entry.get("scopes", {}).get("global"):
                    known = set(entry.get("paths", []))
                    user_paths.update(
                        str(path)
                        for key, path in mgr.collect_managed_surface_paths(target).items()
                        if not key.startswith(("project:", "project-slash:"))
                        and str(path) in known
                        and path.exists()
                    )
                if target == "deepseek-harness":
                    for name in sm.scoped_user_skill_cleanup_names(target):
                        user_paths.update(
                            str(path)
                            for path in mgr.expected_skill_paths(target, name)
                            if path.is_file()
                        )
                manifest_paths = sorted(project_paths | user_paths)
                record_install_manifest(
                    project_dir,
                    host=target,
                    family=mgr.host_family(target),
                    scopes={
                        "project": bool(project_paths),
                        "global": bool(user_paths),
                        "runtime": target == "claude-code"
                        and any(
                            path.endswith(".claude/settings.local.json") for path in manifest_paths
                        ),
                    },
                    paths=manifest_paths,
                )
            except Exception as exc:
                changes.append(f"{target} 迁移记录更新失败: {exc}")

    # 3. 创建 .fundev/memory/ 目录
    memory_dir = project_dir / ".fundev" / "memory"
    if not memory_dir.exists():
        memory_dir.mkdir(parents=True, exist_ok=True)
        changes.append("已创建 .fundev/memory/ 目录")

    if not changes:
        changes.append("项目已是最新版本，无需迁移")

    return changes
