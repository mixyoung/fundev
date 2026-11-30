"""Artifact inspection uses real archives; Git and publication remain simulated."""

import io
import json
import sys
import tarfile
import zipfile

import pytest

from scripts import check_release_artifacts as checker
from tests.unit.test_release_script_routing import COMMIT
from tests.unit.test_release_script_routing import release_sandbox as _release_sandbox_fixture

release_sandbox = _release_sandbox_fixture


@pytest.fixture
def prepared_artifacts(release_sandbox, monkeypatch):
    root, run = release_sandbox
    result, _ = run()
    assert result.returncode == 0, result.stdout + result.stderr

    def git(_project, *args):
        if args[0] == "rev-parse":
            return COMMIT
        if args[0] == "ls-files":
            return "super_dev/__init__.py\0pyproject.toml\0README.md\0"
        return ""

    monkeypatch.setattr(checker, "_git", git)
    return root


def _check(root, monkeypatch, *, verify=True, commit=COMMIT):
    arguments = ["check", "--project-dir", str(root), "--version", "9.9.9", "--commit", commit]
    if verify:
        arguments.append("--verify")
    monkeypatch.setattr(sys, "argv", arguments)
    return checker.main()


def test_declared_dependencies_extras_python_and_entry_points_are_accepted():
    project = {
        "name": "super-dev",
        "version": "9.9.9",
        "requires-python": ">=3.10",
        "dependencies": ["PyYAML>=6.0.0", "tomli>=2.0.0; python_version<'3.11'"],
        "optional-dependencies": {"dev": ["pytest>=7.0.0"]},
        "scripts": {"super-dev": "super_dev.cli:main"},
    }
    raw = (
        b"Metadata-Version: 2.4\nName: super-dev\nVersion: 9.9.9\nRequires-Python: >=3.10\n"
        b'Requires-Dist: pyyaml>=6.0.0\nRequires-Dist: tomli>=2.0.0; python_version < "3.11"\n'
        b'Requires-Dist: pytest>=7.0.0; extra == "dev"\nProvides-Extra: dev\n'
    )
    checker._metadata(raw, "9.9.9", project)
    checker._entry_points(b"[console_scripts]\nsuper-dev = super_dev.cli:main\n", project)


@pytest.mark.parametrize(
    "marker",
    [
        'python_version >= "3.11" and extra == "dev"',
        '(python_version >= "3.11") and (extra == "dev")',
        'extra == "dev" and python_version >= "3.11"',
    ],
)
def test_conditional_dependency_metadata_preserves_boolean_meaning(marker):
    project = {
        "name": "super-dev",
        "version": "9.9.9",
        "optional-dependencies": {"dev": ["audit-helper>=1.0; python_version >= '3.11'"]},
    }
    header = (
        "Name: super-dev\nVersion: 9.9.9\nProvides-Extra: dev\nRequires-Dist: audit-helper>=1.0; "
    )
    checker._metadata((header + marker + "\n").encode(), "9.9.9", project)
    with pytest.raises(ValueError, match="依赖声明"):
        checker._metadata(
            (header + marker.replace(" and ", " or ") + "\n").encode(), "9.9.9", project
        )


def test_unchanged_artifacts_and_receipt_verify(prepared_artifacts, monkeypatch):
    assert _check(prepared_artifacts, monkeypatch) == 0


@pytest.mark.parametrize("damage", ["wheel", "sdist", "checksum", "receipt", "source"])
def test_changed_artifacts_or_inputs_fail_without_repair(prepared_artifacts, monkeypatch, damage):
    root = prepared_artifacts
    receipt = root / "dist/release-artifacts.json"
    checksums = root / "dist/SHA256SUMS.txt"
    if damage == "receipt":
        data = json.loads(receipt.read_text(encoding="utf-8"))
        data["commit"] = "b" * 40
        receipt.write_text(json.dumps(data), encoding="utf-8")
    elif damage == "checksum":
        checksums.write_text("stale checksum", encoding="utf-8")
    elif damage == "source":
        with (root / "super_dev/__init__.py").open("a", encoding="utf-8") as stream:
            stream.write("VALUE = 2\n")
    else:
        path = (
            root
            / "dist"
            / (
                "super_dev-9.9.9-py3-none-any.whl"
                if damage == "wheel"
                else "super_dev-9.9.9.tar.gz"
            )
        )
        path.write_bytes(b"not the original artifact")
    before = receipt.read_bytes(), checksums.read_bytes()
    assert _check(root, monkeypatch) == 1
    assert (receipt.read_bytes(), checksums.read_bytes()) == before


def test_different_commit_is_rejected(prepared_artifacts, monkeypatch):
    assert _check(prepared_artifacts, monkeypatch, commit="b" * 40) == 1


