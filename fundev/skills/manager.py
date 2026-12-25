"""
Skill 安装管理器
"""

from __future__ import annotations

import shutil
import subprocess  # nosec B404
import tempfile
from dataclasses import dataclass
from pathlib import Path

from ..catalogs import HOST_TOOL_IDS
from ..host_registry import HostInstallMode, get_install_mode
from ..native_skill_hosts import NATIVE_SKILL_HOSTS
from ..user_directories import UserDirectoryContext, ensure_plain_path
from .skill_template import SkillTemplate


@dataclass
class SkillInstallResult:
    name: str
    target: str
    path: Path
    source: str


class SkillManager:
    """跨平台 AI Coding 工具 Skill 管理"""

    CANONICAL_SKILL_NAMES = {
        "codex-cli": "fundev",
        "claude-code": "fundev",
    }

    # Default skill name for hosts not listed in CANONICAL_SKILL_NAMES.
    DEFAULT_SKILL_NAME = "fundev"
    OWNED_SKILL_HOSTS = frozenset(
        {
            *NATIVE_SKILL_HOSTS,
            "deepseek-harness",
            "workbuddy",
            "zcode",
            "antigravity-cli",
            "vscode-copilot",
        }
    )
    SUPPLEMENTAL_BUILTIN_SKILLS = {
        **{key: ["fundev-jam"] for key in NATIVE_SKILL_HOSTS},
        "deepseek-harness": ["fundev-jam"],
        "codex-cli": ["fundev-jam"],
        "codex": ["fundev-jam"],
        "claude-code": ["fundev-jam"],
        "antigravity": ["fundev-jam"],
        "antigravity-cli": ["fundev-jam"],
        "cline": ["fundev-jam"],
        "codebuddy-cli": ["fundev-jam"],
        "codebuddy": ["fundev-jam"],
        "codebuddy-cn": ["fundev-jam"],
        "droid-cli": ["fundev-jam"],
        "copilot-cli": ["fundev-jam"],
        "cursor-cli": ["fundev-jam"],
        "cursor": ["fundev-jam"],
        "gemini-cli": ["fundev-jam"],
        "kimi-code": ["fundev-jam"],
        "kiro-cli": ["fundev-jam"],
        "kiro": ["fundev-jam"],
        "kilo-code": ["fundev-jam"],
        "opencode": ["fundev-jam"],
        "qwen-code": ["fundev-jam"],
        "workbuddy": ["fundev-jam"],
        "zcode": ["fundev-jam"],
        "qoder-cli": ["fundev-jam"],
        "qoder": ["fundev-jam"],
        "roo-code": ["fundev-jam"],
        "trae": ["fundev-jam"],
        "trae-cn": ["fundev-jam"],
        "trae-solo": ["fundev-jam"],
        "trae-solocn": ["fundev-jam"],
        "vscode-copilot": ["fundev-jam"],
        "windsurf": ["fundev-jam"],
    }

    # Official user-level skill paths confirmed by vendor docs.
    OFFICIAL_TARGET_PATHS = {
        **{key: host.user for key, host in NATIVE_SKILL_HOSTS.items()},
        "kilo-code": "~/.kilo/skills",
        "deepseek-harness": "~/.dsh/skills",
        "antigravity": "~/.gemini/config/skills",
        "antigravity-cli": "~/.gemini/config/skills",
        "vscode-copilot": "~/.copilot/skills",
        "claude-code": "~/.claude/skills",
        "cline": "~/.cline/skills",
        "codebuddy-cli": "~/.codebuddy/skills",
        "codebuddy": "~/.codebuddy/skills",
        "codebuddy-cn": "~/.codebuddy/skills",
        "copilot-cli": "~/.copilot/skills",
        "droid-cli": "~/.factory/skills",
        "codex": "~/.agents/skills",
        "codex-cli": "~/.agents/skills",
        "kiro-cli": "~/.kiro/skills",
        "kiro": "~/.kiro/skills",
        "kimi-code": "~/.kimi-code/skills",
        "opencode": "~/.config/opencode/skills",
        "qwen-code": "~/.qwen/skills",
        "trae-cn": "~/.trae-cn/skills",
        "trae-solocn": "~/.trae-cn/skills",
        "workbuddy": "~/.workbuddy/skills",
        "zcode": "~/.zcode/skills",
        "qoder-cli": "~/.qoder/skills",
        "qoder": "~/.qoder/skills",
        "roo-code": "~/.roo/skills",
        "windsurf": "~/.codeium/windsurf/skills",
    }

    # Observed compatibility paths used when a host exposes a local skill loader
    # but the vendor docs do not yet publish a stable user-level install path.
    OBSERVED_TARGET_PATHS = {
        "cursor-cli": "~/.cursor/skills",
        "cursor": "~/.cursor/skills",
        "gemini-cli": "~/.gemini/skills",
        "trae": "~/.trae/skills",
        "trae-solo": "~/.trae/skills",
    }

    COMPATIBILITY_MIRROR_PATHS: dict[str, list[str]] = {
        "kimi-code": ["~/.config/agents/skills", "~/.agents/skills"],
        "codex": ["~/.codex/skills"],
    }

    TARGET_PATHS = {
        **OBSERVED_TARGET_PATHS,
        **OFFICIAL_TARGET_PATHS,
    }

    def __init__(
        self,
        project_dir: Path,
        user_directories: UserDirectoryContext | None = None,
    ):
        ensure_plain_path(Path(project_dir))
        self.project_dir = Path(project_dir).resolve()
        self.user_directories = user_directories or UserDirectoryContext.current()

    @classmethod
    def coverage_gaps(cls) -> dict[str, list[str]]:
        manual_hosts = {
            host_id
            for host_id in HOST_TOOL_IDS
            if get_install_mode(host_id) == HostInstallMode.MANUAL
        }
        declared = set(HOST_TOOL_IDS) - manual_hosts
        target_keys = set(cls.TARGET_PATHS)
        comparable_target_keys = target_keys - manual_hosts
        return {
            "missing_in_skill_targets": sorted(declared - comparable_target_keys),
            "extra_in_skill_targets": sorted(comparable_target_keys - declared),
        }

    def list_targets(self) -> list[str]:
        return list(self.TARGET_PATHS.keys())

    @classmethod
    def default_skill_name(cls, target: str) -> str:
        return cls.CANONICAL_SKILL_NAMES.get(target, cls.DEFAULT_SKILL_NAME)

    @classmethod
    def codex_home_dir(cls) -> Path:
        return UserDirectoryContext.current().codex_home

    @classmethod
    def compatibility_skill_names(cls, target: str, requested_name: str | None = None) -> list[str]:
        """Return the requested custom name or the single Fundev built-in name."""
        if isinstance(requested_name, str) and requested_name.strip():
            return [requested_name]
        return [cls.default_skill_name(target)]

    @classmethod
    def supplemental_builtin_skills(cls, target: str) -> list[str]:
        return list(cls.SUPPLEMENTAL_BUILTIN_SKILLS.get(target, []))

    @classmethod
    def managed_builtin_skill_names(cls, target: str) -> list[str]:
        names = [cls.default_skill_name(target), *cls.supplemental_builtin_skills(target)]
        managed: list[str] = []
        for name in names:
            if name not in managed:
                managed.append(name)
        return managed

    @classmethod
    def target_path_kind(cls, target: str) -> str:
        if target in cls.OFFICIAL_TARGET_PATHS:
            return "official-user-surface"
        if target in cls.OBSERVED_TARGET_PATHS:
            return "observed-compatibility-surface"
        return "unknown"

    def skill_surface_available(self, target: str) -> bool:
        kind = self.target_path_kind(target)
        target_dir = self._target_dir(target)
        if kind == "official-user-surface":
            return True
        if kind == "observed-compatibility-surface":
            return target_dir.exists()
        return False

    def list_installed(self, target: str) -> list[str]:
        names: set[str] = set()
        for base in self._all_target_dirs(target):
            if not base.exists():
                continue
            names.update(d.name for d in base.iterdir() if d.is_dir() and (d / "SKILL.md").exists())
        return sorted(names)

    def install(
        self,
        source: str,
        target: str,
        name: str | None = None,
        force: bool = False,
    ) -> SkillInstallResult:
        """安装 skill 到指定 target"""
        base = self._target_dir(target)
        if target in self.OWNED_SKILL_HOSTS and source == "fundev":
            from ..integrations.managed_content import plain_path, write_owned_file

            skill_name = name or self.default_skill_name(target)
            if skill_name not in self.managed_builtin_skill_names(target):
                raise ValueError(f"Unsupported {target} builtin skill: {skill_name}")
            names = [skill_name, *self.supplemental_builtin_skills(target)]
            for builtin_name in dict.fromkeys(names):
                plain_path(base / builtin_name / "SKILL.md")
            plain_path(self.project_dir / ".fundev/install-manifest.json")
            for builtin_name in dict.fromkeys(names):
                content = SkillTemplate.for_builtin(builtin_name, target).render(target)
                sibling = {"antigravity-cli": "antigravity", "vscode-copilot": "copilot-cli"}.get(
                    target
                )
                if target in NATIVE_SKILL_HOSTS:
                    sibling = NATIVE_SKILL_HOSTS[target].sibling
                path = base / builtin_name / "SKILL.md"
                if (
                    sibling
                    and path.exists()
                    and path.read_text("utf-8")
                    == SkillTemplate.for_builtin(builtin_name, sibling).render(sibling)
                ):
                    continue
                write_owned_file(
                    self.project_dir, base / builtin_name / "SKILL.md", content.encode("utf-8")
                )
            return SkillInstallResult(skill_name, target, base / skill_name, "builtin")
        base.mkdir(parents=True, exist_ok=True)

        if self._is_git_source(source):
            return self._install_from_git(source=source, target=target, name=name, force=force)

        if source != "fundev":
            source_path = self.user_directories.expanduser(source).resolve()
            if source_path.is_dir():
                return self._install_from_directory(
                    source_dir=source_path,
                    target=target,
                    name=name,
                    force=force,
                )

        # 内置 skill
        if source == "fundev":
            skill_name = name or self.default_skill_name(target)
            if skill_name not in self.managed_builtin_skill_names(target):
                raise ValueError(f"Unsupported Fundev builtin skill: {skill_name}")
            target_dir = base / skill_name

            if target_dir.exists() and not force:
                raise FileExistsError(f"Target skill already exists: {target_dir}")
            self._write_builtin_skill(target_dir, skill_name, target)
            for extra_name in self.supplemental_builtin_skills(target):
                if extra_name == skill_name:
                    continue
                extra_dir = base / extra_name
                if extra_dir.exists() and not force:
                    continue  # 补充 Skill 已存在且不强制 → 静默跳过
                self._write_builtin_skill(extra_dir, extra_name, target)
            return SkillInstallResult(
                name=skill_name,
                target=target,
                path=target_dir,
                source="builtin",
            )

        raise FileNotFoundError(
            f"Skill source not found: {source}. Use a local directory, git url, or 'fundev'."
        )

    def install_user_builtins(self, targets: list[str], *, check_only: bool = False) -> list[Path]:
        """Install only requested native skill files, with ownership anchored at home."""
        from ..integrations.managed_content import digest, ownership, plain_path, write_owned_file

        home = self.user_directories.home
        records = ownership(home)
        planned: dict[Path, bytes] = {}
        for target in targets:
            if get_install_mode(target) == HostInstallMode.MANUAL:
                raise ValueError(f"{target} 需要手动接入。")
            base = self._target_dir(target)
            for name in self.managed_builtin_skill_names(target):
                path = base / name / "SKILL.md"
                if path in planned:
                    continue
                plain_path(path)
                content = SkillTemplate.for_builtin(name, target).render(target).encode("utf-8")
                if path.exists():
                    existing = path.read_bytes()
                    record = records.get(str(path.absolute()), {})
                    if existing != content and (
                        not isinstance(record, dict)
                        or digest(existing)
                        not in {record.get("sha256"), record.get("pending_sha256")}
                    ):
                        raise ValueError(f"保留用户修改或未登记的技能 {path}")
                planned[path] = content
        if check_only:
            return list(planned)
        for path, content in planned.items():
            if not path.exists() or path.read_bytes() != content:
                write_owned_file(home, path, content)
        return list(planned)

    def refresh_all_installed(self) -> list[str]:
        """Re-install skills for all hosts that already have them, updating to current version."""
        refreshed = []
        for target, target_path_str in {
            **self.OFFICIAL_TARGET_PATHS,
            **self.OBSERVED_TARGET_PATHS,
        }.items():
            target_path = self._target_dir(target)
            # Check if fundev skill exists for this target
            skill_dir = target_path / "fundev"
            if skill_dir.exists() and (skill_dir / "SKILL.md").exists():
                try:
                    self.install(source="fundev", target=target, force=True)
                    refreshed.append(target)
                except Exception:
                    if target == "deepseek-harness":
                        raise
        return refreshed

    def uninstall(self, name: str, target: str) -> Path:
        if target in self.OWNED_SKILL_HOSTS or name in self.managed_builtin_skill_names(target):
            from ..integrations.managed_content import (
                ownership,
                reconcile_owned_installation,
                remove_owned_file,
            )

            if name not in self.managed_builtin_skill_names(target):
                raise ValueError(f"Unsupported {target} builtin skill: {name}")
            directory = self._target_dir(target) / name

            removed = False
            metadata = directory / "agents/openai.yaml"
            if target == "codex-cli" and str(metadata) in ownership(self.project_dir):
                removed = remove_owned_file(self.project_dir, metadata)
            removed = remove_owned_file(self.project_dir, directory / "SKILL.md") or removed
            if target in self.OWNED_SKILL_HOSTS:
                reconcile_owned_installation(self.project_dir, self.user_directories, target)
            if not removed:
                raise FileNotFoundError(f"Skill not found: {name} ({target})")
            return directory
        names = self.compatibility_skill_names(target, name)
        target_dir = self._target_dir(target) / name
        removed_any = False
        for candidate in names:
            primary = self._target_dir(target) / candidate
            if primary.exists():
                shutil.rmtree(primary)
                removed_any = True
            for mirror_base in self._compatibility_target_dirs(target):
                mirror_dir = mirror_base / candidate
                if mirror_dir.exists():
                    shutil.rmtree(mirror_dir)
                    removed_any = True
        if not removed_any:
            raise FileNotFoundError(f"Skill not found: {name} ({target})")
        return target_dir

    def managed_skill_cleanup_paths(self, target: str, name: str) -> list[Path]:
        if name in self.managed_builtin_skill_names(target):
            if name not in self.scoped_user_skill_cleanup_names(target):
                return []
            return [self._target_dir(target) / name]
        paths: list[Path] = []
        for candidate in self.compatibility_skill_names(target, name):
            paths.append(self._target_dir(target) / candidate)
            for mirror_base in self._compatibility_target_dirs(target):
                paths.append(mirror_base / candidate)
        deduped: list[Path] = []
        seen: set[str] = set()
        for path in paths:
            key = str(path)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(path)
        return deduped

    def scoped_user_skill_cleanup_names(self, target: str) -> list[str]:
        from ..integrations.install_manifest import load_install_manifest
        from ..integrations.managed_content import ownership

        records = ownership(self.project_dir)
        targets = load_install_manifest(self.project_dir)["targets"]
        entry = targets.get(target, {})
        shared = {
            Path(p)
            for other, data in targets.items()
            if other != target and isinstance(data, dict)
            for p in data.get("paths", [])
            if isinstance(p, str)
        }
        scopes = entry.get("scopes", {}) if isinstance(entry, dict) else {}
        paths = entry.get("paths", []) if isinstance(entry, dict) else []
        names: list[str] = []
        for name in self.managed_builtin_skill_names(target):
            path = self._target_dir(target) / name / "SKILL.md"
            if path in shared or path.parent in shared:
                continue
            record = records.get(str(path.absolute()))
            if str(path.absolute()) in records:
                if not isinstance(record, dict) or not any(
                    isinstance(record.get(key), str)
                    and len(record[key]) == 64
                    and all(character in "0123456789abcdef" for character in record[key])
                    for key in ("sha256", "pending_sha256")
                ):
                    raise ValueError(f"用户技能归属记录损坏，保留现场：{path}")
                names.append(name)
                continue
            if (
                target in self.OWNED_SKILL_HOSTS
                and isinstance(scopes, dict)
                and scopes.get("global") is True
                and isinstance(paths, list)
            ):
                if any(
                    isinstance(item, str)
                    and Path(item).is_absolute()
                    and Path(item) in {path.absolute(), path.parent.absolute()}
                    for item in paths
                ):
                    names.append(name)
        return names

    def _target_dir(self, target: str) -> Path:
        if target == "deepseek-harness":
            return (
                self.user_directories.dsh_home or self.user_directories.home / ".dsh"
            ) / "skills"
        relative = self.TARGET_PATHS.get(target)
        if relative is None:
            raise ValueError(f"Unsupported target: {target}")
        raw_path = self.user_directories.expanduser(relative)
        if raw_path.is_absolute():
            return raw_path
        return self.project_dir / relative

    def _compatibility_target_dirs(self, target: str) -> list[Path]:
        paths = self.COMPATIBILITY_MIRROR_PATHS.get(target, [])
        resolved: list[Path] = []
        for item in paths:
            raw_path = (
                self.user_directories.codex_home / "skills"
                if target in {"codex", "codex-cli"}
                else self.user_directories.expanduser(item)
            )
            resolved.append(raw_path if raw_path.is_absolute() else self.project_dir / raw_path)
        return resolved

    def _all_target_dirs(self, target: str) -> list[Path]:
        return [self._target_dir(target), *self._compatibility_target_dirs(target)]

    def _mirror_skill_install(
        self,
        *,
        target: str,
        skill_name: str,
        force: bool,
        writer,
    ) -> None:
        for mirror_base in self._compatibility_target_dirs(target):
            mirror_dir = mirror_base / skill_name
            self._prepare_target_dir(mirror_dir, force=force)
            writer(mirror_dir)

    def _is_git_source(self, source: str) -> bool:
        return (
            source.startswith("http://") or source.startswith("https://") or source.endswith(".git")
        )

    def _validate_git_source(self, source: str) -> None:
        """验证 Git 源地址安全性"""
        dangerous_chars = [";", "|", "&", "`", "$", "(", ")", "{", "}", "<", ">", "\n", "\r"]
        if any(c in source for c in dangerous_chars):
            raise ValueError(f"Git 源地址包含危险字符: {source}")
        if source.startswith("-") or source.startswith("--"):
            raise ValueError(f"Git 源地址不允许以 - 开头: {source}")
        if not (
            source.startswith("https://") or source.startswith("http://") or source.endswith(".git")
        ):
            raise ValueError(f"Git 源地址格式无效，必须以 https:// 或 http:// 开头: {source}")

    def _install_from_git(
        self,
        source: str,
        target: str,
        name: str | None,
        force: bool,
    ) -> SkillInstallResult:
        self._validate_git_source(source)
        git_executable = shutil.which("git")
        if not git_executable:
            raise FileNotFoundError("git executable not found in PATH")

        with tempfile.TemporaryDirectory(prefix="fundev-skill-") as temp_dir:
            temp_path = Path(temp_dir)
            clone_dir = temp_path / "repo"
            subprocess.run(
                [git_executable, "clone", "--depth", "1", "--", source, str(clone_dir)],
                check=True,
                capture_output=True,
                text=True,
            )  # nosec B603

            skill_dirs = self._find_skill_dirs(clone_dir)
            if not skill_dirs:
                raise FileNotFoundError("No SKILL.md found in git repository")

            selected_dir = self._select_skill_dir(skill_dirs, name)
            return self._install_from_directory(
                source_dir=selected_dir,
                target=target,
                name=name or selected_dir.name,
                force=force,
            )

    def _install_from_directory(
        self,
        source_dir: Path,
        target: str,
        name: str | None,
        force: bool,
    ) -> SkillInstallResult:
        if not (source_dir / "SKILL.md").exists():
            raise FileNotFoundError(f"Directory does not contain SKILL.md: {source_dir}")

        skill_name = name or source_dir.name
        target_dir = self._target_dir(target) / skill_name
        self._prepare_target_dir(target_dir, force=force)
        shutil.copytree(source_dir, target_dir)
        self._mirror_skill_install(
            target=target,
            skill_name=skill_name,
            force=force,
            writer=lambda mirror_dir: shutil.copytree(source_dir, mirror_dir),
        )
        return SkillInstallResult(
            name=skill_name,
            target=target,
            path=target_dir,
            source=str(source_dir),
        )

    def _prepare_target_dir(self, target_dir: Path, force: bool) -> None:
        if target_dir.exists():
            if not force:
                raise FileExistsError(f"Target skill already exists: {target_dir}")
            shutil.rmtree(target_dir)

    def _find_skill_dirs(self, root: Path) -> list[Path]:
        dirs = []
        for file_path in root.rglob("SKILL.md"):
            parent = file_path.parent
            if ".git" in parent.parts:
                continue
            dirs.append(parent)
        return dirs

    def _select_skill_dir(self, skill_dirs: list[Path], name: str | None) -> Path:
        if name is None:
            return skill_dirs[0]
        for skill_dir in skill_dirs:
            if skill_dir.name == name:
                return skill_dir
        raise FileNotFoundError(f"Skill '{name}' not found in repository")

    def _write_builtin_skill(self, target_dir: Path, skill_name: str, target: str) -> None:
        from ..integrations.managed_content import write_generated_file

        template = SkillTemplate.for_builtin(skill_name, target)
        skill_content = template.render(target)
        write_generated_file(self.project_dir, target_dir / "SKILL.md", skill_content, force=True)

        if target == "codex-cli":
            display_name = "Fundev JAM" if skill_name == "fundev-jam" else "Fundev"
            short_description = (
                "Competition-fast governed delivery mode for Codex."
                if skill_name == "fundev-jam"
                else "Research-first governed delivery pipeline for Codex."
            )
            default_prompt = (
                "In Codex CLI use $fundev-jam. In Codex app choose fundev-jam from the slash skill list. Continue the JAM competition flow for the current request."
                if skill_name == "fundev-jam"
                else "In Codex CLI use $fundev. In Codex app choose fundev from the slash skill list. Continue the Fundev pipeline for the current request."
            )
            metadata_dir = target_dir / "agents"
            openai_yaml = (
                "interface:\n"
                f'  display_name: "{display_name}"\n'
                f'  short_description: "{short_description}"\n'
                f'  default_prompt: "{default_prompt}"\n'
                "policy:\n"
                "  allow_implicit_invocation: true\n"
            )
            write_generated_file(
                self.project_dir, metadata_dir / "openai.yaml", openai_yaml, force=True
            )
