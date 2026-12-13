"""Terminal Noir palette loading. Every colour the generator draws comes from here."""

import json
import re
from dataclasses import dataclass
from importlib import resources

_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
_SURFACE_KEYS = ("raised", "elevated", "border", "outline")


class PaletteError(Exception):
    """The palette file cannot be read or is missing a colour."""


@dataclass(frozen=True)
class Palette:
    base: str
    accent: str
    steps: tuple[str, ...]

    @property
    def allowed(self) -> frozenset[str]:
        return frozenset(c.upper() for c in (self.base, self.accent, *self.steps))

    def is_allowed(self, color: str) -> bool:
        return color.upper() in self.allowed


def _color(value, where: str) -> str:
    if not isinstance(value, str) or not _HEX.match(value):
        raise PaletteError(f"palette: {where} is not a #RRGGBB colour")
    return value.upper()


def _read(path: str | None) -> dict:
    try:
        if path is None:
            text = (
                resources.files("wallgen")
                .joinpath("data/palette.json")
                .read_text(encoding="utf-8")
            )
        else:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        return json.loads(text)
    except OSError as exc:
        raise PaletteError(
            f"cannot read palette {path or '(bundled)'}: {exc.strerror or exc}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise PaletteError(
            f"palette {path or '(bundled)'} is not valid JSON: {exc.msg}"
        ) from exc


def load_palette(path: str | None = None) -> Palette:
    data = _read(path)
    try:
        dark = data["variants"]["dark"]
        surface = dark["surface"]
        base = _color(surface["base"], "surface.base")
        steps = tuple(_color(surface[k], f"surface.{k}") for k in _SURFACE_KEYS)
        accent = _color(dark["accent"]["primary"], "accent.primary")
    except (KeyError, TypeError) as exc:
        raise PaletteError(
            f"palette {path or '(bundled)'} is missing variants.dark colours: {exc}"
        ) from exc
    return Palette(base=base, accent=accent, steps=steps)
