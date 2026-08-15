#!/usr/bin/env python3
"""Generate synthetic, contribution-grid-shaped system activity artwork."""

from __future__ import annotations

import argparse
import calendar
import datetime as dt
import html
import json
import math
import random
import re
from dataclasses import dataclass
from pathlib import Path

from patterns import PATTERNS, build_pattern

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEFAULT_CONFIG = HERE / "config.json"


@dataclass(frozen=True)
class Settings:
    year: int
    seed: int
    base_activity_probability: float = 0.42
    burst_probability: float = 0.12
    max_intensity: int = 4
    pattern: str = "agent_swarm"
    silence_windows: int = 3
    noise: float = 0.16


def calendar_slots(year: int) -> tuple[list[dt.date | None], int]:
    """Build Sunday-first cells covering the calendar year."""
    first = dt.date(year, 1, 1)
    last = dt.date(year, 12, 31)
    sunday_offset = (first.weekday() + 1) % 7
    grid_start = first - dt.timedelta(days=sunday_offset)
    final_offset = (6 - ((last.weekday() + 1) % 7)) % 7
    grid_end = last + dt.timedelta(days=final_offset)
    weeks = ((grid_end - grid_start).days + 1) // 7
    slots: list[dt.date | None] = []
    cursor = grid_start
    while cursor <= grid_end:
        slots.append(cursor if cursor.year == year else None)
        cursor += dt.timedelta(days=1)
    return slots, weeks


def activity(settings: Settings) -> tuple[list[dt.date | None], list[int], int]:
    rng = random.Random(settings.seed)
    slots, weeks = calendar_slots(settings.year)
    field = build_pattern(settings.pattern, weeks, 7, rng)

    silence: set[int] = set()
    for _ in range(settings.silence_windows):
        start = rng.randrange(2, max(3, weeks - 5))
        silence.update(range(start, min(weeks, start + rng.randint(1, 4))))

    bursts = [rng.randrange(weeks) for _ in range(max(2, int(weeks * settings.burst_probability)))]
    values: list[int] = []
    for index, date in enumerate(slots):
        if date is None:
            values.append(0)
            continue
        week, day = divmod(index, 7)
        pattern_strength = field[week][day]
        probability = settings.base_activity_probability * (0.24 + pattern_strength * 1.32)
        probability += rng.uniform(-settings.noise, settings.noise)
        if any(abs(week - burst) <= 1 for burst in bursts):
            probability += 0.32
            pattern_strength = min(1.0, pattern_strength + 0.28)
        if week in silence:
            probability *= 0.06
        if rng.random() > max(0.0, min(0.96, probability)):
            values.append(0)
            continue
        shaped = (pattern_strength * 0.74) + (rng.random() * 0.42)
        values.append(max(1, min(settings.max_intensity, 1 + int(shaped * settings.max_intensity))))
    return slots, values, weeks


PALETTE = {
    0: ("#1a1b19", "empty stone"),
    1: ("#665f50", "dust trace"),
    2: ("#9a7659", "archival ink"),
    3: ("#c1875f", "machine heat"),
    4: ("#e2b477", "active aperture"),
}


def _cell_art(x: float, y: float, size: int, level: int, token: int) -> str:
    fill, label = PALETTE[level]
    title = html.escape(label)
    parts = [f'<g><title>{title}</title><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="1" fill="{fill}"/>']
    if level == 1:
        parts.append(f'<path d="M{x+2} {y+size-2}L{x+size-2} {y+2}" stroke="#b0a38d" stroke-width=".7" opacity=".45"/>')
    elif level == 2:
        parts.append(f'<path d="M{x+2} {y+3}H{x+size-2}M{x+2} {y+size-3}H{x+size-2}" stroke="#e0c39c" stroke-width=".55" opacity=".6"/>')
    elif level == 3:
        parts.append(f'<circle cx="{x+size/2}" cy="{y+size/2}" r="1.4" fill="#231f1a" opacity=".8"/>')
    elif level == 4:
        glyph = ("·", "+", "×", ":")[token % 4]
        parts.append(f'<text x="{x+size/2}" y="{y+size-2.2}" text-anchor="middle" font-size="7" fill="#241f19">{glyph}</text>')
    parts.append("</g>")
    return "".join(parts)


