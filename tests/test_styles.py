"""Invariants every style must hold: calm zone, palette, amber share, determinism."""

import pytest

from wallgen.compose import build_elements, to_svg
from wallgen.field import calm_distance
from wallgen.palette import load_palette
from wallgen.params import MAX_ACCENT, STYLE_NAMES, Params

PALETTE = load_palette()
AMBER = PALETTE.accent
FIELD_STYLES = ["tri", "arcs", "halftone", "cubes", "hatch", "honeycomb"]
W, H = 3440, 1440


def make(style, **kw):
    base = dict(
        width=W,
        height=H,
        seed=1,
        style=style,
        layout="radial",
        density=0.8,
        accent=0.04,
    )
    base.update(kw)
    return Params(**base)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_style_is_registered_and_draws_something(style):
    assert build_elements(make(style), PALETTE)


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_no_element_centre_is_in_the_calm_zone(style):
    for e in build_elements(make(style), PALETTE):
        assert calm_distance(e.cx / W, e.cy / H) >= 1.0, (style, e.cx, e.cy)


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_every_colour_is_in_the_palette(style):
    assert {e.color for e in build_elements(make(style), PALETTE)} <= PALETTE.allowed


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_amber_share_matches_and_respects_the_cap(style):
    els = build_elements(make(style, accent=0.05), PALETTE)
    assert sum(e.color == AMBER for e in els) == round(
        0.05 * sum(e.accentable for e in els)
    )
    capped = build_elements(make(style, accent=MAX_ACCENT), PALETTE)
    assert (
        sum(e.color == AMBER for e in capped)
        <= MAX_ACCENT * sum(e.accentable for e in capped) + 1
    )


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_zero_accent_has_no_amber(style):
    assert not any(
        e.color == AMBER for e in build_elements(make(style, accent=0.0), PALETTE)
    )


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_amber_stays_away_from_the_calm_zone(style):
    ambers = [
        e for e in build_elements(make(style, accent=0.08), PALETTE) if e.color == AMBER
    ]
    assert all(calm_distance(e.cx / W, e.cy / H) > 1.3 for e in ambers)


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_same_seed_same_svg_other_seed_differs(style):
    assert to_svg(make(style, seed=4), PALETTE) == to_svg(make(style, seed=4), PALETTE)
    assert to_svg(make(style, seed=4), PALETTE) != to_svg(make(style, seed=5), PALETTE)


@pytest.mark.parametrize("style", STYLE_NAMES)
def test_small_canvas_works(style):
    assert build_elements(make(style, width=320, height=180), PALETTE)


@pytest.mark.parametrize("style", FIELD_STYLES)
def test_density_adds_elements(style):
    low = len(build_elements(make(style, density=0.3), PALETTE))
    high = len(build_elements(make(style, density=0.9), PALETTE))
    assert high > low


@pytest.mark.parametrize("style", FIELD_STYLES)
def test_layouts_concentrate_where_the_field_is_strong(style):
    assert (
        mean(e.cy for e in build_elements(make(style, layout="vertical"), PALETTE))
        > H * 0.6
    )
    assert (
        mean(e.cx for e in build_elements(make(style, layout="horizontal"), PALETTE))
        > W * 0.6
    )
    diagonal = build_elements(make(style, layout="diagonal"), PALETTE)
    assert mean(e.cx for e in diagonal) > W * 0.55
    assert mean(e.cy for e in diagonal) > H * 0.55
    radial = build_elements(make(style, layout="radial"), PALETTE)
    assert any(e.cx < W * 0.25 for e in radial) and any(e.cx > W * 0.75 for e in radial)


@pytest.mark.skipif("arcs" not in STYLE_NAMES, reason="arcs not registered yet")
def test_arcs_mix_quarter_circles_and_circles():
    els = build_elements(make("arcs"), PALETTE)
    quarters = [e for e in els if "L" in e.d]
    circles = [e for e in els if "L" not in e.d]
    assert quarters and circles
    assert len(quarters) > len(circles)
    assert all("A" in e.d for e in quarters)  # arc command in the quarter paths


