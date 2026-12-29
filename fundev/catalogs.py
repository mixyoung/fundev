"""
统一维护 Fundev 的枚举目录（平台、前后端模板、领域、语言偏好等）。

该模块用于消除 CLI / Config / Web API 之间的重复定义，保证单一真源。
"""

from __future__ import annotations

import contextlib
import glob
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any, cast

from .host_adapters import get_pass_criteria, get_resume_checklist, get_runtime_checklist
from .native_skill_hosts import NATIVE_SKILL_HOSTS

# 执行模板仅覆盖既有平台；其他目标用于记录项目实际的交付形态。
PIPELINE_PLATFORM_CATALOG: list[dict[str, str]] = [
    {"id": "web", "name": "Web 应用"},
    {"id": "mobile", "name": "H5 / APP"},
    {"id": "wechat", "name": "微信小程序（MiniApp）"},
    {"id": "desktop", "name": "桌面应用"},
    {"id": "cli", "name": "命令行工具"},
]
PIPELINE_PLATFORM_IDS = tuple(item["id"] for item in PIPELINE_PLATFORM_CATALOG)
PLATFORM_CATALOG: list[dict[str, str]] = [
    *PIPELINE_PLATFORM_CATALOG,
    {"id": "h5", "name": "移动网页（H5）"},
    {"id": "app", "name": "手机应用"},
    {"id": "miniapp", "name": "其他小程序"},
    {"id": "service", "name": "服务与 API"},
    {"id": "library", "name": "程序库与开发包（SDK）"},
    {"id": "extension", "name": "插件与扩展"},
    {"id": "embedded", "name": "嵌入式设备"},
]

_PLATFORM_GUIDE = {
    "web": "通过浏览器访问，例如管理后台或在线协作网站。",
    "h5": "面向手机浏览器或内置网页。",
    "app": "安装在 Android 或 iOS 设备上。",
    "wechat": "在微信的小程序环境中运行。",
    "miniapp": "其他平台的小程序，需另行说明运行环境。",
    "desktop": "安装在 Windows、macOS 或 Linux 上。",
    "cli": "通过终端命令使用，可选择无需前端。",
    "service": "通过接口为其他应用提供服务。",
    "library": "供其他应用引用的可复用模块。",
    "extension": "在已有应用或开发工具内加载。",
    "embedded": "运行在专用硬件上的软件。",
    "mobile": "兼容已有 H5 / APP 项目，新建时可区分移动网页和手机应用。",
}


def project_platform_catalog() -> list[dict[str, str]]:
    """按目标展示使用说明，避免把项目描述误认成可执行模板。"""
    names = {row["id"]: row["name"] for row in PLATFORM_CATALOG}
    return [
        {
            "id": key,
            "name": names[key],
            "description": hint
            + ("" if key in PIPELINE_PLATFORM_IDS else "仅用于项目描述，暂无工作流模板。"),
        }
        for key, hint in _PLATFORM_GUIDE.items()
    ]


# GB/T 4754—2017 及第 1 号修改单，门类层级。空值由配置层表示不限行业。
INDUSTRY_CATALOG = [
    {"id": code, "name": name}
    for code, name in (
        ("A", "农、林、牧、渔业"),
        ("B", "采矿业"),
        ("C", "制造业"),
        ("D", "电力、热力、燃气及水生产和供应业"),
        ("E", "建筑业"),
        ("F", "批发和零售业"),
        ("G", "交通运输、仓储和邮政业"),
        ("H", "住宿和餐饮业"),
        ("I", "信息传输、软件和信息技术服务业"),
        ("J", "金融业"),
        ("K", "房地产业"),
        ("L", "租赁和商务服务业"),
        ("M", "科学研究和技术服务业"),
        ("N", "水利、环境和公共设施管理业"),
        ("O", "居民服务、修理和其他服务业"),
        ("P", "教育"),
        ("Q", "卫生和社会工作"),
        ("R", "文化、体育和娱乐业"),
        ("S", "公共管理、社会保障和社会组织"),
        ("T", "国际组织"),
    )
]
INDUSTRY_IDS = tuple(item["id"] for item in INDUSTRY_CATALOG)

PIPELINE_FRONTEND_TEMPLATE_CATALOG: list[dict[str, str]] = [
    {"id": "react", "name": "React"},
    {"id": "vue", "name": "Vue"},
    {"id": "angular", "name": "Angular"},
    {"id": "svelte", "name": "Svelte"},
    {"id": "none", "name": "无"},
]

FULL_FRONTEND_TEMPLATE_CATALOG: list[dict[str, str]] = [
    {"id": "next", "name": "Next.js"},
    {"id": "remix", "name": "Remix"},
    {"id": "react-vite", "name": "React + Vite"},
    {"id": "gatsby", "name": "Gatsby"},
    {"id": "nuxt", "name": "Nuxt"},
    {"id": "vue-vite", "name": "Vue + Vite"},
    {"id": "angular", "name": "Angular"},
    {"id": "sveltekit", "name": "SvelteKit"},
    {"id": "astro", "name": "Astro"},
    {"id": "solid", "name": "Solid"},
    {"id": "qwik", "name": "Qwik"},
    {"id": "expo", "name": "Expo"},
    {"id": "react-native", "name": "React Native"},
    {"id": "flutter", "name": "Flutter"},
    {"id": "uni-app", "name": "uni-app"},
    {"id": "taro", "name": "Taro"},
    {"id": "tauri", "name": "Tauri"},
    {"id": "electron", "name": "Electron"},
    {"id": "wails", "name": "Wails"},
    {"id": "ionic", "name": "Ionic"},
    {"id": "capacitor", "name": "Capacitor"},
    {"id": "react", "name": "React"},
    {"id": "vue", "name": "Vue"},
    {"id": "svelte", "name": "Svelte"},
    {"id": "none", "name": "无"},
]

# 只映射已知且同属一个框架的组合。其他技术保留原值，由需要模板的入口提示。
_FRONTEND_FAMILIES = {
    "next": "react",
    "remix": "react",
    "react-vite": "react",
    "gatsby": "react",
    "nuxt": "vue",
    "vue-vite": "vue",
    "sveltekit": "svelte",
}


def pipeline_frontend(frontend: str) -> str:
    return _FRONTEND_FAMILIES.get(frontend, frontend)


def _frontend_guide(key: str) -> tuple[list[str], str]:
    if key == "none":
        return [
            "cli",
            "service",
            "library",
            "embedded",
            "extension",
        ], "适合不需要可视界面的工具、程序库或接口服务。"
    if key in {"tauri", "electron", "wails"}:
        return ["desktop"], "桌面应用容器，可搭配网页界面使用。"
    if key in {"taro", "uni-app"}:
        return ["miniapp", "wechat", "h5", "app", "mobile"], "面向小程序和移动端的跨平台方案。"
    if key in {"react-native", "expo", "flutter", "ionic", "capacitor"}:
        targets = ["app", "mobile"]
        if key == "flutter":
            targets.append("desktop")
        return targets, "移动端开发方案，需核对目标系统及平台适配。"
    targets = ["web", "h5", "mobile", "extension"]
    if key in {"react", "vue", "react-vite", "vue-vite", "svelte"}:
        targets.append("desktop")
    if key.endswith("-vite"):
        return targets, "界面框架与 Vite 构建工具的组合，也可以用作桌面应用的界面。"
    return targets, "用于构建用户界面，可按项目需求选择具体工具组合。"


def init_frontend_catalog() -> list[dict[str, Any]]:
    """初始化可选项和推荐目标，不限制已有项目的选型。"""
    result = []
    for row in FULL_FRONTEND_TEMPLATE_CATALOG:
        key = row["id"]
        targets, description = _frontend_guide(key)
        if pipeline_frontend(key) not in PIPELINE_FRONTEND_TEMPLATE_IDS:
            description += "当前工作流没有对应的生成模板。"
        result.append(
            {
                "id": key,
                "name": "无需前端" if key == "none" else row["name"],
                "platforms": targets,
                "description": description,
            }
        )
    return result


