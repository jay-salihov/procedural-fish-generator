# Geometry Module Review

**Last updated: 2026-06-01.** This revision follows two rounds of work on
2026-06-01: first reconciling the review with the now-decoupled architecture,
then implementing the short- and medium-term backlog it recommended. All file
references reflect the current source.

## Executive Summary

The `geometry/` package is a clean, dependency-free 2D primitives library with
no rendering coupling — rendering lives entirely in the application
(`fish_app/renderer.py`), which reads geometry data and calls pygame. The
package is installable (`pyproject.toml`, including a `dev` extra), linted with
`ruff`, and covered by a `pytest` suite (`tests/`) plus a headless
`smoke_test.py`.

As of this revision the previously flagged correctness bugs and polish items are
**fixed**, and the bulk of the medium-term feature backlog (richer `Vector2D`,
distance helpers, `BezierCurve` calculus, JSON serialization) is **implemented**.
The architecture is sound; what remains is optional feature growth.

## Resolved

### Fixed this round (were open issues)
- **`Ray2D.intersection_with_point`** now verifies the point actually lies on the
  ray (perpendicular distance ≈ 0 within `tol`) in addition to `t >= 0`, instead
  of accepting any point "ahead of" the origin (`ray2d.py`).
- **`Rectangle2D` transforms preserve type**: `translate` and `scale` now return a
  `Rectangle2D` (axis-aligned, negative-scale-safe); `rotate` is documented to
  return a `Polygon2D` since a rotated rectangle isn't axis-aligned
  (`rectangle2d.py`).
- **`BezierCurve` algorithm comment** corrected to "Bernstein polynomial form"
  (the implementation uses `math.comb`, not De Casteljau) (`bezier_curve2d.py`).
- **Defensive copy at construction**: `Polygon2D` and `BezierCurve` now copy their
  input vertices/points, so later external mutation can't bleed in.
- **`Polygon2D.check_self_intersection`** is now a `@staticmethod`.
- **`Circle2D.radius`** is float-normalized (`float(radius)`), matching `Ellipse2D`.

### Fixed in the prior round
- `Point2D.coordinates()` (was a `@classmethod` using `self`) → instance method.
- `ray2d.py` self/circular import → relative imports; stray module-level
  `Ray2D(...)` instantiation removed.
- Imports standardized to **relative** across the package.
- Rendering adapter delivered (`fish_app/renderer.py`); package made installable;
  smoke test added.
- Conveniences: flexible `Point2D` constructor (`((x,y))`, `(x,y)`, `(x=,y=)`);
  `Line2D.curveBezier(control_points)`.
- Prior-review inaccuracies corrected: `Rectangle2D.area()` and
  `Line2D.reverse_slope()` were never actually buggy.

### Medium-term features implemented this round
- **`Vector2D`**: `cross` (2D scalar), `angle`, `angle_between`, `perpendicular`,
  `project_onto`.
- **Distance helpers** (focused set): `Point2D.distance_to`; `Line2D.closest_point_to`
  and `segment_distance_to_point` (segment-aware, distinct from the infinite-line
  `distance_to_point`); `Polygon2D.distance_to_point`; `Circle2D.distance_to_point`.
- **`BezierCurve`**: `point_at(t)`, `arc_length`, `tangent_at(t)`, `normal_at(t)`,
  and `split(t)` (true De Casteljau).
- **JSON serialization**: every primitive has `to_dict()` / `from_dict()`;
  `geometry/serialization.py` adds a type-dispatching `from_dict`, plus `to_json`
  / `from_json`, all exported from `geometry/__init__.py`.

## Overall Architecture

```
geometry/
├── point2d.py        # Fundamental point class
├── vector2d.py       # Vector operations
├── line2d.py         # Line segments
├── ray2d.py          # Rays extending from a point
├── ellipse2d.py      # Ellipse shape
├── circle2d.py       # Circle (extends Ellipse2D)
├── polygon2d.py      # General polygons
├── rectangle2d.py    # Rectangle (extends Polygon2D)
├── bezier_curve2d.py # Bezier curves
└── serialization.py  # JSON (de)serialization helpers
```

