"""Mechanical Sweep 与变更影响范围路由。

借鉴 LocalHarness / DeepSeek Harness 的确定性静态清扫思路，以纯 Python
AST/tokenize 与项目依赖清单完成以下零运行时依赖检查：
1. 跨语言幻觉/损坏导入检查（Python 相对导入、本地包子模块、声明清单缺失包；JS/TS 相对导入与 package.json）；
2. 生产源码占位符/未实现存根检查（concrete ``raise NotImplementedError``、TODO/FIXME/TBD 注释、JS/TS 未实现错误与 Lorem ipsum）；
3. 高置信度内联密钥泄漏扫描（AWS/GitHub/OpenAI/Private Key 等，排除正则与占位符样例）；
4. 基于 Git 变更文件与反向依赖图的受影响测试/规则范围路由（``select_affected_checks``）。
"""

from __future__ import annotations

import ast
import fnmatch
import io
import json
import re
import subprocess  # nosec B404
import sys
import tokenize
from collections import defaultdict, deque
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

from ..analyzer.dependency_graph import DependencyGraphBuilder
from .js_lexical import mask_js_noncode
from .source_inventory import SourceScanError, source_scan_scope

_SWEEP_SCAN_IGNORED_DIRS = frozenset(
    {
        ".git",
        ".super-dev",
        ".venv",
        "venv",
        "env",
        "node_modules",
        "build",
        "dist",
        "output",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "super_dev.egg-info",
    }
)

_DEFAULT_IGNORED_PREFIXES = (
    "tests/",
    "test/",
    "docs/",
    "knowledge/",
    "templates/",
    "fixtures/",
    "examples/",
    "migrations/",
    "scripts/",
)

_PY_STDLIB_NAMES: frozenset[str] = (
    frozenset(getattr(sys, "stdlib_module_names", set()))
    | frozenset(sys.builtin_module_names)
    | frozenset({"__future__", "typing_extensions"})
)

_PY_IMPORT_ALIASES: dict[str, set[str]] = {
    "yaml": {"pyyaml"},
    "pil": {"pillow"},
    "cv2": {"opencv-python", "opencv-python-headless", "opencv-contrib-python"},
    "bs4": {"beautifulsoup4"},
    "sklearn": {"scikit-learn"},
    "dotenv": {"python-dotenv"},
    "jwt": {"pyjwt", "python-jose"},
    "jose": {"python-jose"},
    "dateutil": {"python-dateutil"},
    "magic": {"python-magic", "python-magic-bin"},
    "git": {"gitpython"},
    "serial": {"pyserial"},
    "crypto": {"pycryptodome", "pycryptodomex"},
    "fitz": {"pymupdf"},
    "docx": {"python-docx"},
    "pptx": {"python-pptx"},
    "multipart": {"python-multipart"},
    "ddgs": {"duckduckgo-search", "ddgs"},
    "starlette": {"starlette", "fastapi"},
    "anyio": {"anyio", "fastapi", "httpx", "starlette"},
    "click": {"click", "typer", "uvicorn", "rich"},
    "rich": {"rich"},
    "pydantic": {"pydantic", "fastapi"},
    "markupsafe": {"markupsafe", "jinja2", "flask"},
    "pkg_resources": {"setuptools"},
    "setuptools": {"setuptools"},
}

_NODE_CORE_MODULES: frozenset[str] = frozenset(
    {
        "assert",
        "async_hooks",
        "buffer",
        "child_process",
        "cluster",
        "console",
        "constants",
        "crypto",
        "dgram",
        "diagnostics_channel",
        "dns",
        "domain",
        "events",
        "fs",
        "http",
        "http2",
        "https",
        "inspector",
        "module",
        "net",
        "os",
        "path",
        "perf_hooks",
        "process",
        "punycode",
        "querystring",
        "readline",
        "repl",
        "stream",
        "string_decoder",
        "sys",
        "timers",
        "tls",
        "trace_events",
        "tty",
        "url",
        "util",
        "v8",
        "vm",
        "wasi",
        "worker_threads",
        "zlib",
    }
)

