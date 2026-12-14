"""Read-only stage decisions shared by native tool integrations."""

from __future__ import annotations

from pathlib import Path

from .workflow_guard import require_docs_confirmation, require_preview_confirmation

BASELINE_SUFFIXES = ("baseline-audit.md", "baseline-audit.json")
DOC_SUFFIXES = ("prd.md", "architecture.md", "uiux.md")
IMPLEMENT_STAGES = {"backend", "build_fullstack", "polish", "quality", "delivery"}


def stage_write_scope(
    project: Path, *, stage: str, mode: str, status: str, fresh_draft: bool, docs_complete: bool
) -> tuple[str, tuple[str, ...]]:
    """Host adapters must also verify ownership, Spec readiness and individual paths."""
    policy = "wait"
    artifact_suffixes: tuple[str, ...] = ()
    if stage == "baseline":
        if status == "missing_baseline" and fresh_draft:
            policy, artifact_suffixes = "draft", BASELINE_SUFFIXES
    elif stage == "research" and fresh_draft:
        policy, artifact_suffixes = "draft", ("research.md",)
    elif stage == "docs" and not docs_complete and fresh_draft:
        policy, artifact_suffixes = "draft", DOC_SUFFIXES
    elif stage in {"frontend", *IMPLEMENT_STAGES}:
        require_docs_confirmation(
            project,
            action="native implementation",
            requested_phases=["spec"],
            require_context=False,
        )
        if stage == "frontend" and mode == "standard":
            policy = "frontend"
        else:
            require_preview_confirmation(
                project,
                action="native implementation",
                requested_phases=[stage],
                require_context=False,
            )
            policy = "implement"
    return policy, artifact_suffixes
