"""Invariant tests for the fish anatomy model (no pygame required).

Built with origin (0, 0) and length 1, all geometry is in fish-space units:
x in [0, 1 + caudal_length], y centered on the axis (dorsal negative).
"""

import dataclasses

import pytest

from geometry import Polygon2D

from fish_params import FishParams, CAUDAL_TYPES, FIN_SHAPES, MOUTH_TYPES
from presets import PRESETS
from fish_model import build_fish, layout_fish


def build(params: FishParams):
    return build_fish(params, origin=(0.0, 0.0), length_px=1.0)


def all_param_variants():
    """Every preset, caudal type, fin shape, and mouth type."""
    variants = []
    for name, preset in PRESETS.items():
        p = FishParams()
        p.apply(preset)
        variants.append((f"preset:{name}", p))
    for caudal in CAUDAL_TYPES:
        p = FishParams()
        p.caudal_type = caudal
        variants.append((f"caudal:{caudal}", p))
    for shape in FIN_SHAPES:
        p = FishParams()
        p.d1_shape = shape
        p.anal_shape = shape
        variants.append((f"shape:{shape}", p))
    for mouth in MOUTH_TYPES:
        p = FishParams()
        p.mouth_type = mouth
        variants.append((f"mouth:{mouth}", p))
    return variants


def closed_polygon(path):
    return Polygon2D(path.get_points(), allow_self_intersection=True)


@pytest.mark.parametrize("label,params", all_param_variants())
def test_body_is_simple_closed_with_positive_area(label, params):
    fish = build(params)
    vertices = fish.body.get_points()
    assert not Polygon2D.check_self_intersection(vertices), f"{label}: body self-intersects"
    assert closed_polygon(fish.body).area() > 0.01


@pytest.mark.parametrize("label,params", all_param_variants())
def test_all_parts_within_expected_bounds(label, params):
    fish = build(params)
    points = []
    for fin in fish.dorsal_fins + [fish.anal, fish.caudal, fish.pectoral] + (
            [fish.pelvic] if fish.pelvic else []):
        points.extend(fin.shape.get_points())
    points.extend(fish.body.get_points())
    xs = [p.x for p in points]
    ys = [p.y for p in points]
    assert min(xs) >= -0.05 and max(xs) <= 1.0 + params.caudal_length + 0.35
    assert min(ys) >= -2.0 and max(ys) <= 2.0


@pytest.mark.parametrize("label,params", all_param_variants())
def test_fins_have_positive_area(label, params):
    fish = build(params)
    for fin in fish.dorsal_fins + [fish.anal, fish.caudal, fish.pectoral] + (
            [fish.pelvic] if fish.pelvic else []):
        assert closed_polygon(fin.shape).area() > 1e-5
        assert len(fin.rays) > 0


@pytest.mark.parametrize("label,params", all_param_variants())
def test_peduncle_narrower_than_body(label, params):
    fish = build(params)
    ped_gap = abs(fish.caudal.base_a.y - fish.caudal.base_b.y)
    assert ped_gap < params.body_depth


@pytest.mark.parametrize("label,params", all_param_variants())
def test_eye_inside_head(label, params):
    fish = build(params)
    ex, ey = fish.eye_center.x, fish.eye_center.y
    assert 0 < ex < params.head_length
    assert fish.dorsal_y(ex) < ey < fish.ventral_y(ex)
    assert fish.eye_radius > 0


@pytest.mark.parametrize("label,params", all_param_variants())
def test_fin_bases_sit_on_profiles(label, params):
    fish = build(params)
    for fin in fish.dorsal_fins:
        for base in (fin.base_a, fin.base_b):
            # Base is nudged slightly inside the body, below the dorsal profile.
            assert fish.dorsal_y(base.x) <= base.y <= fish.dorsal_y(base.x) + 0.03
    for base in (fish.anal.base_a, fish.anal.base_b):
        assert fish.ventral_y(base.x) - 0.03 <= base.y <= fish.ventral_y(base.x)


def test_forked_notch_anterior_to_lobe_tips():
    p = FishParams()
    p.caudal_type = "forked"
    fish = build(p)
    margin_points = fish.caudal.margin.get_points()
    notch = min(margin_points, key=lambda q: abs(q.y))
    tip_x = max(q.x for q in margin_points)
    assert notch.x < tip_x - 0.02


def test_rounded_tail_bulges_beyond_lobe_corners():
    p = FishParams()
    p.caudal_type = "rounded"
    fish = build(p)
    margin_points = fish.caudal.margin.get_points()
    corner_x = 1.0 + p.caudal_length
    assert max(q.x for q in margin_points) > corner_x + 0.01


def test_slider_extremes_build_valid_bodies():
    for f in dataclasses.fields(FishParams):
        if f.metadata["kind"] != "slider":
            continue
        for value in (f.metadata["min"], f.metadata["max"]):
            p = FishParams()
            setattr(p, f.name, value)
            fish = build(p)
            vertices = fish.body.get_points()
            assert not Polygon2D.check_self_intersection(vertices), \
                f"{f.name}={value}: body self-intersects"
            assert closed_polygon(fish.body).area() > 0.005


def test_layout_fits_canvas():
    canvas = (0, 0, 790, 760)
    for preset in PRESETS.values():
        p = FishParams()
        p.apply(preset)
        origin, scale = layout_fish(p, canvas)
        fish = build_fish(p, origin, scale)
        points = list(fish.body.get_points())
        for fin in fish.dorsal_fins + [fish.anal, fish.caudal, fish.pectoral] + (
                [fish.pelvic] if fish.pelvic else []):
            points.extend(fin.shape.get_points())
        xs = [q.x for q in points]
        ys = [q.y for q in points]
        assert min(xs) >= -5 and max(xs) <= 795
        assert min(ys) >= -5 and max(ys) <= 765


def test_presets_produce_distinct_bodies():
    depths = set()
    for preset in PRESETS.values():
        p = FishParams()
        p.apply(preset)
        fish = build(p)
        ys = [q.y for q in fish.body.get_points()]
        depths.add(round(max(ys) - min(ys), 3))
    assert len(depths) == len(PRESETS)
