from __future__ import annotations

import asyncio
import threading
from collections import Counter
from pathlib import Path

import pytest

from fundev.orchestrator.experts import ExpertDispatcher


def test_async_document_generation_keeps_expert_context_and_quality_checks(
    temp_project_dir: Path, monkeypatch
) -> None:
    contexts: list[tuple[str, str]] = []
    quality_checks: list[str] = []

    class FakeDocumentGenerator:
        def __init__(self, *args, **kwargs):
            self.expert_context = None

        def generate_prd(self):
            contexts.append(("prd", self.expert_context["role"]))
            return "# 产品愿景\n# 功能需求\n# 验收标准"

        def generate_architecture(self):
            contexts.append(("architecture", self.expert_context["role"]))
            return "# 技术栈\n# 数据库\n# API\n# 安全"

        def generate_uiux(self):
            contexts.append(("uiux", self.expert_context["role"]))
            return "# 设计系统\n# 色彩\n# 组件"

    monkeypatch.setattr(
        "fundev.creators.document_generator.DocumentGenerator",
        FakeDocumentGenerator,
    )
    monkeypatch.setattr(
        ExpertDispatcher,
        "_score_document",
        lambda self, content, required_sections: 80,
    )

    def fake_quality_check(self, content, profile, base_score):
        quality_checks.append(profile.role.value)
        return base_score + 5

    monkeypatch.setattr(ExpertDispatcher, "_expert_quality_check", fake_quality_check)

    dispatcher = ExpertDispatcher(temp_project_dir)
    result = asyncio.run(
        dispatcher.dispatch_document_generation_async(
            name="demo",
            description="商业项目",
            platform="web",
            frontend="react",
            backend="node",
            domain="saas",
        )
    )

    assert len(result.outputs) == 3
    assert {item.metadata.get("expert_active") for item in result.outputs} == {True}
    assert {doc_type for doc_type, _ in contexts} == {"prd", "architecture", "uiux"}
    assert {role for _, role in contexts} == {"产品经理", "架构师", "UI 设计师"}
    assert set(quality_checks) == {"PM", "ARCHITECT", "UI"}
    assert all(item.quality_score == 85 for item in result.outputs)


@pytest.mark.parametrize("transient", [True, False])
def test_retry_only_the_failed_document_after_peers_finish(tmp_path, monkeypatch, transient):
    dispatcher = ExpertDispatcher(tmp_path)
    calls: Counter[str] = Counter()
    lock = threading.Lock()
    done = threading.Event()

    def generate(*, document_type, **kwargs):
        with lock:
            calls[document_type] += 1
            attempt = calls[document_type]
        if document_type == "uiux" and attempt == 1:
            if transient:
                raise TimeoutError("temporary")
            raise ValueError("invalid inputs")
        if document_type == "architecture":
            done.set()
        if attempt > 1:
            assert done.is_set()
        return document_type, 90

    monkeypatch.setattr(dispatcher, "_generate_document_with_expert", generate)
    call = dispatcher.dispatch_document_generation_async("demo", "sample")
    if transient:
        result = asyncio.run(call)
        assert [o.document_type for o in result.outputs] == ["prd", "architecture", "uiux"]
    else:
        with pytest.raises(ValueError, match="invalid inputs"):
            asyncio.run(call)
    assert calls == {"prd": 1, "architecture": 1, "uiux": 2 if transient else 1}
