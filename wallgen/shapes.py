"""Drawing primitives shared by every style."""

from dataclasses import dataclass


@dataclass
class Element:
    """One drawable shape. `weight` is the field value where it sits (0..1)."""

    d: str
    color: str
    weight: float
    cx: float
    cy: float
    area: float
    kind: str = "fill"  # "fill" or "stroke"
    width: float = 0.0  # stroke width, for kind == "stroke"
    dash: str = ""  # stroke-dasharray, for kind == "stroke"
    accentable: bool = (
        True  # the amber accent may land here (not on a cube side or a ring)
    )
    box: tuple[float, float, float, float] | None = (
        None  # x, y, width, height, for box shapes
    )


def num(x: float) -> str:
    text = f"{x:.1f}"
    return text[:-2] if text.endswith(".0") else text


def triangle(x: float, y: float, size: float, orientation: int) -> str:
    """A right triangle that fills half of the square at (x, y); four orientations."""
    a, b, c, d = (x, y), (x + size, y), (x + size, y + size), (x, y + size)
    pts = [(a, b, c), (b, c, d), (c, d, a), (d, a, b)][orientation % 4]
    first, *rest = pts
    return (
        f"M{num(first[0])},{num(first[1])}"
        + "".join(f"L{num(px)},{num(py)}" for px, py in rest)
        + "Z"
    )


def circle(cx: float, cy: float, r: float) -> str:
    """A full circle as two arcs, so it merges into one path with its neighbours."""
    return (
        f"M{num(cx - r)},{num(cy)}"
        f"a{num(r)},{num(r)} 0 1 0 {num(2 * r)},0"
        f"a{num(r)},{num(r)} 0 1 0 {num(-2 * r)},0Z"
    )


def quarter(x: float, y: float, r: float, orientation: int) -> str:
    """A quarter circle of radius r whose corner sits on a corner of the square at (x, y)."""
    return [
        f"M{num(x)},{num(y)}L{num(x + r)},{num(y)}A{num(r)},{num(r)} 0 0 1 {num(x)},{num(y + r)}Z",
        f"M{num(x + r)},{num(y)}L{num(x)},{num(y)}A{num(r)},{num(r)} 0 0 0 {num(x + r)},{num(y + r)}Z",
        f"M{num(x + r)},{num(y + r)}L{num(x + r)},{num(y)}A{num(r)},{num(r)} 0 0 0 {num(x)},{num(y + r)}Z",
        f"M{num(x)},{num(y + r)}L{num(x)},{num(y)}A{num(r)},{num(r)} 0 0 1 {num(x + r)},{num(y + r)}Z",
    ][orientation % 4]


def ellipse(cx: float, cy: float, rx: float, ry: float) -> str:
    """A full ellipse as two arcs."""
    return (
        f"M{num(cx - rx)},{num(cy)}"
        f"a{num(rx)},{num(ry)} 0 1 0 {num(2 * rx)},0"
        f"a{num(rx)},{num(ry)} 0 1 0 {num(-2 * rx)},0Z"
    )


def rect(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rectangle with rounded corners of radius r."""
    r = min(r, w / 2, h / 2)
    return (
        f"M{num(x + r)},{num(y)}H{num(x + w - r)}A{num(r)},{num(r)} 0 0 1 {num(x + w)},{num(y + r)}"
        f"V{num(y + h - r)}A{num(r)},{num(r)} 0 0 1 {num(x + w - r)},{num(y + h)}"
        f"H{num(x + r)}A{num(r)},{num(r)} 0 0 1 {num(x)},{num(y + h - r)}"
        f"V{num(y + r)}A{num(r)},{num(r)} 0 0 1 {num(x + r)},{num(y)}Z"
    )
