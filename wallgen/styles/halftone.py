"""The `halftone` style: a grid of dots whose radius follows the field."""

import math
import random

from wallgen.field import calm_factor, layout_field
from wallgen.grid import ROWS, cell_size
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element, circle
from wallgen.styles.tri import pick_step

MAX_RADIUS = 0.45  # of the cell size
MIN_RADIUS = 0.04  # dots smaller than this are left out


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    field = layout_field(p.layout)
    size = cell_size(p)
    cols = math.ceil(p.width / size)
    out: list[Element] = []
    for row in range(ROWS):
        for col in range(cols):
            cx, cy = (col + 0.5) * size, (row + 0.5) * size
            u, v = min(1.0, cx / p.width), cy / p.height
            weight = field(u, v) * calm_factor(u, v)
            radius = MAX_RADIUS * size * (p.density * weight) ** 0.9
            if radius < MIN_RADIUS * size:
                continue
            out.append(
                Element(
                    circle(cx, cy, radius),
                    pick_step(rng, palette, weight),
                    weight,
                    cx,
                    cy,
                    math.pi * radius**2,
                )
            )
    return out