def render_svg(settings: Settings) -> str:
    slots, values, weeks = activity(settings)
    cell, gap = 11, 3
    step = cell + gap
    left, top = 54, 92
    width = left + weeks * step + 28
    height = 236
    rng = random.Random(settings.seed ^ 0xA17)
    cells: list[str] = []
    for index, (date, level) in enumerate(zip(slots, values, strict=True)):
        week, day = divmod(index, 7)
        x, y = left + week * step, top + day * step
        if date is None:
            continue
        cells.append(_cell_art(x, y, cell, level, rng.randrange(9999)))

    months: list[str] = []
    for month in range(1, 13):
        first = dt.date(settings.year, month, 1)
        first_year = dt.date(settings.year, 1, 1)
        offset = (first_year.weekday() + 1) % 7
        week = ((first - first_year).days + offset) // 7
        months.append(f'<text x="{left + week * step}" y="78" class="micro">{calendar.month_abbr[month].upper()}</text>')

    active = sum(value > 0 for value in values)
    checksum = sum((index + 1) * value for index, value in enumerate(values)) % 100000
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{settings.year} synthetic system activity map</title>
<desc id="desc">An artistic, fictional visualization using the {settings.pattern} pattern. It is not GitHub contribution history.</desc>
<style>
  .label{{font:700 15px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:2px;fill:#e4d8c3}}
  .micro{{font:9px ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:1px;fill:#9c9282}}
  .note{{font:italic 10px Georgia,serif;fill:#b8aa94}}
</style>
<rect width="100%" height="100%" rx="5" fill="#111311"/>
<path d="M20 19H{width-20}V{height-19}H20Z" fill="none" stroke="#49473f"/>
<path d="M31 29H{width-31}" stroke="#6f6658" stroke-dasharray="2 6"/>
<text x="34" y="55" class="label">SYSTEM ACTIVITY MAP / {settings.year}</text>
<text x="{width-34}" y="55" text-anchor="end" class="micro">PLATE {str(settings.year)[-2:]}—{checksum:05d}</text>
{''.join(months)}
<text x="24" y="109" class="micro">S</text><text x="24" y="137" class="micro">T</text><text x="24" y="165" class="micro">T</text>
{''.join(cells)}
<path d="M34 205H{width-34}" stroke="#49473f"/>
<text x="34" y="222" class="micro">PATTERN: {settings.pattern.upper()} · SEED: {settings.seed} · ACTIVE CELLS: {active}</text>
<text x="{width-34}" y="222" text-anchor="end" class="note">synthetic visualization — not official contribution history</text>
</svg>
'''


def load_settings(config_path: Path, year: int | None, seed: int | None, pattern: str | None) -> Settings:
    data = json.loads(config_path.read_text(encoding="utf-8"))
    chosen_year = year or int(data.get("year", dt.date.today().year))
    merged = {**data.get("defaults", {}), **data.get("years", {}).get(str(chosen_year), {})}
    merged["year"] = chosen_year
    if seed is not None:
        merged["seed"] = seed
    if pattern is not None:
        merged["pattern"] = pattern
    merged.setdefault("seed", chosen_year)
    return Settings(**{key: merged[key] for key in Settings.__dataclass_fields__ if key in merged})


def write_year(settings: Settings, output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_svg(settings), encoding="utf-8", newline="\n")
    return output


def render_combined(first: Path, second: Path, output: Path) -> None:
    """Compose two standalone maps as a self-contained nested SVG."""
    def nest(path: Path, y: int) -> str:
        source = path.read_text(encoding="utf-8")
        source = re.sub(
            r"<svg[^>]*viewBox=\"([^\"]+)\"[^>]*>",
            rf'<svg x="18" y="{y}" width="864" height="228" viewBox="\1" preserveAspectRatio="xMidYMid meet">',
            source,
            count=1,
        )
        return source

    first_svg = nest(first, 45)
    second_svg = nest(second, 276)
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 520" role="img" aria-labelledby="title desc">
<title id="title">Synthetic system activity archive 2025 to 2026</title>
<desc id="desc">Two fictional activity plates. This is profile artwork, not GitHub contribution history.</desc>
<rect width="900" height="520" fill="#0e100f" rx="6"/>
<text x="26" y="31" fill="#d8ccb8" font-family="ui-monospace,monospace" font-size="12" letter-spacing="2">THE ARCHIVE / 2025—2026</text>
{first_svg}
{second_svg}
<text x="874" y="511" text-anchor="end" fill="#8d8577" font-family="ui-monospace,monospace" font-size="8">SYNTHETIC RESEARCH-INTENSITY ATLAS / NON-OFFICIAL</text>
</svg>
'''
    output.write_text(content, encoding="utf-8", newline="\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--year", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--pattern", choices=sorted(PATTERNS))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--all", action="store_true", help="Generate configured years and the combined plate")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.all:
        data = json.loads(args.config.read_text(encoding="utf-8"))
        paths: list[Path] = []
        for year_text in sorted(data["years"]):
            settings = load_settings(args.config, int(year_text), None, None)
            paths.append(write_year(settings, ROOT / "assets" / f"activity-{year_text}.svg"))
        if len(paths) >= 2:
            render_combined(paths[0], paths[1], ROOT / "assets" / "activity-combined.svg")
        return
    settings = load_settings(args.config, args.year, args.seed, args.pattern)
    output = args.output or ROOT / "assets" / f"activity-{settings.year}.svg"
    write_year(settings, output)


if __name__ == "__main__":
    main()
