"""The `arcs` style: Bauhaus tiles of quarter circles and small circles."""

import math
import random

from wallgen.grid import filled_cells
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element, circle, quarter
from wallgen.styles.tri import pick_step

CIRCLE_SHARE = 0.25
CIRCLE_RADIUS = 1 / 2.6  # of the cell size


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    out: list[Element] = []
    for c in filled_cells(p, rng):
        if rng.random() < CIRCLE_SHARE:
            r = c.size * CIRCLE_RADIUS
            d, area = circle(c.cx, c.cy, r), math.pi * r * r
        else:
            d, area = (
                quarter(c.x, c.y, c.size, rng.randrange(4)),
                math.pi * c.size**2 / 4,
            )
        out.append(
            Element(d, pick_step(rng, palette, c.weight), c.weight, c.cx, c.cy, area)
        )
    return out
