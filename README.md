# Lithography Simulator

![Circle printed on a wafer](docs/example_circle.png)

## Quick start

```bash
git clone https://github.com/clauudus/lithography_sim.git
cd lithography_sim
pip install -r requirements.txt

python -m litho_sim --pattern circle --size 20
```

Run `python -m litho_sim` with no arguments and it will ask you which pattern and size to print.

### Options

| Option | Description |
|---|---|
| `--pattern` | `circle`, `square` or `triangle` |
| `--size` | radius (circle), side length (square) or height (triangle), in pixels |
| `--wafer-size` | wafer width/height in pixels (default 100) |
| `--dxf FILE` | print a pattern from a CAD `.dxf` file instead |
| `--save FILE` | save the picture to a file |
| `--no-show` | don't open a plot window |

### Use it from Python

```python
from litho_sim import make_pattern

wafer = make_pattern("square", 30, wafer_size=100)   # 100x100 numpy array of 0s and 1s
```

## Features

- [x] Circle, square and triangle patterns on a configurable wafer grid
- [x] Size checks with clear error messages (shapes must fit on the wafer)
- [x] DXF import from CAD drawings (circles)
- [x] Command line interface
- [x] Automated tests (`pytest`)

## Roadmap

- [ ] **Aerial image:** blur the mask with the optics (wavelength and numerical aperture, resolution ≈ k₁·λ/NA)
- [ ] **Resist model:** threshold on the exposure dose to get the final printed pattern
- [ ] **Mirror losses:** dose lost through reflectivity and angle of incidence in the optical path
- [ ] More DXF entities (lines, polylines, rectangles)
- [ ] YAML config files so each user can define their own wafer and pattern
- [ ] Graphical interface

## How it works

The wafer is a 2D grid of pixels, where `0` is bare wafer and `1` is printed material. For now, patterns are drawn directly onto the grid and distances are in pixels, not nanometers. Realistic units come with the optics step on the roadmap.

In a real lithography system the final pattern depends mainly on:

1. **The mask** (the design to print),
2. **The optics**, which blur the mask because of diffraction, set by the wavelength and the numerical aperture,
3. **The resist**, which only reacts where the received dose passes a threshold.

The planned modules follow this chain. Other effects, such as radiation pressure on the mirrors, are physically interesting but far too small to change the printed pattern, so they are left as possible side experiments.

## Project structure

```
litho_sim/    simulator package (patterns, DXF import, CLI)
tests/        pytest test suite
docs/         example images
```

## Development

```bash
pip install -r requirements-dev.txt
pytest
```

## About

Learning project by Clàudia Pàmies (UAB). This repo comes from a personal-deleted repo
which was created three years ago and was, honestly, pretty bad. I'm having free time now so
I decided to redo the whole thing and hopefully improve its work as well by adding new functionalities and, maybe someday,
a graphic interface as well to make it as user-friendly a possible.

Feedback and suggestions are more than welcome, so feel free to open an issue. :)
