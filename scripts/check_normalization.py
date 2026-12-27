"""Run the scoped repository and project normalization checks without changing repository files."""

from __future__ import annotations

import argparse
import ast
import importlib.util
import os
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
RULES = ("terms", "version", "generated", "project")

# These are content boundaries, not permission to hide current product copy violations.
EXEMPT_PREFIXES = {
    "docs/releases/": "历史发布说明保留当时事实",
    "docs/references/": "第三方或上游参考原文",
    "knowledge/": "经评审的外部知识内容，不是当前产品文案真源",
    "tests/": "测试夹具、反向样例与断言",
    "output/": "本地生成的历史验证证据",
    "artifacts-local/": "本地历史测试输出",
    ".fundev/changes/": "历史 change 回执与当时证据",
    ".fundev/baselines/": "历史测试基线",
    ".fundev/extensions/": "本地运行生成的测试证据",
}
EXEMPT_FILES = {
    "CHANGELOG.md": "历史发布说明保留当时事实",
    "docs/PRODUCT_BLUEPRINT_2.4.0.md": "历史产品蓝图，只登记漂移不改写历史",
    "fundev-website/components/pages/ChangelogPageContent.tsx": "历史更新日志",
}
EXEMPT_NAMES = {
    "uv.lock",
    "requirements.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
}
SKIPPED_PARTS = {".git", ".next", "build", "node_modules", "dist", "__pycache__", ".venv", "venv"}
CANDIDATE_RE = re.compile(r"候选(?:代码)?版本")
STATUS_RE = re.compile(r"\b(PASS|FAIL)\b")
STATUS_CONTEXT_RE = re.compile(r"状态|结果|status|result", re.I)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
TSX_COPY_KEYS = (
    "title",
    "body",
    "label",
    "text",
    "description",
    "message",
    "note",
    "answer",
    "question",
    "bestFor",
    "firstPrompt",
    "triggerLabel",
)
TSX_COPY_RE = re.compile(r"\b(?:" + "|".join(TSX_COPY_KEYS) + r")\s*:\s*['\"]([^'\"\n]+)['\"]")
JSX_TEXT_RE = re.compile(r">([^<>{}\n]+)<")


@dataclass(frozen=True)
class Finding:
    rule: str
    path: str
    line: int
    message: str

    def render(self) -> str:
        return f"HIT {self.rule} {self.path}:{self.line}: {self.message}"