BACKEND_TEMPLATE_CATALOG: list[dict[str, str]] = [
    {"id": "node", "name": "Node.js"},
    {"id": "python", "name": "Python"},
    {"id": "go", "name": "Go"},
    {"id": "java", "name": "Java"},
    {"id": "rust", "name": "Rust"},
    {"id": "php", "name": "PHP"},
    {"id": "ruby", "name": "Ruby"},
    {"id": "csharp", "name": "C# (.NET)"},
    {"id": "kotlin", "name": "Kotlin"},
    {"id": "swift", "name": "Swift"},
    {"id": "elixir", "name": "Elixir"},
    {"id": "scala", "name": "Scala"},
    {"id": "dart", "name": "Dart"},
    {"id": "none", "name": "无"},
]

DOMAIN_CATALOG: list[dict[str, str]] = [
    {"id": "", "name": "通用"},
    {"id": "fintech", "name": "金融科技"},
    {"id": "ecommerce", "name": "电子商务"},
    {"id": "medical", "name": "医疗健康"},
    {"id": "social", "name": "社交媒体"},
    {"id": "iot", "name": "物联网"},
    {"id": "education", "name": "在线教育"},
    {"id": "auth", "name": "认证安全"},
    {"id": "content", "name": "内容平台"},
    {"id": "saas", "name": "SaaS"},
    {"id": "devtools", "name": "开发工具", "description": "适合开发、调试和环境同步。"},
    {"id": "office", "name": "办公协作", "description": "适合多人办公、文档和项目协同。"},
    {"id": "game", "name": "游戏", "description": "适合互动玩法、关卡和游戏内容。"},
]

CICD_PLATFORM_CATALOG: list[dict[str, str]] = [
    {"id": "all", "name": "全部平台"},
    {"id": "github", "name": "GitHub Actions"},
    {"id": "gitlab", "name": "GitLab CI"},
    {"id": "jenkins", "name": "Jenkins"},
    {"id": "azure", "name": "Azure DevOps"},
    {"id": "bitbucket", "name": "Bitbucket Pipelines"},
]

LANGUAGE_PREFERENCE_CATALOG: list[dict[str, str]] = [
    {"id": "python", "name": "Python"},
    {"id": "typescript", "name": "TypeScript"},
    {"id": "javascript", "name": "JavaScript"},
    {"id": "go", "name": "Go"},
    {"id": "java", "name": "Java"},
    {"id": "csharp", "name": "C#"},
    {"id": "cpp", "name": "C++"},
    {"id": "c", "name": "C"},
    {"id": "rust", "name": "Rust"},
    {"id": "kotlin", "name": "Kotlin"},
    {"id": "swift", "name": "Swift"},
    {"id": "objective-c", "name": "Objective-C"},
    {"id": "php", "name": "PHP"},
    {"id": "ruby", "name": "Ruby"},
    {"id": "scala", "name": "Scala"},
    {"id": "dart", "name": "Dart"},
    {"id": "elixir", "name": "Elixir"},
    {"id": "erlang", "name": "Erlang"},
    {"id": "clojure", "name": "Clojure"},
    {"id": "haskell", "name": "Haskell"},
    {"id": "ocaml", "name": "OCaml"},
    {"id": "fsharp", "name": "F#"},
    {"id": "lua", "name": "Lua"},
    {"id": "perl", "name": "Perl"},
    {"id": "groovy", "name": "Groovy"},
    {"id": "r", "name": "R"},
    {"id": "julia", "name": "Julia"},
    {"id": "matlab", "name": "MATLAB"},
    {"id": "sql", "name": "SQL"},
    {"id": "bash", "name": "Bash"},
    {"id": "powershell", "name": "PowerShell"},
    {"id": "solidity", "name": "Solidity"},
    {"id": "zig", "name": "Zig"},
    {"id": "nim", "name": "Nim"},
    {"id": "fortran", "name": "Fortran"},
    {"id": "assembly", "name": "Assembly"},
]

PLATFORM_IDS: tuple[str, ...] = tuple(item["id"] for item in PLATFORM_CATALOG)
PIPELINE_FRONTEND_TEMPLATE_IDS: tuple[str, ...] = tuple(
    item["id"] for item in PIPELINE_FRONTEND_TEMPLATE_CATALOG
)
FULL_FRONTEND_TEMPLATE_IDS: tuple[str, ...] = tuple(
    item["id"] for item in FULL_FRONTEND_TEMPLATE_CATALOG
)
PIPELINE_BACKEND_IDS: tuple[str, ...] = tuple(item["id"] for item in BACKEND_TEMPLATE_CATALOG)
DOMAIN_IDS: tuple[str, ...] = tuple(item["id"] for item in DOMAIN_CATALOG)
CICD_PLATFORM_IDS: tuple[str, ...] = tuple(item["id"] for item in CICD_PLATFORM_CATALOG)
CICD_PLATFORM_TARGET_IDS: tuple[str, ...] = tuple(
    item for item in CICD_PLATFORM_IDS if item != "all"
)

HOST_TOOL_CATALOG: list[dict[str, str]] = [
    *({"id": key, "name": host.name} for key, host in NATIVE_SKILL_HOSTS.items()),
    {"id": "antigravity-cli", "name": "Antigravity CLI"},
    {"id": "antigravity", "name": "Antigravity"},
    {"id": "claude", "name": "Claude"},
    {"id": "claude-code", "name": "Claude Code"},
    {"id": "deepseek-harness", "name": "DeepSeek Harness（桌面版）"},
    {"id": "cline", "name": "Cline"},
    {"id": "codebuddy-cli", "name": "CodeBuddy CLI"},
    {"id": "codebuddy", "name": "CodeBuddy"},
    {"id": "codebuddy-cn", "name": "CodeBuddyCN"},
    {"id": "droid-cli", "name": "Droid CLI"},
    {"id": "codex", "name": "Codex"},
    {"id": "codex-cli", "name": "Codex CLI"},
    {"id": "copilot-cli", "name": "Copilot CLI"},
    {"id": "cursor-cli", "name": "Grok Build TUI"},
    {"id": "windsurf", "name": "Devin Desktop"},
    {"id": "gemini-cli", "name": "Gemini CLI"},
    {"id": "kimi-code", "name": "Kimi Code"},
    {"id": "kilo-code", "name": "Kilo Code"},
    {"id": "kiro-cli", "name": "Kiro CLI"},
    {"id": "opencode", "name": "OpenCode"},
    {"id": "qoder-cli", "name": "Qoder CLI"},
    {"id": "qwen-code", "name": "Qwen Code"},
    {"id": "roo-code", "name": "Roo Code"},
    {"id": "vscode-copilot", "name": "GitHub Copilot（VS Code）"},
    {"id": "cursor", "name": "Grok Build（原 Cursor）"},
    {"id": "kiro", "name": "Kiro"},
    {"id": "qoder", "name": "Qoder"},
    {"id": "trae", "name": "Trae"},
    {"id": "trae-cn", "name": "TRAE CN"},
    {"id": "trae-solo", "name": "TRAE Work"},
    {"id": "trae-solocn", "name": "Trae SOLOCN"},
    {"id": "workbuddy", "name": "WorkBuddy"},
    {"id": "zcode", "name": "ZCode"},
]

