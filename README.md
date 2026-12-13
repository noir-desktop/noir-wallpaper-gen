# noir-wallpaper-gen

Reproducible geometric wallpapers in the Terminal Noir palette, from one command.

![A triangle-grid wallpaper in near-black greys with a few amber triangles and an empty centre](gallery/tri.svg)

## Why

A desktop that has its own palette looks broken the moment a wallpaper ignores it. The generators I found are interactive web editors that export a PNG (for example [dux-wallpaper-creator](https://github.com/duxlabs-dev/dux-wallpaper-creator), which has no command line and no seed) or scripts that pick random colours. Neither can be run from a script, repeated, or told to keep the centre empty for a login clock and password field.

`noir-wallpaper-gen` takes a seed and a few options, draws only in the Terminal Noir palette, and always leaves a calm zone in the middle of the screen.

## Features

- The same seed and options give the same SVG, byte for byte.
- Nine styles and four layouts, picked at random from the seed when you do not choose.
- Only palette colours. Amber, the accent, never goes above 8% of the elements.
- An empty ellipse in the centre keeps the clock and the password field of a login screen readable.
- Full HD by default, with `QHD`, `4K` and `UWQHD` aliases for `--size`.
- No dependencies at run time. PNG export needs ImageMagick.

## Install

You need Python 3.12 or newer. ImageMagick (`magick`) is only needed for `--png`.

```sh
git clone <repository-url> noir-wallpaper-gen
cd noir-wallpaper-gen
python3 -m wallgen --seed 1 --out wallpaper.svg
```

The command prints `style: ..., layout: ...` on stderr and writes `wallpaper.svg`.

## Usage

The smallest run draws a random style and layout at Full HD and prints the SVG on stdout:

```sh
python3 -m wallgen
```

The seed is printed on stderr, so you can repeat a result you liked:

```sh
python3 -m wallgen --seed 1 --style halftone --accent 0.02 --png wallpaper.png
python3 -m wallgen --seed 1 --size 4K --style waves --out wallpaper.svg
python3 -m wallgen --seed 7 --dry-run
```

| Option | Values | Default | What it does |
|---|---|---|---|
| `--seed` | integer | random | Repeats a result |
| `--size` | `WIDTHxHEIGHT` or an alias | `FHD` | Image size in pixels |
| `--style` | `random` or a style below | `random` | Visual family |
| `--layout` | `random`, `radial`, `vertical`, `diagonal`, `horizontal` | `random` | Where the elements gather |
| `--density` | 0 to 1 | `0.8` | How full the canvas is |
| `--accent` | 0 to 0.08 | `0.04` | Share of amber elements |
| `-o`, `--out` | file | stdout | Write the SVG to a file |
| `--png` | file | none | Also write a PNG with ImageMagick. Alone, it keeps the SVG off stdout |
| `-f`, `--force` | | off | Overwrite existing output files |
| `-n`, `--dry-run` | | off | Show what would be written and write nothing |
| `--palette` | `palette.json` | bundled | Use another palette file |

Size aliases are not case sensitive: `FHD` is 1920x1080, `QHD` is 2560x1440, `4K` is 3840x2160 and `UWQHD` is 3440x1440.

### Styles

| Style | What it draws | `--layout` |
|---|---|---|
| `tri` | A grid of right triangles, each cell filled by probability | applies |
| `arcs` | Bauhaus tiles of quarter circles and circles | applies |
| `halftone` | Dots whose size follows the field and fades out at the calm zone | applies |
| `cubes` | Isometric cubes with three tones of face | applies |
| `hatch` | Dashed diagonal hairlines | applies |
| `honeycomb` | Hexagons, some filled and some outlined | applies |
| `orbits` | Concentric elliptical rings with a few dots | ignored |
| `blocks` | A canvas split into rectangles, some of them filled | ignored |
| `waves` | Parallel wavy lines that stop at the calm zone | ignored |

`halftone` and `hatch` have many elements, so the default 4% of amber is heavy. Try `--accent 0.02` for `halftone` and `--accent 0.01` for `hatch`. The [`gallery/`](gallery/) folder has every style with `--seed 1`.

## How it works

Each style asks a density field where on the canvas an element is likely to appear. The field has a layout (radial, vertical, diagonal or horizontal) and a calm zone: an ellipse of 19% of the width by 36% of the height around the centre where nothing is drawn. Colours come from the palette (`surface.base` for the background, four grey steps, and the amber accent). The amber share is an exact fraction of the elements that can take it, picked only far from the calm zone.

## Development

```sh
uv run --no-project --with pytest pytest
```

The suite covers the palette, the command line (help, usage errors, no colour without a terminal, `--force`, `--dry-run`), the density fields, the calm zone, the amber share, determinism, every style, and PNG export with a fake `magick`.

## Status

Pre-1.0. The styles and defaults can still change.

## Security

Nothing here uses the network and nothing listens on a port. The program:

- reads the palette file you pass with `--palette` (parsed as JSON), or its bundled copy;
- writes only the files you name with `--out` and `--png`, through a temporary file in the same folder, and refuses to replace an existing file without `--force`;
- runs `magick` from your `PATH` for `--png`, without a shell, with the SVG on stdin and a 120 second timeout.

It stores no secrets and sends no telemetry.

## Contributing

Issues and pull requests are welcome. Run the tests before you open one.

## Acknowledgements

- [dux-wallpaper-creator](https://github.com/duxlabs-dev/dux-wallpaper-creator) started the idea.
- The `tri` style follows [generative-geometry](https://github.com/jtebert/generative-geometry) by jtebert.

## License

MIT, copyright Fernando Moreira. See [LICENSE](LICENSE).
