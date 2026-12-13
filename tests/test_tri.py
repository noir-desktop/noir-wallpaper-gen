import re

import pytest

from wallgen.compose import build_elements, to_svg
from wallgen.field import calm_distance
from wallgen.palette import load_palette
from wallgen.params import MAX_ACCENT, Params

PALETTE = load_palette()
AMBER = PALETTE.accent


def make(**kw):
    base = dict(
        width=3440,
        height=1440,
        seed=1,
        style="tri",
        layout="radial",
        density=0.8,
        accent=0.04,
    )
    base.update(kw)
    return Params(**base)


def amber_count(elements):
    return sum(1 for e in elements if e.color == AMBER)


def test_no_element_centre_is_inside_the_calm_zone():
    for layout in ("radial", "vertical", "diagonal", "horizontal"):
        els = build_elements(make(layout=layout), PALETTE)
        assert els
        for e in els:
            assert calm_distance(e.cx / 3440, e.cy / 1440) >= 1.0, (layout, e.cx, e.cy)


def test_every_colour_is_in_the_palette():
    els = build_elements(make(), PALETTE)
    assert {e.color for e in els} <= PALETTE.allowed


def test_amber_share_matches_the_accent():
    els = build_elements(make(accent=0.05), PALETTE)
    assert amber_count(els) == round(0.05 * len(els))


def test_zero_accent_has_no_amber():
    els = build_elements(make(accent=0.0), PALETTE)
    assert amber_count(els) == 0


def test_amber_is_never_above_the_cap():
    els = build_elements(make(accent=MAX_ACCENT), PALETTE)
    assert amber_count(els) <= MAX_ACCENT * len(els) + 1


def test_accent_above_the_cap_is_rejected():
    with pytest.raises(ValueError):
        make(accent=MAX_ACCENT + 0.01)


@pytest.mark.parametrize("bad", [-0.1, 1.1])
def test_density_out_of_range_is_rejected(bad):
    with pytest.raises(ValueError):
        make(density=bad)


def test_unknown_style_and_layout_are_rejected():
    with pytest.raises(ValueError):
        make(style="nope")
    with pytest.raises(ValueError):
        make(layout="nope")


def test_density_adds_elements():
    low = len(build_elements(make(density=0.3), PALETTE))
    high = len(build_elements(make(density=0.9), PALETTE))
    assert high > low


def test_amber_only_far_from_the_calm_zone():
    els = build_elements(make(accent=0.08), PALETTE)
    ambers = [e for e in els if e.color == AMBER]
    assert ambers
    assert all(calm_distance(e.cx / 3440, e.cy / 1440) > 1.3 for e in ambers)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def test_vertical_layout_concentrates_at_the_bottom():
    els = build_elements(make(layout="vertical"), PALETTE)
    assert mean(e.cy for e in els) > 1440 * 0.6


def test_horizontal_layout_concentrates_on_the_right():
    els = build_elements(make(layout="horizontal"), PALETTE)
    assert mean(e.cx for e in els) > 3440 * 0.6


def test_diagonal_layout_concentrates_at_the_bottom_right():
    els = build_elements(make(layout="diagonal"), PALETTE)
    assert mean(e.cx for e in els) > 3440 * 0.55
    assert mean(e.cy for e in els) > 1440 * 0.55


def test_radial_layout_keeps_elements_on_both_sides():
    els = build_elements(make(layout="radial"), PALETTE)
    assert any(e.cx < 3440 * 0.25 for e in els)
    assert any(e.cx > 3440 * 0.75 for e in els)


def test_triangles_are_closed_three_point_paths():
    els = build_elements(make(), PALETTE)
    for e in els[:50]:
        assert e.d.startswith("M") and e.d.endswith("Z")
        assert e.d.count("L") == 2


def test_same_params_same_svg_and_other_seed_differs():
    a = to_svg(make(seed=5), PALETTE)
    b = to_svg(make(seed=5), PALETTE)
    c = to_svg(make(seed=6), PALETTE)
    assert a == b
    assert a != c


def test_svg_uses_only_palette_fills():
    svg = to_svg(make(), PALETTE)
    fills = set(re.findall(r'fill="(#[0-9A-Fa-f]{6})"', svg))
    assert fills <= PALETTE.allowed
    assert svg.startswith("<svg")
    assert "<path" in svg


def test_small_sizes_still_work():
    els = build_elements(make(width=320, height=180), PALETTE)
    assert els
