#!/usr/bin/env python3
"""Bind local release artifacts to the current package inputs and Git commit.

This checker never publishes, changes tags, or updates product workflow state.
"""

from __future__ import annotations

import argparse
import ast
import configparser
import hashlib
import json
import subprocess
import sys
import tarfile
import zipfile
from collections import Counter
from email.parser import BytesParser
from pathlib import Path, PurePosixPath
from typing import Any

from packaging.markers import Marker
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


def _git(project: Path, *arguments: str) -> str:
    return subprocess.check_output(["git", *arguments], cwd=project).decode("utf-8").strip()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read(project: Path, name: str) -> bytes:
    path = project / name
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(project):
        raise ValueError(f"构建输入不是项目内的普通文件：{name}")
    return path.read_bytes()


def _members(names: list[str]) -> None:
    if len(names) != len(set(names)):
        raise ValueError("制品包含重复成员")
    for name in names:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name:
            raise ValueError("制品成员路径不安全")


def _marker_key(marker: Marker | None) -> Any:
    if marker is None:
        return ""
    text = str(marker)
    try:
        tree = ast.parse(text, mode="eval").body
    except SyntaxError:
        # PEP-only comparison operators remain strict; never evaluate a marker as code.
        return ("literal", text)

    def normalize(node: ast.AST) -> Any:
        if isinstance(node, ast.BoolOp):
            values: list[Any] = []
            for child in node.values:
                value = normalize(child)
                if isinstance(child, ast.BoolOp) and type(child.op) is type(node.op):
                    values.extend(value[2])
                else:
                    values.append(value)
            return ("boolean", type(node.op).__name__, tuple(sorted(values, key=repr)))
        return ast.dump(node, include_attributes=False)

    return normalize(tree)


def _dependency_key(value: str, extra: str | None = None) -> tuple[Any, ...]:
    requirement = Requirement(value)
    if extra is not None:
        condition = f'extra == "{canonicalize_name(extra)}"'
        requirement.marker = Marker(
            f"({requirement.marker}) and {condition}" if requirement.marker else condition
        )
    return (
        canonicalize_name(requirement.name),
        frozenset(canonicalize_name(item) for item in requirement.extras),
        requirement.specifier,
        requirement.url,
        _marker_key(requirement.marker),
    )


def _metadata(raw: bytes, version: str, project_metadata: dict[str, Any]) -> None:
    metadata = BytesParser().parsebytes(raw)
    if any(len(metadata.get_all(key, [])) > 1 for key in ("Name", "Version", "Requires-Python")):
        raise ValueError("制品存在重复的关键元数据字段")
    expected_name = canonicalize_name(project_metadata.get("name", ""))
    if expected_name != "super-dev" or canonicalize_name(metadata.get("Name", "")) != expected_name:
        raise ValueError("制品包名与当前项目不一致")
    if metadata.get("Version") != version:
        raise ValueError("制品版本与当前版本不一致")
    if SpecifierSet(metadata.get("Requires-Python", "")) != SpecifierSet(
        project_metadata.get("requires-python", "")
    ):
        raise ValueError("制品 Python 版本约束与 pyproject.toml 不一致")
    expected = Counter(_dependency_key(value) for value in project_metadata.get("dependencies", []))
    optional = project_metadata.get("optional-dependencies", {})
    for extra, requirements in optional.items():
        expected.update(_dependency_key(value, extra) for value in requirements)
    actual = Counter(_dependency_key(value) for value in metadata.get_all("Requires-Dist", []))
    if actual != expected:
        raise ValueError("制品依赖声明与 pyproject.toml 不一致")
    if {canonicalize_name(value) for value in metadata.get_all("Provides-Extra", [])} != {
        canonicalize_name(value) for value in optional
    }:
        raise ValueError("制品可选依赖组与 pyproject.toml 不一致")


class _EntryPointParser(configparser.ConfigParser):
    def optionxform(self, optionstr: str) -> str:
        return optionstr


def _entry_points(raw: bytes | None, project_metadata: dict[str, Any]) -> None:
    expected = {
        name: dict(values) for name, values in project_metadata.get("entry-points", {}).items()
    }
    for field, group in (("scripts", "console_scripts"), ("gui-scripts", "gui_scripts")):
        if project_metadata.get(field):
            if group in expected:
                raise ValueError("pyproject.toml 存在冲突的命令入口组")
            expected[group] = dict(project_metadata[field])
    parser = _EntryPointParser(interpolation=None)
    if raw is not None:
        parser.read_string(raw.decode("utf-8"))
    actual = {group: dict(parser.items(group, raw=True)) for group in parser.sections()}
    if parser.defaults() or actual != expected:
        raise ValueError("制品命令入口与 pyproject.toml 不一致")


