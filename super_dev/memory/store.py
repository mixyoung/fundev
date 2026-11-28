"""
持久化记忆存储 — 4 种记忆类型 + MEMORY.md 索引

记忆文件格式:
    ---
    name: Memory title
    description: One-line relevance description
    type: user|feedback|project|reference
    created_at: ISO-8601
    updated_at: ISO-8601
    ---
    Content here ...

所有记忆文件存放在 memory_dir 目录中，以 MEMORY.md 作为索引。
"""

from __future__ import annotations

import logging
import re
import stat
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_logger = logging.getLogger("super_dev.memory.store")

MEMORY_TYPES = ("user", "feedback", "project", "reference")
MEMORY_STATUSES = ("approved", "proposed", "rejected")
MAX_INDEX_LINES = 200
MAX_INDEX_BYTES = 25 * 1024  # 25 KB


def format_untrusted_recall(entries: list[MemoryEntry]) -> str:
    """将召回的历史记忆/修复胶囊包裹在不可信参考边界标签中，防过期经验误导当前任务。"""
    if not entries:
        return ""
    lines = [
        '<historical-experience trust="untrusted-reference" verify-against-source="required">',
        "以下历史经验仅供参考，实施前必须对照当前仓库真实源码、依赖清单与运行输出逐项核验。",
    ]
    for entry in entries:
        lines.append(f"- [{entry.type}/{entry.kind}] {entry.name}: {entry.description}")
        snippet = " ".join(entry.content.splitlines()[:4]).strip()
        if snippet:
            lines.append(f"  {snippet[:260]}")
    lines.append("</historical-experience>")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Data class
# ---------------------------------------------------------------------------


@dataclass
class MemoryEntry:
    """一条记忆记录。"""

    name: str
    description: str
    type: str  # user | feedback | project | reference
    filename: str
    content: str
    created_at: str = ""
    updated_at: str = ""
    status: str = "approved"  # approved | proposed | rejected
    kind: str = "general"  # general | repair_capsule

    def __post_init__(self) -> None:
        now = datetime.now(timezone.utc).isoformat()
        if not self.created_at:
            self.created_at = now
        if not self.updated_at:
            self.updated_at = now
        if self.type not in MEMORY_TYPES:
            _logger.warning("Unknown memory type '%s'; expected one of %s", self.type, MEMORY_TYPES)
        if self.status not in MEMORY_STATUSES:
            self.status = "approved"
        if not self.kind:
            self.kind = "general"

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_frontmatter_md(self) -> str:
        """Render as Markdown with YAML frontmatter."""
        lines = [
            "---",
            f"name: {self.name}",
            f"description: {self.description}",
            f"type: {self.type}",
            f"status: {self.status}",
            f"kind: {self.kind}",
            f"created_at: {self.created_at}",
            f"updated_at: {self.updated_at}",
            "---",
            "",
            self.content,
        ]
        return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Frontmatter parser
# ---------------------------------------------------------------------------

