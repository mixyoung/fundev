"""
Session Brief Manager -- 10 段标准格式的会话状态管理。
10 段标准格式的会话状态管理。

管理 .fundev/SESSION_BRIEF.md，提供加载、保存、单段更新、
模板生成和压缩摘要等能力，供 pipeline 各阶段和宿主集成使用。
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_logger = logging.getLogger("fundev.session.brief")

# ---------------------------------------------------------------------------
# Section constants
# ---------------------------------------------------------------------------

SECTION_NAMES: list[str] = [
    "Session Title",
    "Current State",
    "Open Decisions",
    "Task Specification",
    "Files and Functions",
    "Workflow",
    "Errors & Corrections",
    "Codebase Documentation",
    "Learnings",
    "Key Results",
    "Worklog",
]

MAX_SECTION_TOKENS = 2000
MAX_TOTAL_TOKENS = 12000

BRIEF_FILENAME = "SESSION_BRIEF.md"
BRIEF_DIR = ".fundev"

# Rough token estimator: 1 token ~ 4 chars for English, ~2 chars for CJK.
# We use a conservative 3-char-per-token average for mixed content.
_CHARS_PER_TOKEN = 3

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _estimate_tokens(text: str) -> int:
    """Rough token count based on character length."""
    return max(1, len(text) // _CHARS_PER_TOKEN)


def _state_file_path(project_dir: str | Path, filename: str) -> Path:
    from ..user_directories import ensure_plain_path

    root = Path(project_dir).absolute()
    path = root / BRIEF_DIR / filename
    # Check before resolving: resolution alone hides directory junctions and symlinks.
    ensure_plain_path(path)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("会话文件不在当前项目内，保留原文件。")
    return path


def _brief_path(project_dir: str | Path) -> Path:
    return _state_file_path(project_dir, BRIEF_FILENAME)


def _write_session_file(path: Path, content: str) -> None:
    from ..integrations.managed_content import atomic_write

    # Recheck ancestors before replacement; never truncate the destination inode.
    # os.replace also replaces a last-moment leaf link instead of following it.
    atomic_write(path, content.encode("utf-8"))


def _section_header(name: str) -> str:
    """Return the Markdown H2 header for a section."""
    return f"## {name}"


# ---------------------------------------------------------------------------
# SessionBrief
# ---------------------------------------------------------------------------


class SessionBrief:
    """Manages a 10-section SESSION_BRIEF.md file.

    Each section is stored as a Markdown H2 block.  The class provides CRUD
    operations at the section level plus a condensed-context builder for
    injecting brief state into prompts.
    """

    # -- load ---------------------------------------------------------------

    @staticmethod
    def load(project_dir: str | Path) -> dict[str, str]:
        """Load an existing brief and return sections as a dict.

        Returns an empty dict if the file does not exist.  Unknown sections
        found in the file are preserved under their original header name.
        """
        path = _brief_path(project_dir)
        if not path.exists():
            _logger.debug("SESSION_BRIEF.md not found at %s", path)
            return {}

        raw = path.read_text(encoding="utf-8")
        return SessionBrief._parse_sections(raw)

    # -- save ---------------------------------------------------------------

    @staticmethod
    def save(project_dir: str | Path, sections: dict[str, str]) -> Path:
        """Write *sections* to SESSION_BRIEF.md, using the canonical order.

        Sections whose names are in ``SECTION_NAMES`` are written in the
        standard order; any extra keys are appended at the end.
        Returns the path of the written file.
        """
        path = _brief_path(project_dir)
        path.parent.mkdir(parents=True, exist_ok=True)

        lines: list[str] = ["# SESSION BRIEF", ""]
        # Canonical sections first
        for name in SECTION_NAMES:
            content = sections.get(name, "")
            lines.append(_section_header(name))
            lines.append("")
            if content.strip():
                lines.append(content.strip())
            else:
                lines.append("_(empty)_")
            lines.append("")

        # Extra non-standard sections
        extra_keys = [k for k in sections if k not in SECTION_NAMES]
        for name in extra_keys:
            content = sections[name]
            lines.append(_section_header(name))
            lines.append("")
            lines.append(content.strip() if content.strip() else "_(empty)_")
            lines.append("")

        text = "\n".join(lines)
        _write_session_file(path, text)
        _logger.info("SESSION_BRIEF.md saved to %s (%d chars)", path, len(text))
        return path

    # -- update_section -----------------------------------------------------

    @staticmethod
    def update_section(
        project_dir: str | Path,
        section_name: str,
        content: str,
    ) -> Path:
        """Update (or create) a single section, preserving the rest.

        If the brief does not exist yet a new one is created with only the
        given section populated.
        """
        sections = SessionBrief.load(project_dir)
        sections[section_name] = content
        return SessionBrief.save(project_dir, sections)

    # -- generate_template --------------------------------------------------

    @staticmethod
    def generate_template(project_name: str) -> str:
        """Return an empty 10-section template as a Markdown string.

        Useful for bootstrapping a new brief before any pipeline phase runs.
        """
        lines: list[str] = ["# SESSION BRIEF", ""]
        for name in SECTION_NAMES:
            lines.append(_section_header(name))
            lines.append("")
            if name == "Session Title":
                lines.append(f"{project_name} -- new session")
            else:
                lines.append("_(empty)_")
            lines.append("")
        return "\n".join(lines)

    # -- sync_parking_lot ---------------------------------------------------

    @staticmethod
    def sync_parking_lot(project_dir: str | Path) -> None:
        """从 .fundev/parking-lot.json 自动同步未决事项到 SESSION_BRIEF.md 的 Open Decisions 段落。"""
        from fundev.parking_lot import ParkingLotRegister

        project_path = Path(project_dir)
        brief_path = _brief_path(project_path)
        reg = ParkingLotRegister.load(project_path)
        table_md = reg.render_markdown_table()

        # 若 SESSION_BRIEF.md 由 StateStore 生成（含来源工作项/状态修订元数据），则仅就地刷新
        # ## Open Decisions 段落，避免破坏 StateStore.session_brief_health() 校验头。
        if brief_path.exists():
            raw = brief_path.read_text(encoding="utf-8")
            if "- 来源工作项:" in raw and "- 状态修订:" in raw:
                updated = SessionBrief._replace_section_preserving_header(
                    raw, "Open Decisions", table_md
                )
                _write_session_file(brief_path, updated)
                return

        SessionBrief.update_section(project_path, "Open Decisions", table_md)

    @staticmethod
    def _replace_section_preserving_header(raw: str, section_name: str, content: str) -> str:
        header_line = _section_header(section_name)
        lines = raw.splitlines()
        start_idx: int | None = None
        end_idx: int = len(lines)
        for idx, line in enumerate(lines):
            if line.strip() == header_line:
                start_idx = idx
                continue
            if start_idx is not None and re.match(r"^##\s+.+$", line):
                end_idx = idx
                break

        replacement_block = [header_line, "", content.strip() or "_(empty)_", ""]
        if start_idx is not None:
            new_lines = lines[:start_idx] + replacement_block + lines[end_idx:]
        else:
            insert_at = len(lines)
            for idx, line in enumerate(lines):
                if re.match(r"^##\s+.+$", line):
                    insert_at = idx
                    break
            new_lines = lines[:insert_at] + [""] + replacement_block + lines[insert_at:]
        return "\n".join(new_lines).rstrip() + "\n"

    # -- summarize_for_context ----------------------------------------------

    @staticmethod
    def summarize_for_context(
        project_dir: str | Path,
        max_tokens: int = MAX_TOTAL_TOKENS,
    ) -> str:
        """Build a condensed context string suitable for prompt injection.

        Sections are included in canonical order.  If the total exceeds
        *max_tokens* (estimated), later sections are truncated with a
        ``[truncated]`` marker.
        """
        sections = SessionBrief.load(project_dir)
        if not sections:
            return ""

        parts: list[str] = []
        remaining = max_tokens

        for name in SECTION_NAMES:
            content = sections.get(name, "").strip()
            if not content or content == "_(empty)_":
                continue

            header = f"### {name}"
            header_tokens = _estimate_tokens(header)

            if remaining <= header_tokens + 10:
                parts.append("... [truncated]")
                break

            remaining -= header_tokens
            content_tokens = _estimate_tokens(content)

            if content_tokens <= remaining:
                parts.append(header)
                parts.append(content)
                remaining -= content_tokens
            else:
                # Truncate content to fit
                char_budget = remaining * _CHARS_PER_TOKEN
                truncated = content[: max(0, char_budget - 20)] + " ...[truncated]"
                parts.append(header)
                parts.append(truncated)
                remaining = 0
                break

        return "\n\n".join(parts)

    # -- internal -----------------------------------------------------------

    @staticmethod
    def _parse_sections(raw: str) -> dict[str, str]:
        """Parse Markdown text into a section-name -> content dict."""
        sections: dict[str, str] = {}
        current_name: str | None = None
        buffer: list[str] = []

        for line in raw.splitlines():
            match = re.match(r"^##\s+(.+)$", line)
            if match:
                # Flush previous section
                if current_name is not None:
                    sections[current_name] = "\n".join(buffer).strip()
                current_name = match.group(1).strip()
                buffer = []
            elif current_name is not None:
                buffer.append(line)

        # Flush last section
        if current_name is not None:
            sections[current_name] = "\n".join(buffer).strip()

        return sections


# ---------------------------------------------------------------------------
# Immutable Primary Task Anchor & Post-Compaction Re-Orientation Card
# ---------------------------------------------------------------------------


@dataclass
class PrimaryObjectiveAnchor:
    """不可变主任务锚点（防止长会话/压缩后任务目标漂移）。"""

    objective: str
    constraints: list[str] = field(default_factory=list)
    work_item_id: str = ""
    change_id: str = ""
    pinned_at: str = ""
    immutable: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "objective": self.objective,
            "constraints": list(self.constraints),
            "work_item_id": self.work_item_id,
            "change_id": self.change_id,
            "pinned_at": self.pinned_at,
            "immutable": self.immutable,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PrimaryObjectiveAnchor:
        raw_constraints = data.get("constraints", [])
        constraints = [
            str(item).strip()
            for item in (raw_constraints if isinstance(raw_constraints, list) else [])
            if str(item).strip()
        ]
        return cls(
            objective=str(data.get("objective", "")).strip(),
            constraints=constraints,
            work_item_id=str(data.get("work_item_id", "")).strip(),
            change_id=str(data.get("change_id", "")).strip(),
            pinned_at=str(data.get("pinned_at", "")).strip(),
            immutable=bool(data.get("immutable", True)),
        )


def primary_task_path(project_dir: Path) -> Path:
    return _state_file_path(project_dir, "primary-task.json")


def load_primary_objective(project_dir: Path) -> PrimaryObjectiveAnchor | None:
    path = primary_task_path(project_dir)
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return None
    if not isinstance(payload, dict) or not str(payload.get("objective", "")).strip():
        return None
    return PrimaryObjectiveAnchor.from_dict(payload)


def pin_primary_objective(
    project_dir: Path,
    objective: str,
    *,
    constraints: list[str] | None = None,
    work_item_id: str = "",
    change_id: str = "",
    force: bool = False,
) -> tuple[PrimaryObjectiveAnchor, bool]:
    """锁定主任务锚点；若已存在且未传 ``force=True``，保持不可变原值返回。"""
    cleaned = str(objective or "").strip()
    if not cleaned:
        raise ValueError("Primary objective cannot be empty.")
    existing = load_primary_objective(project_dir)
    if existing is not None and not force:
        return existing, False
    anchor = PrimaryObjectiveAnchor(
        objective=cleaned,
        constraints=[str(item).strip() for item in (constraints or []) if str(item).strip()],
        work_item_id=str(work_item_id or "").strip(),
        change_id=str(change_id or "").strip(),
        pinned_at=datetime.now(UTC).isoformat(),
        immutable=True,
    )
    target = primary_task_path(project_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    _write_session_file(target, json.dumps(anchor.to_dict(), ensure_ascii=False, indent=2) + "\n")
    return anchor, True


def _collect_open_spec_tasks(project_dir: Path, limit: int = 5) -> list[str]:
    from ..artifact_utils import resolve_work_item_identity

    root = Path(project_dir).resolve()
    identity = resolve_work_item_identity(root)
    if not identity.valid or not identity.active_change_id:
        return []
    tasks = root / ".fundev" / "changes" / identity.active_change_id / "tasks.md"
    if not tasks.resolve().is_relative_to(root):
        return []
    try:
        content = tasks.read_text(encoding="utf-8")
    except OSError:
        return []
    unchecked: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith(("- [ ]", "- [~]")):
            unchecked.append(stripped[5:].strip())
            if len(unchecked) >= limit:
                break
    return unchecked


def build_compact_reorient_card(project_dir: Path, *, max_tokens: int = 800) -> str:
    """构建压缩/重开后专用的紧凑重定位卡片（预算严格控制在 max_tokens 内）。"""
    from ..enforcement.edit_debt import EditDebtTracker
    from ..parking_lot import ParkingLotRegister
    from ..workflow_state import load_workflow_state

    root = Path(project_dir).resolve()
    anchor = load_primary_objective(root)
    workflow_state = load_workflow_state(root) or {}
    debt = EditDebtTracker(root).load()
    parking_reg = ParkingLotRegister.load(root)
    parking_open = [item for item in parking_reg.items if item.status == "pending"]

    brief_path = root / ".fundev" / "SESSION_BRIEF.md"
    brief_sections: dict[str, str] = {}
    if brief_path.is_file():
        try:
            brief_sections = SessionBrief._parse_sections(brief_path.read_text(encoding="utf-8"))
        except OSError:
            brief_sections = {}

    from ..artifact_utils import resolve_work_item_identity

    identity = resolve_work_item_identity(root)
    anchor_matches = bool(
        identity.valid
        and identity.work_item_id
        and anchor
        and anchor.work_item_id == identity.work_item_id
        and (not anchor.change_id or anchor.change_id == identity.active_change_id)
    )
    objective = (
        anchor.objective
        if anchor_matches and anchor
        else "受阻（BLOCKED）：当前工作项目标锚点未验证"
    )
    if not anchor_matches:
        anchor = None
        brief_sections = {}
    phase = str(
        workflow_state.get("current_stage_canonical_id")
        or workflow_state.get("current_stage")
        or workflow_state.get("status")
        or "research"
    ).strip()
    work_item = str(
        workflow_state.get("work_item_id") or (anchor.work_item_id if anchor else "") or "-"
    ).strip()
    open_tasks = _collect_open_spec_tasks(root, limit=5)

    lines: list[str] = [
        "## Fundev Post-Compaction Re-Orientation",
        f"- **Immutable Primary Objective**: {objective}",
    ]
    if anchor and anchor.constraints:
        lines.append(f"- **Frozen Constraints**: {'; '.join(anchor.constraints[:4])}")
    lines.append(f"- **Active Phase**: `{phase}` | **Work Item**: `{work_item}`")

    if parking_open:
        blocking_count = sum(1 for item in parking_open if item.blocks_delivery)
        lines.append(
            f"- **Open Parking Lot**: {len(parking_open)} 项未决（阻断交付 {blocking_count} 项）"
        )
    if debt.integrity_error:
        lines.append(f"- **Edit Debt**: 受阻（BLOCKED），{debt.integrity_error}")
    elif debt.pending_files:
        lines.append(
            f"- **Edit Debt**: {len(debt.pending_files)} 个待验证文件 ({', '.join(debt.pending_files[:5])})"
        )
    else:
        lines.append("- **Edit Debt**: 0 待验证文件")

    if open_tasks:
        lines.append("- **Next Unchecked Tasks**:")
        for task in open_tasks[:4]:
            lines.append(f"  - [ ] {task}")

    current_state_note = brief_sections.get("Current State", "").strip()
    if current_state_note and current_state_note != "_(empty)_":
        compact_note = " ".join(current_state_note.splitlines()[:2]).strip()
        if compact_note:
            lines.append(f"- **Brief State**: {compact_note[:220]}")

    errors_note = brief_sections.get("Errors & Corrections", "").strip()
    if errors_note and errors_note != "_(empty)_":
        compact_err = " ".join(errors_note.splitlines()[:2]).strip()
        if compact_err:
            lines.append(f"- **Open Corrections**: {compact_err[:180]}")

    from ..harness_principles import stage_guidance
    from .handoff import _previous

    if identity.valid and identity.work_item_id:
        try:
            previous = _previous(root, workflow_state)
            if previous:
                for key, label in (
                    ("next", "上次建议下一步"),
                    ("risk", "风险"),
                    ("verification", "上次验证"),
                ):
                    if previous["notes"].get(key):
                        lines.append(f"- {label} {previous['notes'][key]}")
        except (ValueError, TypeError, KeyError, OSError):
            lines.append("- 交接记录不可用，请核对原始文件。")
        lines.extend(stage_guidance(phase).splitlines())

    text = "\n".join(lines).strip()
    while _estimate_tokens(text) > max_tokens and len(lines) > 3:
        lines.pop()
        text = "\n".join(lines).strip()
    if _estimate_tokens(text) > max_tokens:
        char_limit = max(60, max_tokens * _CHARS_PER_TOKEN - 20)
        text = text[:char_limit].rstrip() + " ...[truncated]"
    return text