HOST_TOOL_IDS: tuple[str, ...] = tuple(item["id"] for item in HOST_TOOL_CATALOG)
HOST_TOOL_NAME_MAP: dict[str, str] = {item["id"]: item["name"] for item in HOST_TOOL_CATALOG}
HOST_TOOL_ALIASES: dict[str, list[str]] = {
    "deepseek-harness": ["dsh"],
    "claude": ["claude-app", "claude-desktop"],
    "claude-code": ["claude-cli", "claudecode"],
    "droid-cli": ["droid", "factory", "factory-droid"],
    "codebuddy-cn": ["codebuddycn"],
    "codex": ["codex-app", "codex-desktop"],
    "codex-cli": ["codexcli", "openai-codex-cli"],
    "copilot-cli": ["copilot"],
    "cursor-cli": ["cursor-agent", "grok", "grok-build-tui"],
    "gemini-cli": ["gemini"],
    "antigravity-cli": ["agy"],
    "windsurf": ["devin-desktop"],
    "cursor": ["grok-build"],
    "trae-solo": ["traesolo", "trae-work", "traework"],
    "kimi-code": ["kimi", "moonshot-kimi"],
    "kimi-desktop": ["kimi-code-desktop"],
    "minimax-code": ["mcode"],
    "qoder-cn": ["qodercn"],
    "jetbrains-ai": ["jetbrains-ai-assistant"],
    "opencode": ["open-code"],
    "qwen-code": ["qwen", "qwen-cli", "qwencli"],
    "trae-cn": ["traecn", "trae-ide-cn"],
    "trae-solocn": ["trae-solo-cn", "traecnsolo"],
    "workbuddy": ["work-buddy", "腾讯虾"],
    "zcode": ["z-code", "zcode-desktop"],
    "vscode-copilot": ["copilot-chat", "vscode"],
}

# Presentation priority is separate from runtime certification and local evidence.
FEATURED_HOSTS = (
    "deepseek-harness",
    "claude-code",
    "codex",
    "codex-cli",
    "vscode-copilot",
    "cursor",
    "opencode",
    "antigravity",
    "trae-cn",
    "qoder-cn",
    "workbuddy",
    "zcode",
)
COMMON_HOSTS = (
    "kimi-code",
    "qwen-code",
    "codebuddy",
    "kiro",
    "antigravity-cli",
    "copilot-cli",
    "windsurf",
    "droid-cli",
    "cursor-cli",
    "trae",
    "jetbrains-ai",
    "kimi-desktop",
    "codebuddy-cn",
    "codebuddy-cli",
    "kiro-cli",
    "qoder",
    "qoder-cli",
    "trae-solo",
    "junie",
)
EXPERIMENTAL_HOSTS = ("minimax-code", "pi", "warp", "copilot-app", "cline", "kilo-code")
MANUAL_HOSTS = ("claude",)
LEGACY_HOSTS = ("gemini-cli", "trae-solocn", "roo-code")
HOST_DISPLAY_GROUPS = {
    "优先展示": FEATURED_HOSTS,
    "其他常用": COMMON_HOSTS,
    "实验性": EXPERIMENTAL_HOSTS,
    "手动接入": MANUAL_HOSTS,
    "历史兼容": LEGACY_HOSTS,
}
PRIMARY_HOST_TOOL_IDS = FEATURED_HOSTS + COMMON_HOSTS + EXPERIMENTAL_HOSTS
SPECIAL_INSTALL_HOST_TOOL_IDS: tuple[str, ...] = ()
PRODUCT_HOST_TOOL_IDS = PRIMARY_HOST_TOOL_IDS + SPECIAL_INSTALL_HOST_TOOL_IDS
PUBLIC_HOST_TOOL_IDS = PRIMARY_HOST_TOOL_IDS + MANUAL_HOSTS + LEGACY_HOSTS


def public_host_counts() -> dict[str, int]:
    """Count the public matrix by host category."""
    return {
        "cli": len(CLI_HOST_TOOL_IDS),
        "ide": len(IDE_HOST_TOOL_IDS),
        "assistant": len(ASSISTANT_HOST_TOOL_IDS),
    }


CLI_HOST_TOOL_IDS: tuple[str, ...] = (
    *(key for key, host in NATIVE_SKILL_HOSTS.items() if host.category == "cli"),
    "claude-code",
    "codebuddy-cli",
    "droid-cli",
    "codex-cli",
    "copilot-cli",
    "cursor-cli",
    "gemini-cli",
    "antigravity-cli",
    "kimi-code",
    "kiro-cli",
    "opencode",
    "qoder-cli",
    "qwen-code",
)
IDE_HOST_TOOL_IDS: tuple[str, ...] = (
    *(key for key, host in NATIVE_SKILL_HOSTS.items() if host.category == "ide"),
    "antigravity",
    "cline",
    "codebuddy",
    "codebuddy-cn",
    "cursor",
    "kiro",
    "kilo-code",
    "qoder",
    "roo-code",
    "trae",
    "trae-cn",
    "vscode-copilot",
    "windsurf",
)
ASSISTANT_HOST_TOOL_IDS: tuple[str, ...] = (
    *(key for key, host in NATIVE_SKILL_HOSTS.items() if host.category == "assistant"),
    "deepseek-harness",
    "claude",
    "codex",
    "trae-solo",
    "trae-solocn",
    "workbuddy",
    "zcode",
)

PRIMARY_CLI_HOST_TOOL_IDS = tuple(h for h in PRIMARY_HOST_TOOL_IDS if h in CLI_HOST_TOOL_IDS)
PRIMARY_IDE_HOST_TOOL_IDS = tuple(h for h in PRIMARY_HOST_TOOL_IDS if h in IDE_HOST_TOOL_IDS)
DESKTOP_ASSISTANT_HOST_TOOL_IDS = tuple(
    h for h in PRIMARY_HOST_TOOL_IDS if h in ASSISTANT_HOST_TOOL_IDS
)

HOST_TOOL_CATEGORY_MAP: dict[str, str] = {}
for _host_id in HOST_TOOL_IDS:
    if _host_id in CLI_HOST_TOOL_IDS:
        HOST_TOOL_CATEGORY_MAP[_host_id] = "cli"
    elif _host_id in ASSISTANT_HOST_TOOL_IDS:
        HOST_TOOL_CATEGORY_MAP[_host_id] = "assistant"
    else:
        HOST_TOOL_CATEGORY_MAP[_host_id] = "ide"

