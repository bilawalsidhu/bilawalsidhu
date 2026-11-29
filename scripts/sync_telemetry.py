#!/usr/bin/env python3
"""Sync live GitHub stars & forks for bilawalsidhu/gods-eye-view into profile SVGs."""
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_API = "https://api.github.com/repos/bilawalsidhu/gods-eye-view"


def fmt_compact(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def fetch_repo_stats() -> tuple[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "bilawalsidhu-profile-sync",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(REPO_API, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    stars = fmt_compact(int(data["stargazers_count"]))
    forks = fmt_compact(int(data["forks_count"]))
    return stars, forks


def update_svg(path: Path, pattern: str, replacement: str) -> bool:
    orig = path.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, replacement, orig, count=1)
    if count != 1:
        raise RuntimeError(f"Expected 1 match in {path.name}, found {count}")
    if updated == orig:
        return False
    ET.fromstring(updated)  # Guard XML validity before writing
    path.write_text(updated, encoding="utf-8")
    return True


def main() -> None:
    stars, forks = fetch_repo_stats()
    changed = False

    for name in ("assets/austin-dark.svg", "assets/austin-light.svg"):
        changed |= update_svg(
            ROOT / name,
            r'(<tspan[^>]*font-weight="600">)[0-9.]+[KM]?(</tspan>)',
            rf"\g<1>{stars}\g<2>",
        )

    for name in ("assets/headers/01-gev-dark.svg", "assets/headers/01-gev-light.svg"):
        changed |= update_svg(
            ROOT / name,
            r">[0-9.]+[KM]? ★ · [0-9.]+[KM]? FORKS</text>",
            f">{stars} ★ · {forks} FORKS</text>",
        )

    print(f"Synced gods-eye-view: {stars} stars, {forks} forks (changed={changed})")


if __name__ == "__main__":
    main()
