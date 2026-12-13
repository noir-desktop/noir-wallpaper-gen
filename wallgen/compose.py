"""Turn parameters into elements, place the amber accent and write the SVG."""

import random
from collections import defaultdict

from wallgen.field import calm_distance
from wallgen.palette import Palette
from wallgen.params import Params
from wallgen.shapes import Element
from wallgen.styles import STYLES

AMBER_MIN_WEIGHT = 0.45  # amber only where the field is strong
AMBER_MIN_CALM_DISTANCE = 1.3  # and well away from the calm zone
AMBER_STROKE_BOOST = 1.5
AMBER_MAX_AREA_SHARE = (
    0.006  # no single amber element covers more than this share of the canvas
)


def _place_amber(els: list[Element], p: Params, palette: Palette) -> None:
    share = round(p.accent * sum(e.accentable for e in els))
    if share == 0:
        return
    limit = AMBER_MAX_AREA_SHARE * p.width * p.height
    eligible = [
        i
        for i, e in enumerate(els)
        if e.accentable
        and e.weight >= AMBER_MIN_WEIGHT
        and e.area <= limit
        and calm_distance(e.cx / p.width, e.cy / p.height) > AMBER_MIN_CALM_DISTANCE
    ]
    random.Random(p.seed * 2654435761 + 97).shuffle(eligible)
    for i in eligible[:share]:
        els[i].color = palette.accent
        if els[i].kind == "stroke":
            els[
                i
            ].width *= (
                AMBER_STROKE_BOOST  # an amber line reads thicker than its neighbours
            )


def build_elements(p: Params, palette: Palette) -> list[Element]:
    els = STYLES[p.style](p, palette, random.Random(p.seed))
    _place_amber(els, p, palette)
    return els


def to_svg(p: Params, palette: Palette) -> str:
    groups: dict[tuple, list[str]] = defaultdict(list)
    for e in build_elements(p, palette):
        groups[(e.kind, e.color, e.width, e.dash)].append(e.d)
    body = []
    for (kind, color, width, dash), ds in groups.items():
        d = " ".join(ds)
        if kind == "fill":
            body.append(f'<path fill="{color}" d="{d}"/>')
        else:
            extra = f' stroke-dasharray="{dash}"' if dash else ""
            body.append(
                f'<path fill="none" stroke="{color}" stroke-width="{width:g}"{extra} d="{d}"/>'
            )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{p.width}" height="{p.height}" '
        f'viewBox="0 0 {p.width} {p.height}">'
        f'<rect width="{p.width}" height="{p.height}" fill="{palette.base}"/>'
        + "".join(body)
        + "</svg>\n"
    )
