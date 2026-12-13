"""The `waves` style: stacked wavy lines that flow in parallel and stop at the calm zone."""

import math
import random

from wallgen.field import calm_distance, layout_field
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element

MIN_LINES, LINES_SPAN = 12, 22.5  # lines = 12 + 22.5 * density: 30 at the default 0.8
STEP = 20.0  # sample spacing along x, at 1440 px of height
PHASE_DRIFT = 0.11  # neighbouring lines stay almost in step, so they flow in parallel
WAVELENGTH = 1100.0
CLEARANCE = 1.2  # lines keep this far from the calm zone, in calm-zone units
RADIAL = layout_field(
    "radial"
)  # waves ignore --layout; the weight only gates the amber


def elements(p: Params, palette: Palette, rng: random.Random) -> list[Element]:
    border, outline = palette.steps[2], palette.steps[3]
    scale = p.height / 1440
    lines = round(MIN_LINES + LINES_SPAN * p.density)
    phase0 = rng.uniform(0, math.tau)
    width = max(1.0, 2 * scale)
    out: list[Element] = []
    for k in range(lines):
        phase = phase0 + k * PHASE_DRIFT
        base = (k + 0.5) * p.height / lines
        amp = (30 + 60 * abs(k / max(1, lines - 1) - 0.5) * 2) * scale
        color = rng.choices([border, outline], weights=[0.85, 0.15])[0]
        runs: list[list[tuple[float, float]]] = [[]]
        x = 0.0
        while x <= p.width:
            wave = math.sin(math.tau * x / (WAVELENGTH * scale) + phase)
            ripple = 0.18 * math.sin(
                math.tau * x / (WAVELENGTH * scale / 2.7) + phase * 1.3
            )
            y = base + amp * (wave + ripple)
            if calm_distance(x / p.width, y / p.height) >= CLEARANCE:
                runs[-1].append((x, y))
            elif runs[-1]:
                runs.append([])
            x += STEP * scale
        for run in runs:
            if len(run) < 2:
                continue
            mx, my = run[len(run) // 2]
            d = "M" + "L".join(f"{px:.0f},{py:.0f}" for px, py in run)
            weight = RADIAL(min(1.0, mx / p.width), min(1.0, max(0.0, my / p.height)))
            length = STEP * scale * (len(run) - 1)
            out.append(
                Element(d, color, weight, mx, my, length * width, "stroke", width)
            )
    return out
