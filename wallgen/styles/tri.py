"""The `tri` style: a grid of right triangles, filled by probability (after jtebert/generative-geometry)."""

import random

from wallgen.grid import filled_cells
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element, triangle


def pick_step(rng: random.Random, palette: Palette, weight: float) -> str:
    """Lighter steps become more likely where the field is strong."""
    weights = [0.40, 0.33, 0.22 + 0.2 * weight, 0.02 + 0.06 * weight]
    return rng.choices(palette.steps, weights=weights)[0]


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    out: list[Element] = []
    for c in filled_cells(p, rng):
        d = triangle(c.x, c.y, c.size, rng.randrange(4))
        color = pick_step(rng, palette, c.weight)
        out.append(Element(d, color, c.weight, c.cx, c.cy, c.size * c.size / 2))
    return out
