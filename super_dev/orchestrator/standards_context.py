"""项目清单驱动的紧凑技术标准注入与验证诚实标签。

借鉴 LocalHarness 的 Manifest-Driven Standards 思路：
1. 自动识别 ``package.json``、``tsconfig.json``、``pyproject.toml``、``requirements*.txt``、
   ``go.mod``、``Cargo.toml``、``pom.xml``、``Dockerfile``；
2. 面向命中技术栈输出紧凑规范卡片，降低空泛模板噪声；
3. 基于当前编辑债务与候选产物指纹（``candidate_digest``）显式标注
   ``[verification: not-run]`` 或 ``[verification: verified]``，杜绝“未验证当已通过”。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib


@dataclass
class DetectedManifestStack:
    """从项目清单识别出的技术栈与紧凑规范条目。"""

    name: str
    manifest_file: str
    language: str
    rules: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "manifest_file": self.manifest_file,
            "language": self.language,
            "rules": list(self.rules),
        }


def detect_project_manifests(project_dir: Path) -> list[DetectedManifestStack]:
    """扫描项目根目录清单文件，返回去重保序的命中技术栈清单。"""
    root = Path(project_dir).resolve()
    stacks: list[DetectedManifestStack] = []
    seen_names: set[str] = set()

    def _add(stack: DetectedManifestStack) -> None:
        if stack.name not in seen_names:
            seen_names.add(stack.name)
            stacks.append(stack)

    pyproject = root / "pyproject.toml"
    req_files = sorted(root.glob("requirements*.txt"))
    if pyproject.is_file() or req_files:
        manifest_name = "pyproject.toml" if pyproject.is_file() else req_files[0].name
        py_rules = [
            "公共函数与数据契约补全精确类型注解，路径操作统一使用 pathlib.Path。",
            "严禁对外部异常做静默 except Exception: pass 吞吐，测试文件放 tests/ 并使用 pytest 真实断言。",
        ]
        deps_text = ""
        if pyproject.is_file():
            try:
                deps_text = pyproject.read_text(encoding="utf-8", errors="ignore").lower()
                tomllib.loads(deps_text)
            except Exception:
                pass
        for req in req_files:
            try:
                deps_text += "\n" + req.read_text(encoding="utf-8", errors="ignore").lower()
            except OSError:
                continue
        if "fastapi" in deps_text:
            py_rules.append("FastAPI 写接口显式校验输入边界与项目根目录，鉴权依赖不得缺失。")
        if "django" in deps_text:
            py_rules.append("Django 变更模型同步补齐迁移与权限装饰器。")
        _add(
            DetectedManifestStack(
                name="python",
                manifest_file=manifest_name,
                language="python",
                rules=py_rules,
            )
        )

    pkg_json = root / "package.json"
    tsconfig = root / "tsconfig.json"
    if pkg_json.is_file() or tsconfig.is_file():
        pkg_data: dict[str, Any] = {}
        if pkg_json.is_file():
            try:
                loaded = json.loads(pkg_json.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    pkg_data = loaded
            except (OSError, json.JSONDecodeError):
                pkg_data = {}
        all_deps = {
            **dict(pkg_data.get("dependencies") or {}),
            **dict(pkg_data.get("devDependencies") or {}),
        }
        dep_names = {str(k).lower() for k in all_deps}
        ts_rules = [
            "界面图标统一使用已声明图标库，禁止以 emoji 作为功能图标或占位符。",
            "前端 API 调用路径与后端路由常量严格一致，禁止硬编码猜测端口或接口。",
        ]
        if tsconfig.is_file() or "typescript" in dep_names:
            ts_rules.append("启用严格类型检查，避免 any 与未校验的非空断言。")
        if "next" in dep_names:
            ts_rules.append(
                "Next.js Route Handler 使用命名导出（GET/POST 等），区分 Server/Client 边界。"
            )
        elif "react" in dep_names:
            ts_rules.append("React 列表渲染使用稳定 key，避免在 render 内制造副作用。")
        elif "vue" in dep_names:
            ts_rules.append("Vue 组件显式声明 props/emits 类型并保持单向数据流。")
        _add(
            DetectedManifestStack(
                name="javascript-typescript",
                manifest_file=(
                    "tsconfig.json"
                    if tsconfig.is_file() and not pkg_json.is_file()
                    else "package.json"
                ),
                language=(
                    "typescript"
                    if (tsconfig.is_file() or "typescript" in dep_names)
                    else "javascript"
                ),
                rules=ts_rules,
            )
        )

    if (root / "go.mod").is_file():
        _add(
            DetectedManifestStack(
                name="go",
                manifest_file="go.mod",
                language="go",
                rules=[
                    '所有阻塞/IO 边界以 context.Context 作为首参并显式传播错误（fmt.Errorf("%w", err)）。',
                    "变更后运行 `go test ./...` 与竞态检查，不得忽略返回 err。",
                ],
            )
        )

    if (root / "Cargo.toml").is_file():
        _add(
            DetectedManifestStack(
                name="rust",
                manifest_file="Cargo.toml",
                language="rust",
                rules=[
                    "生产路径优先使用 Result 与 ? 向上传播错误，禁止新增无保护 unwrap()/expect()。",
                    "变更后运行 `cargo clippy` 与 `cargo test`。",
                ],
            )
        )

    if (root / "pom.xml").is_file() or any(
        (root / name).is_file() for name in ("build.gradle", "build.gradle.kts")
    ):
        manifest = "pom.xml" if (root / "pom.xml").is_file() else "build.gradle"
        _add(
            DetectedManifestStack(
                name="jvm",
                manifest_file=manifest,
                language="java",
                rules=[
                    "保持 DTO 与实体边界分离，外部入参必须经 Bean Validation 校验。",
                ],
            )
        )

    if (root / "Dockerfile").is_file():
        _add(
            DetectedManifestStack(
                name="docker",
                manifest_file="Dockerfile",
                language="docker",
                rules=[
                    "镜像固定基础标签版本，避免以 root 运行并清理构建缓存以减小攻击面。",
                ],
            )
        )

    return stacks


def resolve_verification_status(
    project_dir: Path,
    *,
    verified_commands: list[str] | None = None,
    candidate_digest: str | None = None,
) -> tuple[str, str]:
    """基于编辑债务与最新证据摘要判定当前技术验证标签（``verified`` 或 ``not-run``）。"""
    from ..artifact_utils import resolve_work_item_identity
    from ..enforcement.edit_debt import EditDebtTracker
    from ..extensions.evidence import build_candidate_identity
    from ..reviewers.fresh_verification_evidence import inspect_current_fresh_verification

    root = Path(project_dir).resolve()
    debt = EditDebtTracker(root).load()
    if debt.integrity_error:
        return "not-run", debt.integrity_error
    if debt.pending_files:
        return "not-run", f"存在 {len(debt.pending_files)} 个未验证编辑文件"
    identity = resolve_work_item_identity(root)
    if not identity.valid or not identity.work_item_id:
        return "not-run", "缺少有效的当前工作项绑定"
    current_digest = build_candidate_identity(root).candidate_digest
    if not current_digest or (candidate_digest is not None and candidate_digest != current_digest):
        return "not-run", "当前代码版本摘要缺失或不匹配"
    receipt = debt.last_verification
    if (
        debt.last_verified_at
        and receipt.get("full_project") is True
        and receipt.get("candidate_digest") == current_digest
        and receipt.get("work_item_id") == identity.work_item_id
    ):
        return "verified", "已有绑定当前工作项及当前代码版本的完整范围验证回执"
    evidence = inspect_current_fresh_verification(root)
    envelope = (evidence.payload or {}).get("evidence_envelope", {})
    if (
        evidence.passed
        and evidence.candidate_digest == current_digest
        and isinstance(envelope, dict)
        and envelope.get("work_item_id") == identity.work_item_id
    ):
        return "verified", "已有绑定当前工作项和当前代码版本的真实测试证据"
    # A list of command strings, timestamps or an unbound legacy JSON is not evidence.
    return "not-run", "尚未观测到匹配当前工作项和代码版本的新鲜通过证据"


def build_standards_card(
    project_dir: Path,
    *,
    max_chars: int = 1800,
    verified_commands: list[str] | None = None,
    candidate_digest: str | None = None,
) -> str:
    """构造清单驱动的紧凑技术规范卡片，默认强制携带 ``[verification: not-run]`` 或 ``verified`` 标记。"""
    stacks = detect_project_manifests(project_dir)
    if not stacks:
        return ""

    status, reason = resolve_verification_status(
        project_dir,
        verified_commands=verified_commands,
        candidate_digest=candidate_digest,
    )
    lines: list[str] = [
        f"## 清单驱动工程规范 [verification: {status}]",
        f"> 验证状态说明: {reason}",
        "",
    ]
    for stack in stacks:
        lines.append(f"- **{stack.name}** (`{stack.manifest_file}`):")
        for rule in stack.rules:
            lines.append(f"  - {rule}")

    card = "\n".join(lines).strip()
    if len(card) > max_chars:
        card = card[: max(120, max_chars - 24)].rstrip() + "\n... [standards truncated]"
    return card
