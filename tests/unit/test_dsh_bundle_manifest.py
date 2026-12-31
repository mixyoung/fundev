import json
from fnmatch import fnmatchcase
from pathlib import Path

import pytest
import yaml

from fundev import __version__
from fundev.integrations import dsh_plugin_copy as plugin
from scripts.sync_dsh_market import published_versions

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "fundev/integrations/dsh_plugin"


def test_bundle_manifest_and_patch():
    package = json.loads((PLUGIN / "package.json").read_text(encoding="utf-8"))
    assert package["name"] == "fundev-dsh"
    assert package["version"] == __version__
    assert package["license"] == "MIT" and "private" not in package
    assert package["engines"]["dsh"] == plugin.required_dsh()
    assert package["repository"]["directory"] == PLUGIN.relative_to(ROOT).as_posix()
    assert package["exports"] == {
        ".": "./index.js",
        "./icon": "./icon.png",
        "./locale/*.json": "./locale/*.json",
    }
    assert package["dsh"]["bundle"]["patch"] == "./cordis.patch.yml"
    patch = yaml.safe_load((PLUGIN / "cordis.patch.yml").read_text(encoding="utf-8"))
    assert patch == [{"insert": [{"id": "fundev-dsh", "name": "fundev-dsh", "config": {}}]}]
    for filename in (
        "README.md",
        "docs/DETAIL.md",
        "cordis.patch.yml",
        "index.js",
        "setup.js",
        "icon.png",
        "locale/en.json",
        "locale/zh.json",
    ):
        assert (PLUGIN / filename).is_file()
        assert any(fnmatchcase(filename, rule) for rule in package["files"])
    assert (PLUGIN / "icon.png").read_bytes() == (
        ROOT / "fundev-website/public/apple-touch-icon.png"
    ).read_bytes()


@pytest.mark.parametrize(
    ("version", "expected"),
    [
        ("0.2.1", False),
        ("0.2.2", True),
        ("0.3.0-rc.5", True),
        ("0.3.0", False),
        ("0.4.0-alpha.0", False),
        ("0.4.0-alpha.1", True),
        ("0.4.0-alpha.2", True),
        ("0.4.0-alpha.3", True),
        ("0.4.0-rc.1", True),
        ("0.4.0-rc.2", False),
        ("0.4.0", False),
        ("0.4.1-alpha.0", False),
        ("0.4.1-alpha.1", True),
        ("0.4.1-alpha.2", False),
        ("0.4.1-rc.1", False),
        ("0.4.1", False),
        ("0.5.0-alpha.1", False),
        ("unknown", None),
    ],
)
def test_install_preflight_matches_dsh_prerelease_boundaries(version, expected):
    assert plugin._compatible(version, plugin.required_dsh()) is expected


def test_market_preserves_published_ranges_and_skips_staged_packages():
    package = json.loads((PLUGIN / "package.json").read_bytes())
    historical = {"dsh": ">=0.2.2 <0.3.0"}
    registry = {
        "name": package["name"],
        "versions": {
            "0.0.0-stage": {},
            "5.9.0": {**package, "version": "5.9.0", "engines": historical},
            "5.10.0": {**package, "version": "5.10.0"},
        },
        "time": {"5.9.0": "2026-01-01T00:00:00Z", "5.10.0": "2026-02-01T00:00:00Z"},
    }
    latest, previous = published_versions(registry, package)
    assert latest["version"] == "5.10.0" and latest["engines"] == package["engines"]
    assert previous["engines"] == historical
    assert previous["publishTimestamp"] == 1767225600
    assert previous["source"] == {"type": "npm", "registry": "https://registry.npmjs.org/"}
    registry["versions"]["5.9.0"]["repository"] = {"url": "other"}
    with pytest.raises(ValueError, match="metadata"):
        published_versions(registry, package)