def relative_path(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def exemption_for(root: Path, path: Path) -> str | None:
    relative = relative_path(root, path)
    parts = Path(relative).parts
    if parts:
        state_name = parts[0]
        if state_name.startswith(".") and state_name != ".fundev":
            state_root = root / state_name
            if "changes" in parts and (state_root / "changes").is_dir():
                return "非当前 change 档案保留当时事实"
            if (state_root / "SESSION_BRIEF.md").exists() or (
                state_root / "workflow-state.json"
            ).exists():
                return "非当前本地状态目录不参与当前文案检查"
    if path.name in EXEMPT_NAMES:
        return "第三方依赖锁文件"
    if relative in EXEMPT_FILES:
        return EXEMPT_FILES[relative]
    for prefix, reason in EXEMPT_PREFIXES.items():
        if relative.startswith(prefix):
            return reason
    return None


def eligible_file(root: Path, path: Path) -> bool:
    if SKIPPED_PARTS & set(path.parts):
        return False
    return exemption_for(root, path) is None


def iter_source_files(root: Path, suffixes: set[str]):
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            capture_output=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        # Synthetic fixtures and exported source archives may not have Git metadata.
        for directory, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(name for name in dirnames if name not in SKIPPED_PARTS)
            for name in sorted(filenames):
                path = Path(directory) / name
                if path.suffix in suffixes and eligible_file(root, path):
                    yield path
        return
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        path = root / os.fsdecode(raw)
        if path.is_file() and path.suffix in suffixes and eligible_file(root, path):
            yield path


def markdown_copy_lines(text: str):
    in_fence = False
    for line_number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        visible = INLINE_CODE_RE.sub("", line)
        if visible.strip():
            yield line_number, visible


class UserOutputStrings(ast.NodeVisitor):
    """Collect only direct CLI output strings, not API/schema exception fields."""

    def __init__(self) -> None:
        self.values: list[tuple[int, str]] = []

    def visit_Call(self, node: ast.Call) -> None:
        name = node.func.id if isinstance(node.func, ast.Name) else ""
        if isinstance(node.func, ast.Attribute):
            name = node.func.attr
        if name in {"print", "echo"}:
            for argument in node.args:
                self._collect(argument)
        self.generic_visit(node)

    def _collect(self, node: ast.AST) -> None:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            self.values.append((node.lineno, node.value))
        elif isinstance(node, ast.JoinedStr):
            literals = [
                item.value
                for item in node.values
                if isinstance(item, ast.Constant) and isinstance(item.value, str)
            ]
            if literals:
                self.values.append((node.lineno, "".join(literals)))


def python_copy_lines(path: Path):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (SyntaxError, UnicodeDecodeError):
        return
    collector = UserOutputStrings()
    collector.visit(tree)
    for line_number, value in collector.values:
        for offset, line in enumerate(value.splitlines()):
            yield line_number + offset, line


def tsx_copy_lines(text: str):
    for line_number, line in enumerate(text.splitlines(), 1):
        for match in TSX_COPY_RE.finditer(line):
            yield line_number, match.group(1)
        for match in JSX_TEXT_RE.finditer(line):
            yield line_number, match.group(1)


def copy_findings(path: str, line: int, text: str) -> list[Finding]:
    findings: list[Finding] = []
    if CANDIDATE_RE.search(text):
        findings.append(Finding("terms", path, line, "面向用户应使用‘当前代码版本’"))
    for match in STATUS_RE.finditer(text):
        status = match.group(1)
        prefix = text[: match.start()].rstrip()
        content_prefix = prefix.lstrip("-*#>0123456789. ")
        is_status_display = (
            not content_prefix.strip()
            or content_prefix.endswith((":", "：", "|"))
            or bool(STATUS_CONTEXT_RE.search(text))
        )
        if not is_status_display:
            continue
        required = "通过" if status == "PASS" else "失败"
        if required not in text:
            findings.append(Finding("terms", path, line, f"{status} 必须同时标注中文‘{required}’"))
    return findings


def check_terms(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_source_files(root, {".md", ".py", ".tsx"}):
        relative = relative_path(root, path)
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".md":
            lines = markdown_copy_lines(HTML_COMMENT_RE.sub("", text))
        elif path.suffix == ".py":
            lines = python_copy_lines(path)
        else:
            lines = tsx_copy_lines(text)
        for line_number, visible in lines:
            findings.extend(copy_findings(relative, line_number, visible))
    return findings


def version_line(root: Path, relative: str, pattern: str) -> tuple[str, int]:
    path = root / relative
    text = path.read_text(encoding="utf-8")
    match = re.search(pattern, text, re.M)
    if not match:
        raise ValueError(f"缺少版本定义: {relative}")
    return match.group(1), text[: match.start()].count("\n") + 1


def check_version(root: Path) -> list[Finding]:
    try:
        metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
        expected = str(metadata["project"]["version"])
        pyproject_line = (root / "pyproject.toml").read_text(encoding="utf-8").splitlines()
        pyproject_number = next(
            index for index, line in enumerate(pyproject_line, 1) if line.startswith("version = ")
        )
        runtime_version, runtime_line = version_line(
            root, "fundev/__init__.py", r'^__version__\s*=\s*["\']([^"\']+)["\']'
        )
        configured = yaml.safe_load((root / "fundev.yaml").read_text(encoding="utf-8"))
        config_version = str(configured["version"])
        config_line = next(
            index
            for index, line in enumerate(
                (root / "fundev.yaml").read_text(encoding="utf-8").splitlines(), 1
            )
            if line.startswith("version:")
        )
        template = (root / "fundev/skills/skill_template.py").read_text(encoding="utf-8")
        if "FUNDEV_VERSION = __version__" not in template:
            return [
                Finding(
                    "version",
                    "fundev/skills/skill_template.py",
                    1,
                    "技能模板必须从 fundev.__version__ 派生版本",
                )
            ]
    except (OSError, KeyError, StopIteration, ValueError, yaml.YAMLError) as exc:
        return [Finding("version", "pyproject.toml", 1, str(exc))]
    findings = []
    for actual, relative, line in (
        (runtime_version, "fundev/__init__.py", runtime_line),
        (config_version, "fundev.yaml", config_line),
    ):
        if actual != expected:
            findings.append(
                Finding(
                    "version", relative, line, f"版本 {actual} 与 pyproject 的 {expected} 不一致"
                )
            )
    if expected != runtime_version:
        findings.append(
            Finding(
                "version",
                "pyproject.toml",
                pyproject_number,
                f"元数据 {expected} 与运行时 {runtime_version} 不一致",
            )
        )
    return findings


def check_generated(root: Path) -> list[Finding]:
    sync_path = root / "scripts" / "sync_fundev_skills.py"
    if not sync_path.is_file():
        return [Finding("generated", "scripts/sync_fundev_skills.py", 1, "缺少既有同步检查")]
    spec = importlib.util.spec_from_file_location("_normalization_skill_sync", sync_path)
    if spec is None or spec.loader is None:
        return [Finding("generated", "scripts/sync_fundev_skills.py", 1, "无法加载既有同步检查")]
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return [
        Finding("generated", relative_path(root, path), 1, "生成物与唯一 Skill 模板逐字节不一致")
        for path in module.collect_mismatches()
    ]


def check_project(root: Path) -> list[Finding]:
    # This orchestration belongs to contributors. The product checker has no
    # dependency on this checkout or the names of Fundev's own files.
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from fundev.normalization import REGISTER, inspect_project

    if not (root / REGISTER).is_file():
        return [Finding("project", REGISTER, 1, "Fundev 仓库的规范来源登记缺失")]
    report = inspect_project(root)
    return [
        Finding("project", item["path"], 1, f"{item['rule']} · {item['message']}")
        for item in report.findings
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help=argparse.SUPPRESS)
    parser.add_argument("--rule", choices=("all", *RULES), default="all")
    parser.add_argument(
        "--warn", action="store_true", help="Print findings without failing the process"
    )
    args = parser.parse_args()
    root = args.root.resolve()
    selected = RULES if args.rule == "all" else (args.rule,)
    total = 0
    for rule in selected:
        findings = globals()[f"check_{rule}"](root)
        total += len(findings)
        for finding in findings:
            print(finding.render())
        print(f"SUMMARY {rule} hits={len(findings)}")
    print(f"TOTAL hits={total} mode={'warn' if args.warn else 'strict'}")
    return 0 if args.warn or total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
