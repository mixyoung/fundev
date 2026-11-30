"""Auto-memory system — 从 pipeline 执行结果中自动提取和管理记忆。"""

from __future__ import annotations

from .consolidator import ConsolidationConfig, ConsolidationResult, MemoryConsolidator
from .extractor import MemoryExtractor
from .store import MEMORY_STATUSES, MemoryEntry, MemoryStore, format_untrusted_recall

__all__ = [
    "ConsolidationConfig",
    "ConsolidationResult",
    "MEMORY_STATUSES",
    "MemoryConsolidator",
    "MemoryEntry",
    "MemoryExtractor",
    "MemoryStore",
    "format_untrusted_recall",
]
