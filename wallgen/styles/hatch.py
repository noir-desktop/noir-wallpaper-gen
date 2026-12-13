"""The `hatch` style: dashed diagonal hairlines, denser where the field is strong."""

import random

from wallgen.field import calm_factor, layout_field
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element
from wallgen.shapes import num

SPACING = 24.0  # between diagonals, at 1440 px of height
UNIT = 24.0  # length unit of a dash and of a gap
MAX_DASH = 7  # dashes are 1 to MAX_DASH units long
MAX_GAP = 3  # gaps are 0 to MAX_GAP units long
BASE_PROBABILITY = 0.95  # at the default density of 0.8


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    raised, elevated, border, outline = palette.steps
    field = layout_field(p.layout)
    scale = p.height / 1440
    spacing, unit = SPACING * scale, UNIT * scale
    width = max(1.0, 2 * scale)
    out: list[Element] = []
    c = -float(p.height)  # every line satisfies x + y = c and rises to the right
    while c < p.width + p.height:
        x_start, x_end = max(0.0, c - p.height), min(float(p.width), c)
        x = x_start
        while x < x_end:
            x_next = min(x_end, x + rng.randint(1, MAX_DASH) * unit)
            mx, my = (x + x_next) / 2, c - (x + x_next) / 2
            u, v = min(1.0, mx / p.width), min(1.0, max(0.0, my / p.height))
            weight = field(u, v) * calm_factor(u, v)
            chance = min(1.0, BASE_PROBABILITY * (p.density / 0.8) * weight**0.8)
            if weight > 0 and 0 <= my <= p.height and rng.random() < chance:
                color = rng.choices(
                    [border, outline, elevated],
                    weights=[0.55, 0.1 + 0.15 * weight, 0.35],
                )[0]
                d = f"M{num(x)},{num(c - x)}L{num(x_next)},{num(c - x_next)}"
                out.append(
                    Element(
                        d,
                        color,
                        weight,
                        mx,
                        my,
                        (x_next - x) * 1.4142 * width,
                        "stroke",
                        width,
                    )
                )
            x = x_next + unit * rng.randint(0, MAX_GAP)
        c += spacing
    return out
