#!/usr/bin/env python3
"""
开发：Excellent（11964948@qq.com）
功能：Fundev Web API - FastAPI 后端
作用：提供 REST API 服务，支持项目管理和工作流执行
创建时间：2025-12-30
最后修改：2025-12-30
"""

import asyncio
import json
import logging
import os
import re
import zipfile
from contextlib import nullcontext
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Any, Literal, cast
from urllib.parse import urlencode

import uvicorn
from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, HTTPException, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from fundev import __description__, __version__
from fundev.atomic_io import atomic_write_text
from fundev.baseline_governance import inspect_baseline_governance
from fundev.catalogs import (
    BACKEND_TEMPLATE_CATALOG,
    CICD_PLATFORM_CATALOG,
    CICD_PLATFORM_IDS,
    DOMAIN_CATALOG,
    HOST_TOOL_CATALOG,
    INDUSTRY_CATALOG,
    LANGUAGE_PREFERENCE_CATALOG,
    PIPELINE_FRONTEND_TEMPLATE_CATALOG,
    PIPELINE_FRONTEND_TEMPLATE_IDS,
    PIPELINE_PLATFORM_CATALOG,
    PIPELINE_PLATFORM_IDS,
    init_frontend_catalog,
    pipeline_frontend,
    project_platform_catalog,
)
from fundev.config import ConfigManager
from fundev.evidence_contract import EvidenceStatus
from fundev.experts import (
    list_experts as list_expert_catalog,
)
from fundev.host_doctor import resolve_doctor_targets
from fundev.host_runtime_probe import build_host_runtime_probe
from fundev.host_workflow_context import build_host_workflow_context
from fundev.integrations.manager import IntegrationManager
from fundev.orchestrator import Phase, WorkflowContext, WorkflowEngine
from fundev.policy import PipelinePolicy, PipelinePolicyManager
from fundev.proof_pack import ProofPackBuilder
from fundev.release_readiness import ReleaseReadinessEvaluator
from fundev.review_state import (
    architecture_revision_file,
    baseline_confirmation_file,
    docs_confirmation_file,
    load_architecture_revision,
    load_baseline_confirmation,
    load_docs_confirmation,
    load_preview_confirmation,
    load_quality_revision,
    load_ui_revision,
    load_workflow_state,
    preview_confirmation_file,
    quality_revision_file,
    save_architecture_revision,
    save_baseline_confirmation,
    save_quality_revision,
    save_ui_revision,
    ui_revision_file,
)
from fundev.reviewers.ui_review_evidence import (
    KINDS,
    RUNTIME,
    SOURCE,
    UIResult,
    UIReviewEvidence,
    aggregate_ui_status,
    ui_result_details,
    ui_status_ok,
)
from fundev.runtime_evidence import normalize_competition_evidence
from fundev.state_store import StateStore
from fundev.user_directories import ensure_plain_path
from fundev.web.design_catalog import design_context, digest, read_bytes
from fundev.web.design_changes import DesignChange, Restore, history, prepare, transact
from fundev.web.design_exchange import ImportRequest, import_draft
from fundev.web.inspection import inspect_release, saved_reports
from fundev.web.local_session import local_session
from fundev.web.rate_limit import RateLimitMiddleware
from fundev.workflow_contract import RetiredFlowVariantError
from fundev.workflow_guard import (
    WorkflowGateError,
    collect_docs_artifact_binding,
    preview_gate_status,
    require_docs_confirmation,
    require_preview_confirmation,
    save_bound_docs_confirmation,
    save_bound_preview_confirmation,
)
from fundev.workflow_stage_truth import canonical_stage_for_engine_phase, resolve_engine_phase_names

from .api_host_support import (
    _build_detected_host_decision_card,
    _build_host_runtime_validation_payload,
    _build_host_tool_catalog_payload,
    _build_runtime_evidence_record,
    _build_session_resume_card,
    _collect_host_diagnostics,
    _detect_host_targets,
    _detect_pipeline_summary,
    _explain_detection_details,
    _host_runtime_status_label,
    _public_host_targets,
    _serialize_host_usage_profile,
    _update_host_runtime_validation_state,
    _validate_project_dir,
    run_host_doctor,
)

_api_logger = logging.getLogger("fundev.web.api")

# ==================== 路径安全 ====================


def _validate_run_id(run_id: str) -> str:
    """验证 run_id，防止路径遍历和注入攻击。

    run_id 只允许字母数字、连字符和下划线。
    """
    if not run_id or not re.match(r"^[a-zA-Z0-9_-]+$", run_id):
        raise HTTPException(
            status_code=400,
            detail="run_id 只允许包含字母、数字、连字符和下划线",
        )
    return run_id


# ==================== 数据模型 ====================


class ProjectInitRequest(BaseModel):
    """项目初始化请求"""

    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field("", max_length=5000)
    platform: str = "web"
    frontend: str = "react"
    backend: str = "node"
    domain: str = ""
    industry: str = ""
    language_preferences: list[str] = []
    quality_gate: int = Field(80, ge=0, le=100)
    host_compatibility_min_score: int = Field(80, ge=0, le=100)
    host_compatibility_min_ready_hosts: int = Field(1, ge=0, le=50)
    host_profile_targets: list[str] = []
    host_profile_enforce_selected: bool = False


class ProjectConfigResponse(BaseModel):
    """项目配置响应"""

    name: str
    description: str
    version: str
    platform: str
    frontend: str
    backend: str
    domain: str
    industry: str = ""
    language_preferences: list[str]
    quality_gate: int
    host_compatibility_min_score: int
    host_compatibility_min_ready_hosts: int
    host_profile_targets: list[str]
    host_profile_enforce_selected: bool
    phases: list[str]
    experts: list[str]


class WorkflowRunRequest(BaseModel):
    """工作流运行请求"""

    phases: list[str] | None = None
    quality_gate: int | None = None
    host_compatibility_min_score: int | None = None
    host_compatibility_min_ready_hosts: int | None = None
    host_profile_targets: list[str] | None = None
    host_profile_enforce_selected: bool | None = None
    language_preferences: list[str] | None = None
    name: str | None = None
    description: str | None = None
    platform: str | None = None
    frontend: str | None = None
    backend: str | None = None
    domain: str | None = None
    cicd: str | None = None
    orm: str | None = None
    offline: bool = False


class WorkflowRunResponse(BaseModel):
    """工作流运行响应"""

    status: str
    message: str
    run_id: str | None = None


class WorkflowDocsConfirmationRequest(BaseModel):
    """文档确认状态更新请求"""

    status: Literal["pending_review", "revision_requested", "confirmed"]
    comment: str = ""
    actor: str = "user"


class WorkflowBaselineConfirmationRequest(BaseModel):
    """当前项目基线确认状态更新请求"""

    status: Literal["pending_review", "revision_requested", "confirmed"]
    comment: str = ""
    actor: str = "user"


class WorkflowUIRevisionRequest(BaseModel):
    """UI 改版状态更新请求"""

    status: Literal["pending_review", "revision_requested", "confirmed"]
    comment: str = ""
    actor: str = "user"


class WorkflowPreviewConfirmationRequest(BaseModel):
    """前端预览确认状态更新请求"""

    status: Literal["pending_review", "revision_requested", "confirmed"]
    comment: str = ""
    actor: str = "user"


class WorkflowArchitectureRevisionRequest(BaseModel):
    """架构返工状态更新请求"""

    status: Literal["pending_review", "revision_requested", "confirmed"]
    comment: str = ""
    actor: str = "user"


class WorkflowQualityRevisionRequest(BaseModel):
    """质量返工状态更新请求"""

    status: Literal["pending_review", "revision_requested", "confirmed"]
    comment: str = ""
    actor: str = "user"


class HostRuntimeValidationRequest(BaseModel):
    """宿主真人验收状态更新请求"""

    host: str
    status: Literal["pending", "passed", "failed"]
    comment: str = ""
    actor: str = "user"
    competition_evidence: dict[str, Any] = Field(default_factory=dict)


class PipelinePolicyResponse(BaseModel):
    require_redteam: bool
    require_quality_gate: bool
    require_rehearsal_verify: bool
    min_quality_threshold: int
    allowed_cicd_platforms: list[str]
    require_host_profile: bool
    required_hosts: list[str]
    enforce_required_hosts_ready: bool
    min_required_host_score: int
    policy_file: str
    policy_exists: bool


class PipelinePolicyUpdateRequest(BaseModel):
    preset: str | None = None
    require_redteam: bool | None = None
    require_quality_gate: bool | None = None
    require_rehearsal_verify: bool | None = None
    min_quality_threshold: int | None = None
    allowed_cicd_platforms: list[str] | None = None
    require_host_profile: bool | None = None
    required_hosts: list[str] | None = None
    enforce_required_hosts_ready: bool | None = None
    min_required_host_score: int | None = None


class ParkingLotCreateRequest(BaseModel):
    """新增未决事项请求"""

    title: str
    reason_for_deferral: str
    revisit_trigger: str
    current_compromise: str
    affected_components: list[str] = Field(default_factory=list)
    blocks_delivery: bool = False


class ParkingLotResolveRequest(BaseModel):
    """解除未决事项请求"""

    resolution_notes: str
    resolved_target: str = ""
    status: Literal["resolved", "superseded"] = "resolved"


# ==================== FastAPI 应用 ====================

app = FastAPI(title="Fundev API", description=f"{__description__} - Web API", version=__version__)


