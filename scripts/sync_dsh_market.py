"""Refresh the DSH discovery feed from published npm manifests, never working copies."""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs/plugin-market/index.json"
MANIFEST = ROOT / "fundev/integrations/dsh_plugin/package.json"
REGISTRY = "https://registry.npmjs.org/"


def published_versions(registry: dict, package: dict) -> list[dict]:
    """Keep each stable release's original engine declaration and publication time."""
    if registry["name"] != package["name"]:
        raise ValueError("Unexpected package name")
    releases = []
    for version, manifest in registry["versions"].items():
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            continue
        if (
            manifest["name"] != package["name"]
            or manifest["version"] != version
            or manifest["repository"]["url"] != package["repository"]["url"]
            or manifest["dsh"]["bundle"]["patch"] != package["dsh"]["bundle"]["patch"]
        ):
            raise ValueError(f"Unexpected DSH package metadata for {version}")
        requirement = manifest["engines"]["dsh"]
        published = datetime.fromisoformat(registry["time"][version])
        if not isinstance(requirement, str) or not requirement.strip() or not published.tzinfo:
            raise ValueError(f"Incomplete DSH package metadata for {version}")
        releases.append(
            {
                "version": version,
                "publishTimestamp": int(published.timestamp()),
                "source": {"type": "npm", "registry": REGISTRY},
                "engines": {"dsh": requirement},
            }
        )
    if not releases:
        raise ValueError("No stable DSH packages found")
    return sorted(
        releases, key=lambda row: tuple(map(int, row["version"].split("."))), reverse=True
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the checked-in discovery feed")
    args = parser.parse_args()
    package = json.loads(MANIFEST.read_bytes())
    index = json.loads(INDEX.read_bytes())
    entry = next(p for p in index["plugins"] if p["name"] == package["name"])
    with urlopen(REGISTRY + "fundev-dsh", timeout=20) as response:
        versions = published_versions(json.load(response), package)
    if {v["version"] for v in entry["versions"]} - {v["version"] for v in versions}:
        raise ValueError("Published versions disappeared. Check the registry before updating.")
    print(f"npm {entry['name']} {versions[0]['version']} ({len(versions)} releases)")
    if entry["versions"] == versions:
        return 0
    if not args.write:
        print("Run python scripts/sync_dsh_market.py --write to update the discovery feed.")
        return 1
    entry["versions"] = versions
    INDEX.write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
