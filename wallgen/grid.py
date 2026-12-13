"""A square grid shared by the cell-based styles."""

import math
import random
from collections.abc import Iterator
from dataclasses import dataclass

from wallgen.field import calm_factor, layout_field
from wallgen.params import Params

ROWS = 18


@dataclass(frozen=True)
class Cell:
    x: float
    y: float
    size: float
    cx: float
    cy: float
    weight: float


def cell_size(p: Params) -> float:
    return p.height / ROWS


def filled_cells(p: Params, rng: random.Random) -> Iterator[Cell]:
    """Cells chosen by probability: density times the layout field outside the calm zone."""
    field = layout_field(p.layout)
    size = cell_size(p)
    cols = math.ceil(p.width / size)
    for row in range(ROWS):
        for col in range(cols):
            cx, cy = (col + 0.5) * size, (row + 0.5) * size
            u, v = min(1.0, cx / p.width), cy / p.height
            weight = field(u, v) * calm_factor(u, v)
            if weight <= 0 or rng.random() > p.density * weight:
                continue
            yield Cell(col * size, row * size, size, cx, cy, weight)
