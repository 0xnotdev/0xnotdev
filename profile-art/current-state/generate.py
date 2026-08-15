#!/usr/bin/env python3
"""Render a factual current-state plate from public GitHub repository metadata."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPOSITORIES = ("KIN-gateway", "Breach", "Dockside", "eval_engine")


def fetch(owner: str, repository: str, token: str | None) -> dict[str, object]:
    request = urllib.request.Request(
        f"https://api.github.com/repos/{owner}/{repository}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "0xnotdev-profile-state-renderer",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def render(owner: str, records: list[dict[str, object]]) -> str:
    updated_dates = [str(item["pushed_at"])[:10] for item in records]
    snapshot = max(updated_dates)
    blocks: list[str] = []
    for index, record in enumerate(records):
        x = 54 + index * 297
        name = html.escape(str(record["name"]).upper().replace("_", " "))
        language = html.escape(str(record.get("language") or "MULTI"))
        updated = html.escape(str(record["pushed_at"])[:10])
        blocks.append(
            f'<text x="{x}" y="105">0{index + 1}  {name}</text>'
            f'<text x="{x}" y="124" class="detail">{language} / PUSH {updated}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 210" role="img" aria-labelledby="title desc">
<title id="title">Current system state for {html.escape(owner)}</title>
<desc id="desc">A factual public-repository snapshot, last changed {snapshot}.</desc>
<style>.type{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}.detail{{fill:#776b5c;font-size:10px}}</style>
<rect width="1200" height="210" rx="5" fill="#e9e0cf"/>
<path d="M20 20H1180V190H20Z" fill="none" stroke="#47443d"/><path d="M32 32H1168V178H32Z" fill="none" stroke="#a39783" stroke-dasharray="2 6"/>
<g class="type" fill="#33342f" font-size="11">
<text x="53" y="62" font-size="12" letter-spacing="2" fill="#514c43">CURRENT SYSTEM STATE / PUBLIC REPOSITORY SIGNAL</text>
<text x="1147" y="62" text-anchor="end" font-size="9" fill="#857968">OBSERVED {snapshot}</text>
{''.join(blocks)}
<text x="54" y="157" font-size="9" fill="#a15f45">FACTUAL API SNAPSHOT · RENDER CHANGES ONLY WHEN SOURCE REPOSITORIES CHANGE</text>
</g>
<circle cx="1138" cy="153" r="7" fill="#a15f45"/><circle cx="1116" cy="153" r="7" fill="#727b6e"/><circle cx="1094" cy="153" r="7" fill="#c4aa7b"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="0xnotdev")
    parser.add_argument("--output", type=Path, default=ROOT / "assets" / "current-state.svg")
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    records = [fetch(args.owner, repository, token) for repository in REPOSITORIES]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(args.owner, records), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
