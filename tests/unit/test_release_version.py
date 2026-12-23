"""Published runtime/version surfaces must agree with the package metadata."""

import tomllib
from pathlib import Path

import pytest
import yaml

from fundev import __version__
from fundev.branding import VERSION
from fundev.config.manager import ConfigManager, ProjectConfig
from fundev.skills.skill_template import FUNDEV_VERSION


def test_runtime_version_surfaces_agree_with_pyproject(capsys):
    from fundev.cli import FundevCLI

    root = Path(__file__).resolve().parents[2]
    version_line = next(
        line
        for line in (root / "pyproject.toml").read_text(encoding="utf-8").splitlines()
        if line.startswith("version = ")
    )
    assert version_line.split('"')[1] == __version__ == VERSION == FUNDEV_VERSION
    assert ProjectConfig(name="release-test").version == __version__
    with pytest.raises(SystemExit) as result:
        FundevCLI().run(["--version"])
    assert result.value.code == 0
    assert f"fundev {__version__}" in capsys.readouterr().out


def test_current_configuration_and_generated_documents_use_runtime_version(tmp_path):
    import inspect

    from fundev.creators.document_generator import DocumentGenerator
    from fundev.deployers.delivery import DeliveryPackager

    root = Path(__file__).resolve().parents[2]
    configured = yaml.safe_load((root / "fundev.yaml").read_text(encoding="utf-8"))
    locked = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    package = next(item for item in locked["package"] if item["name"] == "fundev")
    assert configured["version"] == package["version"] == __version__
    assert ConfigManager.DEFAULT_CONFIG["version"] == __version__
    assert (
        inspect.signature(ConfigManager.migrate_config).parameters["target_version"].default
        == __version__
    )
    assert DeliveryPackager(tmp_path, "release-version").version == __version__
    generator = DocumentGenerator(
        "release-version", "版本字段检查", platform="cli", frontend="none"
    )
    for document in (
        generator.generate_prd(),
        generator.generate_architecture(),
        generator.generate_uiux(),
    ):
        assert f"> **版本**: v{__version__}" in document
        assert "v{__version__}" not in document


def test_browser_library_is_development_only():
    root = Path(__file__).resolve().parents[2]
    metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    assert not any(item.startswith("playwright") for item in metadata["project"]["dependencies"])
    for dependencies in (
        metadata["project"]["optional-dependencies"]["dev"],
        metadata["dependency-groups"]["dev"],
    ):
        assert any(item.startswith("playwright") for item in dependencies)


def test_python_floor_and_dev_tools_match_supported_interpreters():
    from packaging.requirements import Requirement
    from packaging.specifiers import SpecifierSet

    from fundev import MIN_PYTHON

    root = Path(__file__).resolve().parents[2]
    metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    floor = metadata["project"]["requires-python"]
    assert floor == ">=3.12" and MIN_PYTHON == (3, 12)
    assert tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))["requires-python"] == floor
    versions = SpecifierSet(floor)
    assert all(v not in versions for v in ("3.10.19", "3.11.99"))
    for v in ("3.12", "3.13", "3.14", "3.15"):
        assert v in versions
        assert f"Programming Language :: Python :: {v}" in metadata["project"]["classifiers"]
    runtime = {Requirement(item).name for item in metadata["project"]["dependencies"]}
    assert not {"pip-audit", "filelock", "pillow", "tomli"} & runtime
    for deps in (
        metadata["project"]["optional-dependencies"]["dev"],
        metadata["dependency-groups"]["dev"],
    ):
        unconditional = {
            Requirement(item).name for item in deps if Requirement(item).marker is None
        }
        assert {"pip-audit", "filelock", "httpx2"} <= unconditional


def test_legacy_dependency_pins_and_container_inputs_match_current_metadata():
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name

    root = Path(__file__).resolve().parents[2]
    metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    pins = {
        canonicalize_name(requirement.name): requirement
        for line in (root / "requirements.lock").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#") and (requirement := Requirement(line))
    }
    for raw in metadata["project"]["dependencies"]:
        requirement = Requirement(raw)
        pinned = pins[canonicalize_name(requirement.name)]
        versions = list(pinned.specifier)
        assert len(versions) == 1 and versions[0].operator == "=="
        assert versions[0].version in requirement.specifier
        assert pinned.marker == requirement.marker
    dockerfile = (root / "deploy/Dockerfile").read_text(encoding="utf-8")
    build_inputs = next(
        line for line in dockerfile.splitlines() if line.startswith("COPY pyproject.toml")
    )
    assert metadata["project"]["readme"] in build_inputs.split()
    assert "LICENSE" in build_inputs.split()


def test_ci_browser_cache_uses_a_job_level_available_context():
    root = Path(__file__).resolve().parents[2]
    workflow = yaml.safe_load((root / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    for job in ("quality", "windows-baseline"):
        path = workflow["jobs"][job]["env"]["PLAYWRIGHT_BROWSERS_PATH"]
        assert path == "${{ github.workspace }}/output/ci-playwright"


def test_generated_skill_versions_match_runtime():
    root = Path(__file__).resolve().parents[2]
    for name in ("fundev", "fundev-jam"):
        text = (root / ".agents" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = yaml.safe_load(text.split("---", 2)[1])
        assert frontmatter["metadata"]["version"] == __version__


def test_package_discovery_patterns_exclude_the_website_tree():
    from fnmatch import fnmatchcase

    root = Path(__file__).resolve().parents[2]
    metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    patterns = metadata["tool"]["setuptools"]["packages"]["find"]["include"]
    assert any(fnmatchcase("fundev", pattern) for pattern in patterns)
    assert any(fnmatchcase("fundev.creators", pattern) for pattern in patterns)
    assert all(not fnmatchcase("fundev-website", pattern) for pattern in patterns)


def test_package_data_declarations_cover_static_runtime_assets():
    root = Path(__file__).resolve().parents[2]
    metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    frontend = root / "fundev" / "web" / "frontend"
    expected = {
        path.relative_to(root).as_posix()
        for path in (root / "fundev").rglob("*")
        if path.is_file()
        and path.suffix in {".csv", ".yaml", ".yml", ".md", ".html"}
        and not path.is_relative_to(frontend)
    }
    expected.update(
        path.relative_to(root).as_posix()
        for path in (frontend / "dist").rglob("*")
        if path.is_file()
    )
    declared = {
        path.relative_to(root).as_posix()
        for package, patterns in metadata["tool"]["setuptools"]["package-data"].items()
        for pattern in patterns
        for path in (root / package.replace(".", "/")).glob(pattern)
        if path.is_file()
    }
    assert expected
    assert not expected - declared, sorted(expected - declared)