def _generated_setup_config(raw: bytes) -> None:
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(raw.decode("utf-8"))
    if (
        parser.defaults()
        or parser.sections() != ["egg_info"]
        or dict(parser.items("egg_info", raw=True)) != {"tag_build": "", "tag_date": "0"}
    ):
        raise ValueError("源码包生成的 setup.cfg 包含未声明的构建配置")


def inspect_artifacts(project: Path, dist: Path, version: str, commit: str) -> dict[str, Any]:
    project, dist = project.resolve(), dist.resolve()
    if not version or any(
        char not in "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ._+-!"
        for char in version
    ):
        raise ValueError("版本号格式不安全")
    if _git(project, "rev-parse", "HEAD") != commit:
        raise ValueError("当前提交已变化，必须重新验证和构建")
    metadata = tomllib.loads(_read(project, "pyproject.toml").decode("utf-8"))
    if metadata["project"]["version"] != version:
        raise ValueError("pyproject.toml 与发布版本不一致")
    tree = ast.parse(_read(project, "super_dev/__init__.py").decode("utf-8"))
    runtime_versions = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "__version__" for target in node.targets
        )
    ]
    if runtime_versions != [version]:
        raise ValueError("运行时版本与发布版本不一致")

    tracked = set(filter(None, _git(project, "ls-files", "-z").split("\0")))
    expected = {name for name in tracked if name.startswith("super_dev/") and name.endswith(".py")}
    for package, patterns in metadata["tool"]["setuptools"]["package-data"].items():
        for pattern in patterns:
            for path in (project / package.replace(".", "/")).glob(pattern):
                if path.is_file():
                    name = path.relative_to(project).as_posix()
                    if name not in tracked:
                        raise ValueError(f"包资源尚未提交：{name}")
                    expected.add(name)
    if not expected:
        raise ValueError("没有找到当前包的构建输入")
    inputs = {name: _read(project, name) for name in sorted(expected)}
    wheel = dist / f"super_dev-{version}-py3-none-any.whl"
    source = dist / f"super_dev-{version}.tar.gz"
    for artifact in (wheel, source):
        if not artifact.is_file() or artifact.is_symlink():
            raise ValueError(f"缺少普通制品文件：{artifact.name}")

    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        _members(names)
        actual = {
            name for name in names if name.startswith("super_dev/") and not name.endswith("/")
        }
        if actual != expected:
            raise ValueError("wheel 包成员与当前声明的运行时文件不一致")
        for name, raw in inputs.items():
            if archive.read(name) != raw:
                raise ValueError(f"wheel 内容不属于当前构建输入：{name}")
        metadata_prefix = f"super_dev-{version}.dist-info/"
        metadata_files = {"METADATA", "WHEEL", "RECORD", "entry_points.txt", "top_level.txt"}
        license_inputs = {
            path.relative_to(project).as_posix()
            for pattern in metadata["project"].get(
                "license-files", ["LICEN[CS]E*", "COPYING*", "NOTICE*", "AUTHORS*"]
            )
            for path in project.glob(pattern)
            if path.is_file() and path.relative_to(project).as_posix() in tracked
        }
        for name in names:
            if name.endswith("/") or name in expected:
                continue
            if not name.startswith(metadata_prefix):
                raise ValueError(f"wheel 夹带非声明文件：{name}")
            relative = name.removeprefix(metadata_prefix)
            if relative.startswith("licenses/"):
                source_name = relative.removeprefix("licenses/")
                if source_name not in license_inputs:
                    raise ValueError("wheel 夹带未声明的许可证文件")
                raw = _read(project, source_name)
                if archive.read(name) != raw:
                    raise ValueError("wheel 许可证与当前输入不一致")
                inputs[source_name] = raw
            elif relative not in metadata_files:
                raise ValueError(f"wheel 夹带非声明元数据文件：{relative}")
        records = [name for name in names if name.endswith(".dist-info/METADATA")]
        if len(records) != 1:
            raise ValueError("wheel 元数据数量不正确")
        _metadata(archive.read(records[0]), version, metadata["project"])
        entry_path = metadata_prefix + "entry_points.txt"
        _entry_points(
            archive.read(entry_path) if entry_path in names else None, metadata["project"]
        )

    with tarfile.open(source, "r:gz") as archive:
        members = archive.getmembers()
        _members([member.name for member in members])
        prefix = f"super_dev-{version}/"
        if any(not (member.isfile() or member.isdir()) for member in members):
            raise ValueError("源码制品包含链接或特殊文件")
        files = {member.name: member for member in members if member.isfile()}
        actual = {
            name.removeprefix(prefix) for name in files if name.startswith(prefix + "super_dev/")
        }
        if actual != expected:
            raise ValueError("源码包成员与当前声明的运行时文件不一致")
        generated = {
            "PKG-INFO",
            *(
                "super_dev.egg-info/" + name
                for name in (
                    "PKG-INFO",
                    "SOURCES.txt",
                    "dependency_links.txt",
                    "entry_points.txt",
                    "requires.txt",
                    "top_level.txt",
                )
            ),
        }
        for name in (*sorted(expected), "pyproject.toml", "README.md"):
            if prefix + name not in files:
                raise ValueError(f"源码制品缺少输入：{name}")
        for name, member in files.items():
            if not name.startswith(prefix):
                raise ValueError("源码制品根目录不一致")
            relative = name.removeprefix(prefix)
            if relative == "setup.cfg":
                config_stream = archive.extractfile(member)
                if config_stream is None:
                    raise ValueError("源码包构建配置不可读")
                config_data = config_stream.read()
                if relative in tracked:
                    trusted_config = _read(project, relative)
                    if config_data != trusted_config:
                        raise ValueError("源码包 setup.cfg 与受信任输入不一致")
                    inputs[relative] = trusted_config
                else:
                    _generated_setup_config(config_data)
                continue
            if relative in generated:
                if relative.endswith("PKG-INFO") or relative.endswith("entry_points.txt"):
                    generated_stream = archive.extractfile(member)
                    if generated_stream is None:
                        raise ValueError("源码制品元数据不可读")
                    generated_data = generated_stream.read()
                    if relative.endswith("PKG-INFO"):
                        _metadata(generated_data, version, metadata["project"])
                    else:
                        _entry_points(generated_data, metadata["project"])
                continue
            parts = PurePosixPath(relative).parts
            if relative not in tracked or any(
                part.startswith(".") or part == "output" for part in parts
            ):
                raise ValueError(f"源码制品夹带非声明或本地文件：{relative}")
            stream = archive.extractfile(member)
            raw = _read(project, relative)
            if stream is None or stream.read() != raw:
                raise ValueError(f"源码制品内容不属于当前输入：{relative}")
            inputs[relative] = raw
        package_metadata = files.get(prefix + "PKG-INFO")
        if package_metadata is None:
            raise ValueError("源码制品缺少包元数据")
        stream = archive.extractfile(package_metadata)
        if stream is None:
            raise ValueError("源码制品包元数据不可读")
        _metadata(stream.read(), version, metadata["project"])

    inputs.update({name: _read(project, name) for name in ("pyproject.toml", "README.md")})
    input_hashes = {name: _sha(raw) for name, raw in inputs.items()}
    return {
        "schema_version": 1,
        "version": version,
        "commit": commit,
        "working_tree_clean": not bool(_git(project, "status", "--porcelain")),
        "package_files": len(expected),
        "source_digest": _sha(json.dumps(input_hashes, sort_keys=True).encode("utf-8")),
        "artifacts": {path.name: _sha(path.read_bytes()) for path in (wheel, source)},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="检查当前提交与发布制品的一致性，不执行发布")
    parser.add_argument("--project-dir", default=".")
    parser.add_argument("--dist-dir", default="dist")
    parser.add_argument("--version", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--verify", action="store_true", help="核对已有本地构建回执，不重写回执")
    args = parser.parse_args()
    project = Path(args.project_dir).resolve()
    dist = Path(args.dist_dir)
    if not dist.is_absolute():
        dist = project / dist
    try:
        result = inspect_artifacts(project, dist, args.version, args.commit)
        receipt = dist / "release-artifacts.json"
        if args.verify:
            recorded = json.loads(receipt.read_text(encoding="utf-8"))
            if recorded != result or not result["working_tree_clean"]:
                raise ValueError("构建回执、源码或制品已变化，不能发布")
            checksums = (dist / "SHA256SUMS.txt").read_text(encoding="utf-8")
            if checksums != "".join(
                f"{value}  {name}\n" for name, value in result["artifacts"].items()
            ):
                raise ValueError("制品校验和已变化，不能发布")
        else:
            receipt.write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            (dist / "SHA256SUMS.txt").write_text(
                "".join(f"{value}  {name}\n" for name, value in result["artifacts"].items()),
                encoding="utf-8",
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (
        OSError,
        ValueError,
        KeyError,
        SyntaxError,
        subprocess.SubprocessError,
        tarfile.TarError,
        zipfile.BadZipFile,
        configparser.Error,
    ) as exc:
        print(f"失败（FAIL）：发布制品检查未通过：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
