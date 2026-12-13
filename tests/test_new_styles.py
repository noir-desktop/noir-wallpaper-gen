"""cubes, hatch, honeycomb and waves: what is specific to each family."""

import re

import pytest

from wallgen.compose import build_elements, to_svg
from wallgen.field import calm_distance
from wallgen.palette import load_palette
from wallgen.params import STYLE_NAMES, Params

PALETTE = load_palette()
AMBER = PALETTE.accent
RAISED, ELEV, BORDER, OUTLINE = PALETTE.steps
W, H = 1920, 1080


def make(style, **kw):
    base = dict(
        width=W,
        height=H,
        seed=2,
        style=style,
        layout="radial",
        density=0.8,
        accent=0.04,
    )
    base.update(kw)
    return Params(**base)


def els(style, **kw):
    return build_elements(make(style, **kw), PALETTE)


def test_the_four_new_styles_are_registered():
    assert {"cubes", "hatch", "honeycomb", "waves"} <= set(STYLE_NAMES)


class TestCubes:
    def test_each_cube_has_one_accentable_top_and_two_side_faces(self):
        e = els("cubes", accent=0.0)
        tops = [x for x in e if x.accentable]
        sides = [x for x in e if not x.accentable]
        assert tops and len(sides) == 2 * len(tops)

    def test_faces_are_four_point_polygons(self):
        for x in els("cubes")[:60]:
            assert x.d.startswith("M") and x.d.endswith("Z") and x.d.count("L") == 3

    def test_face_tones_give_volume(self):
        e = els("cubes", accent=0.0)
        assert {x.color for x in e if not x.accentable} == {ELEV, RAISED}
        assert {x.color for x in e if x.accentable} <= {BORDER, OUTLINE}

    def test_amber_only_on_tops(self):
        e = els("cubes", accent=0.08)
        assert any(x.color == AMBER for x in e)
        assert all(x.accentable for x in e if x.color == AMBER)
        assert all(x.color != AMBER for x in e if not x.accentable)


class TestHatch:
    def segments(self, **kw):
        out = []
        for x in els("hatch", **kw):
            m = re.fullmatch(r"M([\d.]+),([\d.]+)L([\d.]+),([\d.]+)", x.d)
            assert m, x.d
            out.append(tuple(map(float, m.groups())))
        return out

    def test_all_elements_are_thin_strokes(self):
        e = els("hatch")
        assert e and all(x.kind == "stroke" and x.width >= 1 for x in e)

    def test_segments_run_at_45_degrees_up_to_the_right(self):
        for x1, y1, x2, y2 in self.segments():
            assert x2 > x1
            assert (x2 - x1) == pytest.approx(y1 - y2, abs=0.2)


class TestHoneycomb:
    def test_filled_and_outlined_cells_both_appear(self):
        e = els("honeycomb")
        filled = [x for x in e if x.kind == "fill"]
        outlined = [x for x in e if x.kind == "stroke"]
        assert filled and outlined
        assert all(x.accentable for x in filled)
        assert not any(x.accentable for x in outlined)

    def test_cells_are_hexagons(self):
        for x in els("honeycomb")[:60]:
            assert x.d.count("L") == 5 and x.d.endswith("Z")


class TestWaves:
    def points(self, d):
        return [tuple(map(float, m)) for m in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]

    def test_lines_are_strokes_and_stay_out_of_the_calm_zone(self):
        e = els("waves")
        assert len(e) >= 10 and all(x.kind == "stroke" for x in e)
        for x in e:
            for px, py in self.points(x.d):
                assert calm_distance(px / W, py / H) >= 1.15, (px, py)

    def test_amber_lines_are_thicker(self):
        e = els("waves", accent=0.08)
        amber = [x for x in e if x.color == AMBER]
        other = [x for x in e if x.color != AMBER]
        assert amber
        assert min(x.width for x in amber) > max(x.width for x in other)

    def test_density_changes_the_number_of_lines(self):
        assert len(els("waves", density=1.0)) > len(els("waves", density=0.1))

    def test_layout_is_ignored(self):
        a = to_svg(make("waves", layout="radial"), PALETTE)
        b = to_svg(make("waves", layout="vertical"), PALETTE)
        assert a == b


@pytest.mark.parametrize("style", ["cubes", "hatch", "honeycomb"])
def test_layout_changes_the_picture(style):
    a = to_svg(make(style, layout="radial"), PALETTE)
    b = to_svg(make(style, layout="vertical"), PALETTE)
    assert a != b
