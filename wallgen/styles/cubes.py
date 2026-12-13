"""The `cubes` style: isometric cubes with three tones of face, so they read as volume."""

import math
import random

from wallgen.field import calm_factor, layout_field
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element

CUBE_ROWS = 22.5  # cubes of H / 22.5 edge: 64 px at 1440
SHRINK = 0.9  # leaves a hairline of background between neighbours
HIGHLIGHT = 0.07  # share of tops drawn in the lighter `outline` step


def _poly(points: list[tuple[float, float]]) -> str:
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in points) + "Z"


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    raised, elevated, border, outline = palette.steps
    field = layout_field(p.layout)
    s = p.height / CUBE_ROWS
    a = s * math.sqrt(3) / 2
    sk, ak = s * SHRINK, a * SHRINK
    out: list[Element] = []
    row, y = 0, s
    while y < p.height + s:
        x = a if row % 2 else 0.0
        while x < p.width + a:
            u, v = min(1.0, max(0.0, x / p.width)), min(1.0, max(0.0, y / p.height))
            weight = field(u, v) * calm_factor(u, v)
            if weight > 0 and rng.random() < p.density * weight:
                top_color = outline if rng.random() < HIGHLIGHT else border
                top = [(x, y - sk), (x + ak, y - sk / 2), (x, y), (x - ak, y - sk / 2)]
                left = [(x - ak, y - sk / 2), (x, y), (x, y + sk), (x - ak, y + sk / 2)]
                right = [
                    (x + ak, y - sk / 2),
                    (x + ak, y + sk / 2),
                    (x, y + sk),
                    (x, y),
                ]
                out.append(Element(_poly(top), top_color, weight, x, y, ak * sk))
                out.append(
                    Element(
                        _poly(left), elevated, weight, x, y, ak * sk, accentable=False
                    )
                )
                out.append(
                    Element(
                        _poly(right), raised, weight, x, y, ak * sk, accentable=False
                    )
                )
            x += 2 * a
        y += 1.5 * s
        row += 1
    return out
