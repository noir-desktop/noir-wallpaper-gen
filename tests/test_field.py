import pytest

from wallgen.field import LAYOUTS, calm_distance, calm_factor, layout_field


def test_layout_names():
    assert set(LAYOUTS) == {"radial", "vertical", "diagonal", "horizontal"}


def test_unknown_layout_raises():
    with pytest.raises(ValueError):
        layout_field("spiral")


def test_calm_factor_is_zero_inside_and_one_far_away():
    assert calm_factor(0.5, 0.5) == 0.0
    assert calm_factor(0.0, 0.0) == 1.0
    assert calm_factor(0.5, 0.5 + 0.36 * 0.99) == 0.0  # just inside the ellipse edge
    assert 0.0 < calm_factor(0.5 + 0.19 * 1.3, 0.5) < 1.0  # feathered band


def test_calm_distance_is_one_on_the_ellipse():
    assert calm_distance(0.5 + 0.19, 0.5) == pytest.approx(1.0)
    assert calm_distance(0.5, 0.5 + 0.36) == pytest.approx(1.0)


def test_radial_grows_from_the_centre_to_the_corners():
    f = layout_field("radial")
    assert f(0.5, 0.5) < f(0.8, 0.5) < f(1.0, 1.0)
    assert f(0.0, 0.0) == pytest.approx(1.0)


def test_vertical_grows_downwards():
    f = layout_field("vertical")
    assert f(0.5, 0.1) < f(0.5, 0.5) < f(0.5, 0.95)


def test_diagonal_grows_towards_the_bottom_right():
    f = layout_field("diagonal")
    assert f(0.1, 0.1) < f(0.5, 0.5) < f(0.95, 0.95)


def test_horizontal_grows_to_the_right():
    f = layout_field("horizontal")
    assert f(0.1, 0.5) < f(0.5, 0.5) < f(0.95, 0.5)


@pytest.mark.parametrize("name", sorted(LAYOUTS))
def test_field_stays_between_zero_and_one(name):
    f = layout_field(name)
    for u in (0.0, 0.25, 0.5, 0.75, 1.0):
        for v in (0.0, 0.25, 0.5, 0.75, 1.0):
            assert 0.0 <= f(u, v) <= 1.0
