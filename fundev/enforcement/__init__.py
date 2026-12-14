"""
宿主侧执行机制 — 自动配置 AI coding host 的 hooks 和验证规则。

Fundev 治理模式升级：从 Advisory（建议）到 Enforcement（执行）。
不再只是生成文档和规则，而是在宿主侧配置实际的执行机制。
"""

from .edit_debt import EditDebtState, EditDebtTracker, build_drift_reminder
from .host_hooks import HostHooksConfigurator
from .pre_code_gate import PreCodeGate
from .validation import ValidationScriptGenerator

__all__ = [
    "EditDebtState",
    "EditDebtTracker",
    "HostHooksConfigurator",
    "PreCodeGate",
    "ValidationScriptGenerator",
    "build_drift_reminder",
    "is_verification_command",
    "run_hook_event",
]


def __getattr__(name: str):
    """Keep python -m hook_runner from importing the runner twice."""
    if name in {"is_verification_command", "run_hook_event"}:
        from . import hook_runner

        return getattr(hook_runner, name)
    raise AttributeError(name)
