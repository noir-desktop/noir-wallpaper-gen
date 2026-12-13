"""Style registry. Each style turns parameters into a list of elements."""

from collections.abc import Callable
import random

from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element
from wallgen.styles import (
    arcs,
    blocks,
    cubes,
    halftone,
    hatch,
    honeycomb,
    orbits,
    tri,
    waves,
)

StyleFn = Callable[[Params, Palette, random.Random], list[Element]]

STYLES: dict[str, StyleFn] = {
    "tri": tri.elements,
    "arcs": arcs.elements,
    "halftone": halftone.elements,
    "orbits": orbits.elements,
    "blocks": blocks.elements,
    "cubes": cubes.elements,
    "hatch": hatch.elements,
    "honeycomb": honeycomb.elements,
    "waves": waves.elements,
}
