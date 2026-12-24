# Styles and how they work

The nine styles, which ones follow `--layout`, and how the density field and the calm zone place elements.

## Styles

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

`halftone` and `hatch` have many elements, so the default 4% of amber is heavy. Try `--accent 0.02` for `halftone` and `--accent 0.01` for `hatch`. The [`gallery/`](../gallery/) folder has every style with `--seed 1`.

## How it works

Each style asks a density field where on the canvas an element is likely to appear. The field has a layout (radial, vertical, diagonal or horizontal) and a calm zone: an ellipse of 19% of the width by 36% of the height around the centre where nothing is drawn. Colours come from the palette (`surface.base` for the background, four grey steps, and the amber accent). The amber share is an exact fraction of the elements that can take it, picked only far from the calm zone.
