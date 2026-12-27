"""
Pipeline 执行成本追踪 — 记录每个阶段的耗时和资源消耗。

用于在 pipeline 执行过程中收集各阶段的性能指标，
包括耗时、文件读写数、命令执行数等，并支持持久化到 .fundev/metrics/。
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .atomic_io import atomic_write_text
from .user_directories import ensure_plain_path

MEASURES = {
    "input_tokens": "输入 Token",
    "output_tokens": "输出 Token",
    "estimated_cost_usd": "模型估算费用（美元）",
    "actual_cost_usd": "实际费用（美元）",
    "compute_seconds": "计算秒数",
    "build_seconds": "构建秒数",
    "test_seconds": "测试秒数",
    "human_interventions": "人工干预次数",
    "wait_seconds": "人工等待秒数",
    "retries": "重试次数",
    "rework_count": "返工次数",
    "maintenance_seconds": "维护秒数",
    "defects": "缺陷数",
    "recovery_seconds": "恢复秒数",
}
_COUNTS = {
    "input_tokens",
    "output_tokens",
    "human_interventions",
    "retries",
    "rework_count",
    "defects",
}


def _validate_measure(key: str, value: int | float) -> None:
    if (
        key not in MEASURES
        or type(value) not in (int, float)
        or (key in _COUNTS and type(value) is not int)
        or value < 0
        or not math.isfinite(value)
    ):
        raise ValueError(f"成本数据无效 {key}")


# Rough per-token pricing (USD per 1M tokens) by model family.
_MODEL_PRICING: dict[str, tuple[float, float]] = {
    "opus": (3.0, 15.0),
    "sonnet": (0.80, 4.0),
    "haiku": (0.25, 1.25),
}


@dataclass
class PhaseCost:
    """单阶段成本记录。"""

    phase: str
    duration_seconds: float = 0.0
    files_read: int = 0
    files_written: int = 0
    commands_executed: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0
    model: str = ""
    observed: dict[str, int | float] = field(default_factory=dict)
    unpriced_model: bool = False
    started_at: str = ""
    completed_at: str = ""


@dataclass
class PipelineCost:
    """整条 pipeline 的成本汇总。"""

    phases: dict[str, PhaseCost] = field(default_factory=dict)
    total_duration: float = 0.0
    total_input_tokens: int | None = None
    total_output_tokens: int | None = None
    total_estimated_cost_usd: float | None = None
    started_at: str = ""
    completed_at: str = ""

    def lifecycle(self) -> dict[str, dict[str, int | float | None]]:
        """Only sum observations, exposing coverage instead of filling absent samples with zero."""
        rows = {}
        for key in MEASURES:
            samples = [p.observed[key] for p in self.phases.values() if key in p.observed]
            rows[key] = {
                "value": round(sum(samples), 8) if samples else None,
                "observed_phases": len(samples),
                "phases": len(self.phases),
            }
        return rows


class PipelineCostTracker:
    """Pipeline 执行成本追踪器。

    调用 ``start_phase`` / ``end_phase`` 包裹每个阶段的执行，
    最后通过 ``get_summary`` 获取汇总或 ``save`` 持久化。
    """

    def __init__(self) -> None:
        self._phases: dict[str, PhaseCost] = {}
        self._pipeline_started_at: str = ""
        self._active_starts: dict[str, datetime] = {}

    # ------------------------------------------------------------------
    # public API
    # ------------------------------------------------------------------

    def start_pipeline(self) -> None:
        """标记 pipeline 执行开始。"""
        self._phases.clear()
        self._active_starts.clear()
        self._pipeline_started_at = datetime.now(UTC).isoformat()

    def start_phase(self, phase: str) -> None:
        """记录某阶段开始。"""
        now = datetime.now(UTC)
        self._active_starts[phase] = now
        if phase not in self._phases:
            self._phases[phase] = PhaseCost(phase=phase, started_at=now.isoformat())
        else:
            self._phases[phase].started_at = now.isoformat()

    def end_phase(
        self,
        phase: str,
        *,
        files_read: int = 0,
        files_written: int = 0,
        commands_executed: int = 0,
    ) -> None:
        """记录某阶段结束，附带可选指标。"""
        now = datetime.now(UTC)
        start = self._active_starts.pop(phase, None)
        duration = (now - start).total_seconds() if start else 0.0

        if phase not in self._phases:
            self._phases[phase] = PhaseCost(phase=phase)

        cost = self._phases[phase]
        cost.duration_seconds += duration
        cost.completed_at = now.isoformat()
        cost.files_read = files_read
        cost.files_written = files_written
        cost.commands_executed = commands_executed

    def record_usage(self, phase: str, *, model: str = "", **measures: int | float) -> None:
        """Add a handler's measured deltas. This method cannot authorize a call."""
        for key, value in measures.items():
            _validate_measure(key, value)
        if "estimated_cost_usd" in measures:
            raise ValueError("估算由计价规则生成")
        if "input_tokens" in measures or "output_tokens" in measures:
            if (
                not isinstance(model, str)
                or not model.strip()
                or not {"input_tokens", "output_tokens"} <= measures.keys()
            ):
                raise ValueError("需要模型及完整的输入、输出用量")
            self.record_api_call(
                phase, model, int(measures.pop("input_tokens")), int(measures.pop("output_tokens"))
            )
        cost = self._phases.setdefault(phase, PhaseCost(phase=phase))
        for key, value in measures.items():
            cost.observed[key] = cost.observed.get(key, 0) + value

    def record_api_call(
        self,
        phase: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
    ) -> None:
        """Record an API call's token usage and estimate cost for a phase."""
        _validate_measure("input_tokens", input_tokens)
        _validate_measure("output_tokens", output_tokens)
        if phase not in self._phases:
            self._phases[phase] = PhaseCost(phase=phase)

        cost = self._phases[phase]
        cost.input_tokens += input_tokens
        cost.output_tokens += output_tokens
        cost.model = model
        cost.observed.update(input_tokens=cost.input_tokens, output_tokens=cost.output_tokens)

        # Determine pricing tier from model name
        model_lower = model.lower()
        for key, (inp_price, out_price) in _MODEL_PRICING.items():
            if key in model_lower:
                call_cost = (input_tokens * inp_price + output_tokens * out_price) / 1_000_000
                cost.estimated_cost_usd += call_cost
                if not cost.unpriced_model:
                    cost.observed["estimated_cost_usd"] = cost.estimated_cost_usd
                return

        # An unknown model has no trustworthy default price.
        cost.unpriced_model = True
        cost.observed.pop("estimated_cost_usd", None)

    def _covered(self, key: str) -> bool:
        return bool(self._phases) and all(key in phase.observed for phase in self._phases.values())

    def get_summary(self) -> PipelineCost:
        """返回当前汇总。"""
        total = sum(c.duration_seconds for c in self._phases.values())
        total_input = sum(c.input_tokens for c in self._phases.values())
        total_output = sum(c.output_tokens for c in self._phases.values())
        total_cost = sum(c.estimated_cost_usd for c in self._phases.values())
        completed_at = ""
        if self._phases:
            last_completed = max(
                (c.completed_at for c in self._phases.values() if c.completed_at),
                default="",
            )
            completed_at = last_completed
        return PipelineCost(
            phases=dict(self._phases),
            total_duration=total,
            total_input_tokens=total_input if self._covered("input_tokens") else None,
            total_output_tokens=total_output if self._covered("output_tokens") else None,
            total_estimated_cost_usd=(
                round(total_cost, 8) if self._covered("estimated_cost_usd") else None
            ),
            started_at=self._pipeline_started_at,
            completed_at=completed_at,
        )

    def save(self, project_dir: Path) -> Path:
        """持久化到 .fundev/metrics/pipeline-cost.json，返回文件路径。"""
        metrics_dir = project_dir / ".fundev" / "metrics"
        out_path = metrics_dir / "pipeline-cost.json"
        ensure_plain_path(out_path)

        summary = self.get_summary()
        rows = summary.lifecycle()
        payload = {
            "lifecycle": rows,
            "started_at": summary.started_at,
            "completed_at": summary.completed_at,
            "total_duration": round(summary.total_duration, 3),
            "total_input_tokens": summary.total_input_tokens,
            "total_output_tokens": summary.total_output_tokens,
            "total_estimated_cost_usd": summary.total_estimated_cost_usd,
            "phases": {name: asdict(cost) for name, cost in summary.phases.items()},
        }
        atomic_write_text(
            out_path,
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return out_path

    def load(self, project_dir: Path) -> PipelineCost | None:
        """从 .fundev/metrics/pipeline-cost.json 加载，不存在则返回 None。"""
        path = project_dir / ".fundev" / "metrics" / "pipeline-cost.json"
        ensure_plain_path(path)
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None

        try:
            return self._decode(data)
        except (ValueError, TypeError, AttributeError, OverflowError):
            return None

    def _decode(self, data: dict) -> PipelineCost:
        phases: dict[str, PhaseCost] = {}
        for name, raw in data.get("phases", {}).items():
            observed = raw.get("observed", {})
            for key, value in observed.items():
                _validate_measure(key, value)
            phases[name] = PhaseCost(
                observed=observed,
                unpriced_model=raw.get("unpriced_model", False),
                phase=raw.get("phase", name),
                duration_seconds=float(raw.get("duration_seconds", 0)),
                files_read=int(raw.get("files_read", 0)),
                files_written=int(raw.get("files_written", 0)),
                commands_executed=int(raw.get("commands_executed", 0)),
                input_tokens=int(raw.get("input_tokens", 0)),
                output_tokens=int(raw.get("output_tokens", 0)),
                estimated_cost_usd=float(raw.get("estimated_cost_usd", 0)),
                model=raw.get("model", ""),
                started_at=raw.get("started_at", ""),
                completed_at=raw.get("completed_at", ""),
            )

        return PipelineCost(
            phases=phases,
            total_duration=float(data.get("total_duration", 0)),
            total_input_tokens=(
                int(data["total_input_tokens"])
                if data.get("total_input_tokens") is not None
                else None
            ),
            total_output_tokens=(
                int(data["total_output_tokens"])
                if data.get("total_output_tokens") is not None
                else None
            ),
            total_estimated_cost_usd=(
                float(data["total_estimated_cost_usd"])
                if data.get("total_estimated_cost_usd") is not None
                else None
            ),
            started_at=data.get("started_at", ""),
            completed_at=data.get("completed_at", ""),
        )