HOST_RUNTIME_VALIDATION_OVERRIDES: dict[str, dict[str, list[str]]] = {
    "antigravity": {
        "runtime_checklist": [
            "确认当前 Antigravity Prompt / Agent Chat 绑定的是目标项目，而不是其他工作区。",
            "确认 `GEMINI.md`、`.gemini/commands/fundev.toml` 与当前推荐 `.agent/workflows/fundev.md` 已在新会话里一起生效。",
            "确认触发后直接进入 Fundev 流水线，而不是退回普通 Gemini 对话。",
        ],
        "pass_criteria": [
            "Antigravity 在新聊天里真实读取了 GEMINI 上下文、custom commands 与当前推荐 workflow。",
        ],
        "resume_checklist": [
            "Antigravity 恢复时要确认重新打开的 Prompt / Agent Chat 已重新加载 GEMINI 上下文、custom commands 与当前推荐 workflow。",
        ],
    },
    "droid-cli": {
        "runtime_checklist": [
            "确认当前 Droid CLI 会话就在目标项目目录中，并且项目根 `AGENTS.md` 已被当前会话读取。",
            "确认 `.factory/rules/`、`.factory/commands/` 与 `.factory/skills/` 已存在并在当前会话中可见。",
            "确认 `/fundev` 或 `/fundev-jam` 能在当前 Droid 会话中直接触发，而不是退回普通聊天。",
            '若使用续跑，确认 `droid exec --session-id <id> "continue with next steps"` 能继续当前 session。',
        ],
        "pass_criteria": [
            "Droid CLI 在当前项目会话中真实读取 `AGENTS.md + .factory/rules + .factory/commands + .factory/skills`，并稳定进入 Fundev 流程。",
            "Droid CLI 的 JAM 入口在同一 session 中仍保留比赛快链路和恢复能力。",
        ],
        "resume_checklist": [
            "Droid CLI 恢复时优先确认当前 session 仍绑定目标项目，并在需要时使用 `droid exec --session-id <id>` 继续。",
        ],
    },
    "claude-code": {
        "runtime_checklist": [
            "确认当前 Claude Code 会话就在目标项目目录中，不是在其他工作区触发。",
            "确认项目根 `CLAUDE.md`、兼容 `.claude/CLAUDE.md`、项目级 `.claude/skills/fundev/` 与用户级 `~/.claude/skills/` 已被当前会话重新加载。",
            "确认 `/fundev` 直接进入 Fundev，而不是普通聊天或旁路兼容命令面。",
            "确认改文档、补充、继续修改等自然语言仍留在当前 Fundev 流程内。",
            "冲刺模式验收时，确认 `/fundev-jam` 会进入 30 分钟比赛链路，并在 12 分钟内先跑出第一个可见、可点击、可截图的界面。",
            "确认 JAM 若初始化失败一次，会立刻切轻量回退栈，而不是继续死磕重配置方案。",
            "若 execution_mode 为 plan-execute，确认 .fundev/plans/ 目录可写且 PlanExecutor 已初始化。",
            "若 codex_review_enabled 为 true，确认 codex CLI 可用（运行 which codex 验证）且 Overseer 已启用。",
        ],
        "pass_criteria": [
            "Claude Code 在 `CLAUDE.md + skills` 主模型下进入并保持同一条 Fundev 流程，兼容 commands/agents 与可选 plugin enhancement 不会造成分叉。",
            "Claude Code 的 JAM 入口会保住比赛主路径：先跑出可演示界面，再补 wow 点，初始化失败会主动降级回退栈。",
            "Plan-Execute 模式下，每个阶段执行前有对应的 execution plan 文件。Overseer 审查报告在 .fundev/overseer/ 中持续更新。",
        ],
        "resume_checklist": [
            "Claude Code 恢复时不能绕过当前确认门或返工门，并要确认重新打开的会话再次读取了 `CLAUDE.md + skills`。",
            "若当前是 JAM 冲刺模式，恢复后仍应保持当前回退栈与演示主路径，不要重新做重初始化方案。",
        ],
    },
    "cline": {
        "runtime_checklist": [
            "确认当前 Cline 聊天面板绑定的是目标工作区，而不是其他 VS Code 工作区。",
            "确认 `.clinerules/` 与项目级 `.cline/skills/` 已在当前工作区重新加载。",
            "确认使用 `fundev:` 继续补充或返工时，Cline 不会退回普通对话。",
        ],
        "pass_criteria": [
            "Cline 在目标工作区真实读取了 `.clinerules/` 与 `.cline/skills/`。",
        ],
        "resume_checklist": [
            "Cline 恢复时要确认聊天仍绑定目标工作区，并重新读取 `.clinerules/`。",
        ],
    },
    "codebuddy-cli": {
        "runtime_checklist": [
            "确认当前 CodeBuddy CLI 会话就在目标项目目录中，再触发 `/fundev`。",
            "确认项目级 `.codebuddy/commands/`、`.codebuddy/skills/` 与兼容 `AGENTS.md` 都被当前会话加载。",
            "确认文档返工与确认门阶段仍然保持在 Fundev 流程内。",
            "冲刺模式验收时，确认 `/fundev-jam` 或 `fundev-jam:` 会进入半小时时间盒，而不是回到标准长链路。",
            "确认冲刺模式会按 P0/P1/P2 控制范围，优先保住主演示路径，再补 wow 点。",
        ],
        "pass_criteria": [
            "CodeBuddy CLI 真实读取了项目级 commands、skills 与兼容规则面。",
            "CodeBuddy CLI 的 JAM 入口会进入 compact docs + compact spec + full-stack sprint 的比赛合同。",
        ],
        "resume_checklist": [
            "CodeBuddy CLI 恢复时要确认仍在目标项目目录，并重新加载 `.codebuddy/commands/` 与 skills。",
            "若正在 JAM 冲刺模式中恢复，确认继续语句仍回到当前比赛合同，而不是重新开题。",
        ],
    },
    "codebuddy": {
        "runtime_checklist": [
            "确认当前 CodeBuddy Agent Chat 绑定的是目标项目，而不是其他工作区。",
            "确认 `.codebuddy/commands/`、`.codebuddy/agents/` 与 `.codebuddy/skills/` 已在当前会话真实生效。",
            "确认用户继续说“改一下 / 补充 / 继续改”时，CodeBuddy 仍然停留在当前确认门内。",
            "冲刺模式验收时，确认 `/fundev-jam` 或 `fundev-jam:` 进入的是 30 分钟比赛链路，而不是标准 preview gate 流程。",
            "确认冲刺模式下固定同一个 Agent Chat 仍能持续沿用当前上下文，不因子会话切换而丢失范围控制。",
        ],
        "pass_criteria": [
            "CodeBuddy 在目标工作区真实读取了 commands、agents 与 skills。",
            "CodeBuddy 的 JAM 入口会保留 compact 文档确认门，并在 Spec 后直接进入一体化快速开发。",
        ],
        "resume_checklist": [
            "CodeBuddy 恢复时要确认 Agent Chat 仍在目标项目，并继续当前确认门而不是重新开题。",
            "若当前是 JAM 冲刺模式，恢复后仍应保持在同一个比赛冲刺会话里，而不是切回标准模式。",
        ],
    },
    "codex-cli": {
        "runtime_checklist": [
            "确认接入完成后已经彻底重开 codex，新会话会重新加载 AGENTS.md 与官方 Skills。",
            "确认项目根 `AGENTS.md`、项目级 `.agents/skills/fundev/` 与官方用户级 Skills 一起生效；只有显式启用 `--with-user-surfaces` 时才再检查 `CODEX_HOME/AGENTS.md`（默认 `~/.codex/AGENTS.md`）。",
            "确认 repo plugin enhancement 已落地：`.agents/plugins/marketplace.json` 与 `plugins/fundev-codex/.codex-plugin/plugin.json` 存在，并且 Codex App/Desktop 能看到本地 plugin 面。",
            "确认 Codex CLI 当前终端就在目标项目目录里，并优先使用 `$fundev` 显式调用 Skill。",
            "确认 Codex App/Desktop 若在 `/` 列表里出现 `fundev`，它被当作已启用 Skill 入口，而不是项目自定义 slash 文件。",
            "确认 `fundev:` 仍可作为 AGENTS 驱动的自然语言回退入口，但不是 Codex 官方主触发面。",
            "冲刺模式验收时，确认 `$fundev-jam`、App/Desktop 的 `/fundev-jam` 或 `fundev-jam:` 会进入 30 分钟比赛链路，并在 12 分钟内先跑出第一个可见、可点击、可截图的界面。",
            "确认 JAM 若初始化失败一次，会立刻切轻量回退栈，而不是继续死磕重配置方案。",
            "确认会话没有先解释 skill 或退回普通聊天，而是直接进入 Fundev 流程。",
            "若被用于 Claude-Codex 混合模式审查，确认 codex --quiet --prompt 可正常执行。",
        ],
        "pass_criteria": [
            "重开 codex 后的新会话确实加载了项目 AGENTS.md、项目级 `.agents/skills/fundev/` 与官方 Skills，并识别 repo plugin enhancement；若显式启用了 `--with-user-surfaces`，则额外确认全局 AGENTS 已生效。",
            "无论使用 Codex App/Desktop 的 `/fundev` Skill 入口、CLI 的 `$fundev`，还是 `fundev:` 回退入口，都会进入同一条 Fundev 流程。",
            "Codex 的 JAM 模式会优先保住比赛主路径：先跑出可演示界面，再补 wow 点，初始化失败会主动降级到更轻的回退栈。",
        ],
        "resume_checklist": [
            "Codex 必须在新会话里恢复，不能复用接入前的旧会话；若 App/Desktop 没看到本地 plugin 面，先确认 repo marketplace 已被当前项目加载。",
            "恢复时优先沿用当前会话表面：App/Desktop 继续从 `/` 列表选 `fundev`，CLI 继续用 `$fundev`；如果当前是在自然语言上下文中恢复，也要保持同一条 Fundev 流程。",
            "若当前是 JAM 冲刺模式，恢复后仍应保持当前回退栈与演示主路径，不要重新做重初始化方案。",
        ],
    },
    "copilot-cli": {
        "runtime_checklist": [
            "确认当前 Copilot CLI 会话就在目标项目目录，并已读取 `.github/copilot-instructions.md`。",
            "确认项目级 `.github/skills/` 与用户级 `~/.copilot/skills/` 已一起生效。",
            "确认使用 `fundev:` 继续返工或确认时，Copilot CLI 不会退回普通聊天。",
        ],
        "pass_criteria": [
            "Copilot CLI 真实读取了 copilot-instructions 与 skills，并保持当前流程连续。",
        ],
        "resume_checklist": [
            "Copilot CLI 恢复时要确认新会话再次读取 `.github/copilot-instructions.md`。",
        ],
    },
    "cursor-cli": {
        "runtime_checklist": [
            "确认当前 Grok Build TUI 终端就在目标项目目录，并已读取项目根 `AGENTS.md` / `CLAUDE.md` 与 `.cursor/rules/`。",
            "如果命令列表未刷新，先重开一次 Grok Build TUI 会话再验收。",
            "确认规则来自当前项目而不是其他工作区残留上下文。",
        ],
        "pass_criteria": [
            "Grok Build TUI 使用的是当前项目规则，而不是错误目录或旧会话上下文。",
        ],
        "resume_checklist": [
            "Grok Build TUI 恢复时要确认当前终端目录仍是目标项目。",
        ],
    },
    "cursor": {
        "runtime_checklist": [
            "确认在正确项目工作区的 Agent Chat 中触发，而不是错误工作区。",
            "确认 `/fundev` 后读取的是当前工作区规则，而不是旧会话上下文。",
            "确认用户持续修改 UI / 文档时仍然留在 Fundev 流程中。",
        ],
        "pass_criteria": [
            "Grok Build Agent Chat 绑定到正确工作区，并在返工阶段保持流程连续性。",
        ],
        "resume_checklist": [
            "Grok Build Agent Chat 恢复时要确认仍在正确工作区。",
        ],
    },
    "gemini-cli": {
        "runtime_checklist": [
            "确认当前 Gemini CLI 会话就在目标项目目录，并已读取 `GEMINI.md`。",
            "确认 `/fundev` 后先做 research，而不是直接编码。",
            "确认重开会话后仍能根据当前仓库上下文继续现有 Fundev 流程。",
        ],
        "pass_criteria": [
            "Gemini CLI 真实读取了 `GEMINI.md`，并按 slash 流程执行而非普通聊天。",
        ],
        "resume_checklist": [
            "Gemini CLI 恢复时要确认新会话再次读取了 `GEMINI.md`。",
        ],
    },
    "kiro-cli": {
        "runtime_checklist": [
            "确认当前 Kiro CLI 会话就在目标项目目录，并已重新加载 `AGENTS.md`、`.kiro/steering/` 与 `.kiro/skills/`。",
            "确认使用 `/fundev` 触发时，Kiro CLI 按 steering 流程执行而不是普通聊天。",
            "确认文档返工、确认门与继续修改都还能留在当前流程内。",
        ],
        "pass_criteria": [
            "Kiro CLI 在新会话里真实读取了 AGENTS.md、steering 与 skills，并保持流程连续。",
        ],
        "resume_checklist": [
            "Kiro CLI 恢复时要确认新会话再次加载 AGENTS.md、`.kiro/steering/` 与 skills。",
        ],
    },
    "kiro": {
        "runtime_checklist": [
            "确认当前 Kiro IDE Agent Chat 打开的就是目标项目，而不是其他工作区。",
            "确认 `AGENTS.md`、`.kiro/steering/` 与 `.kiro/skills/` 已在新的 Agent Chat 里生效。",
            "确认用户在确认门里补充和修改时，Kiro IDE 仍然留在 Fundev 流程内。",
        ],
        "pass_criteria": [
            "Kiro IDE 在目标工作区真实读取了 AGENTS.md、steering 与 skills。",
        ],
        "resume_checklist": [
            "Kiro IDE 恢复时要确认重新打开的 Agent Chat 仍加载当前项目的 AGENTS.md、steering 与 skills。",
        ],
    },
    "kilo-code": {
        "runtime_checklist": [
            "确认当前 Kilo Code 聊天面板绑定的是目标工作区，并已重新加载 `.kilocode/rules/`。",
            "确认使用 `fundev:` 继续返工或确认时，Kilo Code 不会退回普通对话。",
            "确认当前工作区里的规则比旧聊天残留上下文优先。",
        ],
        "pass_criteria": [
            "Kilo Code 在目标工作区真实读取了 `.kilocode/rules/` 并保持流程连续。",
        ],
        "resume_checklist": [
            "Kilo Code 恢复时要确认聊天仍在目标工作区，并重新读取 `.kilocode/rules/`。",
        ],
    },
    "opencode": {
        "runtime_checklist": [
            "确认当前 OpenCode 会话就是目标项目目录，并使用 `/fundev` 进入。",
            "如果命令列表没刷新，重开一次当前 OpenCode 会话后再验收。",
            "确认项目级 AGENTS.md、commands、skills 都被当前会话真实加载。",
        ],
        "pass_criteria": [
            "项目级 AGENTS.md、commands、skills 被当前 OpenCode 会话真实读取。",
        ],
        "resume_checklist": [
            "OpenCode 必须在当前项目会话里恢复，不允许切到普通聊天上下文。",
        ],
    },
    "qoder-cli": {
        "runtime_checklist": [
            "确认当前 Qoder CLI 会话就在目标项目目录，并且 `/fundev` 命令已经刷新可见。",
            "确认 `.qoder/rules/`、`.qoder/commands/` 与 `.qoder/skills/` 都被当前会话加载。",
            "确认文档返工和确认门阶段不会退回普通聊天。",
        ],
        "pass_criteria": [
            "Qoder CLI 真实读取了 rules、commands 与 skills，并保持流程连续。",
        ],
        "resume_checklist": [
            "Qoder CLI 恢复时要确认新会话再次加载 `.qoder/rules/`、commands 与 skills。",
        ],
    },
    "qoder": {
        "runtime_checklist": [
            "确认当前 Qoder IDE Agent Chat 绑定的是目标项目，而不是其他工作区。",
            "确认 `.qoder/rules/`、`.qoder/commands/` 与 `.qoder/skills/` 在当前 IDE 会话里真实生效。",
            "确认用户持续修改文档或 UI 时，Qoder IDE 仍然留在当前 Fundev 流程内。",
        ],
        "pass_criteria": [
            "Qoder IDE 在目标工作区真实读取了 rules、commands 与 skills。",
        ],
        "resume_checklist": [
            "Qoder IDE 恢复时要确认 Agent Chat 仍在目标项目，并继续当前确认门。",
        ],
    },
    "roo-code": {
        "runtime_checklist": [
            "确认当前 Roo Code 聊天位于目标项目工作区，并且 `/fundev` 命令已刷新可用。",
            "确认 `.roo/rules/` 与 `.roo/commands/` 已在当前聊天真实加载。",
            "确认返工与确认阶段继续使用 Roo Code 当前工作区规则，而不是普通聊天。",
        ],
        "pass_criteria": [
            "Roo Code 在目标工作区真实读取了 `.roo/rules/` 与 `.roo/commands/`。",
        ],
        "resume_checklist": [
            "Roo Code 恢复时要确认聊天仍位于目标工作区，并重新加载 `.roo/` 规则与命令。",
        ],
    },
    "trae": {
        "runtime_checklist": [
            "确认当前 Trae Agent Chat 绑定的是目标项目工作区，而不是其他项目。",
            "确认 `.trae/project_rules.md` 或兼容 `.trae/rules.md` 已在当前聊天里真实加载。",
            "确认使用 `fundev:` 继续补充、返工或确认时，Trae 不会退回普通对话。",
        ],
        "pass_criteria": [
            "Trae 在目标工作区真实读取了项目规则，并在返工阶段保持流程连续。",
        ],
        "resume_checklist": [
            "Trae 恢复时要确认新聊天仍绑定目标项目，并重新读取 `.trae/project_rules.md`。",
        ],
    },
    "vscode-copilot": {
        "runtime_checklist": [
            "确认当前 VS Code Copilot Chat 绑定的是目标项目工作区，而不是其他工作区。",
            "确认 `.github/copilot-instructions.md` 已被当前聊天真实加载。",
            "确认继续说“改一下 / 补充 / 确认”时，Copilot Chat 仍然留在当前 Fundev 流程内。",
        ],
        "pass_criteria": [
            "VS Code Copilot 在目标工作区真实读取了 copilot-instructions，并保持流程连续。",
        ],
        "resume_checklist": [
            "VS Code Copilot 恢复时要确认聊天仍在目标工作区，并重新读取 `.github/copilot-instructions.md`。",
        ],
    },
    "windsurf": {
        "runtime_checklist": [
            "确认当前 Windsurf Agent Chat / Workflow 入口绑定的是目标项目工作区。",
            "确认 `AGENTS.md`、`.windsurf/rules/`、`.windsurf/workflows/` 与 `.windsurf/skills/` 已在当前会话真实加载。",
            "确认通过 workflow 或 `/fundev` 返工时，Windsurf 仍然留在当前流程内。",
        ],
        "pass_criteria": [
            "Windsurf 在目标工作区真实读取了 AGENTS、rules、workflows 与 skills。",
        ],
        "resume_checklist": [
            "Windsurf 恢复时要确认 Agent Chat / Workflow 已重新加载当前项目的 AGENTS、rules、workflow 与 skills。",
        ],
    },
}


