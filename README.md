# Procedural Fish Generator

Generate realistic 2D fish geometry from real fish anatomy, with a live
[pygame](https://www.pygame.org/) UI. Move sliders and switch options to
reshape the fish in real time, or load a preset archetype and fine-tune from
there.

## Features

- **Parametric anatomy** — a spine-based model where dorsal and ventral body
  profiles are Bezier curves through anatomical landmarks (snout, head, max-depth
  apex, caudal peduncle). Every fin attaches at a point sampled from those
  profiles, so all parts stay coherent as you adjust parameters:
  - body forms from elongated (eel) to deep/laterally-compressed (angelfish)
  - 6 caudal (tail) fin types: forked, lunate, emarginate, truncate, rounded, pointed
  - dorsal (single or double), anal, pectoral, and pelvic fins in multiple shapes
    (spiny-triangular, soft-rounded, falcate, long-low)
  - fin rays, eye with pupil and highlight, operculum (gill cover), lateral line,
    and terminal/superior/inferior mouths
- **Preset archetypes** — Perch, Tuna, Angelfish, and Eel, each setting every
  parameter at once
- **Live controls** — ~25 sliders and option selectors grouped by anatomy
  section, plus a Randomize button; the fish rebuilds instantly on any change

## Project layout

- **`geometry/`** — a standalone, rendering-agnostic 2D geometry library
  (`Point2D`, `Vector2D`, `Line2D`, `Ray2D`, `Circle2D`, `Ellipse2D`,
  `Polygon2D`, `Rectangle2D`, `BezierCurve`, `Path2D`). Pure math, no pygame
  dependency, immutable-by-default primitives. Installable via `pyproject.toml`.
- **`fish_app/`** — the pygame application:
  - `fish_model.py` — the anatomy model (`build_fish`), no pygame import
  - `fish_params.py` / `presets.py` — parameters and preset archetypes
  - `renderer.py` — the only module that turns geometry into pixels
  - `ui.py` / `main.py` — widgets and the live app loop
  - `dump_previews.py` — headless PNG export of every preset and tail type

## Setup

Requires Python 3.10+ (developed on 3.14).

```bash
python -m venv .venv
source .venv/bin/activate          # or: .venv/bin/python ... directly
pip install -e .                   # installs the geometry package
pip install -r requirements.txt    # installs pygame for the app
```

## Running

```bash
python fish_app/main.py
```

Generate preview images without opening a window:

```bash
SDL_VIDEODRIVER=dummy python fish_app/dump_previews.py previews
```

## Testing

```bash
pytest tests/          # geometry primitives + fish-model invariants
python smoke_test.py   # headless import/render smoke test (SDL dummy driver)
```