@pytest.mark.skipif("halftone" not in STYLE_NAMES, reason="halftone not registered yet")
def test_halftone_dots_shrink_towards_the_calm_zone():
    els = build_elements(make("halftone"), PALETTE)
    near = [e.area for e in els if calm_distance(e.cx / W, e.cy / H) < 1.5]
    far = [e.area for e in els if calm_distance(e.cx / W, e.cy / H) > 2.4]
    assert near and far
    assert mean(far) > 2 * mean(near)


def test_amber_elements_respect_the_area_cap():
    from wallgen.compose import AMBER_MAX_AREA_SHARE

    for style in STYLE_NAMES:
        ambers = [
            e
            for e in build_elements(make(style, accent=0.08), PALETTE)
            if e.color == AMBER
        ]
        assert all(e.area <= AMBER_MAX_AREA_SHARE * W * H for e in ambers), style


@pytest.mark.skipif("orbits" not in STYLE_NAMES, reason="orbits not registered yet")
class TestOrbits:
    def rings(self, **kw):
        import re

        out = []
        for e in build_elements(make("orbits", **kw), PALETTE):
            if e.kind == "stroke":
                m = re.search(r"a([\d.]+),([\d.]+) 0 1 0", e.d)
                out.append((float(m.group(1)), float(m.group(2)), e))
        return out

    def test_rings_enclose_the_calm_zone(self):
        from wallgen.field import CALM_RX, CALM_RY

        rings = self.rings()
        assert len(rings) >= 5
        for rx, ry, _ in rings:
            assert rx >= CALM_RX * W and ry >= CALM_RY * H

    def test_rings_are_thin_strokes_in_palette_colours(self):
        for _, _, e in self.rings():
            assert 0 < e.width <= 4
            assert e.color in PALETTE.allowed

    def test_dots_sit_inside_the_canvas(self):
        for e in build_elements(make("orbits"), PALETTE):
            if e.kind == "fill":
                assert 0 <= e.cx <= W and 0 <= e.cy <= H

    def test_density_changes_the_number_of_dots(self):
        def dots(density):
            return sum(
                e.kind == "fill"
                for e in build_elements(make("orbits", density=density), PALETTE)
            )

        assert dots(1.0) > dots(0.1)

    def test_layout_is_ignored(self):
        a = to_svg(make("orbits", layout="radial"), PALETTE)
        b = to_svg(make("orbits", layout="vertical"), PALETTE)
        assert a == b


@pytest.mark.skipif("blocks" not in STYLE_NAMES, reason="blocks not registered yet")
class TestBlocks:
    def boxes(self, **kw):
        els = build_elements(make("blocks", **kw), PALETTE)
        assert els
        assert all(e.box for e in els)
        return [e.box for e in els]

    def test_blocks_do_not_overlap(self):
        boxes = self.boxes()
        for i, (ax, ay, aw, ah) in enumerate(boxes):
            for bx, by, bw, bh in boxes[i + 1 :]:
                overlap_x = min(ax + aw, bx + bw) - max(ax, bx)
                overlap_y = min(ay + ah, by + bh) - max(ay, by)
                assert not (overlap_x > 0.5 and overlap_y > 0.5), (
                    (ax, ay, aw, ah),
                    (bx, by, bw, bh),
                )

    def test_blocks_keep_out_of_the_calm_zone(self):
        from wallgen.field import CALM_RX, CALM_RY

        for x, y, w, h in self.boxes():
            # nearest point of the box to the centre, in calm-zone units
            nx = max(0.0, abs((x + w / 2) - W / 2) - w / 2) / (CALM_RX * W)
            ny = max(0.0, abs((y + h / 2) - H / 2) - h / 2) / (CALM_RY * H)
            assert (nx**2 + ny**2) ** 0.5 >= 1.0, (x, y, w, h)

    def test_blocks_stay_inside_the_canvas(self):
        for x, y, w, h in self.boxes():
            assert x >= 0 and y >= 0 and x + w <= W + 0.5 and y + h <= H + 0.5

    def test_density_adds_blocks(self):
        assert len(self.boxes(density=1.0)) > len(self.boxes(density=0.2))

    def test_layout_is_ignored(self):
        a = to_svg(make("blocks", layout="radial"), PALETTE)
        b = to_svg(make("blocks", layout="horizontal"), PALETTE)
        assert a == b