def host_runtime_validation_overrides(target: str) -> dict[str, list[str]]:
    adapter_runtime_checklist = list(get_runtime_checklist(target))
    adapter_pass_criteria = list(get_pass_criteria(target))
    adapter_resume_checklist = list(get_resume_checklist(target))
    if adapter_runtime_checklist or adapter_pass_criteria or adapter_resume_checklist:
        return {
            "runtime_checklist": adapter_runtime_checklist,
            "pass_criteria": adapter_pass_criteria,
            "resume_checklist": adapter_resume_checklist,
        }
    return HOST_RUNTIME_VALIDATION_OVERRIDES.get(target, {})


HOST_COMMAND_CANDIDATES: dict[str, list[str]] = {
    **{key: list(host.commands) for key, host in NATIVE_SKILL_HOSTS.items() if host.commands},
    "deepseek-harness": ["dsh"],
    "antigravity": ["antigravity"],
    "antigravity-cli": ["agy"],
    "claude-code": ["claude", "claude-code"],
    "cline": ["cline"],
    "codebuddy-cli": ["codebuddy", "codebuddy-cli"],
    "codebuddy-cn": ["codebuddy-cn"],
    "droid-cli": ["droid", "factory-droid"],
    "codex-cli": ["codex"],
    "copilot-cli": ["copilot", "copilot-cli"],
    "cursor-cli": ["grok", "cursor-agent", "cursor-cli"],
    "windsurf": ["devin-desktop", "windsurf"],
    "gemini-cli": ["gemini", "gemini-cli"],
    "kimi-code": ["kimi", "kimi-code"],
    "kilo-code": ["kilo-code"],
    "kiro-cli": ["kiro"],
    "opencode": ["opencode"],
    "qoder-cli": ["qoder", "qodercli", "qoder-cli", "qodercli-cn"],
    "qwen-code": ["qwen", "qwen-code"],
    "roo-code": ["roo", "roo-code"],
    "trae": ["trae"],
    "trae-cn": ["trae-cn", "traecn"],
    "trae-solo": ["traework", "trae-work", "trae-solo", "traesolo"],
    "trae-solocn": ["trae-solocn", "traecnsolo"],
    "workbuddy": ["workbuddy"],
    "zcode": ["zcode"],
}

