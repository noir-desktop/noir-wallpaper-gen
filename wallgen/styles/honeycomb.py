"""The `honeycomb` style: hexagonal cells, some filled and some only outlined."""

import math
import random

from wallgen.field import calm_factor, layout_field
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element, num

HEX_ROWS = 22.0  # cells of H / 22 radius: 66 px at 1440
INSET = 0.9  # leaves a hairline between neighbours
FILL_SHARE = 0.5
OUTLINE_SHARE = 0.5


def _hexagon(cx: float, cy: float, r: float) -> str:
    pts = [
        (
            cx + r * math.cos(math.radians(60 * k - 30)),
            cy + r * math.sin(math.radians(60 * k - 30)),
        )
        for k in range(6)
    ]
    first, *rest = pts
    return (
        f"M{num(first[0])},{num(first[1])}"
        + "".join(f"L{num(x)},{num(y)}" for x, y in rest)
        + "Z"
    )


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    field = layout_field(p.layout)
    r = p.height / HEX_ROWS
    dx, dy = math.sqrt(3) * r, 1.5 * r
    boost = p.density / 0.8
    out: list[Element] = []
    row, y = 0, 0.0
    while y < p.height + r:
        x = dx / 2 if row % 2 else 0.0
        while x < p.width + dx:
            u, v = min(1.0, max(0.0, x / p.width)), min(1.0, max(0.0, y / p.height))
            weight = field(u, v) * calm_factor(u, v)
            if weight > 0:
                roll = rng.random()
                area = 2.598 * (r * INSET) ** 2
                if roll < FILL_SHARE * weight * boost:
                    color = rng.choices(
                        palette.steps, weights=[0.35, 0.35, 0.25, 0.05]
                    )[0]
                    out.append(
                        Element(_hexagon(x, y, r * INSET), color, weight, x, y, area)
                    )
                elif roll < (FILL_SHARE + OUTLINE_SHARE) * weight * 0.9 * boost:
                    out.append(
                        Element(
                            _hexagon(x, y, r * INSET),
                            palette.steps[2],
                            weight,
                            x,
                            y,
                            area,
                            "stroke",
                            max(1.0, 2 * p.height / 1440),
                            accentable=False,
                        )
                    )
            x += dx
        y += dy
        row += 1
    return out
