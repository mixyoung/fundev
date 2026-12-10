"""
Skill 管理测试
"""

from pathlib import Path

import pytest

from fundev.skills import SkillManager
from tests.fixtures.legacy_names import LEGACY_SKILL_ALIAS, LEGACY_SKILL_NAME


class TestSkillManager:
    def test_managed_builtin_skill_names_contain_only_current_names(self):
        assert SkillManager.managed_builtin_skill_names("codex-cli") == [
            "fundev",
            "fundev-jam",
        ]
        assert SkillManager.managed_builtin_skill_names("claude-code") == [
            "fundev",
            "fundev-jam",
        ]

    def test_coverage_gaps_are_empty(self):
        gaps = SkillManager.coverage_gaps()
        assert gaps["missing_in_skill_targets"] == []
        assert gaps["extra_in_skill_targets"] == []

    def test_target_path_kind_distinguishes_official_and_observed(self):
        assert SkillManager.target_path_kind("antigravity") == "official-user-surface"
        assert SkillManager.target_path_kind("claude-code") == "official-user-surface"
        assert SkillManager.target_path_kind("cline") == "official-user-surface"
        assert SkillManager.target_path_kind("qoder-cli") == "official-user-surface"
        assert SkillManager.target_path_kind("kimi-code") == "official-user-surface"
        assert SkillManager.target_path_kind("trae-solocn") == "official-user-surface"
        assert SkillManager.target_path_kind("trae") == "observed-compatibility-surface"
        assert SkillManager.target_path_kind("trae-solo") == "observed-compatibility-surface"
        assert SkillManager.TARGET_PATHS["antigravity"] == "~/.gemini/skills"
        assert SkillManager.TARGET_PATHS["claude-code"] == "~/.claude/skills"
        assert SkillManager.TARGET_PATHS["cline"] == "~/.cline/skills"
        assert SkillManager.TARGET_PATHS["codex-cli"] == "~/.agents/skills"
        assert SkillManager.COMPATIBILITY_MIRROR_PATHS["kimi-code"] == [
            "~/.config/agents/skills",
            "~/.agents/skills",
        ]
        assert SkillManager.TARGET_PATHS["qoder"] == "~/.qoder/skills"
        assert SkillManager.TARGET_PATHS["kiro"] == "~/.kiro/skills"
        assert SkillManager.TARGET_PATHS["windsurf"] == "~/.codeium/windsurf/skills"
        assert SkillManager.TARGET_PATHS["opencode"] == "~/.config/opencode/skills"
        assert SkillManager.TARGET_PATHS["kimi-code"] == "~/.kimi/skills"
        assert SkillManager.TARGET_PATHS["trae-solocn"] == "~/.trae-cn/skills"

    def test_install_from_directory_and_uninstall(self, temp_project_dir: Path, monkeypatch):
        source_skill = temp_project_dir / "my-skill"
        source_skill.mkdir(parents=True, exist_ok=True)
        (source_skill / "SKILL.md").write_text("# My Skill", encoding="utf-8")

        manager = SkillManager(temp_project_dir)
        result = manager.install(
            source=str(source_skill),
            target="codex-cli",
            name="my-skill",
        )

        assert result.path.exists()
        assert "my-skill" in manager.list_installed("codex-cli")

        removed = manager.uninstall("my-skill", "codex-cli")
        assert not removed.exists()

    @pytest.mark.parametrize(
        "target",
        list(SkillManager.TARGET_PATHS.keys()),
    )
    def test_install_builtin_skill(self, temp_project_dir: Path, target: str, monkeypatch):
        manager = SkillManager(temp_project_dir)
        result = manager.install(source="fundev", target=target, name="fundev")

        assert result.path.exists()
        assert (result.path / "SKILL.md").exists()
        skill_content = (result.path / "SKILL.md").read_text(encoding="utf-8")
        assert skill_content.startswith("---\nname: fundev\n")
        assert "当前宿主负责调用模型、工具、终端与实际代码修改" in skill_content
        assert "Fundev 不是大模型平台" in skill_content
        assert "Runtime Contract（强制）" in skill_content
        assert "首轮响应契约（强制）" in skill_content
        assert "当前阶段是 `research`" in skill_content
        assert "三份核心文档完成后暂停等待确认；未经确认不创建 Spec 也不编码。" in skill_content
        assert "本地知识库契约（强制）" in skill_content
        assert "output/knowledge-cache/*-knowledge-bundle.json" in skill_content
        assert "必须真实写入项目文件" in skill_content
        assert "不能只在聊天中口头描述" in skill_content
        assert "文档确认后，Spec 与任务分别写入" in skill_content
        assert ".fundev/changes/<id>/proposal.md" in skill_content
        assert ".fundev/changes/<id>/tasks.md" in skill_content
        assert "fundev：" in skill_content
        assert ".fundev/SESSION_BRIEF.md" in skill_content
        assert "确认门/返工门" in skill_content
        assert "fundev" in manager.list_installed(target)

        removed = manager.uninstall("fundev", target)
        assert not removed.exists()

    def test_codex_builtin_skill_no_duplicate_mirrors(self, temp_project_dir: Path, monkeypatch):
        fake_home = Path.home()
        manager = SkillManager(temp_project_dir)

        result = manager.install(source="fundev", target="codex-cli", name="fundev")

        primary_skill = result.path / "SKILL.md"
        metadata_file = result.path / "agents" / "openai.yaml"
        assert primary_skill.exists()
        assert metadata_file.exists()
        # No mirrors should exist in ~/.codex/skills/
        codex_mirror = fake_home / ".codex" / "skills" / "fundev" / "SKILL.md"
        codex_legacy_mirror = fake_home / ".codex" / "skills" / LEGACY_SKILL_ALIAS / "SKILL.md"
        assert not codex_mirror.exists()
        assert not codex_legacy_mirror.exists()
        # Historical skill aliases are not installed into ~/.agents/skills/.
        agents_legacy = fake_home / ".agents" / "skills" / LEGACY_SKILL_ALIAS / "SKILL.md"
        assert not agents_legacy.exists()
        primary_content = primary_skill.read_text(encoding="utf-8")
        metadata_content = metadata_file.read_text(encoding="utf-8")
        assert "Do not answer with variants of" in primary_content
        assert "$fundev" in primary_content
        assert "interface:" in metadata_content
        assert 'display_name: "Fundev"' in metadata_content
        assert "$fundev" in metadata_content
        assert "slash skill list" in metadata_content
        assert "allow_implicit_invocation: true" in metadata_content
        assert {"fundev", "fundev-jam"} == set(manager.list_installed("codex-cli"))

        manager.uninstall("fundev", "codex-cli")
        assert not primary_skill.exists()

    def test_codex_builtin_skill_installs_jam_metadata(self, temp_project_dir: Path, monkeypatch):
        fake_home = Path.home()
        manager = SkillManager(temp_project_dir)

        manager.install(source="fundev", target="codex-cli", name="fundev")

        jam_skill = fake_home / ".agents" / "skills" / "fundev-jam" / "SKILL.md"
        metadata_file = fake_home / ".agents" / "skills" / "fundev-jam" / "agents" / "openai.yaml"
        assert jam_skill.exists()
        assert metadata_file.exists()
        jam_content = jam_skill.read_text(encoding="utf-8")
        assert "$fundev-jam" in jam_content
        assert "比赛短文档模板" in jam_content
        assert "首轮输出模板（强制）" in jam_content
        assert "`P0 主路径`" in jam_content
        assert "# 作品目标" in jam_content
        assert "官网类" in jam_content
        assert "默认技术栈：React/Vite 或 Next.js + Tailwind + Framer Motion" in jam_content
        assert (
            "默认 sprint：主循环可玩 -> 积分/胜负反馈 -> 特效/音效 -> 复玩和 polish" in jam_content
        )
        assert "题型识别提示" in jam_content
        assert "品牌、官网、落地页、活动宣传、首屏" in jam_content
        assert "时间不够时优先删功能，不要删完成度、动效记忆点和演示闭环" in jam_content
        assert "冲刺模式比赛设计系统（强制）" in jam_content
        assert "Arena Neon" in jam_content
        assert "冲刺模式执行守卫（强制）" in jam_content
        assert "12 分钟内必须跑出第一个可见" in jam_content
        assert "模块真实生效规则" in jam_content
        assert "每个保留下来的模块都必须真实启动" in jam_content
        assert "初始化失败一次后，立刻切到更轻的备选栈" in jam_content
        assert "评委视角自检" in jam_content
        metadata_content = metadata_file.read_text(encoding="utf-8")
        assert 'display_name: "Fundev JAM"' in metadata_content
        assert "$fundev-jam" in metadata_content

    def test_codex_no_compatibility_mirror_when_codex_home_set(
        self, temp_project_dir: Path, monkeypatch
    ):
        codex_home = temp_project_dir / "custom-codex-home"
        codex_home.mkdir(parents=True, exist_ok=True)
        monkeypatch.setenv("CODEX_HOME", str(codex_home))
        manager = SkillManager(temp_project_dir)

        result = manager.install(source="fundev", target="codex-cli", name="fundev")

        assert (result.path / "SKILL.md").exists()
        # No mirror should be created in CODEX_HOME since we removed codex-cli mirrors
        assert not (codex_home / "skills" / "fundev" / "SKILL.md").exists()
        assert not (codex_home / "skills" / LEGACY_SKILL_ALIAS / "SKILL.md").exists()

    def test_builtin_install_leaves_historical_aliases_untouched(
        self, temp_project_dir: Path, monkeypatch
    ):
        fake_home = Path.home()
        manager = SkillManager(temp_project_dir)

        legacy_dir = fake_home / ".agents" / "skills" / LEGACY_SKILL_ALIAS
        legacy_dir.mkdir(parents=True, exist_ok=True)
        legacy_file = legacy_dir / "SKILL.md"
        legacy_file.write_text("# user-owned historical file", encoding="utf-8")

        manager.install(source="fundev", target="codex-cli", name="fundev")

        assert legacy_file.read_text(encoding="utf-8") == "# user-owned historical file"

    @pytest.mark.parametrize("retired_entry", [LEGACY_SKILL_NAME, "fundev-seeai"])
    def test_builtin_install_rejects_retired_entries(self, temp_project_dir: Path, retired_entry):
        manager = SkillManager(temp_project_dir)

        with pytest.raises(ValueError, match="Unsupported Fundev builtin skill"):
            manager.install(source="fundev", target="codex-cli", name=retired_entry)

        legacy_path = Path.home() / ".agents" / "skills" / retired_entry
        assert not legacy_path.exists()