HOST_PATH_PATTERNS: dict[str, list[str]] = {
    **{
        key: [
            pattern
            for app in host.applications
            for pattern in (
                f"%LOCALAPPDATA%/Programs/{app}/{app}.exe",
                f"%PROGRAMFILES%/{app}/{app}.exe",
                f"/Applications/{app}.app",
                f"~/Applications/{app}.app",
            )
        ]
        for key, host in NATIVE_SKILL_HOSTS.items()
        if host.applications
    },
    "jetbrains-ai": [
        "%APPDATA%/JetBrains/*/plugins/llm/lib/*.jar",
        "~/.local/share/JetBrains/*/plugins/llm/lib/*.jar",
        "~/Library/Application Support/JetBrains/*/plugins/llm/lib/*.jar",
    ],
    "cline": ["~/.vscode/extensions/saoudrizwan.claude-dev-*/package.json"],
    "kilo-code": ["~/.vscode/extensions/kilocode.kilo-code-*/package.json"],
    "deepseek-harness": [
        "%LOCALAPPDATA%/Programs/DeepSeek Harness/DeepSeek Harness.exe",
        "%PROGRAMFILES%/DeepSeek Harness/DeepSeek Harness.exe",
    ],
    "antigravity": [
        "~/Applications/Antigravity.app",
        "/Applications/Antigravity.app",
        "%LOCALAPPDATA%/Programs/Google/Antigravity/Antigravity.exe",
        "%PROGRAMFILES%/Google/Antigravity/Antigravity.exe",
        "%PROGRAMFILES(X86)%/Google/Antigravity/Antigravity.exe",
        "%LOCALAPPDATA%/Programs/Antigravity/Antigravity.exe",
        "%PROGRAMFILES%/Antigravity/Antigravity.exe",
        "%PROGRAMFILES(X86)%/Antigravity/Antigravity.exe",
    ],
    "claude": [
        "~/Applications/Claude.app",
        "/Applications/Claude.app",
        "%LOCALAPPDATA%/Programs/Claude/Claude.exe",
        "%PROGRAMFILES%/Claude/Claude.exe",
        "%PROGRAMFILES(X86)%/Claude/Claude.exe",
    ],
    "codebuddy": [
        "~/Applications/CodeBuddy.app",
        "/Applications/CodeBuddy.app",
        "%LOCALAPPDATA%/Programs/CodeBuddy/CodeBuddy.exe",
        "%PROGRAMFILES%/CodeBuddy/CodeBuddy.exe",
        "%PROGRAMFILES(X86)%/CodeBuddy/CodeBuddy.exe",
    ],
    "codebuddy-cn": [
        "~/Applications/CodeBuddyCN.app",
        "/Applications/CodeBuddyCN.app",
        "%LOCALAPPDATA%/Programs/CodeBuddyCN/CodeBuddyCN.exe",
        "%PROGRAMFILES%/CodeBuddyCN/CodeBuddyCN.exe",
        "%PROGRAMFILES(X86)%/CodeBuddyCN/CodeBuddyCN.exe",
    ],
    "codex": [
        "~/Applications/Codex.app",
        "/Applications/Codex.app",
        "~/Applications/OpenAI Codex.app",
        "/Applications/OpenAI Codex.app",
        "%LOCALAPPDATA%/Programs/Codex/Codex.exe",
        "%PROGRAMFILES%/Codex/Codex.exe",
        "%PROGRAMFILES(X86)%/Codex/Codex.exe",
        "%LOCALAPPDATA%/Programs/OpenAI Codex/Codex.exe",
        "%PROGRAMFILES%/OpenAI Codex/Codex.exe",
        "%PROGRAMFILES(X86)%/OpenAI Codex/Codex.exe",
    ],
    "cursor": [
        "%LOCALAPPDATA%/Programs/Grok Build/Grok Build.exe",
        "%PROGRAMFILES%/Grok Build/Grok Build.exe",
        "/Applications/Grok Build.app",
        "~/Applications/Cursor.app",
        "/Applications/Cursor.app",
        "%LOCALAPPDATA%/Programs/Cursor/Cursor.exe",
        "%PROGRAMFILES%/Cursor/Cursor.exe",
        "%PROGRAMFILES(X86)%/Cursor/Cursor.exe",
    ],
    "kiro": [
        "~/Applications/Kiro.app",
        "/Applications/Kiro.app",
        "%LOCALAPPDATA%/Programs/Kiro/Kiro.exe",
        "%PROGRAMFILES%/Kiro/Kiro.exe",
        "%PROGRAMFILES(X86)%/Kiro/Kiro.exe",
    ],
    "windsurf": [
        "%LOCALAPPDATA%/Programs/Devin Desktop/Devin Desktop.exe",
        "%PROGRAMFILES%/Devin Desktop/Devin Desktop.exe",
        "/Applications/Devin Desktop.app",
        "~/Applications/Windsurf.app",
        "/Applications/Windsurf.app",
        "%LOCALAPPDATA%/Programs/Windsurf/Windsurf.exe",
        "%PROGRAMFILES%/Windsurf/Windsurf.exe",
        "%PROGRAMFILES(X86)%/Windsurf/Windsurf.exe",
    ],
    "qoder": [
        "~/Applications/Qoder.app",
        "/Applications/Qoder.app",
        "%LOCALAPPDATA%/Programs/Qoder/Qoder.exe",
        "%PROGRAMFILES%/Qoder/Qoder.exe",
        "%PROGRAMFILES(X86)%/Qoder/Qoder.exe",
    ],
    "trae": [
        "~/Applications/Trae.app",
        "/Applications/Trae.app",
        "%LOCALAPPDATA%/Programs/Trae/Trae.exe",
        "%PROGRAMFILES%/Trae/Trae.exe",
        "%PROGRAMFILES(X86)%/Trae/Trae.exe",
    ],
    "trae-cn": [
        "~/Applications/TraeCN.app",
        "/Applications/TraeCN.app",
        "%LOCALAPPDATA%/Programs/TraeCN/TraeCN.exe",
        "%PROGRAMFILES%/TraeCN/TraeCN.exe",
        "%PROGRAMFILES(X86)%/TraeCN/TraeCN.exe",
    ],
    "zcode": [
        "~/Applications/ZCode.app",
        "/Applications/ZCode.app",
        "%LOCALAPPDATA%/Programs/ZCode/ZCode.exe",
        "%PROGRAMFILES%/ZCode/ZCode.exe",
    ],
    "trae-solo": [
        "%LOCALAPPDATA%/Programs/TraeWork/TraeWork.exe",
        "%PROGRAMFILES%/TraeWork/TraeWork.exe",
        "/Applications/TraeWork.app",
    ],
    "vscode-copilot": [
        "~/.vscode/extensions/github.copilot-chat-*/package.json",
        "~/.vscode/extensions/github.copilot-*/package.json",
        "~/.vscode-insiders/extensions/github.copilot-chat-*/package.json",
    ],
    "workbuddy": [
        "~/Applications/WorkBuddy.app",
        "/Applications/WorkBuddy.app",
        "%LOCALAPPDATA%/Programs/WorkBuddy/WorkBuddy.exe",
        "%PROGRAMFILES%/WorkBuddy/WorkBuddy.exe",
        "%PROGRAMFILES(X86)%/WorkBuddy/WorkBuddy.exe",
    ],
}


