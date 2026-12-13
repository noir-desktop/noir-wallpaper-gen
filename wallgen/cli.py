"""Command line entry point for noir-wallgen."""

import argparse
import os
import re
import secrets
import sys
import tempfile

from wallgen import __version__
from wallgen.compose import to_svg
from wallgen.export import ExportError, svg_to_png
from wallgen.field import LAYOUTS
from wallgen.palette import PaletteError, load_palette
from wallgen.params import (
    MAX_ACCENT,
    MAX_SIDE,
    MIN_SIDE,
    RANDOM,
    STYLE_NAMES,
    Params,
    resolve_choice,
)

_SIZE = re.compile(r"^(\d+)x(\d+)$")

SIZE_ALIASES = {
    "fhd": (1920, 1080),
    "qhd": (2560, 1440),
    "4k": (3840, 2160),
    "uwqhd": (3440, 1440),
}
DEFAULT_SIZE = "fhd"


class _Parser(argparse.ArgumentParser):
    """argparse with a capitalised `Usage:` line, as the CLI guidelines ask."""

    def format_usage(self) -> str:
        return super().format_usage().replace("usage:", "Usage:", 1)

    def format_help(self) -> str:
        return super().format_help().replace("usage:", "Usage:", 1)


def parse_size(text: str) -> tuple[int, int]:
    name = text.strip().lower()
    if name in SIZE_ALIASES:
        return SIZE_ALIASES[name]
    m = _SIZE.match(name)
    if not m:
        aliases = ", ".join(n.upper() for n in SIZE_ALIASES)
        raise argparse.ArgumentTypeError(
            f"invalid size '{text}': expected WIDTHxHEIGHT (for example 3440x1440) or one of {aliases}"
        )
    w, h = int(m.group(1)), int(m.group(2))
    if not (MIN_SIDE <= w <= MAX_SIDE and MIN_SIDE <= h <= MAX_SIDE):
        raise argparse.ArgumentTypeError(
            f"invalid size '{text}': each side must be {MIN_SIDE} to {MAX_SIDE}"
        )
    return w, h


def _ranged_float(name: str, low: float, high: float):
    def parse(text: str) -> float:
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(
                f"invalid {name} '{text}': not a number"
            ) from None
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(
                f"invalid {name} '{text}': use {low:g} to {high:g}"
            )
        return value

    return parse


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(
        prog="noir-wallgen",
        description="Generate a deterministic geometric wallpaper (SVG) in the Terminal Noir palette.",
        epilog="example: noir-wallgen --seed 1 --style tri --layout radial --out wallpaper.svg",
    )
    p.add_argument(
        "--seed",
        type=int,
        help="random seed; the same seed and options give the same SVG",
    )
    p.add_argument(
        "--size",
        type=parse_size,
        default=parse_size(DEFAULT_SIZE),
        metavar="SIZE",
        help="WIDTHxHEIGHT or an alias: FHD 1920x1080, QHD 2560x1440, 4K 3840x2160, "
        "UWQHD 3440x1440 (default: FHD)",
    )
    p.add_argument(
        "--style",
        choices=(*STYLE_NAMES, RANDOM),
        default=RANDOM,
        help="visual family (default: random, picked from the seed)",
    )
    p.add_argument(
        "--layout",
        choices=(*sorted(LAYOUTS), RANDOM),
        default=RANDOM,
        help="where elements gather (default: random, picked from the seed)",
    )
    p.add_argument(
        "--density",
        type=_ranged_float("density", 0.0, 1.0),
        default=0.8,
        metavar="0-1",
        help="how full the canvas is (default: 0.8)",
    )
    p.add_argument(
        "--accent",
        type=_ranged_float("accent", 0.0, MAX_ACCENT),
        default=0.04,
        metavar=f"0-{MAX_ACCENT:g}",
        help="share of amber elements (default: 0.04)",
    )
    p.add_argument(
        "-o", "--out", metavar="FILE", help="write the SVG to FILE instead of stdout"
    )
    p.add_argument(
        "-f", "--force", action="store_true", help="overwrite FILE when it exists"
    )
    p.add_argument(
        "--png",
        metavar="FILE",
        help="also write a PNG to FILE (needs ImageMagick); with --png alone the SVG is not printed",
    )
    p.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="show what would be written and write nothing",
    )
    p.add_argument(
        "--palette",
        metavar="FILE",
        help="palette.json to use instead of the bundled Terminal Noir",
    )
    p.add_argument(
        "-V", "--version", action="version", version=f"noir-wallgen {__version__}"
    )
    return p


def _write_atomic(path: str, data: str) -> None:
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".noir-wallgen-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(data)
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(
            tmp, 0o666 & ~mask
        )  # mkstemp creates 0600; a wallpaper follows the umask
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _refuse_existing(path: str | None, force: bool) -> bool:
    if path and os.path.exists(path) and not force:
        print(
            f"error: {path} already exists; use --force to overwrite it",
            file=sys.stderr,
        )
        return True
    return False


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    svg_file = args.out if args.out not in (None, "-") else None
    to_stdout = svg_file is None and args.png is None
    if _refuse_existing(svg_file, args.force) or _refuse_existing(args.png, args.force):
        return 2

    try:
        palette = load_palette(args.palette)
    except PaletteError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    seed = args.seed
    if seed is None:
        seed = secrets.randbelow(2**31)
        print(f"seed: {seed}", file=sys.stderr)

    width, height = args.size
    style = resolve_choice(args.style, STYLE_NAMES, seed, "style")
    layout = resolve_choice(args.layout, tuple(sorted(LAYOUTS)), seed, "layout")
    if RANDOM in (args.style, args.layout):
        print(f"style: {style}, layout: {layout}", file=sys.stderr)
    params = Params(
        width=width,
        height=height,
        seed=seed,
        style=style,
        layout=layout,
        density=args.density,
        accent=args.accent,
    )

    if args.dry_run:
        print(
            f"would draw {width}x{height}, style {style}, layout {layout}, seed {seed}"
        )
        if svg_file:
            print(f"would write SVG to {svg_file}")
        if to_stdout:
            print("would write SVG to stdout")
        if args.png:
            print(f"would write PNG to {args.png} with magick")
        return 0

    svg = to_svg(params, palette)
    try:
        if svg_file:
            _write_atomic(svg_file, svg)
        elif to_stdout:
            sys.stdout.write(svg)
        if args.png:
            svg_to_png(svg, args.png)
    except ExportError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: cannot write the output: {exc.strerror or exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
