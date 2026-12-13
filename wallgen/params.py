"""Validated generation parameters."""

import random
from dataclasses import dataclass

from wallgen.field import LAYOUTS

STYLE_NAMES = (
    "tri",
    "arcs",
    "halftone",
    "orbits",
    "blocks",
    "cubes",
    "hatch",
    "honeycomb",
    "waves",
)
RANDOM = "random"
MAX_ACCENT = 0.08
MIN_SIDE, MAX_SIDE = 16, 16384


@dataclass(frozen=True)
class Params:
    width: int
    height: int
    seed: int
    style: str = "tri"
    layout: str = "radial"
    density: float = 0.8
    accent: float = 0.04

    def __post_init__(self) -> None:
        for name, side in (("width", self.width), ("height", self.height)):
            if not MIN_SIDE <= side <= MAX_SIDE:
                raise ValueError(f"{name} must be {MIN_SIDE} to {MAX_SIDE}")
        if self.style not in STYLE_NAMES:
            raise ValueError(
                f"unknown style '{self.style}'; choose from {', '.join(STYLE_NAMES)}"
            )
        if self.layout not in LAYOUTS:
            raise ValueError(
                f"unknown layout '{self.layout}'; choose from {', '.join(sorted(LAYOUTS))}"
            )
        if not 0.0 <= self.density <= 1.0:
            raise ValueError("density must be between 0 and 1")
        if not 0.0 <= self.accent <= MAX_ACCENT:
            raise ValueError(f"accent must be between 0 and {MAX_ACCENT}")


def resolve_choice(value: str, options: tuple[str, ...], seed: int, salt: str) -> str:
    """Return `value`, or for "random" one of `options` picked from the seed.

    Style and layout use different salts, so they are drawn independently, and the
    draw never touches the random stream the style itself uses.
    """
    if value != RANDOM:
        return value
    return random.Random(f"{seed}:{salt}").choice(options)