def _expand_host_pattern(pattern: str) -> str:
    expanded = pattern
    windows_aliases = {
        "%LOCALAPPDATA%": os.environ.get("LOCALAPPDATA", ""),
        "%APPDATA%": os.environ.get("APPDATA", ""),
        "%PROGRAMFILES%": os.environ.get("PROGRAMFILES", ""),
        "%PROGRAMFILES(X86)%": os.environ.get("PROGRAMFILES(X86)", ""),
        "%USERPROFILE%": os.environ.get("USERPROFILE", str(Path.home())),
    }
    for key, value in windows_aliases.items():
        if key in expanded:
            expanded = expanded.replace(key, value)
    return os.path.expanduser(os.path.expandvars(expanded))


def host_path_candidates(host_id: str) -> list[str]:
    seen: set[str] = set()
    candidates: list[str] = []
    for pattern in HOST_PATH_PATTERNS.get(host_id, []):
        expanded = _expand_host_pattern(pattern)
        if not expanded or expanded in seen:
            continue
        seen.add(expanded)
        candidates.append(expanded)
    return candidates


def _host_path_override_env_keys(host_id: str) -> list[str]:
    normalized = host_id.upper().replace("-", "_")
    return [
        f"FUNDEV_HOST_PATH_{normalized}",
        f"FUNDEV_HOST_LOCATION_{normalized}",
    ]


def _split_override_paths(raw: str) -> list[str]:
    if not raw.strip():
        return []
    normalized = raw.replace("\r\n", "\n").replace("\r", "\n")
    chunks: list[str] = []
    for line in normalized.split("\n"):
        line = line.strip()
        if not line:
            continue
        if os.pathsep in line:
            chunks.extend(item.strip() for item in line.split(os.pathsep) if item.strip())
        else:
            chunks.append(line)
    return chunks


def host_override_path_candidates(host_id: str) -> list[str]:
    seen: set[str] = set()
    candidates: list[str] = []
    for key in _host_path_override_env_keys(host_id):
        for item in _split_override_paths(os.environ.get(key, "")):
            expanded = _expand_host_pattern(item)
            if not expanded or expanded in seen:
                continue
            seen.add(expanded)
            candidates.append(expanded)
    return candidates


def _host_windows_probe_names(host_id: str) -> list[str]:
    names: set[str] = set()
    for command in HOST_COMMAND_CANDIDATES.get(host_id, []):
        cmd = command.strip()
        if not cmd:
            continue
        names.add(cmd)
        names.add(f"{cmd}.exe")
        names.add(f"{cmd}.cmd")
    for pattern in HOST_PATH_PATTERNS.get(host_id, []):
        if "*" in pattern:
            continue
        base = Path(_expand_host_pattern(pattern)).name.strip()
        if base:
            names.add(base)
    return sorted(item for item in names if item)


def _normalize_windows_launch_target(value: str) -> str:
    cleaned = str(value).strip().strip('"')
    if not cleaned:
        return ""
    lowered = cleaned.lower()
    for suffix in (".exe", ".cmd", ".bat", ".ps1", ".app"):
        index = lowered.find(suffix)
        if index != -1:
            return cleaned[: index + len(suffix)]
    return cleaned.split(" ", 1)[0]


def _windows_registry_path_candidates(host_id: str) -> list[str]:
    with contextlib.suppress(ImportError):
        import winreg as _winreg  # type: ignore[import-not-found]

        winreg = cast(Any, _winreg)

        seen: set[str] = set()
        candidates: list[str] = []
        for probe_name in _host_windows_probe_names(host_id):
            subkey = rf"Software\Microsoft\Windows\CurrentVersion\App Paths\{probe_name}"
            for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                with contextlib.suppress(FileNotFoundError, OSError):
                    key = winreg.OpenKey(hive, subkey)
                    try:
                        for value_name in (None, ""):
                            with contextlib.suppress(FileNotFoundError, OSError, TypeError):
                                raw_value, _ = winreg.QueryValueEx(key, value_name)
                                candidate = _normalize_windows_launch_target(raw_value)
                                if candidate and candidate not in seen:
                                    seen.add(candidate)
                                    candidates.append(candidate)
                        with contextlib.suppress(FileNotFoundError, OSError):
                            raw_path, _ = winreg.QueryValueEx(key, "Path")
                            folder = _normalize_windows_launch_target(raw_path)
                            if folder:
                                joined = str(Path(folder) / probe_name)
                                if joined not in seen:
                                    seen.add(joined)
                                    candidates.append(joined)
                    finally:
                        winreg.CloseKey(key)
        return candidates
    return []


