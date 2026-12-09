"""Exercise release routing with fake tools, never publish or push anything."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "a" * 40


@pytest.fixture
def release_sandbox(tmp_path):
    git = shutil.which("git")
    candidates = (
        [Path(git).parent.parent / "bin/bash.exe", Path(git).parent.parent.parent / "bin/bash.exe"]
        if os.name == "nt" and git
        else [Path(shutil.which("bash") or "/missing")]
    )
    bash = next((path for path in candidates if path.is_file()), Path("/missing"))
    if not bash.is_file():
        pytest.skip("Git Bash / bash is required for isolated release script tests")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("release.sh", "publish.sh", "check_release_artifacts.py"):
        (scripts / name).write_text(
            (ROOT / "scripts" / name).read_text(encoding="utf-8"),
            encoding="utf-8",
            newline="\n",
        )
    (tmp_path / "fundev").mkdir()
    (tmp_path / "fundev/__init__.py").write_text('__version__ = "9.9.9"\n', encoding="utf-8")
    (tmp_path / "README.md").write_text("Isolated release routing fixture\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "fundev"\nversion = "9.9.9"\n'
        "[tool.setuptools.package-data]\nfundev = []\n",
        encoding="utf-8",
    )
    (tmp_path / "build_fixture.py").write_text(
        """import io, tarfile, zipfile
from pathlib import Path
root = Path.cwd()
dist = root / "dist"
dist.mkdir(exist_ok=True)
version = "9.9.8" if (root / ".test-wrong-version").exists() else "9.9.9"
metadata = f"Metadata-Version: 2.4\\nName: fundev\\nVersion: {version}\\n"
with zipfile.ZipFile(dist / "fundev-9.9.9-py3-none-any.whl", "w") as archive:
    archive.write(root / "fundev/__init__.py", "fundev/__init__.py")
    archive.writestr("fundev-9.9.9.dist-info/METADATA", metadata)
    archive.writestr("fundev-9.9.9.dist-info/WHEEL", "Wheel-Version: 1.0\\nTag: py3-none-any\\n")
with tarfile.open(dist / "fundev-9.9.9.tar.gz", "w:gz") as archive:
    for name in ("fundev/__init__.py", "pyproject.toml", "README.md"):
        archive.add(root / name, arcname="fundev-9.9.9/" + name)
    data = metadata.encode()
    item = tarfile.TarInfo("fundev-9.9.9/PKG-INFO")
    item.size = len(data)
    archive.addfile(item, io.BytesIO(data))
if (root / ".test-dirty-after-build").exists():
    (root / ".test-dirty").touch()
if (root / ".test-head-after-build").exists():
    (root / ".test-new-head").touch()
""",
        encoding="utf-8",
    )
    # Python subprocesses cannot execute extensionless shell shims on Windows.
    # Route only the checker's Git boundary through the same fake Bash tool;
    # archive parsing, source comparison and receipt validation remain real.
    (tmp_path / "check_fixture.py").write_text(
        """import os, runpy, subprocess, sys
sys.argv = sys.argv[1:]
namespace = runpy.run_path(sys.argv[0])
def fake_git(project, *arguments):
    return subprocess.check_output(
        [os.environ["RELEASE_TEST_BASH"], "fakebin/git", *arguments], cwd=project
    ).decode("utf-8").strip()
namespace["inspect_artifacts"].__globals__["_git"] = fake_git
raise SystemExit(namespace["main"]())
""",
        encoding="utf-8",
    )
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir()
    tools = {
        "git": """echo "git $*" >> "$RELEASE_TEST_LOG"
commit=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
if [[ -f .test-new-head ]]; then commit=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb; fi
case "$1" in
  branch) echo main ;;
  rev-parse|rev-list) echo "$commit" ;;
  status) if [[ -f .test-dirty ]]; then echo ' M fundev/__init__.py'; fi ;;
  remote) echo https://github.com/mixyoung/super-dev.git ;;
  show-ref) if [[ -f .test-local-tag ]]; then exit 0; fi; exit 1 ;;
  ls-files) printf 'fundev/__init__.py\\0pyproject.toml\\0README.md\\0' ;;
  tag) touch .test-created-tag ;;
  ls-remote)
    if [[ -f .test-git-error ]]; then exit 7; fi
    if [[ "$*" == *refs/heads/main* ]]; then
      printf '%s\\trefs/heads/main\\n' "$commit"
    elif [[ -f .test-remote-tag || -f .test-created-tag ]]; then
      if [[ -f .test-wrong-remote-commit && -f .test-created-tag ]]; then
        commit=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
      fi
      printf '%s\\trefs/tags/v9.9.9^{}\\n' "$commit"
    fi ;;
