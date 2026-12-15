"""Host-specific discovery and prompts for integrations using only native skill files."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NativeSkillHost:
    name: str
    category: str
    project: str
    user: str
    entry: str
    guidance: str
    docs: str
    commands: tuple[str, ...] = ()
    applications: tuple[str, ...] = ()
    sibling: str = ""

    def project_skill(self, name: str = "fundev") -> str:
        return f"{self.project}/{name}/SKILL.md"

    @property
    def jam(self) -> str:
        return self.entry.replace("fundev", "fundev-jam")

    @property
    def slash(self) -> bool:
        return self.entry.startswith("/")


NATIVE_SKILL_HOSTS = {
    "qoder-cn": NativeSkillHost(
        "Qoder CN",
        "ide",
        ".qoder/skills",
        "~/.qoder-cn/skills",
        "/fundev",
        "在 Qoder CN 的技能与指令中检查项目与用户来源，输入 /fundev。",
        "https://docs.qoder.cn/user-guide/skills",
        applications=("Qoder CN", "QoderCN"),
        sibling="qoder",
    ),
    "kimi-desktop": NativeSkillHost(
        "Kimi Code Desktop",
        "assistant",
        ".kimi-code/skills",
        "~/.kimi-code/skills",
        "fundev:",
        "在 Kimi Code 桌面会话中从技能列表选择 fundev 或 fundev-jam。",
        "https://www.kimi.com/code/docs/kimi-code-desktop/settings-and-extensions.html",
        applications=("Kimi Code",),
        sibling="kimi-code",
    ),
    "jetbrains-ai": NativeSkillHost(
        "JetBrains AI",
        "ide",
        ".agents/skills",
        "~/.agents/skills",
        "fundev:",
        "在 AI Assistant 的 Skills 设置中选择并启用对应的本地技能目录，再核对当前智能体。",
        "https://www.jetbrains.com/help/ai-assistant/agent-skills.html",
        sibling="codex",
    ),
    "junie": NativeSkillHost(
        "Junie CLI",
        "cli",
        ".junie/skills",
        "~/.junie/skills",
        "/fundev",
        "在可信项目中启动 Junie CLI，检查 /fundev 和 /fundev-jam。",
        "https://junie.jetbrains.com/docs/agent-skills.html",
        commands=("junie",),
    ),
    "minimax-code": NativeSkillHost(
        "MiniMax Code",
        "cli",
        ".minimax/skills",
        "~/.minimax/skills",
        "fundev:",
        "在 mcode 中运行 /skills fundev，核对技能来源与启用状态。",
        "https://github.com/MiniMax-AI/minimax-code",
        commands=("mcode",),
    ),
    "pi": NativeSkillHost(
        "Pi",
        "cli",
        ".pi/skills",
        "~/.pi/agent/skills",
        "/skill:fundev",
        "先核对 Pi 项目信任状态，再用 /reload 加载并检查 /skill:fundev。",
        "https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md",
        commands=("pi",),
    ),
    "warp": NativeSkillHost(
        "Warp",
        "cli",
        ".warp/skills",
        "~/.warp/skills",
        "fundev:",
        "在 Warp Agent 的 /skills 菜单核对当前项目下的 fundev 与 fundev-jam。",
        "https://docs.warp.dev/agents/capabilities/skills/",
        commands=("warp-cli", "oz"),
        applications=("Warp",),
    ),
    "copilot-app": NativeSkillHost(
        "GitHub Copilot App",
        "assistant",
        ".github/skills",
        "~/.copilot/skills",
        "fundev:",
        "在 Copilot App 的 Customize → Skills 中核对当前项目与个人技能。",
        "https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app",
        applications=("GitHub Copilot",),
        sibling="copilot-cli",
    ),
}
