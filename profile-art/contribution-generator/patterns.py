"""Deterministic pattern fields for the synthetic system-activity maps."""

from __future__ import annotations

import math
import random
from collections.abc import Callable

Grid = list[list[float]]
Pattern = Callable[[int, int, random.Random], Grid]


def _blank(weeks: int, days: int) -> Grid:
    return [[0.0 for _ in range(days)] for _ in range(weeks)]


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def random_field(weeks: int, days: int, rng: random.Random) -> Grid:
    return [[rng.random() for _ in range(days)] for _ in range(weeks)]


def clustered(weeks: int, days: int, rng: random.Random) -> Grid:
    grid = _blank(weeks, days)
    centres = [(rng.uniform(2, weeks - 3), rng.uniform(0, days - 1), rng.uniform(2.5, 7.0)) for _ in range(7)]
    for x in range(weeks):
        for y in range(days):
            field = 0.0
            for cx, cy, radius in centres:
                distance = ((x - cx) ** 2 + ((y - cy) * 1.8) ** 2) / (2 * radius**2)
                field += math.exp(-distance) * rng.uniform(0.68, 1.0)
            grid[x][y] = _clamp(field * 0.48)
    return grid


def agent_swarm(weeks: int, days: int, rng: random.Random) -> Grid:
    grid = _blank(weeks, days)
    agents = [rng.uniform(0.8, days - 1.8) for _ in range(4)]
    velocities = [rng.choice((-0.22, -0.12, 0.12, 0.22)) for _ in agents]
    for x in range(weeks):
        for index in range(len(agents)):
            if rng.random() < 0.24:
                velocities[index] += rng.uniform(-0.16, 0.16)
            velocities[index] = max(-0.48, min(0.48, velocities[index]))
            agents[index] += velocities[index]
            if agents[index] < 0 or agents[index] > days - 1:
                velocities[index] *= -1
                agents[index] = max(0, min(days - 1, agents[index]))
            for y in range(days):
                distance = abs(y - agents[index])
                if distance < 1.7:
                    grid[x][y] = max(grid[x][y], (1.0 - distance / 2.0) * rng.uniform(0.7, 1.0))
        if x in (13, 29, 42):
            agents.append(rng.uniform(0, days - 1))
            velocities.append(rng.uniform(-0.3, 0.3))
    return grid


def cathedral(weeks: int, days: int, rng: random.Random) -> Grid:
    grid = _blank(weeks, days)
    centre = (weeks - 1) / 2
    for x in range(weeks):
        distance = abs(x - centre)
        roof = 1 + int(distance / 5.4)
        tower = (7 <= x <= 13) or (weeks - 14 <= x <= weeks - 8)
        for y in range(days):
            body = y >= min(days - 1, roof)
            buttress = x % 6 in (0, 1) and y >= 3
            if body or buttress or (tower and y >= 1):
                grid[x][y] = rng.uniform(0.52, 0.98)
            # Negative-space lancet windows reveal themselves on a second look.
            if x in range(9, 12) or x in range(weeks - 12, weeks - 9):
                if y in (3, 4):
                    grid[x][y] = 0.02
            if abs(x - centre) < 4 and y >= 3:
                arch = 3 + int(((x - centre) / 2.6) ** 2)
                if y >= arch:
                    grid[x][y] *= 0.08
    return grid


def brutalist(weeks: int, days: int, rng: random.Random) -> Grid:
    grid = _blank(weeks, days)
    x = 0
    while x < weeks:
        width = rng.randint(2, 6)
        height = rng.randint(1, days)
        if rng.random() < 0.18:
            height = days
        for bx in range(x, min(weeks, x + width)):
            for y in range(days - height, days):
                grid[bx][y] = rng.uniform(0.5, 1.0)
            if height > 3 and bx % 2 == 0:
                grid[bx][days - height + 1] *= 0.12
        x += width + rng.randint(0, 2)
    return grid


def signal_noise(weeks: int, days: int, rng: random.Random) -> Grid:
    grid = _blank(weeks, days)
    phase = rng.uniform(0, math.tau)
    for x in range(weeks):
        signal = 3 + 2.1 * math.sin(x / 4.3 + phase) + 0.8 * math.sin(x / 1.7)
        for y in range(days):
            distance = abs(y - signal)
            if distance < 1.25:
                grid[x][y] = _clamp(1.0 - distance / 1.4)
            elif rng.random() < 0.08:
                grid[x][y] = rng.uniform(0.15, 0.55)
    return grid


def architectural_grid(weeks: int, days: int, rng: random.Random) -> Grid:
    grid = _blank(weeks, days)
    bays = rng.choice((4, 5, 6))
    datum = rng.choice((2, 3, 4))
    for x in range(weeks):
        for y in range(days):
            column = x % bays == 0
            beam = y in (datum, days - 1)
            brace = (x + y * 2) % (bays * 2) == 0
            if column or beam:
                grid[x][y] = rng.uniform(0.55, 0.95)
            elif brace:
                grid[x][y] = rng.uniform(0.28, 0.65)
    return grid


PATTERNS: dict[str, Pattern] = {
    "random": random_field,
    "clustered": clustered,
    "agent_swarm": agent_swarm,
    "cathedral": cathedral,
    "brutalist": brutalist,
    "signal_noise": signal_noise,
    "architectural_grid": architectural_grid,
}


def build_pattern(name: str, weeks: int, days: int, rng: random.Random) -> Grid:
    """Return a normalized field for a named pattern."""
    try:
        return PATTERNS[name](weeks, days, rng)
    except KeyError as exc:
        choices = ", ".join(sorted(PATTERNS))
        raise ValueError(f"Unknown pattern {name!r}. Choose one of: {choices}") from exc
