"""Recoverable publication of engine-owned outputs. The workflow state is the commit point."""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from collections.abc import Callable
from pathlib import Path

from ..atomic_io import atomic_write_bytes, atomic_write_text
from ..state_store import StateConflictError, StateStore, StateStoreError
from ..user_directories import ensure_plain_path

# A recovery manifest is data. Never let it name unrelated source files or state.
_GENERATED = re.compile(
    r"(?:output/.+|\.fundev/checkpoints/(?:[a-z_]+|sessions/latest)\.json"
    r"|\.github/workflows/c[di]\.yml|\.gitlab-ci\.yml|Jenkinsfile|\.azure-pipelines\.yml"
    r"|bitbucket-pipelines\.yml|Dockerfile|docker-compose\.yml|\.dockerignore"
    r"|k8s/(?:deployment|service|ingress|configmap|secret)\.yaml"
    r"|prisma/(?:schema\.prisma|migrations/\d+_init/migration\.sql)"
    r"|src/(?:models(?:/__init__)?\.py|models/[^/]+\.model\.js|migrations/\d+_(?:Init\.ts|initial\.py))"
    r"|alembic/versions/\d+_initial_migration\.py|migrations/\d+_(?:up|down)\.sql)"
)


def _digest(data: bytes | None) -> str | None:
    return hashlib.sha256(data).hexdigest() if data is not None else None


def _read(path: Path) -> bytes | None:
    ensure_plain_path(path)
    return path.read_bytes() if path.exists() else None


class PhasePublication:
    """Only the active project writer can prepare or recover a batch."""

    def __init__(self, project: Path):
        self.root = project.resolve()
        self.key = uuid.uuid4().hex
        self.journal = self.root / ".fundev/checkpoints/pending-publication.json"
        self.contents: dict[Path, bytes] = {}
        self.documents: dict[str, str] = {}
        self.originals: dict[Path, str | None] = {}
        self.emit_evidence: Callable[[Callable[[Path, str], None]], None] | None = None
        self.check: Callable[[], None] = lambda: None

    def _target(self, path: Path) -> Path:
        # Check links and traversal before normalizing Windows 8.3 aliases.
        if ".." in path.parts:
            raise StateConflictError(f"产物路径越界：{path}")
        ensure_plain_path(path)
        target = path.resolve()
        if not target.is_relative_to(self.root):
            raise StateConflictError(f"产物路径越界：{path}")
        rel = target.relative_to(self.root)
        if not _GENERATED.fullmatch(rel.as_posix()) or target == self.journal:
            raise StateConflictError(f"无效的产物路径：{path}")
        return target

    def observe(self, path: Path) -> Path:
        target = self._target(path)
        if target not in self.originals:
            self.originals[target] = _digest(_read(target))
        return target

    def stage(self, path: Path, data: str | bytes) -> None:
        target = self.observe(path)
        self.contents[target] = data.encode("utf8") if isinstance(data, str) else data

    def commit_cli_documents(self, revision: int) -> None:
        """Use a separate receipt without advancing engine phases or confirming documents."""
        store = StateStore(self.root)
        state = store.load_workflow()
        pending = store.commit_workflow(
            {**state, "cli_publication": {"pending_publication_id": self.key}},
            expected_revision=revision,
            event="cli_documents_pending",
        )
        try:
            store.commit_workflow(
                {**pending.payload, "cli_publication": {"publication_id": self.key}},
                expected_revision=pending.revision,
                event="cli_documents_saved",
                before_publish=self.publish,
            )
        finally:
            self.recover(self.root, expected_key=self.key)

    def publish(self) -> None:
        """Called under the existing workflow revision lock, before committing progress."""
        self.check()
        if _read(self.journal) is not None:
            raise StateConflictError("存在未恢复的阶段写入")
        entries: list[dict[str, str | None]] = []
        backup = self.journal.parent / self.key
        ensure_plain_path(backup)
        backup.mkdir(parents=True, exist_ok=False)

        def write(path: Path, data: str | bytes) -> None:
            self.check()
            path = self._target(path)
            content = data.encode("utf8") if isinstance(data, str) else data
            old = _read(path)
            if path in self.originals and _digest(old) != self.originals[path]:
                raise StateConflictError(f"产物在生成期间发生变化：{path}")
            if content == old:
                return
            if old is not None:
                atomic_write_bytes(backup / str(len(entries)), old)
            entries.append(
                {
                    "path": path.relative_to(self.root).as_posix(),
                    "old": _digest(old),
                    "new": _digest(content),
                }
            )
            atomic_write_text(self.journal, json.dumps({"key": self.key, "files": entries}))
            if _digest(_read(path)) != entries[-1]["old"]:
                raise StateConflictError(f"拒绝覆盖外部修改：{path}")
            atomic_write_bytes(path, content)

        try:
            if self.emit_evidence:
                self.emit_evidence(write)
            for path, data in self.contents.items():
                write(path, data)
            self.check()
        finally:
            if not entries:
                backup.rmdir()

    @staticmethod
    def _cleanup(backup: Path, count: int) -> None:
        for index in range(count):
            (backup / str(index)).unlink(missing_ok=True)
        backup.rmdir()

    @classmethod
    def recover(cls, project: Path, *, expected_key: str | None = None) -> None:
        """After interruption, undo only our writes, never a later edit or committed phase."""
        batch = cls(project)
        store = StateStore(project)
        with store.exclusive_commit():
            raw = _read(batch.journal)
            if raw is None:
                return
            try:
                record = json.loads(raw)
                key = record["key"]
                if not isinstance(key, str) or uuid.UUID(hex=key).hex != key:
                    raise ValueError("invalid batch ID")
                if expected_key is not None and expected_key != key:
                    raise StateConflictError("其他提交待恢复")
                entries = record["files"]
                if not isinstance(entries, list) or not entries:
                    raise ValueError("missing file manifest")
                backup = batch.journal.parent / key
                ensure_plain_path(backup)
                if not backup.is_dir():
                    raise ValueError("missing backup directory")
                # The authoritative file is the only commit point. Never infer a commit from history.
                state = json.loads(store.workflow_path.read_bytes())
                progress = state.get("engine_progress", {})
                cli = state.get("cli_publication", {})
                if key in (cli.get("publication_id"), cli.get("pending_publication_id")):
                    progress = cli
                committed = progress.get("publication_id") == key
                if (
                    not committed
                    and key != progress.get("pending_publication_id")
                    and key != expected_key
                ):
                    raise StateConflictError("阶段写入记录不属于当前工作项")
                if not committed:
                    restore = []
                    for index, entry in enumerate(entries):
                        path = batch._target(batch.root / entry["path"])
                        if path.relative_to(batch.root).as_posix() != entry["path"]:
                            raise ValueError("invalid manifest path")
                        current = _digest(_read(path))
                        if current == entry["old"]:
                            continue
                        if current != entry["new"] or current is None:
                            raise StateConflictError(f"中断后产物被修改，保留现场：{path}")
                        original = _read(backup / str(index))
                        if _digest(original) != entry["old"]:
                            raise StateConflictError(f"缺少一致的恢复副本：{path}")
                        restore.append((path, original, current))
                    for path, original, expected in reversed(restore):
                        if _digest(_read(path)) != expected:
                            raise StateConflictError(f"恢复时文件发生变化：{path}")
                        if original is None:
                            path.unlink()
                        else:
                            atomic_write_bytes(path, original)
                batch.journal.unlink()
                batch._cleanup(backup, len(entries))
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                raise StateStoreError(f"阶段写入记录不可恢复：{batch.journal}") from exc