@app.exception_handler(RetiredFlowVariantError)
async def _retired_flow_variant(_request: Request, error: RetiredFlowVariantError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": error.to_dict()})


# CORS 配置
_CORS_ORIGINS = os.getenv(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:5173,http://localhost:8080",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _CORS_ORIGINS if o.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Request-ID", "X-Fundev-Key"],
)

app.add_middleware(cast(Any, RateLimitMiddleware))

# ── API Versioning ───────────────────────────────────────
# /api/v1/ is the canonical versioned prefix.
# Legacy /api/ routes remain for backward compatibility but are deprecated.
v1_router = APIRouter(prefix="/api/v1")

# ==================== API Key 认证 ====================

API_KEY_HEADER = APIKeyHeader(name="X-Fundev-Key", auto_error=False)


def get_api_key(api_key: str | None = Security(API_KEY_HEADER)) -> str:
    """Keep the header mandatory, including for loopback requests."""
    if not api_key or not local_session.authorized(api_key):
        raise HTTPException(
            status_code=401,
            detail={"error": "invalid_api_key", "message": "Valid X-Fundev-Key header required."},
        )
    return api_key


@app.post("/api/session/pair", include_in_schema=False)
async def pair_console(request: Request) -> JSONResponse:
    return local_session.exchange(request)


# ==================== 工作流运行状态 ====================

_RUN_STORE: dict[str, dict[str, Any]] = {}
_RUN_STORE_LOCK = Lock()
_RUN_STORE_MAX = 1000


def _evict_run_store() -> None:
    """Evict oldest in-memory run states when store exceeds max size."""
    if len(_RUN_STORE) <= _RUN_STORE_MAX:
        return
    # Remove oldest entries (first N inserted) to stay under limit
    overflow = len(_RUN_STORE) - _RUN_STORE_MAX
    keys_to_remove = list(_RUN_STORE.keys())[:overflow]
    for key in keys_to_remove:
        _RUN_STORE.pop(key, None)


VALID_CICD_PLATFORMS: set[str] = set(CICD_PLATFORM_IDS)
SUPPORTED_BACKEND_TEMPLATES: list[dict[str, str]] = BACKEND_TEMPLATE_CATALOG
SUPPORTED_LANGUAGE_PREFERENCES: list[dict[str, str]] = LANGUAGE_PREFERENCE_CATALOG


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _run_state_dir(project_dir: Path) -> Path:
    return project_dir / ".fundev" / "runs"


def _run_state_file(project_dir: Path, run_id: str) -> Path:
    return _run_state_dir(project_dir) / f"{run_id}.json"


def _load_persisted_run_state(project_dir: Path, run_id: str) -> dict[str, Any] | None:
    path = _run_state_file(project_dir, _validate_run_id(run_id))
    ensure_plain_path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        _api_logger.warning("无法读取运行记录 %s: %s", run_id, exc)
        return None
    if not isinstance(data, dict) or data.get("run_id") != run_id:
        return None
    if (
        data.get("project_dir")
        and Path(str(data["project_dir"])).resolve() != project_dir.resolve()
    ):
        return None
    return data


def _store_run_state(run_id: str, persist_dir: Path | None = None, **fields: Any) -> dict[str, Any]:
    """Serialize transitions across processes, including queued cancel racing startup."""
    lock = StateStore(persist_dir).run_record_lock() if persist_dir is not None else nullcontext()
    with lock, _RUN_STORE_LOCK:
        if persist_dir is not None:
            current = _load_persisted_run_state(persist_dir, run_id)
            if current is None and _run_state_file(persist_dir, run_id).exists():
                raise ValueError("运行记录损坏或项目不匹配")
        else:
            current = _RUN_STORE.get(run_id)
        run = dict(current or {})
        if run.get("status") in {"cancelled", "completed", "failed"}:
            return run
        if fields.get("status") == "cancelling" and run.get("status") == "queued":
            fields.update(
                status="cancelled", message="工作流已取消（未开始执行）", finished_at=_utc_now()
            )
        elif run.get("cancel_requested"):
            fields["cancel_requested"] = True
            if fields.get("status") == "running":
                return run
        run.update(fields)
        run.update(
            run_id=run_id,
            updated_at=_utc_now(),
            status_normalized=_normalize_run_status(run.get("status")),
        )
        if persist_dir is not None:
            atomic_write_text(
                _run_state_file(persist_dir, run_id), json.dumps(run, ensure_ascii=False, indent=2)
            )
        _RUN_STORE[run_id] = dict(run)
        _evict_run_store()
        return run


def _get_run_state(run_id: str, project_dir: Path | None = None) -> dict[str, Any] | None:
    if project_dir is not None:
        # Atomic replacement gives readers a whole snapshot, even in another worker.
        return _load_persisted_run_state(project_dir, run_id)
    with _RUN_STORE_LOCK:
        run = _RUN_STORE.get(run_id)
        return None if run is None else dict(run)


def _list_persisted_runs(project_dir: Path, limit: int = 20) -> list[dict[str, Any]]:
    state_dir = _run_state_dir(project_dir)
    if not state_dir.exists():
        return []

    runs: list[dict[str, Any]] = []
    files = sorted(state_dir.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True)
    for file_path in files[:limit]:
        data: dict[str, Any] | None = None
        try:
            loaded = json.loads(file_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data = loaded
        except Exception as e:
            _api_logger.debug(f"Failed to load persisted run file {file_path.name}: {e}")
            data = None
        if data is not None:
            runs.append(data)
    return runs


def _with_pipeline_summary(run: dict[str, Any], project_dir: Path) -> dict[str, Any]:
    enriched = dict(run)
    enriched["status_normalized"] = _normalize_run_status(enriched.get("status"))
    enriched["pipeline_summary"] = _detect_pipeline_summary(project_dir, run)
    return enriched


def _is_cancel_requested(run_id: str, project_dir: Path | None = None) -> bool:
    run = _get_run_state(run_id, project_dir)
    return run is None or bool(run.get("cancel_requested")) or run.get("status") == "cancelled"


def _normalize_run_status(status: Any) -> str:
    normalized = str(status or "").strip().lower()
    if normalized in {"success", "completed"}:
        return "completed"
    if normalized in {"failed"}:
        return "failed"
    if normalized in {"cancelled"}:
        return "cancelled"
    if normalized in {
        "running",
        "cancelling",
        "waiting_confirmation",
        "waiting_preview_confirmation",
        "waiting_ui_revision",
        "waiting_architecture_revision",
        "waiting_quality_revision",
    }:
        return "running"
    if normalized in {"queued"}:
        return "queued"
    return "unknown"


def _sanitize_run_payload(value: Any, depth: int = 0) -> Any:
    """将阶段输出裁剪为可安全持久化的 JSON 结构。"""
    if depth > 4:
        return "<truncated>"

    if value is None or isinstance(value, bool | int | float):
        return value

    if isinstance(value, str):
        return value[:500] if len(value) > 500 else value

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for idx, (k, v) in enumerate(value.items()):
            if idx >= 80:
                out["__truncated__"] = True
                break
            out[str(k)] = _sanitize_run_payload(v, depth + 1)
        return out

    if isinstance(value, list | tuple | set):
        out_list = []
        for idx, item in enumerate(value):
            if idx >= 120:
                out_list.append("<truncated>")
                break
            out_list.append(_sanitize_run_payload(item, depth + 1))
        return out_list

    return str(value)


def _collect_workflow_artifact_files(project_dir_path: Path) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()

    def _append(path: Path) -> None:
        resolved = path.resolve()
        if resolved in seen or not resolved.exists() or not resolved.is_file():
            return
        seen.add(resolved)
        files.append(resolved)

    output_dir = project_dir_path / "output"
    if output_dir.exists():
        for pattern in (
            "**/*.md",
            "**/*.json",
            "**/*.html",
            "**/*.css",
            "**/*.js",
            "**/*.yml",
            "**/*.yaml",
            "**/*.png",
        ):
            for file_path in output_dir.glob(pattern):
                _append(file_path)

    for direct in (
        project_dir_path / ".env.deploy.example",
        project_dir_path / ".gitlab-ci.yml",
        project_dir_path / ".azure-pipelines.yml",
        project_dir_path / "Jenkinsfile",
        project_dir_path / "bitbucket-pipelines.yml",
        project_dir_path / "Dockerfile",
        project_dir_path / "docker-compose.yml",
        project_dir_path / ".dockerignore",
    ):
        _append(direct)

    github_dir = project_dir_path / ".github" / "workflows"
    if github_dir.exists():
        for file_path in github_dir.glob("*.yml"):
            _append(file_path)

    k8s_dir = project_dir_path / "k8s"
    if k8s_dir.exists():
        for file_path in k8s_dir.glob("*.yaml"):
            _append(file_path)

    return files


def _resolve_run_project_dir(run_id: str, project_dir: str) -> tuple[dict[str, Any], Path]:
    requested_project_dir = _validate_project_dir(project_dir)
    run = _get_run_state(run_id, requested_project_dir)
    if run is None:
        raise HTTPException(status_code=404, detail=f"运行记录不存在: {run_id}")
    run_project_dir = Path(run.get("project_dir") or requested_project_dir).resolve()
    return run, run_project_dir


def _run_ui_evidence(project_dir: Path, run_id: str) -> UIReviewEvidence | None:
    config = ConfigManager(project_dir).load()
    evidence = UIReviewEvidence(
        project_dir,
        config.name or project_dir.name,
        required=str(config.frontend or "").strip().lower() not in {"", "none"},
    )
    runtime = evidence.result(RUNTIME)
    if not evidence.required or runtime.payload.get("workflow_run_id") == run_id:
        return evidence
    return None


def _current_ui_screenshot(evidence: UIReviewEvidence | None) -> tuple[Path, str] | None:
    if evidence is None:
        return None
    screenshots = evidence.result(RUNTIME).payload.get("screenshots", [])
    if not screenshots:
        return None
    item = next(
        (capture for capture in screenshots if capture["viewport"]["device"] == "desktop"),
        screenshots[0],
    )
    # The shared validator has checked the confirmed device scope, bytes and run binding.
    return evidence.project / item["file"]["path"], str(item["media_type"])


def _extract_frontend_governance_summary(payload: dict[str, Any]) -> dict[str, str]:
    summary_payload = payload.get("summary", {}) if isinstance(payload.get("summary"), dict) else {}
    executive_summary = str(summary_payload.get("executive_summary", "")).strip()
    if not executive_summary:
        return {"state": "unknown", "message": ""}
    if "契约冻结" in executive_summary:
        return {
            "state": "contract_freeze_incomplete",
            "message": executive_summary,
        }
    if "source/runtime 证据漂移" in executive_summary:
        return {
            "state": "source_runtime_drift",
            "message": executive_summary,
        }
    if "runtime 证明" in executive_summary:
        return {
            "state": "runtime_execution_missing",
            "message": executive_summary,
        }
    if "源码/预览落地" in executive_summary:
        return {
            "state": "source_execution_missing",
            "message": executive_summary,
        }
    if "UI 阶段" in executive_summary:
        return {"state": "ready", "message": executive_summary}
    return {"state": "unknown", "message": executive_summary}


def _extract_compliance_governance_summary(payload: dict[str, Any]) -> dict[str, str]:
    summary_payload = payload.get("summary", {}) if isinstance(payload.get("summary"), dict) else {}
    executive_summary = str(summary_payload.get("executive_summary", "")).strip()
    if not executive_summary:
        return {"state": "unknown", "message": ""}
    if "合规链当前优先卡在证据状态" in executive_summary:
        return {"state": "artifact_gap", "message": executive_summary}
    if "合规链证据已齐，但内容仍未达标" in executive_summary:
        return {"state": "content_gap", "message": executive_summary}
    if "合规链证据与内容检查当前均已闭环" in executive_summary:
        return {"state": "ready", "message": executive_summary}
    return {"state": "unknown", "message": executive_summary}


def _normalize_string_list(values: list[str] | None) -> list[str]:
    if values is None:
        return []
    return [str(item).strip() for item in values if str(item).strip()]


def _build_policy_response(
    policy: PipelinePolicy, manager: PipelinePolicyManager
) -> dict[str, Any]:
    return {
        "require_redteam": policy.require_redteam,
        "require_quality_gate": policy.require_quality_gate,
        "require_rehearsal_verify": policy.require_rehearsal_verify,
        "min_quality_threshold": policy.min_quality_threshold,
        "allowed_cicd_platforms": policy.allowed_cicd_platforms,
        "require_host_profile": policy.require_host_profile,
        "required_hosts": policy.required_hosts,
        "enforce_required_hosts_ready": policy.enforce_required_hosts_ready,
        "min_required_host_score": policy.min_required_host_score,
        "policy_file": str(manager.policy_path),
        "policy_exists": manager.policy_path.exists(),
    }


# ==================== API 路由 ====================
# NOTE: Routes below use /api/ prefix for backward compatibility.
# The canonical prefix is /api/v1/ — see v1_router above.


@app.get("/api/health")
@v1_router.get("/health")
@app.get("/health")  # Alias for k8s probes and load balancers
async def health_check(request: Request):
    """健康检查。仅报告授权状态，不返回凭据。"""
    return {
        "status": "healthy",
        "version": __version__,
        "auth_mode": local_session.mode,
        "authorized": local_session.authorized(request.headers.get("X-Fundev-Key")),
    }


@app.get("/api/config")
@v1_router.get("/config")
async def get_config(project_dir: str = ".") -> dict:
    """获取项目配置"""
    try:
        project_dir_path = _validate_project_dir(project_dir)
        manager = ConfigManager(project_dir_path)
        if not manager.exists():
            raise HTTPException(status_code=404, detail="项目未初始化")

        config = manager.config
        return {
            "name": config.name,
            "description": config.description,
            "version": config.version,
            "platform": config.platform,
            "frontend": config.frontend,
            "backend": config.backend,
            "database": config.database,
            "domain": config.domain,
            "industry": config.industry,
            "language_preferences": config.language_preferences,
            "quality_gate": config.quality_gate,
            "host_compatibility_min_score": config.host_compatibility_min_score,
            "host_compatibility_min_ready_hosts": config.host_compatibility_min_ready_hosts,
            "host_profile_targets": config.host_profile_targets,
            "host_profile_enforce_selected": config.host_profile_enforce_selected,
            "phases": config.phases,
            "experts": config.experts,
            "output_dir": config.output_dir,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/policy", response_model=PipelinePolicyResponse)
async def get_policy(project_dir: str = ".") -> dict[str, Any]:
    """获取 pipeline policy"""
    try:
        project_dir_path = _validate_project_dir(project_dir)
        manager = PipelinePolicyManager(project_dir_path)
        policy = manager.load()
        return _build_policy_response(policy=policy, manager=manager)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/policy/presets")
async def list_policy_presets() -> dict[str, Any]:
    """列出可用策略预设"""
    return {
        "presets": [
            {
                "id": "default",
                "description": "默认策略（兼顾灵活性）",
            },
            {
                "id": "balanced",
                "description": "团队协作增强（要求 host profile）",
            },
            {
                "id": "enterprise",
                "description": "商业级强治理（更高质量阈值 + host profile，可按项目配置关键宿主）",
            },
        ]
    }


@app.put("/api/policy", response_model=PipelinePolicyResponse, dependencies=[Depends(get_api_key)])
async def update_policy(
    request: PipelinePolicyUpdateRequest,
    project_dir: str = ".",
) -> dict[str, Any]:
    """更新 pipeline policy"""
    try:
        project_dir_path = _validate_project_dir(project_dir)
        manager = PipelinePolicyManager(project_dir_path)
        preset_name = request.preset.strip().lower() if isinstance(request.preset, str) else ""
        if preset_name:
            current = manager.build_preset(preset_name)
        else:
            current = manager.load()

        min_quality_threshold = current.min_quality_threshold
        if request.min_quality_threshold is not None:
            if request.min_quality_threshold < 0 or request.min_quality_threshold > 100:
                raise HTTPException(
                    status_code=400, detail="min_quality_threshold 必须在 0-100 之间"
                )
            min_quality_threshold = request.min_quality_threshold

        allowed_cicd_platforms = current.allowed_cicd_platforms
        if request.allowed_cicd_platforms is not None:
            normalized = _normalize_string_list(request.allowed_cicd_platforms)
            if not normalized:
                raise HTTPException(status_code=400, detail="allowed_cicd_platforms 不能为空")
            invalid = [item for item in normalized if item not in VALID_CICD_PLATFORMS]
            if invalid:
                raise HTTPException(
                    status_code=400,
                    detail=f"无效 CI/CD 平台: {', '.join(invalid)}",
                )
            allowed_cicd_platforms = normalized

        required_hosts = current.required_hosts
        if request.required_hosts is not None:
            normalized_hosts = _normalize_string_list(request.required_hosts)
            allowed_hosts = {item["id"] for item in HOST_TOOL_CATALOG}
            invalid_hosts = [item for item in normalized_hosts if item not in allowed_hosts]
            if invalid_hosts:
                raise HTTPException(
                    status_code=400,
                    detail=f"无效宿主: {', '.join(invalid_hosts)}",
                )
            required_hosts = normalized_hosts

        min_required_host_score = current.min_required_host_score
        if request.min_required_host_score is not None:
            if request.min_required_host_score < 0 or request.min_required_host_score > 100:
                raise HTTPException(
                    status_code=400, detail="min_required_host_score 必须在 0-100 之间"
                )
            min_required_host_score = request.min_required_host_score

        updated = PipelinePolicy(
            require_redteam=(
                request.require_redteam
                if request.require_redteam is not None
                else current.require_redteam
            ),
            require_quality_gate=(
                request.require_quality_gate
                if request.require_quality_gate is not None
                else current.require_quality_gate
            ),
            require_rehearsal_verify=(
                request.require_rehearsal_verify
                if request.require_rehearsal_verify is not None
                else current.require_rehearsal_verify
            ),
            min_quality_threshold=min_quality_threshold,
            allowed_cicd_platforms=allowed_cicd_platforms,
            require_host_profile=(
                request.require_host_profile
                if request.require_host_profile is not None
                else current.require_host_profile
            ),
            required_hosts=required_hosts,
            enforce_required_hosts_ready=(
                request.enforce_required_hosts_ready
                if request.enforce_required_hosts_ready is not None
                else current.enforce_required_hosts_ready
            ),
            min_required_host_score=min_required_host_score,
        )
        manager.save(updated)
        return _build_policy_response(policy=updated, manager=manager)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/init", dependencies=[Depends(get_api_key)])
@v1_router.post("/init", dependencies=[Depends(get_api_key)])
async def init_project(request: ProjectInitRequest, project_dir: str = ".") -> dict:
    """初始化项目"""
    try:
        project_dir_path = _validate_project_dir(project_dir)
        manager = ConfigManager(project_dir_path)
        if manager.exists():
            raise HTTPException(status_code=400, detail="项目已初始化")

        config = manager.create(
            name=request.name,
            description=request.description,
            platform=request.platform,
            frontend=request.frontend,
            backend=request.backend,
            domain=request.domain,
            industry=request.industry,
            language_preferences=request.language_preferences,
            quality_gate=request.quality_gate,
            host_compatibility_min_score=request.host_compatibility_min_score,
            host_compatibility_min_ready_hosts=request.host_compatibility_min_ready_hosts,
            host_profile_targets=request.host_profile_targets,
            host_profile_enforce_selected=request.host_profile_enforce_selected,
        )

        return {
            "status": "success",
            "message": "项目已初始化",
            "config": {
                "name": config.name,
                "platform": config.platform,
                "frontend": config.frontend,
                "backend": config.backend,
                "industry": config.industry,
                "domain": config.domain,
            },
        }
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/config", dependencies=[Depends(get_api_key)])
async def update_config(updates: dict, project_dir: str = ".") -> dict:
    """更新项目配置"""
    try:
        project_dir_path = _validate_project_dir(project_dir)
        manager = ConfigManager(project_dir_path)
        if not manager.exists():
            raise HTTPException(status_code=404, detail="项目未初始化")

        config = manager.update(**updates)
        return {"status": "success", "config": config.__dict__}
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/workflow/run", dependencies=[Depends(get_api_key)])
@v1_router.post("/workflow/run", dependencies=[Depends(get_api_key)])
async def run_workflow(
    request: WorkflowRunRequest, background_tasks: BackgroundTasks, project_dir: str = "."
) -> WorkflowRunResponse:
    """运行工作流"""
    try:
        project_dir_path = _validate_project_dir(project_dir)
        manager = ConfigManager(project_dir_path)
        if not manager.exists():
            raise HTTPException(status_code=404, detail="项目未初始化")
        load_workflow_state(project_dir_path)  # Reject retired state before config or run writes.

        # 更新门禁配置
        workflow_updates: dict[str, Any] = {}
        if request.quality_gate is not None:
            workflow_updates["quality_gate"] = request.quality_gate
        if request.host_compatibility_min_score is not None:
            workflow_updates["host_compatibility_min_score"] = request.host_compatibility_min_score
        if request.host_compatibility_min_ready_hosts is not None:
            workflow_updates["host_compatibility_min_ready_hosts"] = (
                request.host_compatibility_min_ready_hosts
            )
        if request.host_profile_targets is not None:
            workflow_updates["host_profile_targets"] = request.host_profile_targets
        if request.host_profile_enforce_selected is not None:
            workflow_updates["host_profile_enforce_selected"] = (
                request.host_profile_enforce_selected
            )
        if request.language_preferences is not None:
            workflow_updates["language_preferences"] = request.language_preferences
        config = manager.config
        effective_tech_stack = {
            "platform": request.platform or config.platform,
            "frontend": request.frontend or config.frontend,
            "backend": request.backend or config.backend,
        }

        if effective_tech_stack["platform"] not in PIPELINE_PLATFORM_IDS:
            raise HTTPException(
                status_code=400,
                detail=f"目标平台 {effective_tech_stack['platform']} 可用于项目描述，当前工作流暂无对应模板。",
            )

        frontend = effective_tech_stack["frontend"]
        if pipeline_frontend(frontend) not in PIPELINE_FRONTEND_TEMPLATE_IDS:
            raise HTTPException(
                status_code=400,
                detail=f"当前工作流没有 {frontend} 对应的前端模板，已保留项目配置。",
            )

        # 解析阶段
        phases = None
        requested_phase_names = None
        if request.phases:
            phase_map = {
                "discovery": Phase.DISCOVERY,
                "intelligence": Phase.INTELLIGENCE,
                "drafting": Phase.DRAFTING,
                "redteam": Phase.REDTEAM,
                "qa": Phase.QA,
                "delivery": Phase.DELIVERY,
                "deployment": Phase.DEPLOYMENT,
            }
            requested_phase_names = list(request.phases)
            resolved_phase_names = resolve_engine_phase_names(requested_phase_names)
            invalid_phases = [p for p in resolved_phase_names if p not in phase_map]
            if invalid_phases:
                raise HTTPException(
                    status_code=400, detail=f"无效阶段: {', '.join(invalid_phases)}"
                )
            phases = [phase_map[p] for p in resolved_phase_names]
        else:
            requested_phase_names = list(manager.config.phases)

        # 确认门禁对最终阶段列表统一执行：不传 phases（走 config 默认全阶段）同样受
        # docs/preview 确认约束，堵住默认路径绕过（governance-remediation-2026-09 批 B）。
        require_docs_confirmation(
            project_dir_path,
            action="workflow_run",
            requested_phases=requested_phase_names,
            require_context=False,
        )
        require_preview_confirmation(
            project_dir_path,
            action="workflow_run",
            requested_phases=requested_phase_names,
            require_context=True,
            tech_stack=effective_tech_stack,
        )

        # A rejected start must leave the user's YAML byte-for-byte intact.
        # Skip a no-op save too, since serializing defaults loses comments.
        changes = {
            key: value for key, value in workflow_updates.items() if getattr(config, key) != value
        }
        if changes:
            config = manager.update(**changes)

        # 生成运行 ID
        import uuid

        run_id = uuid.uuid4().hex

        _store_run_state(
            run_id,
            persist_dir=project_dir_path,
            status="queued",
            project_dir=str(project_dir_path),
            requested_phases=requested_phase_names,
            completed_phases=[],
            progress=0,
            message="工作流排队中",
            cancel_requested=False,
            error=None,
            started_at=_utc_now(),
            finished_at=None,
            results=[],
        )

        # 后台运行工作流
        async def _run_workflow_background() -> None:
            claimed = _store_run_state(
                run_id,
                persist_dir=project_dir_path,
                status="running",
                message="工作流运行中",
                progress=5,
            )
            if claimed.get("status") != "running":
                return
            try:
                engine = WorkflowEngine(project_dir_path)
                context = WorkflowContext(
                    project_dir=project_dir_path,
                    config=manager,
                    user_input={
                        "name": request.name or config.name or project_dir_path.name,
                        "description": (
                            request.description
                            if request.description is not None
                            else config.description
                        ),
                        **effective_tech_stack,
                        "domain": request.domain if request.domain is not None else config.domain,
                        "language_preferences": (
                            request.language_preferences
                            if request.language_preferences is not None
                            else config.language_preferences
                        ),
                        "cicd": request.cicd or "github",
                        "orm": request.orm,
                        "offline": request.offline,
                        "quality_threshold": request.quality_gate,
                        "host_compatibility_min_score": (
                            request.host_compatibility_min_score
                            if request.host_compatibility_min_score is not None
                            else config.host_compatibility_min_score
                        ),
                        "host_compatibility_min_ready_hosts": (
                            request.host_compatibility_min_ready_hosts
                            if request.host_compatibility_min_ready_hosts is not None
                            else config.host_compatibility_min_ready_hosts
                        ),
                        "host_profile_targets": (
                            request.host_profile_targets
                            if request.host_profile_targets is not None
                            else config.host_profile_targets
                        ),
                        "host_profile_enforce_selected": (
                            request.host_profile_enforce_selected
                            if request.host_profile_enforce_selected is not None
                            else config.host_profile_enforce_selected
                        ),
                    },
                )
                context.metadata["workflow_run_id"] = run_id
                results = await engine.run(
                    phases=phases,
                    context=context,
                    stop_requested=lambda: _is_cancel_requested(run_id, project_dir_path),
                )

                planned = max(len(requested_phase_names or []), 1)
                completed = []
                serialized_results = []
                for phase, result in results.items():
                    if result.success:
                        completed.append(phase.value)
                    serialized_results.append(
                        {
                            "phase": phase.value,
                            "success": result.success,
                            "duration": result.duration,
                            "quality_score": result.quality_score,
                            "errors": list(result.errors or []),
                            "output": _sanitize_run_payload(result.output),
                        }
                    )

                all_success = (
                    all(item["success"] for item in serialized_results)
                    if serialized_results
                    else True
                )
                progress = min(100, int(len(completed) / planned * 100))
                if _is_cancel_requested(run_id, project_dir_path) and not (
                    all_success and progress == 100
                ):
                    status = "cancelled"
                    message = "工作流已取消"
                else:
                    status = "completed" if all_success and progress >= 100 else "failed"
                    message = "工作流执行完成" if status == "completed" else "工作流执行失败"

                _store_run_state(
                    run_id,
                    persist_dir=project_dir_path,
                    status=status,
                    message=message,
                    completed_phases=completed,
                    progress=progress,
                    results=serialized_results,
                    finished_at=_utc_now(),
                )
            except asyncio.CancelledError:
                _store_run_state(
                    run_id,
                    persist_dir=project_dir_path,
                    status="cancelled",
                    cancel_requested=True,
                    message="后台工作流已停止",
                    finished_at=_utc_now(),
                )
                raise
            except WorkflowGateError as exc:
                cancel_requested = _is_cancel_requested(run_id, project_dir_path)
                _store_run_state(
                    run_id,
                    persist_dir=project_dir_path,
                    status="cancelled" if cancel_requested else "waiting_confirmation",
                    message=(
                        "工作流已取消" if cancel_requested else "工作流停在确认门，等待有效确认"
                    ),
                    cancel_requested=cancel_requested,
                    error=str(exc),
                    gate_error=exc.to_dict(),
                    finished_at=_utc_now(),
                )
            except Exception as e:
                cancel_requested = _is_cancel_requested(run_id, project_dir_path)
                status = "cancelled" if cancel_requested else "failed"
                message = "工作流已取消" if cancel_requested else "工作流执行异常"
                _store_run_state(
                    run_id,
                    persist_dir=project_dir_path,
                    status=status,
                    message=message,
                    cancel_requested=cancel_requested,
                    error=str(e),
                    finished_at=_utc_now(),
                )

        def _run_workflow_background_sync() -> None:
            asyncio.run(_run_workflow_background())

        background_tasks.add_task(_run_workflow_background_sync)

        return WorkflowRunResponse(
            status="started", message=f"工作流已启动 (ID: {run_id})", run_id=run_id
        )

    except (HTTPException, RetiredFlowVariantError):
        raise
    except WorkflowGateError as e:
        raise HTTPException(status_code=409, detail=e.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflow/summary")
@v1_router.get("/workflow/summary")
def get_project_summary(project_dir: str = ".") -> dict[str, Any]:
    """Project state is independent of the console's optional execution history."""
    root = _validate_project_dir(project_dir)
    summary = _detect_pipeline_summary(root)
    return {"project_dir": str(root), "pipeline_summary": summary}


@app.get("/api/workflow/document", dependencies=[Depends(get_api_key)])
def read_project_document(name: str, project_dir: str = ".") -> dict[str, str]:
    root = _validate_project_dir(project_dir)
    if not name.endswith(("-prd.md", "-architecture.md", "-uiux.md")) or any(
        char in name for char in ("/", "\\", ":", "\0")
    ):
        raise HTTPException(400, "无效的文档名")
    path = root / "output" / name
    try:
        ensure_plain_path(path)
        binding = collect_docs_artifact_binding(root)
        if str(path) not in binding["files"] or not path.is_file():
            raise HTTPException(404, "文档未绑定到当前项目，请刷新。")
        with path.open("rb") as stream:
            content = stream.read(8 * 1024 * 1024 + 1)
        if len(content) > 8 * 1024 * 1024:
            raise HTTPException(413, "文档超过 8 MiB 预览上限。")
        return {"body": content.decode("utf-8-sig")}
    except (OSError, ValueError) as exc:
        raise HTTPException(400, "无法安全读取项目文档。") from exc


@app.get("/api/workflow/status/{run_id}")
@v1_router.get("/workflow/status/{run_id}")
def get_workflow_status(run_id: str, project_dir: str = ".") -> dict:
    """获取工作流状态"""
    run_id = _validate_run_id(run_id)
    project_dir_path = _validate_project_dir(project_dir)
    run = _get_run_state(run_id, project_dir_path)
    if run is None:
        raise HTTPException(status_code=404, detail=f"运行记录不存在: {run_id}")
    # Reading a historical run must not rewrite it or move it to the front of history.
    return _with_pipeline_summary(run, project_dir_path)


@app.get("/api/workflow/docs-confirmation")
@v1_router.get("/workflow/docs-confirmation")
async def get_workflow_docs_confirmation(project_dir: str = ".") -> dict:
    """获取三文档确认状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = load_docs_confirmation(project_dir_path) or {}
    gate_state = require_docs_confirmation(
        project_dir_path,
        action="docs_confirmation_status",
        requested_phases=[],
        require_context=False,
    )
    return {
        "project_dir": str(project_dir_path),
        "status": str(payload.get("status", "")).strip() or "pending_review",
        "comment": str(payload.get("comment", "")).strip(),
        "actor": str(payload.get("actor", "")).strip(),
        "run_id": str(payload.get("run_id", "")).strip(),
        "updated_at": str(payload.get("updated_at", "")).strip(),
        "artifact_binding": payload.get("artifact_binding", {}),
        "current_artifact_binding": gate_state.get("artifact_binding", {}),
        "binding_matches_current": gate_state.get("binding_matches_current", True),
        "ledger_entry": gate_state.get("ledger_entry", {}),
        "exists": bool(payload),
        "file_path": str(docs_confirmation_file(project_dir_path)),
    }


@app.get("/api/workflow/baseline-confirmation")
@v1_router.get("/workflow/baseline-confirmation")
def get_workflow_baseline_confirmation(project_dir: str = ".") -> dict:
    """获取当前项目基线确认状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = load_baseline_confirmation(project_dir_path) or {}
    status = str(payload.get("status", "")).strip() or "pending_review"
    baseline_governance = inspect_baseline_governance(project_dir_path)
    workflow_context = build_host_workflow_context(project_dir_path)
    return {
        "project_dir": str(project_dir_path),
        "status": status,
        "comment": str(payload.get("comment", "")).strip(),
        "actor": str(payload.get("actor", "")).strip(),
        "run_id": str(payload.get("run_id", "")).strip(),
        "updated_at": str(payload.get("updated_at", "")).strip(),
        "exists": bool(payload),
        "file_path": str(baseline_confirmation_file(project_dir_path)),
        "baseline_governance": baseline_governance,
        "workflow_context": workflow_context,
        "host_guidance": {
            "summary": str(baseline_governance.get("host_guidance_summary", "")).strip()
            or "已有项目先 baseline，再由用户确认 baseline，之后才继续差量文档与实现。",
            "next_host_action": (
                "回到宿主里说“继续当前流程”"
                if status == "confirmed"
                else "回到宿主里说“baseline 确认，可以继续当前流程”"
            ),
            "fallback_text_entry": str(baseline_governance.get("fallback_text_entry", "")).strip()
            or (
                "fundev: 继续当前流程"
                if status == "confirmed"
                else "fundev: baseline 确认，可以继续当前流程"
            ),
        },
    }


@app.post("/api/workflow/baseline-confirmation", dependencies=[Depends(get_api_key)])
@v1_router.post("/workflow/baseline-confirmation", dependencies=[Depends(get_api_key)])
async def update_workflow_baseline_confirmation(
    request: WorkflowBaselineConfirmationRequest,
    project_dir: str = ".",
    run_id: str = "",
) -> dict:
    """更新当前项目基线确认状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = {
        "status": request.status,
        "comment": request.comment.strip(),
        "actor": request.actor.strip() or "user",
        "run_id": run_id.strip(),
    }
    file_path = save_baseline_confirmation(project_dir_path, payload)
    baseline_governance = inspect_baseline_governance(project_dir_path)
    workflow_context = build_host_workflow_context(project_dir_path)
    return {
        "status": request.status,
        "comment": payload["comment"],
        "actor": payload["actor"],
        "run_id": payload["run_id"],
        "updated_at": (load_baseline_confirmation(project_dir_path) or {}).get("updated_at", ""),
        "file_path": str(file_path),
        "baseline_governance": baseline_governance,
        "workflow_context": workflow_context,
        "host_guidance": {
            "summary": str(baseline_governance.get("host_guidance_summary", "")).strip()
            or (
                "baseline confirmation 已更新；确认完成后，回到宿主继续当前流程。"
                if request.status == "confirmed"
                else "baseline confirmation 已更新；在宿主里先完成 baseline 确认，再继续当前流程。"
            ),
            "next_host_action": (
                "回到宿主里说“继续当前流程”"
                if request.status == "confirmed"
                else "回到宿主里说“baseline 确认，可以继续当前流程”"
            ),
        },
    }


@app.post("/api/workflow/docs-confirmation", dependencies=[Depends(get_api_key)])
@v1_router.post("/workflow/docs-confirmation", dependencies=[Depends(get_api_key)])
async def update_workflow_docs_confirmation(
    request: WorkflowDocsConfirmationRequest,
    project_dir: str = ".",
    run_id: str = "",
) -> dict:
    """更新三文档确认状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = {
        "status": request.status,
        "comment": request.comment.strip(),
        "actor": request.actor.strip() or "user",
        "run_id": run_id.strip(),
    }
    try:
        file_path, ledger_entry = save_bound_docs_confirmation(project_dir_path, payload)
    except WorkflowGateError as exc:
        raise HTTPException(status_code=409, detail=exc.to_dict()) from exc
    saved_payload = load_docs_confirmation(project_dir_path) or {}
    return {
        "status": request.status,
        "comment": payload["comment"],
        "actor": payload["actor"],
        "run_id": payload["run_id"],
        "updated_at": saved_payload.get("updated_at", ""),
        "artifact_binding": saved_payload.get("artifact_binding", {}),
        "current_artifact_binding": saved_payload.get("artifact_binding", {}),
        "binding_matches_current": True,
        "ledger_entry": ledger_entry,
        "file_path": str(file_path),
    }


@app.get("/api/workflow/preview-confirmation")
@v1_router.get("/workflow/preview-confirmation")
async def get_workflow_preview_confirmation(project_dir: str = ".") -> dict:
    """获取前端预览确认状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = load_preview_confirmation(project_dir_path) or {}
    gate_state = preview_gate_status(project_dir_path)
    return {
        "project_dir": str(project_dir_path),
        "status": str(payload.get("status", "")).strip() or "pending_review",
        "comment": str(payload.get("comment", "")).strip(),
        "actor": str(payload.get("actor", "")).strip(),
        "run_id": str(payload.get("run_id", "")).strip(),
        "updated_at": str(payload.get("updated_at", "")).strip(),
        "artifact_binding": payload.get("artifact_binding", {}),
        "current_artifact_binding": gate_state.get("artifact_binding", {}),
        "binding_matches_current": gate_state.get("binding_matches_current", True),
        "ledger_entry": gate_state.get("ledger_entry", {}),
        "exists": bool(payload),
        "file_path": str(preview_confirmation_file(project_dir_path)),
    }


@app.post("/api/workflow/preview-confirmation", dependencies=[Depends(get_api_key)])
@v1_router.post("/workflow/preview-confirmation", dependencies=[Depends(get_api_key)])
async def update_workflow_preview_confirmation(
    request: WorkflowPreviewConfirmationRequest,
    project_dir: str = ".",
    run_id: str = "",
) -> dict:
    """更新前端预览确认状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = {
        "status": request.status,
        "comment": request.comment.strip(),
        "actor": request.actor.strip() or "user",
        "run_id": run_id.strip(),
    }
    try:
        file_path, ledger_entry = save_bound_preview_confirmation(project_dir_path, payload)
    except WorkflowGateError as exc:
        raise HTTPException(status_code=409, detail=exc.to_dict()) from exc
    saved_payload = load_preview_confirmation(project_dir_path) or {}
    return {
        "status": request.status,
        "comment": payload["comment"],
        "actor": payload["actor"],
        "run_id": payload["run_id"],
        "updated_at": saved_payload.get("updated_at", ""),
        "artifact_binding": saved_payload.get("artifact_binding", {}),
        "current_artifact_binding": saved_payload.get("artifact_binding", {}),
        "binding_matches_current": True,
        "ledger_entry": ledger_entry,
        "file_path": str(file_path),
    }


@app.get("/api/workflow/ui-revision")
async def get_workflow_ui_revision(project_dir: str = ".") -> dict:
    """获取 UI 改版状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = load_ui_revision(project_dir_path) or {}
    return {
        "project_dir": str(project_dir_path),
        "status": str(payload.get("status", "")).strip() or "pending_review",
        "comment": str(payload.get("comment", "")).strip(),
        "actor": str(payload.get("actor", "")).strip(),
        "run_id": str(payload.get("run_id", "")).strip(),
        "updated_at": str(payload.get("updated_at", "")).strip(),
        "exists": bool(payload),
        "file_path": str(ui_revision_file(project_dir_path)),
    }


@app.post("/api/workflow/ui-revision", dependencies=[Depends(get_api_key)])
async def update_workflow_ui_revision(
    request: WorkflowUIRevisionRequest,
    project_dir: str = ".",
    run_id: str = "",
) -> dict:
    """更新 UI 改版状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = {
        "status": request.status,
        "comment": request.comment.strip(),
        "actor": request.actor.strip() or "user",
        "run_id": run_id.strip(),
    }
    file_path = save_ui_revision(project_dir_path, payload)
    return {
        "status": request.status,
        "comment": payload["comment"],
        "actor": payload["actor"],
        "run_id": payload["run_id"],
        "updated_at": (load_ui_revision(project_dir_path) or {}).get("updated_at", ""),
        "file_path": str(file_path),
    }


@app.get("/api/workflow/architecture-revision")
async def get_workflow_architecture_revision(project_dir: str = ".") -> dict:
    """获取架构返工状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = load_architecture_revision(project_dir_path) or {}
    return {
        "project_dir": str(project_dir_path),
        "status": str(payload.get("status", "")).strip() or "pending_review",
        "comment": str(payload.get("comment", "")).strip(),
        "actor": str(payload.get("actor", "")).strip(),
        "run_id": str(payload.get("run_id", "")).strip(),
        "updated_at": str(payload.get("updated_at", "")).strip(),
        "exists": bool(payload),
        "file_path": str(architecture_revision_file(project_dir_path)),
    }


@app.post("/api/workflow/architecture-revision", dependencies=[Depends(get_api_key)])
async def update_workflow_architecture_revision(
    request: WorkflowArchitectureRevisionRequest,
    project_dir: str = ".",
    run_id: str = "",
) -> dict:
    """更新架构返工状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = {
        "status": request.status,
        "comment": request.comment.strip(),
        "actor": request.actor.strip() or "user",
        "run_id": run_id.strip(),
    }
    file_path = save_architecture_revision(project_dir_path, payload)
    return {
        "status": request.status,
        "comment": payload["comment"],
        "actor": payload["actor"],
        "run_id": payload["run_id"],
        "updated_at": (load_architecture_revision(project_dir_path) or {}).get("updated_at", ""),
        "file_path": str(file_path),
    }


@app.get("/api/workflow/quality-revision")
async def get_workflow_quality_revision(project_dir: str = ".") -> dict:
    """获取质量返工状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = load_quality_revision(project_dir_path) or {}
    return {
        "project_dir": str(project_dir_path),
        "status": str(payload.get("status", "")).strip() or "pending_review",
        "comment": str(payload.get("comment", "")).strip(),
        "actor": str(payload.get("actor", "")).strip(),
        "run_id": str(payload.get("run_id", "")).strip(),
        "updated_at": str(payload.get("updated_at", "")).strip(),
        "exists": bool(payload),
        "file_path": str(quality_revision_file(project_dir_path)),
    }


@app.post("/api/workflow/quality-revision", dependencies=[Depends(get_api_key)])
async def update_workflow_quality_revision(
    request: WorkflowQualityRevisionRequest,
    project_dir: str = ".",
    run_id: str = "",
) -> dict:
    """更新质量返工状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    payload = {
        "status": request.status,
        "comment": request.comment.strip(),
        "actor": request.actor.strip() or "user",
        "run_id": run_id.strip(),
    }
    file_path = save_quality_revision(project_dir_path, payload)
    return {
        "status": request.status,
        "comment": payload["comment"],
        "actor": payload["actor"],
        "run_id": payload["run_id"],
        "updated_at": (load_quality_revision(project_dir_path) or {}).get("updated_at", ""),
        "file_path": str(file_path),
    }


@app.post("/api/workflow/cancel/{run_id}", dependencies=[Depends(get_api_key)])
async def cancel_workflow(run_id: str, project_dir: str = ".") -> dict:
    """取消工作流运行"""
    run_id = _validate_run_id(run_id)
    project_dir_path = _validate_project_dir(project_dir)
    run = _get_run_state(run_id, project_dir_path)
    if run is None:
        raise HTTPException(status_code=404, detail=f"运行记录不存在: {run_id}")

    status = str(run.get("status", "unknown"))
    if status in {"completed", "failed", "cancelled"}:
        return {
            "run_id": run_id,
            "status": status,
            "message": "运行已结束，无需取消",
        }

    updated = await asyncio.to_thread(
        _store_run_state,
        run_id,
        persist_dir=project_dir_path,
        status="cancelling",
        cancel_requested=True,
        message="已收到取消请求，正在停止执行并等待资源释放",
    )
    return {
        "run_id": run_id,
        "status": updated["status"],
        "message": updated["message"],
    }


@app.get("/api/workflow/runs")
def list_workflow_runs(project_dir: str = ".", limit: int = 20, compact: bool = False) -> dict:
    """列出工作流运行历史（最近优先）"""
    if limit < 1:
        raise HTTPException(status_code=400, detail="limit 必须大于 0")
    if limit > 500:
        limit = 500

    project_dir_path = _validate_project_dir(project_dir)
    runs = [
        run if compact else _with_pipeline_summary(run, project_dir_path)
        for run in _list_persisted_runs(project_dir_path, limit=limit)
    ]
    return {"runs": runs, "count": len(runs)}


@app.get("/api/workflow/artifacts/{run_id}")
def list_workflow_artifacts(run_id: str, project_dir: str = ".") -> dict:
    """列出某次工作流可下载的交付物文件。"""
    run, run_project_dir = _resolve_run_project_dir(run_id, project_dir)
    artifact_files = _collect_workflow_artifact_files(run_project_dir)
    items = []
    for file_path in artifact_files:
        try:
            relative = file_path.relative_to(run_project_dir).as_posix()
        except ValueError:
            relative = file_path.name
        items.append(
            {
                "name": file_path.name,
                "path": str(file_path),
                "relative_path": str(relative),
                "size_bytes": file_path.stat().st_size,
            }
        )

    return {
        "run_id": run_id,
        "project_dir": str(run_project_dir),
        "count": len(items),
        "items": items,
    }


@app.get("/api/workflow/artifacts/{run_id}/archive")
def download_workflow_artifacts_archive(run_id: str, project_dir: str = ".") -> FileResponse:
    """下载某次工作流交付物压缩包。"""
    _, run_project_dir = _resolve_run_project_dir(run_id, project_dir)
    artifact_files = _collect_workflow_artifact_files(run_project_dir)
    if not artifact_files:
        raise HTTPException(status_code=404, detail="未找到可下载的交付物文件")

    archive_dir = run_project_dir / "output" / "artifacts"
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / f"workflow-{run_id}-artifacts.zip"

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in artifact_files:
            try:
                arcname = str(file_path.relative_to(run_project_dir))
            except ValueError:
                arcname = file_path.name
            zf.write(file_path, arcname=arcname)

    return FileResponse(
        path=archive_path,
        media_type="application/zip",
        filename=archive_path.name,
    )


@app.get("/api/workflow/ui-review/{run_id}")
async def get_workflow_ui_review(run_id: str, project_dir: str = ".") -> dict:
    """获取某次工作流的 UI 审查摘要。"""
    return await asyncio.to_thread(_read_workflow_ui_review, run_id, project_dir)


def _read_workflow_ui_review(run_id: str, project_dir: str) -> dict:
    run, run_project_dir = _resolve_run_project_dir(run_id, project_dir)
    evidence = _run_ui_evidence(run_project_dir, run_id)
    capture = _current_ui_screenshot(evidence)
    screenshot = capture[0] if capture else None
    summary: dict[str, Any] = {}
    if evidence is not None:
        results = evidence.results()
        status = aggregate_ui_status(results)
        source = evidence.result(SOURCE)
        summary = {
            "project_name": evidence.prefix,
            "passed": ui_status_ok(status),
            "status": status.value,
            "results": {item.kind: item.summary() for item in results},
            "score": source.payload.get("score"),
            "findings": source.payload.get("findings", []),
            "alignment_summary": source.payload.get("alignment_summary", {}),
        }
        summary.update(evidence.report_links())
        frontend_governance_summary = {
            "state": status.value.lower(),
            "message": ui_result_details(results),
        }
    else:
        # A historical result stored inside this run is display-only. Never join
        # it to the current project by time, by name sorting or by screenshot presence.
        qa = next(
            (
                item
                for item in (run.get("results") or [])
                if isinstance(item, dict) and item.get("phase") == "qa"
            ),
            {},
        )
        output = qa.get("output")
        historical = output.get("ui_review") if isinstance(output, dict) else None
        if isinstance(historical, dict):
            summary = {
                key: historical[key]
                for key in ("score", "findings", "alignment_summary")
                if key in historical
            }
        results = tuple(
            UIResult(
                kind, EvidenceStatus.BLOCKED, "run_unbound", "没有与本次工作流绑定的当前证据。"
            )
            for kind in KINDS
        )
        summary.update(
            status=EvidenceStatus.BLOCKED.value,
            passed=False,
            historical=bool(historical),
            results={item.kind: item.summary() for item in results},
        )
        frontend_governance_summary = {"state": "blocked", "message": ui_result_details(results)}

    screenshot_url = ""
    screenshot_relative_path = ""
    if screenshot is not None:
        screenshot_url = (
            f"/api/workflow/ui-review/{run_id}/screenshot?"
            f"{urlencode({'project_dir': str(run_project_dir)})}"
        )
        try:
            screenshot_relative_path = screenshot.relative_to(run_project_dir).as_posix()
        except ValueError:
            screenshot_relative_path = screenshot.name

    alignment_summary = (
        summary.get("alignment_summary", {})
        if isinstance(summary, dict) and isinstance(summary.get("alignment_summary"), dict)
        else {}
    )

    return {
        "run_id": run_id,
        "project_dir": str(run_project_dir),
        "summary": summary or {},
        "frontend_governance_summary": frontend_governance_summary,
        "runtime_claude_design_protocol": (
            alignment_summary.get("runtime_claude_design_protocol", {})
            if isinstance(alignment_summary.get("runtime_claude_design_protocol"), dict)
            else {}
        ),
        "source_claude_design_protocol": (
            alignment_summary.get("source_claude_design_protocol", {})
            if isinstance(alignment_summary.get("source_claude_design_protocol"), dict)
            else {}
        ),
        "report_path": summary.get("report_path", "") if isinstance(summary, dict) else "",
        "json_path": summary.get("json_path", "") if isinstance(summary, dict) else "",
        "screenshot": {
            "exists": screenshot is not None,
            "path": str(screenshot) if screenshot is not None else "",
            "relative_path": screenshot_relative_path,
            "url": screenshot_url,
        },
    }


@app.get("/api/workflow/ui-review/{run_id}/screenshot")
async def download_workflow_ui_review_screenshot(
    run_id: str, project_dir: str = "."
) -> FileResponse:
    """获取某次工作流 UI 审查截图。"""
    _, run_project_dir = _resolve_run_project_dir(run_id, project_dir)
    capture = _current_ui_screenshot(_run_ui_evidence(run_project_dir, run_id))
    if capture is None:
        raise HTTPException(status_code=404, detail="未找到与本次工作流绑定的当前 UI 审查截图")
    screenshot, media_type = capture
    return FileResponse(path=screenshot, media_type=media_type, filename=screenshot.name)


@app.get("/api/design/catalog")
@v1_router.get("/design/catalog")
def get_design_catalog(request: Request, project_dir: str = ".") -> dict[str, Any]:
    root = _validate_project_dir(project_dir)
    context = design_context(root)
    if local_session.authorized(request.headers.get("X-Fundev-Key")):
        context["history"] = history(root, context["prefix"])
    else:
        context.update(rules=[], current={}, history=[], locks={}, parts=[])
    return context


@app.post("/api/design/import", dependencies=[Depends(get_api_key)])
@v1_router.post("/design/import", dependencies=[Depends(get_api_key)])
def import_design(request: ImportRequest, project_dir: str = ".") -> dict[str, Any]:
    _validate_project_dir(project_dir)
    return import_draft(request)


@app.post("/api/design/preview", dependencies=[Depends(get_api_key)])
@v1_router.post("/design/preview", dependencies=[Depends(get_api_key)])
def preview_design(request: DesignChange, project_dir: str = ".") -> dict[str, Any]:
    return prepare(_validate_project_dir(project_dir), request)


@app.post("/api/design/apply", dependencies=[Depends(get_api_key)])
@v1_router.post("/design/apply", dependencies=[Depends(get_api_key)])
def apply_design(request: DesignChange, project_dir: str = ".") -> dict[str, Any]:
    return transact(_validate_project_dir(project_dir), request)


@app.post("/api/design/restore", dependencies=[Depends(get_api_key)])
@v1_router.post("/design/restore", dependencies=[Depends(get_api_key)])
def restore_design(request: Restore, project_dir: str = ".") -> dict[str, Any]:
    return transact(_validate_project_dir(project_dir), request)


@app.get("/api/quality/report", dependencies=[Depends(get_api_key)])
@v1_router.get("/quality/report", dependencies=[Depends(get_api_key)])
def project_quality_report(project_dir: str = ".") -> dict[str, Any]:
    from ..reviewers.quality_records import read_quality_record

    return read_quality_record(_validate_project_dir(project_dir))


@app.get("/api/normalization", dependencies=[Depends(get_api_key)])
@v1_router.get("/normalization", dependencies=[Depends(get_api_key)])
def normalization_report(project_dir: str = ".") -> dict[str, Any]:
    """Read-only audit, explicitly scoped to the selected project."""
    from fundev.normalization import inspect_project

    return inspect_project(_validate_project_dir(project_dir)).to_dict()


@app.get("/api/experts")
@v1_router.get("/experts")
async def list_experts() -> dict:
    """列出可用专家"""
    from fundev.orchestrator.experts import (
        ExpertRole,
        get_expert_profile,
        get_expert_prompt_section,
    )

    experts = []
    for item in list_expert_catalog():
        role = ExpertRole(item["id"])
        profile = get_expert_profile(role)
        # The local playbook link contains an absolute installation path.
        prompt = get_expert_prompt_section(role).partition("**方法细节（按需）**")[0].rstrip()
        experts.append(
            {
                **item,
                "goal": profile.goal,
                "stages": profile.stages,
                "focus": profile.focus_areas,
                "criteria": profile.quality_criteria,
                "handoff": profile.handoff_checklist,
                "prompt": prompt,
            }
        )
    return {"experts": experts}


@app.get("/api/phases")
@v1_router.get("/phases")
async def list_phases() -> dict:
    """可执行的引擎任务及其所属的项目阶段。"""
    tasks = [
        ("discovery", "梳理需求", "解析需求，识别项目场景和约束"),
        ("intelligence", "收集资料", "补充市场和竞品研究"),
        ("drafting", "起草文档", "生成产品需求、技术架构和界面设计文档"),
        ("redteam", "红队审查", "排查安全、性能等风险"),
        ("qa", "质量检查", "按项目质量要求检查并汇总结果"),
        ("delivery", "准备交接材料", "生成代码审查指南和开发提示词"),
        ("deployment", "生成部署与交付文件", "生成部署配置、迁移脚本和交付包，不会自动上线"),
    ]
    return {
        "phases": [
            {
                "id": key,
                "name": label,
                "description": detail,
                "stage": canonical_stage_for_engine_phase(key),
            }
            for key, label, detail in tasks
        ]
    }


@app.get("/api/hosts/project")
@v1_router.get("/hosts/project")
def project_hosts(project_dir: str = ".") -> dict[str, Any]:
    """Check only this project's declared targets. Never scan PATH or run repairs."""
    root = _validate_project_dir(project_dir)
    targets, scope = resolve_doctor_targets(
        root, host=None, auto=False, all_hosts=False, available=[], detected=[]
    )
    report = _collect_host_diagnostics(
        project_dir=root,
        targets=targets,
        skill_name="fundev",
        check_integrate=True,
        check_skill=True,
        check_slash=True,
    )
    rows = []
    for target in targets:
        item = report["hosts"].get(target, {})
        dsh = item.get("checks", {}).get("dsh_skill_content", {})
        rows.append(
            {
                "id": target,
                "ready": item.get("ready"),
                "missing": item.get("missing", []),
                "skill_versions": sorted(set(dsh.get("versions", {}).values())),
                "expected_version": dsh.get("expected_version"),
            }
        )
    return {"scope": scope, "hosts": rows}


@app.get("/api/catalogs")
async def get_catalogs() -> dict:
    """返回前端初始化和工作流表单所需的选项目录。"""
    return {
        "platforms": project_platform_catalog(),
        "pipeline_platforms": PIPELINE_PLATFORM_CATALOG,
        "init_frontends": init_frontend_catalog(),
        "industries": INDUSTRY_CATALOG,
        "frontends": PIPELINE_FRONTEND_TEMPLATE_CATALOG,
        "backends": SUPPORTED_BACKEND_TEMPLATES,
        "domains": DOMAIN_CATALOG,
        "cicd_platforms": CICD_PLATFORM_CATALOG,
        "host_tools": _build_host_tool_catalog_payload(),
        "languages": SUPPORTED_LANGUAGE_PREFERENCES,
    }


@app.get("/api/hosts/doctor")
def doctor_hosts(
    project_dir: str = ".",
    host: str | None = None,
    auto: bool = False,
    skill_name: str = "fundev",
    skip_integrate: bool = False,
    skip_skill: bool = False,
    skip_slash: bool = False,
    repair: bool = False,
    force: bool = False,
) -> dict:
    """诊断宿主接入状态（只读）。修复属于写操作，走 POST /api/hosts/doctor/repair。"""
    if repair:
        raise HTTPException(
            status_code=400,
            detail="repair 属于写操作：请改用 POST /api/hosts/doctor/repair 并携带 X-Fundev-Key",
        )
    project_dir_path = _validate_project_dir(project_dir)
    return run_host_doctor(
        project_dir_path,
        host=host,
        auto=auto,
        skill_name=skill_name,
        skip_integrate=skip_integrate,
        skip_skill=skip_skill,
        skip_slash=skip_slash,
        repair=False,
        force=False,
    )


class HostDoctorRepairRequest(BaseModel):
    """宿主修复请求体（写操作，需要 API Key）。"""

    host: str | None = None
    auto: bool = False
    skill_name: str = "fundev"
    skip_integrate: bool = False
    skip_skill: bool = False
    skip_slash: bool = False
    force: bool = False


@app.post("/api/hosts/doctor/repair", dependencies=[Depends(get_api_key)])
def repair_hosts(request: HostDoctorRepairRequest, project_dir: str = ".") -> dict:
    """诊断并修复宿主接入文件（含用户级写入，需要 API Key）。"""
    project_dir_path = _validate_project_dir(project_dir)
    return run_host_doctor(
        project_dir_path,
        host=request.host,
        auto=request.auto,
        skill_name=request.skill_name,
        skip_integrate=request.skip_integrate,
        skip_skill=request.skip_skill,
        skip_slash=request.skip_slash,
        repair=True,
        force=request.force,
    )


@app.get("/api/hosts/validate")
def validate_hosts(
    project_dir: str = ".",
    host: str | None = None,
    auto: bool = False,
    skill_name: str = "fundev",
) -> dict[str, Any]:
    project_dir_path = _validate_project_dir(project_dir)
    integration_manager = IntegrationManager(project_dir_path)
    all_targets = [item.name for item in integration_manager.list_targets()]
    available_targets = _public_host_targets(integration_manager=integration_manager)
    detected_targets, detected_meta = _detect_host_targets(available_targets)

    if host:
        if host not in all_targets:
            raise HTTPException(status_code=400, detail=f"不支持的 host: {host}")
        targets = [host]
    elif auto:
        targets = detected_targets or available_targets
    else:
        targets = available_targets

    report = _collect_host_diagnostics(
        project_dir=project_dir_path,
        targets=targets,
        skill_name=skill_name,
        check_integrate=True,
        check_skill=True,
        check_slash=True,
    )
    usage_profiles = {
        target: _serialize_host_usage_profile(
            integration_manager=integration_manager,
            target=target,
        )
        for target in targets
    }
    decision_card = _build_detected_host_decision_card(
        project_dir=project_dir_path,
        integration_manager=integration_manager,
        detected_targets=detected_targets,
        detected_meta=detected_meta,
        preferred_targets=targets if host else None,
    )
    workflow_context = build_host_workflow_context(
        project_dir_path,
        entry_mode=str(decision_card.get("workflow_mode", "")).strip(),
        target=str(decision_card.get("selected_host", "")).strip(),
    )
    decision_card["workflow_context"] = workflow_context
    payload = _build_host_runtime_validation_payload(
        project_dir=project_dir_path,
        targets=targets,
        detected_meta=detected_meta,
        report=report,
        usage_profiles=usage_profiles,
    )

    return {
        "status": "success",
        "project_dir": str(project_dir_path),
        "selected_targets": targets,
        "detected_targets": detected_targets,
        "detection_details": detected_meta,
        "detection_details_pretty": _explain_detection_details(detected_meta),
        "report": payload,
        "usage_profiles": usage_profiles,
        "adaptation_contracts": {
            target: dict(usage.get("adaptation_contract", {}))
            for target, usage in usage_profiles.items()
            if isinstance(usage, dict) and isinstance(usage.get("adaptation_contract", {}), dict)
        },
        "experience_profiles": {
            target: dict(usage.get("experience_profile", {}))
            for target, usage in usage_profiles.items()
            if isinstance(usage, dict) and isinstance(usage.get("experience_profile", {}), dict)
        },
        "workflow_context": workflow_context,
        "decision_card": decision_card,
        "selected_host_adaptation": (
            dict(
                usage_profiles[str(decision_card.get("selected_host", "")).strip()][
                    "adaptation_contract"
                ]
            )
            if str(decision_card.get("selected_host", "")).strip() in usage_profiles
            and isinstance(
                usage_profiles[str(decision_card.get("selected_host", "")).strip()],
                dict,
            )
            and isinstance(
                usage_profiles[str(decision_card.get("selected_host", "")).strip()].get(
                    "adaptation_contract",
                    {},
                ),
                dict,
            )
            else {}
        ),
        "selected_host_experience": (
            dict(
                usage_profiles[str(decision_card.get("selected_host", "")).strip()][
                    "experience_profile"
                ]
            )
            if str(decision_card.get("selected_host", "")).strip() in usage_profiles
            and isinstance(
                usage_profiles[str(decision_card.get("selected_host", "")).strip()],
                dict,
            )
            and isinstance(
                usage_profiles[str(decision_card.get("selected_host", "")).strip()].get(
                    "experience_profile",
                    {},
                ),
                dict,
            )
            else {}
        ),
        "selected_host_post_onboard_self_check": (
            list(decision_card.get("selected_host_post_onboard_self_check", []))
            if isinstance(decision_card.get("selected_host_post_onboard_self_check", []), list)
            else []
        ),
        "selected_host_start_playbook": (
            list(decision_card.get("selected_host_start_playbook", []))
            if isinstance(decision_card.get("selected_host_start_playbook", []), list)
            else []
        ),
        "selected_host_standard_flow_first_prompt": str(
            decision_card.get("selected_host_standard_flow_first_prompt", "")
        ).strip(),
        "selected_host_competition_flow_first_prompt": str(
            decision_card.get("selected_host_competition_flow_first_prompt", "")
        ).strip(),
        "selected_host_resume_guidance": (
            list(decision_card.get("selected_host_resume_guidance", []))
            if isinstance(decision_card.get("selected_host_resume_guidance", []), list)
            else []
        ),
        "selected_host_injection_closure": (
            dict(decision_card.get("selected_host_injection_closure", {}))
            if isinstance(decision_card.get("selected_host_injection_closure", {}), dict)
            else {}
        ),
        "selected_host_ready_for_standard_flow": bool(
            decision_card.get("selected_host_ready_for_standard_flow", False)
        ),
        "selected_host_ready_for_competition_flow": bool(
            decision_card.get("selected_host_ready_for_competition_flow", False)
        ),
        "selected_host_standard_flow_label": str(
            decision_card.get("selected_host_standard_flow_label", "")
        ).strip(),
        "selected_host_competition_flow_label": str(
            decision_card.get("selected_host_competition_flow_label", "")
        ).strip(),
        "selected_host_official_workflow_checks": (
            list(decision_card.get("selected_host_official_workflow_checks", []))
            if isinstance(decision_card.get("selected_host_official_workflow_checks", []), list)
            else []
        ),
        "selected_host_repair_playbook": str(
            decision_card.get("selected_host_repair_playbook", "")
        ).strip(),
        "session_resume_cards": {
            target: _build_session_resume_card(project_dir_path, target, usage_profiles[target])
            for target in targets
        },
        "auto": auto,
    }


@app.get("/api/hosts/runtime-validation")
def get_hosts_runtime_validation(
    project_dir: str = ".",
    host: str | None = None,
    auto: bool = False,
    skill_name: str = "fundev",
) -> dict[str, Any]:
    """读取宿主真人运行时验收状态。"""
    return validate_hosts(project_dir=project_dir, host=host, auto=auto, skill_name=skill_name)


@app.post("/api/hosts/runtime-validation", dependencies=[Depends(get_api_key)])
def update_hosts_runtime_validation(
    request: HostRuntimeValidationRequest,
    project_dir: str = ".",
) -> dict[str, Any]:
    """更新宿主真人运行时验收状态。"""
    project_dir_path = _validate_project_dir(project_dir)
    integration_manager = IntegrationManager(project_dir_path)
    available_targets = [item.name for item in integration_manager.list_targets()]
    if request.host not in available_targets:
        raise HTTPException(status_code=400, detail=f"不支持的 host: {request.host}")

    runtime_state, file_path = _update_host_runtime_validation_state(
        project_dir=project_dir_path,
        host=request.host,
        status=request.status,
        comment=request.comment,
        actor=request.actor,
        competition_evidence=request.competition_evidence,
    )
    host_entry = runtime_state.get("hosts", {}).get(request.host, {})
    if not isinstance(host_entry, dict):
        host_entry = {}
    return {
        "status": "success",
        "host": request.host,
        "manual_runtime_status": request.status,
        "manual_runtime_status_label": _host_runtime_status_label(request.status),
        "comment": str(host_entry.get("comment", "")).strip(),
        "actor": str(host_entry.get("actor", "")).strip(),
        "updated_at": str(host_entry.get("updated_at", "")).strip(),
        "competition_evidence": normalize_competition_evidence(
            host_entry.get("competition_evidence", {})
        ),
        "competition_evidence_ready": bool(host_entry.get("competition_evidence_ready", False)),
        "competition_evidence_missing": list(host_entry.get("competition_evidence_missing", [])),
        "repo_probe": build_host_runtime_probe(
            project_dir_path,
            target=request.host,
            surface_ready=True,
        ),
        "runtime_evidence": _build_runtime_evidence_record(
            host_id=request.host,
            surface_ready=True,
            runtime_entry=host_entry,
        ),
        "file_path": str(file_path),
    }


class ReleaseEvaluationRequest(BaseModel):
    """发布评估请求体（verify_tests / persist 属于重载或写操作，需要 API Key）。"""

    verify_tests: bool = False
    persist: bool = False


@app.get("/api/release/snapshot")
def release_snapshot(project_dir: str = ".") -> dict[str, Any]:
    return saved_reports(_validate_project_dir(project_dir))


@app.get("/api/release/readiness")
async def _readiness_endpoint(
    request: Request, project_dir: str = ".", verify_tests: bool = False, persist: bool = False
) -> dict[str, Any]:
    return await get_release_readiness(project_dir, verify_tests, persist, request=request)


async def get_release_readiness(
    project_dir: str = ".",
    verify_tests: bool = False,
    persist: bool = False,
    *,
    request: Request | None = None,
) -> dict[str, Any]:
    """只读评估发布就绪（不执行测试、不落盘）；写操作走 POST /api/release/readiness。"""
    if verify_tests or persist:
        raise HTTPException(
            status_code=400,
            detail="verify_tests/persist 属于执行或写操作：请改用 POST /api/release/readiness "
            "并携带 X-Fundev-Key",
        )
    project_dir_path = _validate_project_dir(project_dir)

    def evaluate() -> dict[str, Any]:
        evaluator = ReleaseReadinessEvaluator(project_dir_path, persist_artifacts=False)
        report = evaluator.evaluate(verify_tests=False)
        payload = report.to_dict()
        payload["report_file"] = ""
        payload["json_file"] = ""
        payload["persisted"] = False
        payload["frontend_governance_summary"] = _extract_frontend_governance_summary(payload)
        payload["compliance_governance_summary"] = _extract_compliance_governance_summary(payload)
        return payload

    return await inspect_release(project_dir_path, "readiness", evaluate, request)


@app.post("/api/release/readiness", dependencies=[Depends(get_api_key)])
def post_release_readiness(
    request: ReleaseEvaluationRequest, project_dir: str = "."
) -> dict[str, Any]:
    """评估发布就绪；可选执行测试与持久化报告（需要 API Key）。"""
    project_dir_path = _validate_project_dir(project_dir)
    evaluator = ReleaseReadinessEvaluator(project_dir_path)
    report = evaluator.evaluate(verify_tests=request.verify_tests)
    payload = report.to_dict()
    if request.persist:
        files = evaluator.write(report)
        payload["report_file"] = str(files["markdown"])
        payload["json_file"] = str(files["json"])
    else:
        payload["report_file"] = ""
        payload["json_file"] = ""
    payload["persisted"] = request.persist
    payload["frontend_governance_summary"] = _extract_frontend_governance_summary(payload)
    payload["compliance_governance_summary"] = _extract_compliance_governance_summary(payload)
    return payload


@app.get("/api/release/proof-pack")
async def get_release_proof_pack(
    request: Request,
    project_dir: str = ".",
    verify_tests: bool = False,
    persist: bool = False,
) -> dict[str, Any]:
    """只读组装发布证据包（不执行测试、不落盘）；写操作走 POST /api/release/proof-pack。"""
    if verify_tests or persist:
        raise HTTPException(
            status_code=400,
            detail="verify_tests/persist 属于执行或写操作：请改用 POST /api/release/proof-pack "
            "并携带 X-Fundev-Key",
        )
    project_dir_path = _validate_project_dir(project_dir)

    def evaluate() -> dict[str, Any]:
        builder = ProofPackBuilder(project_dir_path, persist_artifacts=False)
        report = builder.build(verify_tests=False)
        payload = report.to_dict()
        payload["report_file"] = ""
        payload["json_file"] = ""
        payload["summary_file"] = ""
        payload["persisted"] = False
        payload["frontend_governance_summary"] = _extract_frontend_governance_summary(payload)
        payload["compliance_governance_summary"] = _extract_compliance_governance_summary(payload)
        return payload

    return await inspect_release(project_dir_path, "proof-pack", evaluate, request)


@app.post("/api/release/proof-pack", dependencies=[Depends(get_api_key)])
def post_release_proof_pack(
    request: ReleaseEvaluationRequest, project_dir: str = "."
) -> dict[str, Any]:
    """组装发布证据包；可选执行测试与持久化（需要 API Key）。"""
    project_dir_path = _validate_project_dir(project_dir)
    builder = ProofPackBuilder(project_dir_path)
    report = builder.build(verify_tests=request.verify_tests)
    payload = report.to_dict()
    if request.persist:
        files = builder.write(report)
        payload["report_file"] = str(files["markdown"])
        payload["json_file"] = str(files["json"])
        payload["summary_file"] = str(files["summary"])
    else:
        payload["report_file"] = ""
        payload["json_file"] = ""
        payload["summary_file"] = ""
    payload["persisted"] = request.persist
    payload["frontend_governance_summary"] = _extract_frontend_governance_summary(payload)
    payload["compliance_governance_summary"] = _extract_compliance_governance_summary(payload)
    return payload


# ==================== 未决事项登记簿端点 ====================


def _build_parking_lot_payload(project_dir_path: Path) -> dict[str, Any]:
    from ..parking_lot import ParkingLotRegister, summarize_parking_lot

    reg, _ = ParkingLotRegister.inspect_integrity(project_dir_path)
    summary = summarize_parking_lot(project_dir_path)
    return {
        "exists": summary["exists"],
        "file_path": summary["file_path"],
        "integrity_error": summary["integrity_error"],
        "open_count": summary["open_count"],
        "blocking_open_count": summary["blocking_open_count"],
        "total_count": summary["total_count"],
        "items": [
            {**item.to_dict(), "resolution_valid": item.id not in summary["invalid_closed_ids"]}
            for item in reg.items
        ],
        "violations": summary["violations"],
        "core_doc_leaks": summary["core_doc_leaks"],
        "passed": summary["passed"],
        "markdown_table": reg.render_markdown_table(),
    }


@app.get("/api/parking-lot")
@v1_router.get("/parking-lot")
async def get_parking_lot(project_dir: str = ".") -> dict[str, Any]:
    """只读获取未决事项登记簿（.fundev/parking-lot.json）"""
    project_dir_path = _validate_project_dir(project_dir)
    return _build_parking_lot_payload(project_dir_path)


@app.post("/api/parking-lot", dependencies=[Depends(get_api_key)])
@v1_router.post("/parking-lot", dependencies=[Depends(get_api_key)])
async def add_parking_lot_item(
    request: ParkingLotCreateRequest, project_dir: str = "."
) -> dict[str, Any]:
    """新增未决事项并自动同步至 SESSION_BRIEF.md"""
    from ..parking_lot import ParkingLotRegister
    from ..session.brief import SessionBrief

    project_dir_path = _validate_project_dir(project_dir)
    errors = ParkingLotRegister.validate_item_fields(
        request.title,
        request.reason_for_deferral,
        request.revisit_trigger,
        request.current_compromise,
    )
    if errors:
        raise HTTPException(status_code=400, detail="; ".join(errors))

    reg, integrity_error = ParkingLotRegister.inspect_integrity(project_dir_path)
    if integrity_error:
        raise HTTPException(status_code=400, detail=integrity_error)
    item = reg.add_item(
        title=request.title,
        reason_for_deferral=request.reason_for_deferral,
        revisit_trigger=request.revisit_trigger,
        current_compromise=request.current_compromise,
        affected_components=request.affected_components,
        blocks_delivery=request.blocks_delivery,
        project_dir=project_dir_path,
    )
    reg.save(project_dir_path)
    SessionBrief.sync_parking_lot(project_dir_path)
    payload = _build_parking_lot_payload(project_dir_path)
    payload["created_item"] = item.to_dict()
    return payload


@app.post("/api/parking-lot/{item_id}/resolve", dependencies=[Depends(get_api_key)])
@v1_router.post("/parking-lot/{item_id}/resolve", dependencies=[Depends(get_api_key)])
async def resolve_parking_lot_item(
    item_id: str, request: ParkingLotResolveRequest, project_dir: str = "."
) -> dict[str, Any]:
    """解除未决事项并同步 SESSION_BRIEF.md（强制校验核心文档回写落点）"""
    from ..parking_lot import ParkingLotRegister
    from ..session.brief import SessionBrief

    project_dir_path = _validate_project_dir(project_dir)
    reg, integrity_error = ParkingLotRegister.inspect_integrity(project_dir_path)
    if integrity_error:
        raise HTTPException(status_code=400, detail=integrity_error)
    target_item = reg.get_item(item_id)
    if target_item is None:
        raise HTTPException(status_code=404, detail=f"未决事项不存在: {item_id}")

    errors = ParkingLotRegister.validate_resolution_fields(
        request.resolution_notes,
        request.resolved_target,
        project_dir=project_dir_path,
        status=request.status,
        source_doc_digests=target_item.source_doc_digests,
    )
    if errors:
        raise HTTPException(status_code=400, detail="; ".join(errors))

    reg.resolve_item(
        item_id,
        resolution_notes=request.resolution_notes,
        resolved_target=request.resolved_target,
        status=request.status,
        project_dir=project_dir_path,
    )

    reg.save(project_dir_path)
    SessionBrief.sync_parking_lot(project_dir_path)
    payload = _build_parking_lot_payload(project_dir_path)
    resolved_item = reg.get_item(item_id)
    payload["resolved_item"] = resolved_item.to_dict() if resolved_item else None
    return payload


# ==================== 记忆审核门与 UI 截图标注端点 ====================


class MemoryRejectRequest(BaseModel):
    """拒绝记忆提案请求体"""

    reason: str = ""


class UIFeedbackPoint(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    x: float = Field(ge=-100000, le=100000)
    y: float = Field(ge=-100000, le=100000)


class UIFeedbackShape(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    tool: Literal["rect", "arrow", "brush", "text"]
    color: str | None = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    x: float | None = Field(None, ge=-100000, le=100000)
    y: float | None = Field(None, ge=-100000, le=100000)
    w: float | None = Field(None, ge=-100000, le=100000)
    h: float | None = Field(None, ge=-100000, le=100000)
    x1: float | None = Field(None, ge=-100000, le=100000)
    y1: float | None = Field(None, ge=-100000, le=100000)
    x2: float | None = Field(None, ge=-100000, le=100000)
    y2: float | None = Field(None, ge=-100000, le=100000)
    text: str = Field("", max_length=2000)
    points: list[UIFeedbackPoint] = Field(default_factory=list, max_length=2000)


class UIFeedbackAnnotationRequest(BaseModel):
    """有界标注输入；图片另作结构/解码尺寸校验。"""

    model_config = ConfigDict(extra="forbid")
    run_id: str = Field("", max_length=200)
    page_url: str = Field("", max_length=2048)
    screen: str = Field("", max_length=60)
    component: str = Field("", max_length=240)
    viewport: str = Field("", max_length=50)
    design_revision: str = Field("", max_length=64)
    surface_intent: Literal["operate", "persuade", "read", "experience"] = "operate"
    note: str = Field("", max_length=4000)
    image_data_url: str = Field("", max_length=7 * 1024 * 1024 + 22)
    shapes: list[UIFeedbackShape] = Field(default_factory=list, max_length=50)

    @model_validator(mode="after")
    def bounded_vectors(self) -> "UIFeedbackAnnotationRequest":
        vectors = {
            "note": self.note,
            "shapes": [s.model_dump(exclude_none=True) for s in self.shapes],
        }
        if len(json.dumps(vectors, ensure_ascii=False).encode("utf-8")) > 512 * 1024:
            raise ValueError("矢量标注总量超过 512 KiB")
        return self


class _AnnotationBodyLimitMiddleware:
    """Bound bytes before JSON parsing, including requests without Content-Length."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or scope.get("method") != "POST"
            or scope.get("path", "").rstrip("/")
            not in {
                "/api/ui-feedback/annotations",
                "/api/v1/ui-feedback/annotations",
            }
        ):
            await self.app(scope, receive, send)
            return
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > 8 * 1024 * 1024:
                await JSONResponse({"detail": "标注请求超过 8 MiB"}, status_code=413)(
                    scope, receive, send
                )
                return
            body.extend(chunk)
            if not message.get("more_body", False):
                break
        delivered = False

        async def bounded_receive() -> Message:
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, bounded_receive, send)


app.add_middleware(_AnnotationBodyLimitMiddleware)


def _safe_memory_filename(raw_name: str) -> str:
    cleaned = Path(str(raw_name or "").strip()).name
    if not cleaned or not cleaned.endswith(".md") or cleaned in {".", ".."}:
        raise HTTPException(status_code=400, detail="非法的记忆文件名")
    return cleaned


def _build_memory_payload(project_dir_path: Path) -> dict[str, Any]:
    from ..memory.store import MemoryStore, format_untrusted_recall

    store = MemoryStore(project_dir_path / ".fundev" / "memory")
    approved = store.list_all()
    proposed = store.list_proposals(status="proposed")
    rejected = store.list_proposals(status="rejected")
    return {
        "approved_count": len(approved),
        "proposed_count": len(proposed),
        "rejected_count": len(rejected),
        "approved": [
            {
                "name": e.name,
                "description": e.description,
                "type": e.type,
                "status": e.status,
                "kind": e.kind,
                "filename": e.filename,
                "updated_at": e.updated_at,
            }
            for e in approved
        ],
        "proposed": [
            {
                "name": e.name,
                "description": e.description,
                "type": e.type,
                "status": e.status,
                "kind": e.kind,
                "filename": e.filename,
                "content": e.content,
                "updated_at": e.updated_at,
            }
            for e in proposed
        ],
        "rejected": [
            {
                "name": e.name,
                "description": e.description,
                "type": e.type,
                "status": e.status,
                "kind": e.kind,
                "filename": e.filename,
                "updated_at": e.updated_at,
            }
            for e in rejected
        ],
        "untrusted_recall": format_untrusted_recall(approved[:8]),
    }


@app.get("/api/memory/proposals", dependencies=[Depends(get_api_key)])
@v1_router.get("/memory/proposals", dependencies=[Depends(get_api_key)])
async def get_memory_proposals(project_dir: str = ".") -> dict[str, Any]:
    """查看待审核与已批准记忆状态"""
    project_dir_path = _validate_project_dir(project_dir)
    return _build_memory_payload(project_dir_path)


@app.post("/api/memory/proposals/{filename}/approve", dependencies=[Depends(get_api_key)])
@v1_router.post("/memory/proposals/{filename}/approve", dependencies=[Depends(get_api_key)])
async def approve_memory_proposal(filename: str, project_dir: str = ".") -> dict[str, Any]:
    """批准一条待审核记忆提案（含 Repair Capsule）"""
    from ..memory.store import MemoryStore

    project_dir_path = _validate_project_dir(project_dir)
    safe_name = _safe_memory_filename(filename)
    store = MemoryStore(project_dir_path / ".fundev" / "memory")
    approved = store.approve_proposal(safe_name)
    if approved is None:
        raise HTTPException(status_code=404, detail=f"未找到记忆提案: {safe_name}")
    payload = _build_memory_payload(project_dir_path)
    payload["approved_item"] = {"filename": approved.filename, "name": approved.name}
    return payload


@app.post("/api/memory/proposals/{filename}/reject", dependencies=[Depends(get_api_key)])
@v1_router.post("/memory/proposals/{filename}/reject", dependencies=[Depends(get_api_key)])
async def reject_memory_proposal(
    filename: str,
    request: MemoryRejectRequest,
    project_dir: str = ".",
) -> dict[str, Any]:
    """拒绝一条记忆提案并保留原因"""
    from ..memory.store import MemoryStore

    project_dir_path = _validate_project_dir(project_dir)
    safe_name = _safe_memory_filename(filename)
    store = MemoryStore(project_dir_path / ".fundev" / "memory")
    rejected = store.reject_proposal(safe_name, reason=request.reason)
    if rejected is None:
        raise HTTPException(status_code=404, detail=f"未找到记忆提案: {safe_name}")
    return _build_memory_payload(project_dir_path)


def _ui_feedback_dir(project_dir_path: Path) -> Path:
    directory = project_dir_path / ".fundev" / "ui-feedback"
    for path in (directory.parent, directory, directory / "annotations.json"):
        if path.is_symlink() or (
            path.exists() and getattr(path.lstat(), "st_file_attributes", 0) & 0x400
        ):
            raise HTTPException(status_code=400, detail="批注路径不能包含链接")
        if not path.resolve().is_relative_to(project_dir_path.resolve()):
            raise HTTPException(status_code=400, detail="批注路径超出项目范围")
    return directory


def _load_ui_feedback_annotations(project_dir_path: Path) -> list[dict[str, Any]]:
    feedback_dir = _ui_feedback_dir(project_dir_path)
    index_path = feedback_dir / "annotations.json"
    if not index_path.is_file():
        return []
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [dict(item) for item in data if isinstance(item, dict)]
    except (OSError, json.JSONDecodeError):
        return []
    return []


@app.get("/api/ui-feedback/annotations", dependencies=[Depends(get_api_key)])
@v1_router.get("/ui-feedback/annotations", dependencies=[Depends(get_api_key)])
async def get_ui_feedback_annotations(project_dir: str = ".") -> dict[str, Any]:
    """获取已保存的 UI 截图标注列表"""
    project_dir_path = _validate_project_dir(project_dir)
    items = _load_ui_feedback_annotations(project_dir_path)
    return {
        "count": len(items),
        "items": items,
    }


@app.post("/api/ui-feedback/annotations", dependencies=[Depends(get_api_key)])
@v1_router.post("/ui-feedback/annotations", dependencies=[Depends(get_api_key)])
async def save_ui_feedback_annotation(
    request: UIFeedbackAnnotationRequest,
    project_dir: str = ".",
) -> dict[str, Any]:
    return await asyncio.to_thread(_save_bound_feedback, request, project_dir)


def _save_bound_feedback(request: UIFeedbackAnnotationRequest, project_dir: str) -> dict[str, Any]:
    root = _validate_project_dir(project_dir)
    ensure_plain_path(root / ".fundev/state.lock")
    with StateStore(root).exclusive_commit():
        return _write_feedback(request, project_dir)


def _write_feedback(request: UIFeedbackAnnotationRequest, project_dir: str) -> dict[str, Any]:
    """保存可视化截图标注画布（框选/箭头/涂鸦/文字与 PNG）到 .fundev/ui-feedback/"""
    import base64
    from datetime import datetime

    project_dir_path = _validate_project_dir(project_dir)
    feedback_dir = _ui_feedback_dir(project_dir_path)

    context = {}
    if request.design_revision:
        ctx = design_context(project_dir_path)
        if ctx["revision"] != request.design_revision:
            raise HTTPException(409, "设计版本已变化，请重新载入后批注。")
        if request.run_id:
            _, run_dir = _resolve_run_project_dir(request.run_id, project_dir)
            if run_dir != project_dir_path:
                raise HTTPException(409, "运行记录与当前项目不一致。")
        context = {
            "screen": request.screen.strip(),
            "component": request.component.strip(),
            "viewport": request.viewport.strip(),
            "project_version": ctx["version"],
            "design_revision": ctx["revision"],
            "prefix": ctx["prefix"],
        }
    surface_intent = str(request.surface_intent or "operate").strip().lower()
    if surface_intent not in {"operate", "persuade", "read", "experience"}:
        surface_intent = "operate"

    if not request.note.strip() and not request.shapes and not request.image_data_url.strip():
        raise HTTPException(status_code=400, detail="请至少提供标注说明、矢量图形或截图图像")

    now = datetime.now(UTC)
    annotation_id = f"ui-fb-{now.strftime('%Y%m%d%H%M%S-%f')}"
    image_rel_path = ""
    raw_url = str(request.image_data_url or "").strip()
    if raw_url:
        if not raw_url.startswith("data:image/png;base64,"):
            raise HTTPException(status_code=400, detail="仅支持 PNG Base64 DataURL 截图提交")
        encoded = raw_url.split(",", 1)[1]
        if len(encoded) > 7 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="截图标注图像体积超过限制 (5MB)")
        try:
            image_bytes = base64.b64decode(encoded, validate=True)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Base64 截图数据无效") from exc
        from ..reviewers.ui_review_evidence import _image_structure

        try:
            if len(image_bytes) > 5 * 1024 * 1024:
                raise ValueError("截图超过 5 MiB")
            _image_structure(image_bytes, ".png")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        feedback_dir.mkdir(parents=True, exist_ok=True)
        image_file = feedback_dir / f"{annotation_id}.png"
        image_file.write_bytes(image_bytes)
        image_rel_path = image_file.relative_to(project_dir_path).as_posix()

    existing = _load_ui_feedback_annotations(project_dir_path)
    record = {
        "id": annotation_id,
        "run_id": str(request.run_id or "").strip(),
        "page_url": str(request.page_url or "").strip(),
        "surface_intent": surface_intent,
        "note": str(request.note or "").strip(),
        "shapes": [shape.model_dump(exclude_none=True) for shape in request.shapes],
        "image_path": image_rel_path,
        "image_digest": digest(image_bytes) if image_rel_path else "",
        **context,
        "created_at": now.isoformat(),
    }
    existing.insert(0, record)
    existing = existing[:50]
    feedback_dir.mkdir(parents=True, exist_ok=True)
    atomic_write_text(
        feedback_dir / "annotations.json", json.dumps(existing, ensure_ascii=False, indent=2) + "\n"
    )
    return {
        "saved": True,
        "annotation": record,
        "count": len(existing),
        "items": existing,
    }


# ==================== Hooks 端点 ====================


class AnnotationReview(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    before: str = Field(pattern=r"^ui-fb-\d{14}-\d{6}$")
    after: str = Field(pattern=r"^ui-fb-\d{14}-\d{6}$")
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")
    reviewer: str = Field(min_length=1, max_length=80)
    comment: str = Field(min_length=1, max_length=2000)
    status: Literal["resolved", "revisit"]


def _checked_annotation(root: Path, row: dict[str, Any]) -> Path:
    key = str(row.get("id", ""))
    if not re.fullmatch(r"ui-fb-\d{14}-\d{6}", key) or not row.get("image_path"):
        raise HTTPException(404, "没有对应的截图。")
    path = _ui_feedback_dir(root) / (key + ".png")
    raw = read_bytes(path, 5 * 1024 * 1024)
    if not raw or row.get("image_digest") != digest(raw):
        raise HTTPException(409, "截图缺失、已变更或没有可核实的文件摘要。")
    return path


@app.get("/api/design/capture/{key}", dependencies=[Depends(get_api_key)])
@v1_router.get("/design/capture/{key}", dependencies=[Depends(get_api_key)])
def annotation_image(key: str, project_dir: str = ".") -> FileResponse:
    root = _validate_project_dir(project_dir)
    row = next((x for x in _load_ui_feedback_annotations(root) if x.get("id") == key), {})
    return FileResponse(
        _checked_annotation(root, row),
        media_type="image/png",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@app.get("/api/design/evidence", dependencies=[Depends(get_api_key)])
@v1_router.get("/design/evidence", dependencies=[Depends(get_api_key)])
def design_evidence(project_dir: str = ".") -> dict[str, Any]:
    root = _validate_project_dir(project_dir)
    ctx = design_context(root)
    evidence = UIReviewEvidence(root, ctx["prefix"], required=ctx["enabled"])
    results = evidence.results()
    return {
        "revision": ctx["revision"],
        "status": aggregate_ui_status(results).value,
        "results": {r.kind: r.summary() for r in results},
    }


@app.post("/api/design/recheck", dependencies=[Depends(get_api_key)])
@v1_router.post("/design/recheck", dependencies=[Depends(get_api_key)])
def recheck_annotation(review: AnnotationReview, project_dir: str = ".") -> dict[str, Any]:
    root = _validate_project_dir(project_dir)
    ensure_plain_path(root / ".fundev/state.lock")
    with StateStore(root).exclusive_commit():
        ctx = design_context(root)
        items = _load_ui_feedback_annotations(root)
        rows = {row["id"]: row for row in items if row.get("id")}
        before, after = rows.get(review.before), rows.get(review.after)
        if not before or not after:
            raise HTTPException(404, "请重新选择批注。")
        if (
            review.revision != ctx["revision"]
            or after.get("design_revision") != review.revision
            or after.get("project_version") != ctx["version"]
            or before.get("prefix") != ctx["prefix"]
            or before["id"] >= after["id"]
            or before.get("image_digest") == after.get("image_digest")
            or not before.get("screen")
            or not before.get("viewport")
            or any(
                before.get(k) != after.get(k) for k in ("screen", "viewport", "component", "prefix")
            )
        ):
            raise HTTPException(
                409, "需要同一项目、页面、组件和视口的新截图，且复查图必须属于当前设计版本。"
            )
        for item in (before, after):
            _checked_annotation(root, item)
        decision = {**review.model_dump(), "created_at": _utc_now()}
        before.setdefault("rechecks", []).append(decision)
        atomic_write_text(
            _ui_feedback_dir(root) / "annotations.json",
            json.dumps(items, ensure_ascii=False, indent=2) + "\n",
        )
    return {"recorded": True, "decision": decision}


def _mount_frontend_if_present() -> None:
    """在 API 路由注册完成后挂载前端，避免遮蔽 /api 路由。"""
    frontend_path = Path(__file__).parent / "frontend" / "dist"
    if not frontend_path.exists():
        return

    for route in app.routes:
        if getattr(route, "name", "") == "frontend":
            return

    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")


# Mount v1 router
app.include_router(v1_router)

_mount_frontend_if_present()


# ==================== 主函数 ====================


def find_available_port(
    host: str = "127.0.0.1", start_port: int = 7890, max_attempts: int = 100
) -> int:
    """从 start_port 开始探测可用端口，若被占用则自动 +1 直至可用。"""
    import socket

    port = start_port
    for _ in range(max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, port))
                return port
            except OSError:
                port += 1
    return start_port


def main():
    """启动 API 服务器"""
    host = os.getenv("FUNDEV_API_HOST", "127.0.0.1")
    raw_port = int(os.getenv("FUNDEV_API_PORT", "7890"))
    port = find_available_port(host, raw_port)
    if port != raw_port:
        logging.getLogger("fundev.web.api").info(
            "端口 %d 已被占用，已自动切换到可用端口: %d", raw_port, port
        )
    reload_enabled = os.getenv("FUNDEV_API_RELOAD", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    uvicorn.run("fundev.web.api:app", host=host, port=port, reload=reload_enabled, log_level="info")


if __name__ == "__main__":
    main()