_FRONTMATTER_RE = re.compile(
    r"\A---\s*\n(.*?)\n---\s*\n(.*)",
    re.DOTALL,
)


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return (metadata_dict, body) from a frontmatter markdown file."""
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    meta_block, body = m.group(1), m.group(2)
    meta: dict[str, str] = {}
    for line in meta_block.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, body.strip()


# ---------------------------------------------------------------------------
# Store
# ---------------------------------------------------------------------------


class MemoryStore:
    """持久化记忆存储。"""

    def __init__(self, memory_dir: Path):
        self.memory_dir = memory_dir

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def _safe_path(self, filename: str, *, proposal: bool = False) -> Path:
        """Validate before reading, replacing or unlinking a proposal or memory."""
        if (
            not re.fullmatch(r"[\w][\w. -]*\.md", filename, flags=re.UNICODE)
            or filename.casefold() == "memory.md"
            or ".." in filename
        ):
            raise ValueError("非法的记忆文件名")
        root = self.memory_dir.absolute()
        directory = root / "proposals" if proposal else root
        path = directory / filename
        for part in (path, *path.parents):
            if part.is_symlink() or (
                part.exists()
                and getattr(part.lstat(), "st_file_attributes", 0)
                & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
            ):
                raise ValueError("记忆路径不能包含链接或重解析点")
        if path.resolve().parent != directory.resolve():
            raise ValueError("记忆路径超出授权目录")
        return path

    def save(self, entry: MemoryEntry) -> Path:
        """Save a memory entry to disk. Returns the file path."""
        self.memory_dir.mkdir(parents=True, exist_ok=True)

        path = self.memory_dir / entry.filename
        path.write_text(entry.to_frontmatter_md(), encoding="utf-8")

        _logger.info("Saved memory '%s' -> %s", entry.name, path)
        self.update_index()
        return path

    def load(self, filename: str) -> MemoryEntry | None:
        """Load a single memory entry by filename."""
        path = self.memory_dir / filename
        if not path.exists():
            return None
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            _logger.warning("Failed to read memory file %s: %s", path, exc)
            return None

        meta, body = _parse_frontmatter(text)
        if not meta.get("name"):
            return None

        return MemoryEntry(
            name=meta.get("name", ""),
            description=meta.get("description", ""),
            type=meta.get("type", "project"),
            filename=filename,
            content=body,
            created_at=meta.get("created_at", ""),
            updated_at=meta.get("updated_at", ""),
            status=meta.get("status", "approved"),
            kind=meta.get("kind", "general"),
        )

    @property
    def proposals_dir(self) -> Path:
        return self.memory_dir / "proposals"

    def propose(self, entry: MemoryEntry) -> Path:
        """写入待审核记忆提案，不直接污染已批准记忆与 MEMORY.md 索引。"""
        path = self._safe_path(entry.filename, proposal=True)
        self.proposals_dir.mkdir(parents=True, exist_ok=True)
        entry.status = "proposed"
        entry.updated_at = datetime.now(timezone.utc).isoformat()
        original_stem = path.stem
        while True:
            try:
                with path.open("x", encoding="utf-8") as stream:
                    stream.write(entry.to_frontmatter_md())
                break
            except FileExistsError:
                entry.filename = f"{original_stem}-{uuid.uuid4().hex[:12]}.md"
                path = self._safe_path(entry.filename, proposal=True)
        _logger.info("Proposed memory '%s' -> %s", entry.name, path)
        return path

    def load_proposal(self, filename: str) -> MemoryEntry | None:
        path = self._safe_path(filename, proposal=True)
        if not path.is_file():
            return None
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return None
        meta, body = _parse_frontmatter(text)
        if not meta.get("name"):
            return None
        return MemoryEntry(
            name=meta.get("name", ""),
            description=meta.get("description", ""),
            type=meta.get("type", "project"),
            filename=filename,
            content=body,
            created_at=meta.get("created_at", ""),
            updated_at=meta.get("updated_at", ""),
            status=meta.get("status", "proposed"),
            kind=meta.get("kind", "general"),
        )

    def list_proposals(self, status: str = "proposed") -> list[MemoryEntry]:
        if not self.proposals_dir.is_dir():
            return []
        entries: list[MemoryEntry] = []
        for path in sorted(self.proposals_dir.glob("*.md")):
            entry = self.load_proposal(path.name)
            if entry is None:
                continue
            if status == "all" or entry.status == status:
                entries.append(entry)
        return entries

    def approve_proposal(self, filename: str) -> MemoryEntry | None:
        """批准提案：提升至正式 memory_dir 并刷新 MEMORY.md 索引。"""
        proposal_path = self._safe_path(filename, proposal=True)
        target = self._safe_path(filename)
        # Check the index too, before creating the approved entry.
        index_path = self.memory_dir / "MEMORY.md"
        if index_path.is_symlink() or (
            index_path.exists() and getattr(index_path.lstat(), "st_file_attributes", 0) & 0x400
        ):
            raise ValueError("记忆索引不能是链接")
        entry = self.load_proposal(filename)
        if entry is None:
            return None
        if entry.status != "proposed":
            raise ValueError("只能批准待审核提案")
        entry.status = "approved"
        entry.updated_at = datetime.now(timezone.utc).isoformat()
        with target.open("x", encoding="utf-8") as stream:
            stream.write(entry.to_frontmatter_md())
        self.update_index()
        proposal_path.unlink()
        return entry

    def reject_proposal(self, filename: str, reason: str = "") -> MemoryEntry | None:
        """拒绝提案并在 proposals 目录内保留审计记录。"""
        entry = self.load_proposal(filename)
        if entry is None:
            return None
        entry.status = "rejected"
        entry.updated_at = datetime.now(timezone.utc).isoformat()
        if reason.strip():
            entry.content = f"{entry.content.rstrip()}\n\n> Rejection Reason: {reason.strip()}"
        path = self._safe_path(filename, proposal=True)
        path.write_text(entry.to_frontmatter_md(), encoding="utf-8")
        return entry

    def format_recall(self, limit: int = 8) -> str:
        """以不可信参考包裹格式返回已批准历史记忆摘要。"""
        return format_untrusted_recall(self.list_all()[:limit])

    def list_all(self) -> list[MemoryEntry]:
        """List all memory entries in the directory."""
        if not self.memory_dir.exists():
            return []
        entries: list[MemoryEntry] = []
        for path in sorted(self.memory_dir.glob("*.md")):
            if path.name == "MEMORY.md":
                continue
            entry = self.load(path.name)
            if entry is not None:
                entries.append(entry)
        return entries

    def find_duplicate(self, name: str, type: str) -> MemoryEntry | None:
        """Find an existing entry with the same name and type."""
        for entry in self.list_all():
            if entry.name == name and entry.type == type:
                return entry
        return None

    def delete(self, filename: str) -> bool:
        """Delete a memory file. Returns True if deleted."""
        path = self.memory_dir / filename
        if not path.exists():
            return False
        path.unlink()
        _logger.info("Deleted memory file %s", path)
        self.update_index()
        return True

    def scan(self) -> list[dict[str, Any]]:
        """Scan directory for memory files with frontmatter metadata."""
        if not self.memory_dir.exists():
            return []
        results: list[dict[str, Any]] = []
        for path in sorted(self.memory_dir.glob("*.md")):
            if path.name == "MEMORY.md":
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            meta, _body = _parse_frontmatter(text)
            if meta:
                meta["filename"] = path.name
                results.append(meta)
        return results

    # ------------------------------------------------------------------
    # Index management
    # ------------------------------------------------------------------

    def update_index(self) -> None:
        """Regenerate MEMORY.md index from all memory files."""
        entries = self.list_all()
        lines: list[str] = ["# Memory Index", ""]

        # Group by type
        by_type: dict[str, list[MemoryEntry]] = {}
        for entry in entries:
            by_type.setdefault(entry.type, []).append(entry)

        for mtype in MEMORY_TYPES:
            group = by_type.get(mtype, [])
            if not group:
                continue
            lines.append(f"## {mtype.capitalize()}")
            lines.append("")
            for entry in group:
                date_part = entry.updated_at[:10] if entry.updated_at else ""
                desc = entry.description or entry.name
                lines.append(f"- [{entry.name}]({entry.filename}) — {date_part} {desc}")
            lines.append("")

        text = "\n".join(lines) + "\n"

        # Enforce size limits
        if len(text.encode("utf-8")) > MAX_INDEX_BYTES:
            truncated_lines = text.splitlines()[:MAX_INDEX_LINES]
            truncated_lines.append("")
            truncated_lines.append("_(index truncated — too many entries)_")
            text = "\n".join(truncated_lines) + "\n"

        index_path = self.memory_dir / "MEMORY.md"
        index_path.write_text(text, encoding="utf-8")
        _logger.debug("Updated memory index at %s (%d entries)", index_path, len(entries))