esac
exit 0
""",
        "gh": """echo "gh $*" >> "$RELEASE_TEST_LOG"
if [[ -f .test-gh-error ]]; then exit 7; fi
if [[ "$1 $2" == "release list" && -f .test-release-exists ]]; then echo v9.9.9; fi
if [[ "$1 $2" == "release view" ]]; then
  if [[ -f .test-release-exists ]]; then exit 0; fi
  exit 1
fi
exit 0
""",
        "python3": """echo "python3 $*" >> "$RELEASE_TEST_LOG"
if [[ "$*" == *"from fundev import __version__"* ]]; then
  echo 9.9.9
elif [[ "$*" == "-m build" ]]; then
  exec "$RELEASE_TEST_PYTHON" build_fixture.py
elif [[ "$*" == "-m twine check "* ]]; then
  exit 0
elif [[ "$1" == "scripts/check_release_artifacts.py" ]]; then
  exec "$RELEASE_TEST_PYTHON" check_fixture.py "$@"
elif [[ "$1" == "-m" && "$2" == "fundev.release_observation" ]]; then
  exec "$RELEASE_TEST_PYTHON" -I "$@"
else
  exec "$RELEASE_TEST_PYTHON" "$@"
fi
""",
        "uv": """echo "uv $*" >> "$RELEASE_TEST_LOG"