def _windows_package_manager_candidates(host_id: str) -> list[str]:
    base_patterns = [
        "%LOCALAPPDATA%/Microsoft/WinGet/Links",
        "%LOCALAPPDATA%/Microsoft/WindowsApps",
        "%USERPROFILE%/scoop/shims",
        "%PROGRAMDATA%/chocolatey/bin",
        "%APPDATA%/npm",
    ]
    seen: set[str] = set()
    candidates: list[str] = []
    for base_pattern in base_patterns:
        base = _expand_host_pattern(base_pattern)
        if not base:
            continue
        for probe_name in _host_windows_probe_names(host_id):
            candidate = str(Path(base) / probe_name)
            if candidate in seen:
                continue
            seen.add(candidate)
            candidates.append(candidate)
    return candidates


def _bundled_copilot(code: Path) -> Path | None:
    """A registered editor alone does not establish Copilot availability."""
    if code.name.lower() != "code.exe" or not code.is_file():
        return None
    for pattern in (
        "resources/app/extensions/copilot/package.json",
        "*/resources/app/extensions/copilot/package.json",
        "data/extensions/github.copilot-chat-*/package.json",
    ):
        for manifest in code.parent.glob(pattern):
            with contextlib.suppress(OSError, ValueError):
                if manifest.stat().st_size > 8 * 1024 * 1024:
                    continue
                package = json.loads(manifest.read_text("utf-8-sig"))
                if (
                    isinstance(package, dict)
                    and package.get("publisher") == "GitHub"
                    and package.get("name") in ("copilot-chat", "copilot")
                ):
                    return manifest
    return None


def windows_desktop_installations() -> dict[str, list[str]]:
    """Resolve custom Windows installs once per scan, without launching uninstallers."""
    if sys.platform != "win32":
        return {}
    import winreg

    executables = {
        Path(pattern).name.lower(): target
        for target, patterns in HOST_PATH_PATTERNS.items()
        for pattern in patterns
        if pattern.endswith(".exe")
    }
    found: dict[str, list[str]] = {}
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for branch in ("Software", r"Software\WOW6432Node"):
            key = branch + r"\Microsoft\Windows\CurrentVersion\Uninstall"
            with contextlib.suppress(OSError), winreg.OpenKey(hive, key) as root:
                for index in range(winreg.QueryInfoKey(root)[0]):
                    with (
                        contextlib.suppress(OSError),
                        winreg.OpenKey(root, winreg.EnumKey(root, index)) as item,
                    ):
                        for field in ("DisplayIcon", "InstallLocation"):
                            try:
                                value = str(winreg.QueryValueEx(item, field)[0]).strip()
                            except OSError:
                                continue
                            if field == "DisplayIcon":
                                value = re.sub(r",\s*-?\d+$", "", value)
                            path = Path(os.path.expandvars(value.strip('"')))
                            if not path.is_absolute() or str(path).startswith("\\\\"):
                                continue
                            folder = path.parent if field == "DisplayIcon" else path
                            if path.name.lower() in executables:
                                names = [path.name.lower()]
                            else:
                                names = [
                                    name for name in executables if name[:-4] == folder.name.lower()
                                ]
                            for name in names:
                                exe = folder / name
                                if exe.is_file():
                                    found.setdefault(executables[name], []).append(str(exe))
    # Portable builds may only register the vscode:// handler.
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for key in (
            r"Software\Classes\vscode\shell\open\command",
            r"Software\Microsoft\Windows\CurrentVersion\App Paths\Code.exe",
        ):
            with contextlib.suppress(OSError), winreg.OpenKey(hive, key) as handle:
                value = str(winreg.QueryValueEx(handle, "")[0]).strip()
                code = Path(_normalize_windows_launch_target(value))
                if code.is_absolute() and not str(code).startswith("\\\\"):
                    manifest = _bundled_copilot(code)
                    if manifest is not None:
                        found["vscode-copilot"] = [str(manifest)]
    # Store desktop packages do not necessarily have an entry in App Paths.
    store = (
        r"Software\Classes\Local Settings\Software\Microsoft\Windows"
        r"\CurrentVersion\AppModel\Repository\Packages"
    )
    with contextlib.suppress(OSError), winreg.OpenKey(winreg.HKEY_CURRENT_USER, store) as packages:
        for index in range(winreg.QueryInfoKey(packages)[0]):
            package = winreg.EnumKey(packages, index)
            if package.startswith("OpenAI.Codex_") and package.endswith("__2p2nqsd0c76g0"):
                found["codex"] = [package]
    return found


def detect_installed_hosts(available_targets: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    """Use the same installation evidence in terminal and dashboard."""
    detected: list[str] = []
    details: dict[str, list[str]] = {}

    installed = windows_desktop_installations()
    for target in available_targets:
        reasons: list[str] = []

        for command in HOST_COMMAND_CANDIDATES.get(target, []):
            if shutil.which(command):
                reasons.append(f"cmd:{command}")
                break

        for source, candidate in host_detection_path_candidates(target):
            if any(
                Path(hit).is_file() or source == "env" or hit.endswith(".app")
                for hit in glob.glob(candidate)
            ):
                reasons.append(f"{source}:{candidate}")
                break

        if not reasons and installed.get(target):
            reasons.append(f"registry:{installed[target][0]}")
        if reasons:
            detected.append(target)
            details[target] = reasons

    return detected, details


def host_detection_path_candidates(host_id: str) -> list[tuple[str, str]]:
    probes: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def _append(kind: str, values: list[str]) -> None:
        for value in values:
            item = (kind, value)
            if not value or item in seen:
                continue
            seen.add(item)
            probes.append(item)

    _append("env", host_override_path_candidates(host_id))
    _append("path", host_path_candidates(host_id))
    _append("registry", _windows_registry_path_candidates(host_id))
    _append("shim", _windows_package_manager_candidates(host_id))
    return probes


def host_path_override_guide(host_id: str) -> dict[str, object]:
    env_keys = _host_path_override_env_keys(host_id)
    primary_key = env_keys[0] if env_keys else ""
    probe_names = _host_windows_probe_names(host_id)
    probe_name = probe_names[0] if probe_names else host_id
    unix_example = f"/path/to/{probe_name}"
    windows_example = f"C:\\path\\to\\{probe_name}"
    return {
        "env_key": primary_key,
        "legacy_env_keys": env_keys[1:],
        "unix_example": unix_example,
        "windows_example": windows_example,
        "unix_export": f"export {primary_key}={unix_example}" if primary_key else "",
        "powershell_export": f"$env:{primary_key}='{windows_example}'" if primary_key else "",
        "hint": (
            f"如果装在自定义目录，先设置 `{primary_key}=<安装路径>` 再重试。" if primary_key else ""
        ),
        "supported_detection_sources": [
            "命令命中",
            "默认安装路径",
            "自定义路径覆盖",
            "Windows 注册信息",
            "Windows shim / 包管理器目录",
        ],
    }


def host_display_name(host_id: str) -> str:
    return HOST_TOOL_NAME_MAP.get(host_id, host_id)


def normalize_host_tool_id(value: str) -> str:
    normalized = str(value).strip().lower().replace("_", "-").replace(" ", "-")
    if normalized in HOST_TOOL_IDS:
        return normalized
    for host_id, aliases in HOST_TOOL_ALIASES.items():
        if normalized in aliases:
            return host_id
    for host_id, host_name in HOST_TOOL_NAME_MAP.items():
        simplified_name = host_name.lower().replace("_", "-").replace(" ", "-")
        simplified_without_cli = simplified_name.removesuffix("-cli")
        candidates = {simplified_name}
        if simplified_without_cli not in HOST_TOOL_IDS:
            candidates.add(simplified_without_cli)
        if normalized in candidates:
            return host_id
    return normalized