@pytest.mark.parametrize(
    "damage", ["dependencies", "python", "entry-points", "source-dependencies"]
)
def test_metadata_must_match_pyproject_before_recording(prepared_artifacts, monkeypatch, damage):
    root = prepared_artifacts
    if damage == "source-dependencies":
        path = root / "dist/super_dev-9.9.9.tar.gz"
        with tarfile.open(path, "r:gz") as archive:
            items = [
                (item, archive.extractfile(item).read())
                for item in archive.getmembers()
                if item.isfile()
            ]
        with tarfile.open(path, "w:gz") as archive:
            for item, data in items:
                if item.name.endswith("/PKG-INFO"):
                    data += b"Requires-Dist: unexpected-dependency==0.0.1\n"
                    item.size = len(data)
                archive.addfile(item, io.BytesIO(data))
    else:
        path = root / "dist/super_dev-9.9.9-py3-none-any.whl"
        with zipfile.ZipFile(path) as archive:
            contents = {name: archive.read(name) for name in archive.namelist()}
        metadata = "super_dev-9.9.9.dist-info/METADATA"
        if damage == "dependencies":
            contents[metadata] += b"Requires-Dist: unexpected-dependency==0.0.1\n"
        elif damage == "python":
            contents[metadata] += b"Requires-Python: >=3.14\n"
        else:
            contents["super_dev-9.9.9.dist-info/entry_points.txt"] = (
                b"[console_scripts]\nsuper-dev = unrelated.module:main\n"
            )
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in contents.items():
                archive.writestr(name, data)
    before = (root / "dist/release-artifacts.json").read_bytes()
    assert _check(root, monkeypatch, verify=False) == 1
    assert (root / "dist/release-artifacts.json").read_bytes() == before


@pytest.mark.parametrize("name", ["private.txt", "super_dev-9.9.9.dist-info/private.txt"])
def test_unexpected_wheel_member_is_rejected_during_prepare(prepared_artifacts, monkeypatch, name):
    root = prepared_artifacts
    with zipfile.ZipFile(root / "dist/super_dev-9.9.9-py3-none-any.whl", "a") as archive:
        archive.writestr(name, b"test-only unexpected input")
    before = (root / "dist/release-artifacts.json").read_bytes()
    assert _check(root, monkeypatch, verify=False) == 1
    assert (root / "dist/release-artifacts.json").read_bytes() == before


@pytest.mark.parametrize(
    "configuration",
    [
        b"[options]\nsetup_requires = unexpected-build-helper==0.0.1\n",
        b"[egg_info]\ntag_build = +changed\ntag_date = 0\n",
        b"[DEFAULT]\nsetup_requires = unexpected-build-helper==0.0.1\n[egg_info]\ntag_build =\ntag_date = 0\n",
    ],
)
def test_generated_setup_configuration_cannot_override_trusted_build_inputs(
    prepared_artifacts, monkeypatch, configuration
):
    root = prepared_artifacts
    path = root / "dist/super_dev-9.9.9.tar.gz"
    with tarfile.open(path, "r:gz") as archive:
        items = [
            (item, archive.extractfile(item).read())
            for item in archive.getmembers()
            if item.isfile()
        ]
    with tarfile.open(path, "w:gz") as archive:
        for item, data in items:
            archive.addfile(item, io.BytesIO(data))
        extra = tarfile.TarInfo("super_dev-9.9.9/setup.cfg")
        extra.size = len(configuration)
        archive.addfile(extra, io.BytesIO(configuration))
    before = (root / "dist/release-artifacts.json").read_bytes()
    assert _check(root, monkeypatch, verify=False) == 1
    assert (root / "dist/release-artifacts.json").read_bytes() == before


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_normal_generated_setup_configuration_is_accepted(newline):
    checker._generated_setup_config(
        newline.join(["[egg_info]", "tag_build =", "tag_date = 0", ""]).encode()
    )


def test_tracked_setup_configuration_must_match_exact_bytes(prepared_artifacts, monkeypatch):
    root = prepared_artifacts
    trusted = b"[egg_info]\ntag_build =\ntag_date = 0\n# trusted input\n"
    (root / "setup.cfg").write_bytes(trusted)
    original_git = checker._git

    def git(project, *args):
        value = original_git(project, *args)
        return value + "setup.cfg\0" if args[0] == "ls-files" else value

    monkeypatch.setattr(checker, "_git", git)
    path = root / "dist/super_dev-9.9.9.tar.gz"
    with tarfile.open(path, "r:gz") as archive:
        original = [
            (item, archive.extractfile(item).read())
            for item in archive.getmembers()
            if item.isfile()
        ]
    for configuration, expected in ((trusted, 0), (trusted + b"# changed only in artifact\n", 1)):
        with tarfile.open(path, "w:gz") as archive:
            for item, data in original:
                archive.addfile(item, io.BytesIO(data))
            extra = tarfile.TarInfo("super_dev-9.9.9/setup.cfg")
            extra.size = len(configuration)
            archive.addfile(extra, io.BytesIO(configuration))
        assert _check(root, monkeypatch, verify=False) == expected


def test_unexpected_source_member_is_rejected_during_prepare(prepared_artifacts, monkeypatch):
    root = prepared_artifacts
    path = root / "dist/super_dev-9.9.9.tar.gz"
    with tarfile.open(path, "r:gz") as archive:
        items = [
            (item, archive.extractfile(item).read())
            for item in archive.getmembers()
            if item.isfile()
        ]
    with tarfile.open(path, "w:gz") as archive:
        for item, data in items:
            archive.addfile(item, io.BytesIO(data))
        extra = tarfile.TarInfo("super_dev-9.9.9/.env")
        extra.size = 12
        archive.addfile(extra, io.BytesIO(b"fixture-only"))
    before = (root / "dist/release-artifacts.json").read_bytes()
    assert _check(root, monkeypatch, verify=False) == 1
    assert (root / "dist/release-artifacts.json").read_bytes() == before
