"""The `blocks` style: a canvas split recursively into rectangles, some of them filled."""

import random

from wallgen.field import CALM_RX, CALM_RY, layout_field
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element, rect
from wallgen.styles.tri import pick_step

MAX_DEPTH = 7
MIN_SIDE_SHARE = (
    0.153  # of the height; a leaf stops splitting once both sides are below it
)
EARLY_STOP = 0.18  # chance that a deep leaf stops early
GAP = 6  # at 1440 px of height
CALM_MARGIN = (
    1.1  # blocks stay at least this far from the calm zone, in calm-zone units
)
RADIAL = layout_field(
    "radial"
)  # blocks ignore --layout; they always thin out towards the centre


def _split(
    p: Params,
    rng: random.Random,
    x: float,
    y: float,
    w: float,
    h: float,
    depth: int,
    out: list,
) -> None:
    limit = MIN_SIDE_SHARE * p.height
    if (
        depth == 0
        or (w < limit and h < limit)
        or (depth < 5 and rng.random() < EARLY_STOP)
    ):
        out.append((x, y, w, h))
        return
    horizontal = w < h if abs(w - h) > 0.04 * p.height else rng.random() < 0.5
    t = rng.uniform(0.32, 0.68)
    if horizontal:
        _split(p, rng, x, y, w, h * t, depth - 1, out)
        _split(p, rng, x, y + h * t, w, h * (1 - t), depth - 1, out)
    else:
        _split(p, rng, x, y, w * t, h, depth - 1, out)
        _split(p, rng, x + w * t, y, w * (1 - t), h, depth - 1, out)


def _clear_of_calm_zone(p: Params, x: float, y: float, w: float, h: float) -> bool:
    nx = max(0.0, abs(x + w / 2 - p.width / 2) - w / 2) / (CALM_RX * p.width)
    ny = max(0.0, abs(y + h / 2 - p.height / 2) - h / 2) / (CALM_RY * p.height)
    return (nx * nx + ny * ny) ** 0.5 >= CALM_MARGIN


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    leaves: list[tuple[float, float, float, float]] = []
    _split(p, rng, 0.0, 0.0, float(p.width), float(p.height), MAX_DEPTH, leaves)
    gap = GAP * p.height / 1440
    out: list[Element] = []
    for x, y, w, h in leaves:
        weight = RADIAL((x + w / 2) / p.width, (y + h / 2) / p.height)
        keep = min(1.0, p.density * (0.35 + 0.6 * weight) / 0.8)
        if not _clear_of_calm_zone(p, x, y, w, h) or rng.random() > keep:
            continue
        bx, by, bw, bh = x + gap, y + gap, w - 2 * gap, h - 2 * gap
        if bw <= 0 or bh <= 0:
            continue
        out.append(
            Element(
                rect(bx, by, bw, bh, 4 * p.height / 1440),
                pick_step(rng, palette, weight),
                weight,
                bx + bw / 2,
                by + bh / 2,
                bw * bh,
                box=(bx, by, bw, bh),
            )
        )
    return out
