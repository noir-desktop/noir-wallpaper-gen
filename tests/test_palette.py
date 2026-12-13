import json

import pytest

from wallgen.palette import Palette, PaletteError, load_palette


def test_default_palette_is_terminal_noir_dark():
    p = load_palette()
    assert p.base == "#0B0B0C"
    assert p.accent == "#F5A623"
    assert p.steps == ("#121214", "#18181B", "#222226", "#64646B")


def test_allowed_colors_are_exactly_the_palette():
    p = load_palette()
    assert p.is_allowed("#f5a623")
    assert p.is_allowed("#0B0B0C")
    assert not p.is_allowed("#123456")


def test_custom_palette_file(tmp_path):
    custom = {
        "variants": {
            "dark": {
                "surface": {
                    "base": "#000000",
                    "raised": "#111111",
                    "elevated": "#222222",
                    "border": "#333333",
                    "outline": "#444444",
                },
                "accent": {"primary": "#FF0000"},
            }
        }
    }
    f = tmp_path / "p.json"
    f.write_text(json.dumps(custom))
    p = load_palette(str(f))
    assert p.base == "#000000"
    assert p.accent == "#FF0000"
    assert p.steps == ("#111111", "#222222", "#333333", "#444444")


def test_invalid_palette_file_raises(tmp_path):
    f = tmp_path / "bad.json"
    f.write_text("{not json")
    with pytest.raises(PaletteError):
        load_palette(str(f))


def test_palette_missing_keys_raises(tmp_path):
    f = tmp_path / "bad.json"
    f.write_text(json.dumps({"variants": {"dark": {"surface": {}}}}))
    with pytest.raises(PaletteError):
        load_palette(str(f))


def test_palette_is_frozen():
    p = load_palette()
    assert isinstance(p, Palette)
    with pytest.raises(AttributeError):
        p.base = "#FFFFFF"