_COMMENT_PLACEHOLDER_RE = re.compile(
    r"(?:^\s*(?:TODO|FIXME|XXX|HACK|TBD)(?:\s*[:\-(]|\s+[A-Za-z0-9_\u4e00-\u9fff])|(?<![-\w/])(?:TODO|FIXME|HACK|TBD)\s*[:\-])",
    re.IGNORECASE,
)
_TEXT_PLACEHOLDER_RE = re.compile(
    r"(?:\bLorem ipsum\b|not implemented yet|throw new Error\(['\"](?:todo|not implemented|tbd)['\"]\))",
    re.IGNORECASE,
)
_JS_COMMENT_MARKER_RE = re.compile(
    r"(?:^|\s)//\s*(?:TODO|FIXME|TBD|HACK)\b(?:\s*[:\-(]|\s+[A-Za-z0-9_\u4e00-\u9fff])",
    re.IGNORECASE,
)
_JS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[\w*{}\s,]+\s+from\s+)?|export\s+[\w*{}\s,]+\s+from\s+|require\s*\(\s*)["']([^"']+)["']"""
)

_SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16,20}\b")),
    ("github_pat", re.compile(r"\b(?:ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("api_secret_sk", re.compile(r"\bsk-[A-Za-z0-9_-]{24,}(?![A-Za-z0-9_-])")),
    (
        "private_key_block",
        re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |PGP )?PRIVATE KEY-----"),
    ),
)

# Exempt only known placeholder values, never unrelated words on the same line.
_SAFE_SECRET_VALUES = frozenset({"AKIAIOSFODNN7EXAMPLE"})


def normalize_dist_name(name: str) -> str:
    """按照 PEP 503 归一化 Python 包名（小写并将 -, _, . 统一为 -）。"""
    return re.sub(r"[-_.]+", "-", str(name or "").strip().lower())


@dataclass
class SweepFinding:
    """Mechanical Sweep 单条静态发现。"""

    rule_id: str
    category: str
    severity: str
    file: str
    line: int
    symbol: str
    message: str
    suggestion: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "category": self.category,
            "severity": self.severity,
            "file": self.file,
            "line": self.line,
            "symbol": self.symbol,
            "message": self.message,
            "suggestion": self.suggestion,
        }


@dataclass
class SweepReport:
    """Mechanical Sweep 扫描汇总报告。"""

    project_dir: str
    scanned_files: int
    changed_files_only: bool = False
    findings: list[SweepFinding] = field(default_factory=list)
    affected_targets: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(item.severity == "critical" for item in self.findings)

    def summary_by_category(self) -> dict[str, int]:
        counts: dict[str, int] = defaultdict(int)
        for item in self.findings:
            counts[item.category] += 1
        return dict(sorted(counts.items()))

    def to_dict(self) -> dict[str, Any]:
        return {
            "project_dir": self.project_dir,
            "scanned_files": self.scanned_files,
            "changed_files_only": self.changed_files_only,
            "passed": self.passed,
            "findings_count": len(self.findings),
            "summary_by_category": self.summary_by_category(),
            "affected_targets": list(self.affected_targets),
            "findings": [item.to_dict() for item in self.findings],
        }

    def to_markdown(self) -> str:
        lines = [
            "# Mechanical Sweep 静态清扫报告",
            "",
            f"- 扫描范围: {'变更影响范围' if self.changed_files_only else '全项目源码'}",
            f"- 扫描文件数: {self.scanned_files}",
            f"- 结论: {'PASS' if self.passed else 'FAIL'}（发现 {len(self.findings)} 项）",
            "",
        ]
        if self.findings:
            lines.extend(["## 发现明细", ""])
            for item in self.findings[:50]:
                lines.append(
                    f"- [{item.severity.upper()}] `{item.file}:{item.line}` ({item.rule_id}) {item.message}"
                )
        else:
            lines.append("未发现坏导入、生产占位存根或内联密钥风险。")
        lines.append("")
        return "\n".join(lines)


@dataclass
class ScopeImpact:
    """变更文件经过反向依赖图扩展后的影响评估结果。"""

    changed_files: list[str] = field(default_factory=list)
    affected_files: list[str] = field(default_factory=list)
    affected_tests: list[str] = field(default_factory=list)
    fallback_full: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "changed_files": list(self.changed_files),
            "affected_files": list(self.affected_files),
            "affected_tests": list(self.affected_tests),
            "fallback_full": self.fallback_full,
        }


def get_changed_files(project_dir: Path, base_ref: str = "HEAD") -> list[str]:
    """获取当前工作区未提交/相对基线发生变更的文件列表（POSIX 相对路径）。"""
    root = project_dir.resolve()
    changed: list[str] = []
    seen: set[str] = set()

    def _add(raw: bytes) -> None:
        rel = raw.decode("utf-8", errors="surrogateescape")
        if rel and rel not in seen:
            seen.add(rel)
            changed.append(rel)

    try:
        proc = subprocess.run(  # nosec B603 B607
            ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"],
            cwd=root,
            capture_output=True,
            timeout=10,
            check=False,
        )
        if proc.returncode != 0:
            return []  # Unknown scope; caller must fall back to full scan.
        records = iter(proc.stdout.split(b"\0"))
        for record in records:
            if len(record) < 4:
                continue
            _add(record[3:])
            if b"R" in record[:2] or b"C" in record[:2]:
                _add(next(records, b""))  # Include both rename sides (deleted import targets).
        if base_ref and base_ref != "HEAD":
            proc = subprocess.run(  # nosec B603 B607
                ["git", "diff", "--name-only", "--no-renames", "-z", base_ref, "--"],
                cwd=root,
                capture_output=True,
                timeout=10,
                check=False,
            )
            if proc.returncode != 0:
                return []
            for record in proc.stdout.split(b"\0"):
                _add(record)
    except (OSError, subprocess.SubprocessError):
        return []

    return changed


def select_affected_checks(
    project_dir: Path,
    changed_files: list[str] | None = None,
    *,
    base_ref: str = "HEAD",
) -> ScopeImpact:
    """根据变更文件与模块反向依赖图，计算受影响源码与建议运行的测试文件。"""
    root = project_dir.resolve()
    if changed_files is None:
        changed = get_changed_files(root, base_ref=base_ref)
    else:
        changed = [
            str(item).replace("\\", "/").removeprefix("./") for item in changed_files if item
        ]

    if not changed:
        return ScopeImpact(
            changed_files=[], affected_files=[], affected_tests=[], fallback_full=True
        )

    # 配置/核心锁文件改动时回退全量建议
    global_triggers = {
        "pyproject.toml",
        "package.json",
        "super-dev.yaml",
        "conftest.py",
        "go.mod",
        "go.sum",
        "Cargo.toml",
        "Cargo.lock",
        "uv.lock",
        "poetry.lock",
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "bun.lockb",
        "bun.lock",
        "Pipfile",
        "Pipfile.lock",
        "tsconfig.json",
        "setup.cfg",
        "pytest.ini",
        "ruff.toml",
        ".ruff.toml",
    }
    if any(
        Path(path).name in global_triggers
        or Path(path).name.startswith("requirements")
        or Path(path).suffix in {".json", ".yaml", ".yml", ".toml", ".lock"}
        or ".config." in Path(path).name
        or not (root / path).is_file()
        for path in changed
    ):
        all_tests = sorted(
            path.relative_to(root).as_posix()
            for path in root.glob("tests/**/test_*.py")
            if path.is_file()
        )
        return ScopeImpact(
            changed_files=changed,
            affected_files=changed,
            affected_tests=all_tests,
            fallback_full=True,
        )

    reverse_adj: dict[str, set[str]] = defaultdict(set)
    try:
        graph = DependencyGraphBuilder(root).build()
        for edge in graph.edges:
            reverse_adj[edge.target].add(edge.source)
    except Exception:
        return ScopeImpact(changed_files=changed, fallback_full=True)

    affected: list[str] = []
    visited: set[str] = set()
    queue: deque[str] = deque(changed)
    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        affected.append(current)
        for dependent in sorted(reverse_adj.get(current, ())):
            if dependent not in visited:
                queue.append(dependent)

    # 基于文件主干匹配候选测试
    candidate_stems = {
        Path(path).stem.removeprefix("test_").removesuffix("_test")
        for path in affected
        if Path(path).suffix in {".py", ".ts", ".tsx", ".js", ".jsx"}
    }
    affected_tests: list[str] = []
    seen_tests: set[str] = set()

    for path in affected:
        name = Path(path).name
        if name.startswith("test_") or ".test." in name or ".spec." in name:
            if (root / path).is_file() and path not in seen_tests:
                seen_tests.add(path)
                affected_tests.append(path)

    for test_dir_name in ("tests", "test"):
        test_dir = root / test_dir_name
        if not test_dir.is_dir():
            continue
        for candidate in sorted(test_dir.rglob("test_*.py")):
            rel = candidate.relative_to(root).as_posix()
            stem = candidate.stem.removeprefix("test_")
            if stem in candidate_stems or any(
                stem.startswith(f"{item}_") for item in candidate_stems if item
            ):
                if rel not in seen_tests:
                    seen_tests.add(rel)
                    affected_tests.append(rel)

    return ScopeImpact(
        changed_files=changed,
        affected_files=sorted(affected),
        affected_tests=affected_tests,
        fallback_full=False,
    )


def rule_matches_scope(scope_globs: Iterable[str], changed_files: Iterable[str]) -> bool:
    """判断规则声明的 ``scope_globs`` 是否命中给定变更文件集合。"""
    globs = [str(g).strip() for g in scope_globs if str(g).strip()]
    changed = [
        str(f).replace("\\", "/").removeprefix("./") for f in changed_files if str(f).strip()
    ]
    if not globs or not changed:
        return True
    for file_path in changed:
        for pattern in globs:
            if fnmatch.fnmatch(file_path, pattern) or fnmatch.fnmatch(
                Path(file_path).name, pattern
            ):
                return True
    return False


class MechanicalSweep:
    """面向多种源码语言的确定性静态清扫器。"""

    SOURCE_EXTENSIONS = frozenset({".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"})

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir.resolve()

    def scan(
        self,
        changed_files: list[str] | None = None,
        *,
        include_tests: bool = False,
        check_undeclared_imports: bool = True,
    ) -> SweepReport:
        files = self._collect_target_files(changed_files, include_tests=include_tests)
        py_declared_deps, py_manifest_present, py_project_pkg = self._load_python_declared_deps()
        js_declared_deps, js_manifest_present = self._load_js_declared_deps()
        local_py_roots = self._collect_local_python_roots()

        findings: list[SweepFinding] = []
        for path in files:
            rel = path.relative_to(self.project_dir).as_posix()
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
            except (OSError, UnicodeError) as exc:
                raise SourceScanError(f"受阻（BLOCKED）：源码读取未完成：{rel}") from exc

            if path.suffix == ".py":
                findings.extend(
                    self._scan_python_file(
                        path=path,
                        rel=rel,
                        content=content,
                        local_roots=local_py_roots,
                        declared_deps=py_declared_deps,
                        manifest_present=py_manifest_present,
                        project_pkg=py_project_pkg,
                        check_undeclared_imports=check_undeclared_imports,
                    )
                )
            else:
                findings.extend(
                    self._scan_js_file(
                        path=path,
                        rel=rel,
                        content=content,
                        declared_deps=js_declared_deps,
                        manifest_present=js_manifest_present,
                        check_undeclared_imports=check_undeclared_imports,
                    )
                )
            findings.extend(self._scan_secrets(rel=rel, content=content))

        return SweepReport(
            project_dir=str(self.project_dir),
            scanned_files=len(files),
            changed_files_only=changed_files is not None,
            findings=findings,
            affected_targets=[path.relative_to(self.project_dir).as_posix() for path in files],
        )

    def _collect_target_files(
        self, changed_files: list[str] | None, *, include_tests: bool
    ) -> list[Path]:
        if changed_files is not None:
            selected: list[Path] = []
            for raw in changed_files:
                candidate = (self.project_dir / str(raw).removeprefix("./")).resolve()
                try:
                    rel = candidate.relative_to(self.project_dir).as_posix()
                except ValueError:
                    continue
                if (
                    candidate.is_file()
                    and candidate.suffix in self.SOURCE_EXTENSIONS
                    and (include_tests or not self._is_ignored_rel(rel))
                ):
                    selected.append(candidate)
            return sorted(set(selected))

        matched: list[Path] = []
        with source_scan_scope(self.project_dir, _SWEEP_SCAN_IGNORED_DIRS) as inventory:
            for candidate in inventory.files:
                if candidate.suffix not in self.SOURCE_EXTENSIONS:
                    continue
                rel = candidate.relative_to(self.project_dir).as_posix()
                if not include_tests and self._is_ignored_rel(rel):
                    continue
                matched.append(candidate)
        return sorted(matched)

    @staticmethod
    def _is_ignored_rel(rel: str) -> bool:
        lower = rel.lower().replace("\\", "/")
        if any(
            lower.startswith(prefix) or f"/{prefix}" in lower
            for prefix in _DEFAULT_IGNORED_PREFIXES
        ):
            return True
        name = Path(lower).name
        if (
            name.startswith("test_")
            or name.endswith("_test.py")
            or ".test." in name
            or ".spec." in name
        ):
            return True
        return False

    def _collect_local_python_roots(self) -> set[str]:
        roots: set[str] = set()
        for base in (self.project_dir, self.project_dir / "src"):
            if not base.is_dir():
                continue
            for entry in base.iterdir():
                if entry.name.startswith("."):
                    continue
                if entry.is_dir() and (
                    (entry / "__init__.py").is_file() or any(entry.glob("*.py"))
                ):
                    roots.add(entry.name)
                elif entry.is_file() and entry.suffix == ".py":
                    roots.add(entry.stem)
        return roots

    def _load_python_declared_deps(self) -> tuple[set[str], bool, str]:
        deps: set[str] = set()
        manifest_present = False
        project_pkg = ""

        pyproject = self.project_dir / "pyproject.toml"
        if pyproject.is_file():
            try:
                data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
                manifest_present = True
                project_section = data.get("project", {}) if isinstance(data, dict) else {}
                if isinstance(project_section, dict):
                    raw_name = str(project_section.get("name", "")).strip()
                    if raw_name:
                        project_pkg = normalize_dist_name(raw_name)
                        deps.add(project_pkg)
                    for req in project_section.get("dependencies", []) or []:
                        deps.add(self._extract_req_name(str(req)))
                    opt = project_section.get("optional-dependencies", {}) or {}
                    if isinstance(opt, dict):
                        for group_reqs in opt.values():
                            if isinstance(group_reqs, list):
                                for req in group_reqs:
                                    deps.add(self._extract_req_name(str(req)))
                dep_groups = data.get("dependency-groups", {}) if isinstance(data, dict) else {}
                if isinstance(dep_groups, dict):
                    for group_reqs in dep_groups.values():
                        if isinstance(group_reqs, list):
                            for req in group_reqs:
                                if isinstance(req, str):
                                    deps.add(self._extract_req_name(req))
                poetry_deps = (
                    data.get("tool", {}).get("poetry", {}).get("dependencies", {})
                    if isinstance(data, dict)
                    else {}
                )
                if isinstance(poetry_deps, dict):
                    for name in poetry_deps:
                        if str(name).lower() != "python":
                            deps.add(normalize_dist_name(str(name)))
            except (OSError, tomllib.TOMLDecodeError):
                pass

        for req_file in sorted(self.project_dir.glob("requirements*.txt")):
            manifest_present = True
            try:
                for line in req_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                    cleaned = line.split("#", 1)[0].strip()
                    if cleaned and not cleaned.startswith(("-", "--")):
                        deps.add(self._extract_req_name(cleaned))
            except OSError:
                continue

        deps.discard("")
        return deps, manifest_present and bool(deps), project_pkg

    @staticmethod
    def _extract_req_name(spec: str) -> str:
        base = re.split(r"[<>=!~;\[\s@]", spec.strip(), maxsplit=1)[0]
        return normalize_dist_name(base)

    def _load_js_declared_deps(self) -> tuple[set[str], bool]:
        pkg_json = self.project_dir / "package.json"
        if not pkg_json.is_file():
            return set(), False
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return set(), False
        deps: set[str] = set()
        for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
            block = data.get(key)
            if isinstance(block, dict):
                for name in block:
                    deps.add(str(name).strip())
        return deps, bool(deps)

    def _scan_python_file(
        self,
        *,
        path: Path,
        rel: str,
        content: str,
        local_roots: set[str],
        declared_deps: set[str],
        manifest_present: bool,
        project_pkg: str,
        check_undeclared_imports: bool,
    ) -> list[SweepFinding]:
        findings: list[SweepFinding] = []

        # 1. Token-level comment check for TODO/FIXME/TBD/HACK
        try:
            tokens = tokenize.generate_tokens(io.StringIO(content).readline)
            for tok in tokens:
                if tok.type == tokenize.COMMENT:
                    text = tok.string.lstrip("#").strip()
                    if _COMMENT_PLACEHOLDER_RE.search(text):
                        findings.append(
                            SweepFinding(
                                rule_id="SWEEP-PLACEHOLDER-COMMENT",
                                category="placeholder",
                                severity="medium",
                                file=rel,
                                line=tok.start[0],
                                symbol="",
                                message=f"残留注释标记: {text[:80]}",
                                suggestion="在交付或合并前解决该标记或移入 .super-dev/parking-lot.json。",
                            )
                        )
        except tokenize.TokenError:
            pass

        # 2. AST-level import and concrete stub check
        try:
            tree = ast.parse(content, filename=rel)
        except SyntaxError:
            return findings

        self._walk_python_ast(
            node=tree,
            path=path,
            rel=rel,
            local_roots=local_roots,
            declared_deps=declared_deps,
            manifest_present=manifest_present,
            project_pkg=project_pkg,
            check_undeclared_imports=check_undeclared_imports,
            findings=findings,
            in_try_import=False,
            in_type_checking=False,
            in_abstract_class=False,
        )
        return findings

    def _walk_python_ast(
        self,
        *,
        node: ast.AST,
        path: Path,
        rel: str,
        local_roots: set[str],
        declared_deps: set[str],
        manifest_present: bool,
        project_pkg: str,
        check_undeclared_imports: bool,
        findings: list[SweepFinding],
        in_try_import: bool,
        in_type_checking: bool,
        in_abstract_class: bool,
    ) -> None:
        if isinstance(node, ast.Try):
            handles_import_error = any(
                self._handler_catches_import(handler) for handler in node.handlers
            )
            for child in node.body:
                self._walk_python_ast(
                    node=child,
                    path=path,
                    rel=rel,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                    in_try_import=in_try_import or handles_import_error,
                    in_type_checking=in_type_checking,
                    in_abstract_class=in_abstract_class,
                )
            for branch in (*node.handlers, *node.orelse, *node.finalbody):
                self._walk_python_ast(
                    node=branch,
                    path=path,
                    rel=rel,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                    in_try_import=in_try_import,
                    in_type_checking=in_type_checking,
                    in_abstract_class=in_abstract_class,
                )
            return

        if isinstance(node, ast.If) and self._is_type_checking_guard(node.test):
            for child in node.body:
                self._walk_python_ast(
                    node=child,
                    path=path,
                    rel=rel,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                    in_try_import=in_try_import,
                    in_type_checking=True,
                    in_abstract_class=in_abstract_class,
                )
            for child in node.orelse:
                self._walk_python_ast(
                    node=child,
                    path=path,
                    rel=rel,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                    in_try_import=in_try_import,
                    in_type_checking=in_type_checking,
                    in_abstract_class=in_abstract_class,
                )
            return

        if isinstance(node, ast.ClassDef):
            abstract_class = in_abstract_class or self._is_abstract_class(node)
            for child in node.body:
                self._walk_python_ast(
                    node=child,
                    path=path,
                    rel=rel,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                    in_try_import=in_try_import,
                    in_type_checking=in_type_checking,
                    in_abstract_class=abstract_class,
                )
            return

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            is_abstract_fn = in_abstract_class or self._has_abstract_decorator(node)
            if not is_abstract_fn:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Raise) and self._is_not_implemented_raise(sub):
                        findings.append(
                            SweepFinding(
                                rule_id="SWEEP-PLACEHOLDER-STUB",
                                category="placeholder",
                                severity="high",
                                file=rel,
                                line=getattr(sub, "lineno", node.lineno),
                                symbol=node.name,
                                message=f"非抽象函数 `{node.name}` 直接抛出 NotImplementedError 占位存根。",
                                suggestion="补全实现或将该能力显式标记为抽象协议/基类方法。",
                            )
                        )
            # Continue into the executable body for imports, including local imports.

        if isinstance(node, ast.ImportFrom) and not in_try_import and not in_type_checking:
            if node.level > 0:
                self._check_python_relative_import(path=path, rel=rel, node=node, findings=findings)
            elif node.module:
                self._check_python_absolute_import(
                    rel=rel,
                    lineno=node.lineno,
                    module_name=node.module,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                )
        elif isinstance(node, ast.Import) and not in_try_import and not in_type_checking:
            for alias in node.names:
                self._check_python_absolute_import(
                    rel=rel,
                    lineno=node.lineno,
                    module_name=alias.name,
                    local_roots=local_roots,
                    declared_deps=declared_deps,
                    manifest_present=manifest_present,
                    project_pkg=project_pkg,
                    check_undeclared_imports=check_undeclared_imports,
                    findings=findings,
                )

        for sub_node in ast.iter_child_nodes(node):
            self._walk_python_ast(
                node=sub_node,
                path=path,
                rel=rel,
                local_roots=local_roots,
                declared_deps=declared_deps,
                manifest_present=manifest_present,
                project_pkg=project_pkg,
                check_undeclared_imports=check_undeclared_imports,
                findings=findings,
                in_try_import=in_try_import,
                in_type_checking=in_type_checking,
                in_abstract_class=in_abstract_class,
            )

    def _check_python_relative_import(
        self,
        *,
        path: Path,
        rel: str,
        node: ast.ImportFrom,
        findings: list[SweepFinding],
    ) -> None:
        base_dir = path.parent
        for _ in range(max(node.level - 1, 0)):
            base_dir = base_dir.parent
        if node.module:
            target = base_dir.joinpath(*node.module.split("."))
            if target.with_suffix(".py").is_file() or (target / "__init__.py").is_file():
                return
            findings.append(
                SweepFinding(
                    rule_id="SWEEP-IMPORT-BROKEN",
                    category="import",
                    severity="critical",
                    file=rel,
                    line=node.lineno,
                    symbol=f"{'.' * node.level}{node.module}",
                    message=f"相对导入目标不存在: {'.' * node.level}{node.module}",
                    suggestion="确认相对路径拼写与目标模块文件是否已创建。",
                )
            )
            return

        # `from . import submod`
        for alias in node.names:
            if alias.name == "*":
                continue
            target = base_dir / alias.name
            init_file = base_dir / "__init__.py"
            if (
                target.with_suffix(".py").is_file()
                or (target / "__init__.py").is_file()
                or (
                    init_file.is_file()
                    and alias.name in init_file.read_text(encoding="utf-8", errors="ignore")
                )
            ):
                continue
            findings.append(
                SweepFinding(
                    rule_id="SWEEP-IMPORT-BROKEN",
                    category="import",
                    severity="critical",
                    file=rel,
                    line=node.lineno,
                    symbol=f"{'.' * node.level}{alias.name}",
                    message=f"相对导入成员不存在对应子模块或导出: {'.' * node.level} import {alias.name}",
                    suggestion="创建对应模块文件或修正相对导入。",
                )
            )

    def _check_python_absolute_import(
        self,
        *,
        rel: str,
        lineno: int,
        module_name: str,
        local_roots: set[str],
        declared_deps: set[str],
        manifest_present: bool,
        project_pkg: str,
        check_undeclared_imports: bool,
        findings: list[SweepFinding],
    ) -> None:
        parts = [part for part in module_name.split(".") if part]
        if not parts:
            return
        top = parts[0]
        if top in _PY_STDLIB_NAMES:
            return

        if top in local_roots:
            if len(parts) > 1:
                for base in (self.project_dir, self.project_dir / "src"):
                    root_pkg = base / top
                    if root_pkg.is_dir():
                        sub = root_pkg.joinpath(*parts[1:])
                        if sub.with_suffix(".py").is_file() or (sub / "__init__.py").is_file():
                            return
                        parent_init = sub.parent / "__init__.py"
                        if parent_init.is_file() and parts[-1] in parent_init.read_text(
                            encoding="utf-8", errors="ignore"
                        ):
                            return
                        findings.append(
                            SweepFinding(
                                rule_id="SWEEP-IMPORT-BROKEN",
                                category="import",
                                severity="critical",
                                file=rel,
                                line=lineno,
                                symbol=module_name,
                                message=f"本地模块导入路径不存在: {module_name}",
                                suggestion="检查本地包与子模块路径是否一致。",
                            )
                        )
                        return
            return

        if not (check_undeclared_imports and manifest_present):
            return
        normalized_top = normalize_dist_name(top)
        if project_pkg and normalized_top == project_pkg:
            return
        candidates = {normalized_top} | _PY_IMPORT_ALIASES.get(top.lower(), set())
        if any(normalize_dist_name(cand) in declared_deps for cand in candidates):
            return
        findings.append(
            SweepFinding(
                rule_id="SWEEP-IMPORT-UNDECLARED",
                category="import",
                severity="high",
                file=rel,
                line=lineno,
                symbol=module_name,
                message=f"第三方导入 `{top}` 未在项目依赖清单（pyproject.toml / requirements*.txt）中声明。",
                suggestion="将该依赖补充至清单，或在可选环境下使用 try/except ImportError 包裹。",
            )
        )

    def _scan_js_file(
        self,
        *,
        path: Path,
        rel: str,
        content: str,
        declared_deps: set[str],
        manifest_present: bool,
        check_undeclared_imports: bool,
    ) -> list[SweepFinding]:
        findings: list[SweepFinding] = []
        lines = content.splitlines()
        code_lines = mask_js_noncode(content)[0].splitlines()
        for lineno, line_text in enumerate(lines, start=1):
            if _JS_COMMENT_MARKER_RE.search(line_text):
                findings.append(
                    SweepFinding(
                        rule_id="SWEEP-PLACEHOLDER-COMMENT",
                        category="placeholder",
                        severity="medium",
                        file=rel,
                        line=lineno,
                        symbol="",
                        message=f"残留注释标记: {line_text.strip()[:80]}",
                        suggestion="清理占位注释或跟踪至未决事项登记簿。",
                    )
                )
            elif _TEXT_PLACEHOLDER_RE.search(line_text):
                findings.append(
                    SweepFinding(
                        rule_id="SWEEP-PLACEHOLDER-STUB",
                        category="placeholder",
                        severity="high",
                        file=rel,
                        line=lineno,
                        symbol="",
                        message=f"检测到占位文本或未实现存根: {line_text.strip()[:80]}",
                        suggestion="替换为真实业务逻辑与界面文案。",
                    )
                )

            for match in _JS_IMPORT_RE.finditer(line_text):
                if not code_lines[lineno - 1][match.start() : match.start() + 6].strip():
                    continue
                spec = match.group(1).strip()
                if "vite" in declared_deps and "?" in spec:
                    base, _, query = spec.partition("?")
                    if set(query.split("&")) <= {
                        "worker",
                        "sharedworker",
                        "raw",
                        "url",
                        "inline",
                        "init",
                    }:
                        spec = base
                if not spec:
                    continue
                if spec.startswith((".", "..")):
                    if not self._resolve_js_relative(path, spec):
                        findings.append(
                            SweepFinding(
                                rule_id="SWEEP-IMPORT-BROKEN",
                                category="import",
                                severity="critical",
                                file=rel,
                                line=lineno,
                                symbol=spec,
                                message=f"前端相对导入目标不存在: {spec}",
                                suggestion="确认导入路径与后缀文件是否存在。",
                            )
                        )
                elif check_undeclared_imports and manifest_present:
                    if spec.startswith(("node:", "@/", "~/", "virtual:", "/")):
                        continue
                    pkg_name = self._js_package_name(spec)
                    if pkg_name in _NODE_CORE_MODULES or pkg_name in declared_deps:
                        continue
                    findings.append(
                        SweepFinding(
                            rule_id="SWEEP-IMPORT-UNDECLARED",
                            category="import",
                            severity="high",
                            file=rel,
                            line=lineno,
                            symbol=spec,
                            message=f"包导入 `{pkg_name}` 未在 package.json 依赖中声明。",
                            suggestion="将该依赖添加到 package.json。",
                        )
                    )
        return findings

    @staticmethod
    def _resolve_js_relative(source_file: Path, spec: str) -> bool:
        target = (source_file.parent / spec).resolve()
        if target.is_file():
            return True
        exts = (
            ".ts",
            ".tsx",
            ".js",
            ".jsx",
            ".mjs",
            ".cjs",
            ".json",
            ".css",
            ".scss",
            ".svg",
            ".png",
        )
        for ext in exts:
            if Path(f"{target}{ext}").is_file():
                return True
            if not target.suffix and target.with_suffix(ext).is_file():
                return True
        if target.suffix == ".js":
            for ts_ext in (".ts", ".tsx"):
                if target.with_suffix(ts_ext).is_file():
                    return True
        if target.is_dir():
            for ext in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"):
                if (target / f"index{ext}").is_file():
                    return True
        return False

    @staticmethod
    def _js_package_name(spec: str) -> str:
        parts = spec.split("/")
        if spec.startswith("@") and len(parts) >= 2:
            return f"{parts[0]}/{parts[1]}"
        return parts[0]

    @staticmethod
    def _scan_secrets(*, rel: str, content: str) -> list[SweepFinding]:
        findings: list[SweepFinding] = []
        for lineno, line_text in enumerate(content.splitlines(), start=1):
            for kind, pattern in _SECRET_PATTERNS:
                for match in pattern.finditer(line_text):
                    matched_text = match.group(0)
                    if matched_text in _SAFE_SECRET_VALUES or re.fullmatch(
                        r"(?:sk-(?:proj-|live-|ant-)?|ghp_)[xX]{24,}", matched_text
                    ):
                        continue
                    findings.append(
                        SweepFinding(
                            rule_id="SWEEP-SECRET-LEAK",
                            category="secret",
                            severity="critical",
                            file=rel,
                            line=lineno,
                            symbol=kind,
                            message=f"源码中疑似存在内联硬编码凭据 ({kind})。",
                            suggestion="立即移除硬编码密钥并改由环境变量或密钥管理读取。",
                        )
                    )
        return findings

    @staticmethod
    def _handler_catches_import(handler: ast.ExceptHandler) -> bool:
        if handler.type is None:
            return True
        if isinstance(handler.type, ast.Name):
            return handler.type.id in {"ImportError", "ModuleNotFoundError", "Exception"}
        if isinstance(handler.type, ast.Tuple):
            return any(
                isinstance(item, ast.Name)
                and item.id in {"ImportError", "ModuleNotFoundError", "Exception"}
                for item in handler.type.elts
            )
        return False

    @staticmethod
    def _is_type_checking_guard(test: ast.AST) -> bool:
        if isinstance(test, ast.Name):
            return test.id == "TYPE_CHECKING"
        if isinstance(test, ast.Attribute):
            return test.attr == "TYPE_CHECKING"
        return False

    @staticmethod
    def _is_abstract_class(cls: ast.ClassDef) -> bool:
        if cls.name.startswith("Base") or cls.name.endswith(
            ("Base", "Adapter", "Interface", "Mixin", "Protocol")
        ):
            return True
        for base in cls.bases:
            name = base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
            if name in {"ABC", "Protocol", "ABCMeta"}:
                return True
        return False

    @staticmethod
    def _has_abstract_decorator(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
        for dec in fn.decorator_list:
            name = dec.id if isinstance(dec, ast.Name) else getattr(dec, "attr", "")
            if "abstractmethod" in name:
                return True
        return False

    @staticmethod
    def _is_not_implemented_raise(node: ast.Raise) -> bool:
        exc = node.exc
        if isinstance(exc, ast.Name):
            return exc.id == "NotImplementedError"
        if isinstance(exc, ast.Call):
            fn = exc.func
            name = fn.id if isinstance(fn, ast.Name) else getattr(fn, "attr", "")
            return name == "NotImplementedError"
        return False


def run_mechanical_sweep(
    project_dir: Path,
    *,
    changed_files: list[str] | None = None,
    include_tests: bool = False,
) -> SweepReport:
    """执行 Mechanical Sweep 的便捷入口函数。"""
    return MechanicalSweep(project_dir).scan(
        changed_files=changed_files,
        include_tests=include_tests,
    )
