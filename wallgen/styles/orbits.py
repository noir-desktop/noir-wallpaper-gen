"""The `orbits` style: concentric elliptical rings around the calm zone, with a few dots on them."""

import math
import random

from wallgen.field import CALM_RX, CALM_RY
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element, circle, ellipse

FIRST_RX = 1.25 * CALM_RX  # the first ring clears the calm zone
FIRST_RY = 1.08 * CALM_RY
RING_STEP = 0.0203  # of the canvas width, growing with each ring
RING_GROWTH = 0.16
RY_PER_RX = 0.68
LAST_RX = 0.75  # stop once a ring is wider than this share of the width
DASHED = 0.2  # share of dashed rings
DOTS_PER_RING = 3  # at density 1


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    scale = p.height / 1440
    cx0, cy0 = p.width / 2, p.height / 2
    rx, ry = FIRST_RX * p.width, FIRST_RY * p.height
    border, outline = palette.steps[2], palette.steps[3]
    out: list[Element] = []
    rings: list[tuple[float, float]] = []
    index = 0
    while rx < LAST_RX * p.width:
        color = rng.choices([border, outline], weights=[0.8, 0.2])[0]
        dash = f"{2 * scale:g} {14 * scale:g}" if rng.random() < DASHED else ""
        out.append(
            Element(
                ellipse(cx0, cy0, rx, ry),
                color,
                1.0,
                cx0 - rx,
                cy0,
                0.0,
                "stroke",
                max(1.0, 2 * scale),
                dash,
                accentable=False,
            )
        )
        rings.append((rx, ry))
        step = RING_STEP * p.width * (1 + RING_GROWTH * index)
        rx, ry, index = rx + step, ry + step * RY_PER_RX, index + 1
    margin = 20 * scale
    for ring_rx, ring_ry in rings:
        for _ in range(int(p.density * DOTS_PER_RING + rng.random())):
            angle = rng.uniform(0, math.tau)
            x, y = cx0 + ring_rx * math.cos(angle), cy0 + ring_ry * math.sin(angle)
            radius = rng.choice([6, 8, 12]) * scale
            color = rng.choice([palette.steps[1], palette.steps[2], palette.steps[3]])
            if margin < x < p.width - margin and margin < y < p.height - margin:
                out.append(
                    Element(circle(x, y, radius), color, 1.0, x, y, math.pi * radius**2)
                )
    return out
