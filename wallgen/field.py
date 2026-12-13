"""Density fields: where on the canvas elements are likely to appear.

Coordinates are normalised: u runs 0..1 left to right, v runs 0..1 top to bottom.
A field returns a weight from 0 (nothing) to 1 (densest).
"""

import math
from collections.abc import Callable

# The calm zone is an ellipse around the centre, kept empty for the clock, the
# avatar and the password field of a login screen. Radii are fractions of the canvas.
CALM_RX = 0.19
CALM_RY = 0.36
CALM_FEATHER = 1.7  # the density ramps back up between distance 1.0 and 1.7

Field = Callable[[float, float], float]


def smooth(low: float, high: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - low) / (high - low)))
    return t * t * (3 - 2 * t)


def calm_distance(u: float, v: float) -> float:
    """Distance from the centre in calm-zone units: 1.0 lies on the ellipse edge."""
    return math.hypot((u - 0.5) / CALM_RX, (v - 0.5) / CALM_RY)


def calm_factor(u: float, v: float) -> float:
    """0 inside the calm zone, 1 well outside it, a smooth ramp in between."""
    return smooth(1.0, CALM_FEATHER, calm_distance(u, v))


def _radial(u: float, v: float) -> float:
    return smooth(0.15, 1.0, math.hypot((u - 0.5) / 0.5, (v - 0.5) / 0.5))


def _vertical(u: float, v: float) -> float:
    return smooth(0.1, 1.0, v) ** 1.3


def _diagonal(u: float, v: float) -> float:
    return smooth(0.2, 1.0, (u + v) / 2) ** 1.2


def _horizontal(u: float, v: float) -> float:
    return smooth(0.1, 1.0, u) ** 1.2


LAYOUTS: dict[str, Field] = {
    "radial": _radial,
    "vertical": _vertical,
    "diagonal": _diagonal,
    "horizontal": _horizontal,
}


def layout_field(name: str) -> Field:
    try:
        return LAYOUTS[name]
    except KeyError:
        raise ValueError(
            f"unknown layout '{name}'; choose from {', '.join(sorted(LAYOUTS))}"
        ) from None