### Strengths
1. **Clean class hierarchy** — `Circle2D` extends `Ellipse2D`, `Rectangle2D`
   extends `Polygon2D`.
2. **No rendering dependency** — pure standard library (`grep -rn pygame
   geometry/*.py` returns nothing).
3. **Immutable-by-default** — operations return new objects; inputs are copied at
   construction; each class has a `copy()`.
4. **Strong typing and thorough docstrings** (Args/Returns/Raises) throughout.
5. **Tooling** — uniform relative imports, `ruff`-clean, `pytest`-covered.

## Class-by-Class Analysis

### Point2D (`point2d.py`)
`coordinates`, `copy`, `reflect_around_x_axis`, `reflect_around_y_axis`, `offset`,
`distance_to`, `to_dict`/`from_dict`. Flexible constructor (three forms).

### Vector2D (`vector2d.py`)
`copy`, `magnitude`, `normalize`, `add`, `subtract`, `scale`, `dot`, `cross`,
`angle`, `angle_between`, `perpendicular`, `project_onto`, `to_dict`/`from_dict`.

### Line2D (`line2d.py`)
`copy`, `length`, `midpoint`, `slope`, `distance_to_point` (infinite line),
`closest_point_to` / `segment_distance_to_point` (segment-aware), `intersection`,
`mirror_around_axis`, `subdivide`, `offset`, `reverse_slope`, `curveBezier`,
`to_dict`/`from_dict`. Alternate point/slope/length constructor.

### Ray2D (`ray2d.py`)
`copy`, `translate`, `scale`, `point_at`, `intersection_with_point` (now correct),
`intersection_with_ray`, `to_dict`/`from_dict`.

### Ellipse2D / Circle2D (`ellipse2d.py`, `circle2d.py`)
Ellipse: `copy`, `area`, `circumference` (Ramanujan approx), `contains_point`,
`resize`, `translate`, `scale`, `get_bounding_box`, `to_dict`/`from_dict`. Circle
adds `diameter`, exact `circumference`, `distance_to_point`, and overrides
`resize`/`scale`/`translate`. `radius` is float-normalized.
- *Missing:* tangent/normal lines, point-at-angle.

### Polygon2D / Rectangle2D (`polygon2d.py`, `rectangle2d.py`)
Polygon: `copy`, `area` (Shoelace), `perimeter`, `contains_point`, `get_edges`,
`distance_to_point`, `check_self_intersection` (static), `translate`, `scale`,
`rotate`, `to_dict`/`from_dict`. Rectangle adds the side/`get_edges`/`split_*`/
`subdivide`/`contains_rectangle`/`intersects_rectangle` helpers, overrides
`area`/`perimeter`, and overrides `translate`/`scale` (type-preserving) plus
`rotate` (documented to return `Polygon2D`).
- *Missing:* centroid accessor, convex hull.

### BezierCurve (`bezier_curve2d.py`)
`copy`, `get_points`, `get_lines`, `intersections_with_line`, `point_at`,
`arc_length`, `tangent_at`, `normal_at`, `split`, `to_dict`/`from_dict`.

## Remaining Recommendations

### Medium term (still open)
- **SVG export** (JSON round-trip is done) — pairs with the render adapter and
  makes geometry inspectable outside the app.
- **Broaden distance helpers** beyond the current focused set: line↔line,
  segment↔segment, point↔ray, circle↔circle, and an ellipse point-distance.
- **`Polygon2D`**: centroid accessor and convex hull.
- **`Ellipse2D`**: tangent/normal lines and point-at-angle.

### Long term
- 3D extensions with a compatible 2D interface.
- Computational-geometry algorithms (convex hull, Delaunay, Voronoi).
- Numerical robustness: consistent tolerances and exact predicates for critical
  operations.

## Conclusion

The module has moved from "sound but with a known bug/polish list" to "fixed,
tested, and feature-rounded." The decoupling is complete and proven, the six
previously flagged issues are resolved, and the medium-term backlog is largely
delivered with `pytest` coverage and `ruff` linting in place. What remains is
discretionary feature growth (SVG, a fuller distance matrix, comp-geo), not
correctness or architectural work.