if [[ "$1" == "build" ]]; then exec "$RELEASE_TEST_PYTHON" build_fixture.py; fi
""",
        "uvx": 'echo "uvx $*" >> "$RELEASE_TEST_LOG"\n',
    }
    for name, body in tools.items():
        path = bin_dir / name
        path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8", newline="\n")
        path.chmod(0o755)
    preflight = scripts / "preflight.sh"
    preflight.write_text(
        '#!/usr/bin/env bash\necho "preflight.sh $*" >> "$RELEASE_TEST_LOG"\n'
        "if [[ -f .test-preflight-fail ]]; then exit 1; fi\n",
        newline="\n",
    )
    preflight.chmod(0o755)
    log = tmp_path / "calls.log"
    env = {
        **os.environ,
        "PYTHONPATH": str(ROOT),
        "RELEASE_TEST_LOG": log.as_posix(),
        "RELEASE_TEST_PYTHON": Path(sys.executable).as_posix(),
        "RELEASE_TEST_BASH": bash.as_posix(),
    }

    def run(*args, entry="release.sh"):
        result = subprocess.run(
            [
                str(bash),
                "-c",
                'export PATH="$PWD/fakebin:$PATH"; exec bash "scripts/$1" "${@:2}"',
                "test-release",
                entry,
                "--yes",
                *args,
            ],
            cwd=tmp_path,
            env=env,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=45,
            check=False,
        )
        return result, log.read_text(encoding="utf-8") if log.exists() else ""

    return tmp_path, run


def test_default_prepares_github_artifacts_without_upload(release_sandbox):
    _, run = release_sandbox
    result, calls = run()
    assert result.returncode == 0, result.stdout + result.stderr
    assert "preflight.sh --skip-package" in calls
    assert "python3 -m build" in calls
    assert "python3 -m twine check --strict" in calls
    assert "gh release" not in calls
    assert "git push" not in calls
    assert "mixyoung/super-dev" in result.stdout
    assert "没有发布 GitHub Release" in result.stdout


def test_locked_project_builds_and_checks_with_uv(release_sandbox):
    root, run = release_sandbox
    (root / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    result, calls = run()
    assert result.returncode == 0, result.stdout + result.stderr
    assert "uv build" in calls and "uvx twine check --strict" in calls
    assert "python3 -m build" not in calls and "python3 -m twine check" not in calls


def test_explicit_github_release_is_bound_to_fork_with_checksums(release_sandbox):
    root, run = release_sandbox
    result, calls = run("--push-tag", "--github-release")
    assert result.returncode == 0, result.stdout + result.stderr
    gh_calls = [line for line in calls.splitlines() if line.startswith("gh ")]
    assert gh_calls and all("--repo mixyoung/super-dev" in line for line in gh_calls)
    assert "dist/SHA256SUMS.txt" in gh_calls[-1]
    assert f"--target {COMMIT}" in gh_calls[-1]
    assert "dist/release-artifacts.json" in gh_calls[-1]
    assert (root / "dist/SHA256SUMS.txt").read_text().count("\n") == 2


def test_explicit_github_release_records_fact_for_active_workflow(release_sandbox):
    root, run = release_sandbox
    superdev = root / ".super-dev"
    superdev.mkdir()
    (superdev / "workflow-state.json").write_text(
        '{"work_item_id":"release-test","artifact_prefix":"release-test",'
        '"binding_status":"bound","active_change_id":"release-test"}',
        encoding="utf-8",
    )
    result, calls = run("--push-tag", "--github-release")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "python3 -m fundev.release_observation" in calls
    assert (root / "output/release/release-test-9.9.9-release-observation.json").is_file()


def test_tag_without_github_release_does_not_record_released_fact(release_sandbox):
    root, run = release_sandbox
    result, calls = run("--push-tag")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "git tag -a v9.9.9" in calls
    assert "fundev.release_observation" not in calls
    assert not (root / "output/release").exists()


def test_external_release_success_with_local_record_failure_stops_without_retry(release_sandbox):
    root, run = release_sandbox
    (root / ".super-dev").mkdir()
    (root / ".super-dev/workflow-state.json").write_text("{}", encoding="utf-8")
    result, calls = run("--push-tag", "--github-release")
    assert result.returncode == 1
    assert calls.count("gh release create") == 1
    assert "请先只读核对，不要直接重发" in result.stderr


@pytest.mark.parametrize("entry", ["release.sh", "publish.sh"])
@pytest.mark.parametrize("repository", ["pypi", "testpypi", "unknown"])
def test_non_github_routes_are_rejected_before_tool_actions(release_sandbox, repository, entry):
    _, run = release_sandbox
    result, calls = run("--repository", repository, entry=entry)
    assert result.returncode == 2
    assert not calls


def test_legacy_uv_option_only_prepares_github_artifacts(release_sandbox):
    _, run = release_sandbox
    result, calls = run("--uv", entry="publish.sh")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "uv build" in calls
    assert "preflight.sh --skip-package --uv" in calls
    assert "gh release" not in calls and "git push" not in calls


def test_publish_compatibility_entry_prepares_only(release_sandbox):
    _, run = release_sandbox
    result, calls = run(entry="publish.sh")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "python3 -m build" in calls
    assert "gh release" not in calls and "git push" not in calls


@pytest.mark.parametrize("marker", [".test-release-exists", ".test-remote-tag", ".test-local-tag"])
def test_existing_version_is_never_overwritten(release_sandbox, marker):
    root, run = release_sandbox
    (root / marker).touch()
    result, calls = run("--push-tag", "--github-release")
    assert result.returncode != 0
    assert "gh release edit" not in calls and "gh release upload" not in calls
    assert "gh release create" not in calls and "git push" not in calls
    assert "python3 -m build" not in calls


@pytest.mark.parametrize(
    "flag", ["--allow-dirty", "--skip-preflight", "--skip-benchmark", "--skip-publish"]
)
def test_debug_flags_cannot_authorize_publication(release_sandbox, flag):
    _, run = release_sandbox
    result, calls = run("--push-tag", "--github-release", flag)
    assert result.returncode != 0
    assert not calls


def test_release_cannot_reuse_existing_tag(release_sandbox):
    _, run = release_sandbox
    result, calls = run("--github-release")
    assert result.returncode != 0
    assert not calls


@pytest.mark.parametrize(
    "marker",
    [
        ".test-gh-error",
        ".test-git-error",
        ".test-preflight-fail",
        ".test-wrong-version",
        ".test-dirty-after-build",
        ".test-head-after-build",
    ],
)
def test_failed_checks_or_changed_build_inputs_stop_before_tag_push(release_sandbox, marker):
    root, run = release_sandbox
    (root / marker).touch()
    result, calls = run("--push-tag", "--github-release")
    assert result.returncode != 0
    assert "git push" not in calls and "gh release create" not in calls


def test_remote_tag_commit_mismatch_stops_before_release(release_sandbox):
    root, run = release_sandbox
    (root / ".test-wrong-remote-commit").touch()
    result, calls = run("--push-tag", "--github-release")
    assert result.returncode != 0
    assert "git push" in calls and "gh release create" not in calls


def test_reused_local_artifacts_must_match_current_source(release_sandbox):
    root, run = release_sandbox
    first, _ = run()
    assert first.returncode == 0, first.stdout + first.stderr
    with (root / "fundev/__init__.py").open("a", encoding="utf-8") as stream:
        stream.write("VALUE = 2\n")
    result, calls = run("--skip-publish")
    assert result.returncode != 0
    assert "gh release create" not in calls and "git push" not in calls


@pytest.mark.parametrize("argument", ["--repository", "--notes-file", "--title"])
def test_missing_option_value_is_rejected_before_tools(release_sandbox, argument):
    _, run = release_sandbox
    result, calls = run(argument)
    assert result.returncode == 2 and not calls
