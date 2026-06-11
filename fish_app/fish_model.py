"""Procedural fish anatomy construction.

Builds every part of the fish as pure geometry (no pygame) from a
`FishParams` instance. The model is spine-based: a horizontal axis runs from
the snout (x = 0) to the end of the caudal peduncle (x = 1, the "standard
length", SL). Dorsal and ventral body profiles are piecewise quadratic Bezier
curves through anatomical landmarks, and every fin base is sampled from those
profiles, so all parts stay attached and coherent for any slider combination.

Coordinates handed to geometry objects are pixels: fish-space (x, y) maps to
``(origin_x + x * length_px, origin_y + y * length_px)`` with +y pointing
down (screen convention) — dorsal is negative y. Building with origin (0, 0)
and length_px 1 therefore yields fish-space coordinates directly, which is
what the unit tests use.
"""

import math
from bisect import bisect_left
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from geometry import Point2D, Line2D, BezierCurve, Path2D, Circle2D

from colors import (
    BODY_COLOR, BODY_OUTLINE, FIN_COLOR, FIN_OUTLINE, RAY_COLOR,
    EYE_IRIS, EYE_PUPIL, EYE_HIGHLIGHT, DETAIL_COLOR,
)
from fish_params import FishParams

# Caudal fin notch depth as a fraction of fin length, per fin type. fork_tune
# interpolates inside the range; negative values bulge outward (convex).
FORK_RANGES = {
    "forked": (0.35, 0.65),
    "lunate": (0.60, 0.85),
    "emarginate": (0.10, 0.30),
    "truncate": (0.0, 0.0),
    "rounded": (-0.35, -0.10),
}

MEDIAN_FIN_RAYS = 8
CAUDAL_FIN_RAYS = 11
PECTORAL_FIN_RAYS = 6
PELVIC_FIN_RAYS = 4

# How far fin bases are sunk into the body so no seam shows (SL units).
BASE_NUDGE = 0.012


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_pt(p: Point2D, q: Point2D, t: float) -> Point2D:
    return Point2D(_lerp(p.x, q.x, t), _lerp(p.y, q.y, t))


def _quad(p1: Point2D, p2: Point2D, cp: Point2D) -> BezierCurve:
    return BezierCurve(Line2D(p1, p2), [cp])


def _cubic(p1: Point2D, p2: Point2D, cp1: Point2D, cp2: Point2D) -> BezierCurve:
    return BezierCurve(Line2D(p1, p2), [cp1, cp2])


def _reversed_quad(curve: BezierCurve) -> BezierCurve:
    return BezierCurve(Line2D(curve.end, curve.start), [cp.copy() for cp in curve.control_points])


class _ProfileLookup:
    """x -> y interpolation table sampled from a body profile path."""

    def __init__(self, path: Path2D, steps_per_segment: int = 60) -> None:
        points = path.get_points(steps_per_segment)
        samples = sorted((p.x, p.y) for p in points)
        self._xs = [s[0] for s in samples]
        self._ys = [s[1] for s in samples]

    def __call__(self, x: float) -> float:
        xs, ys = self._xs, self._ys
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = bisect_left(xs, x)
        x0, x1 = xs[i - 1], xs[i]
        if x1 == x0:
            return ys[i]
        return _lerp(ys[i - 1], ys[i], (x - x0) / (x1 - x0))


@dataclass
class Fin:
    """One fin: filled shape, its outer margin, base endpoints, and rays."""
    shape: Path2D
    margin: Path2D
    base_a: Point2D
    base_b: Point2D
    rays: List[Line2D] = field(default_factory=list)


@dataclass
class FishGeometry:
    """All built fish parts plus the ordered list of drawables."""
    params: FishParams
    origin: Tuple[float, float]
    length_px: float
    body: Path2D
    dorsal_profile: Path2D
    ventral_profile: Path2D
    dorsal_y: Callable[[float], float]
    ventral_y: Callable[[float], float]
    caudal: Fin
    dorsal_fins: List[Fin]
    anal: Fin
    pectoral: Fin
    pelvic: Optional[Fin]
    eye_center: Point2D
    eye_radius: float
    # (geometry object, renderer.draw keyword args) in back-to-front order.
    render_list: List[Tuple[Any, Dict[str, Any]]] = field(default_factory=list)


def _fin_rays(base_a: Point2D, base_b: Point2D, margin: Path2D, count: int) -> List[Line2D]:
    """Thin lines fanning from the fin base to its outer margin."""
    points = margin.get_points(24)
    n = len(points) - 1
    rays = []
    for i in range(1, count + 1):
        u = i / (count + 1)
        base_point = _lerp_pt(base_a, base_b, u)
        margin_point = points[round(u * n)]
        rays.append(Line2D(base_point, margin_point))
    return rays


def _median_fin(a: Point2D, b: Point2D, h: float, direction: int, shape: str,
                ray_count: int = MEDIAN_FIN_RAYS) -> Fin:
    """Builds a dorsal/anal-style fin on base segment a->b.

    Args:
        a: Anterior base point (already nudged into the body), pixels.
        b: Posterior base point, pixels.
        h: Fin height in pixels (positive).
        direction: -1 extends upward (dorsal), +1 downward (anal/pelvic).
        shape: One of fish_params.FIN_SHAPES.
        ray_count: Number of fin rays to generate.
    """
    base_len = b.x - a.x
    mid_x = (a.x + b.x) / 2

    if shape == "spiny-triangular":
        tip = Point2D(a.x + 0.25 * base_len, a.y + direction * h)
        trail_cp = Point2D((tip.x + b.x) / 2, (tip.y + b.y) / 2 - direction * 0.18 * h)
        margin_segments = [Line2D(a, tip), _quad(tip, b, trail_cp)]
    elif shape == "falcate":
        # Sickle shape: tip swept back over the posterior base, convex leading
        # edge, deeply concave trailing edge.
        tip = Point2D(a.x + 0.85 * base_len + 0.15 * h, a.y + direction * h)
        lead_cp = Point2D(a.x + 0.15 * base_len, a.y + direction * 0.6 * h)
        trail_cp = Point2D(_lerp(tip.x, b.x, 0.25), b.y + direction * 0.2 * h)
        margin_segments = [_quad(a, tip, lead_cp), _quad(tip, b, trail_cp)]
    elif shape == "long-low":
        cp1 = Point2D(_lerp(a.x, b.x, 0.25), a.y + direction * 1.3 * h)
        cp2 = Point2D(_lerp(a.x, b.x, 0.75), b.y + direction * 1.3 * h)
        margin_segments = [_cubic(a, b, cp1, cp2)]
    else:  # soft-rounded
        cp = Point2D(mid_x, (a.y + b.y) / 2 + direction * 2.0 * h)
        margin_segments = [_quad(a, b, cp)]

    margin = Path2D(margin_segments)
    shape_path = Path2D(margin_segments + [Line2D(b, a)], closed=True)
    return Fin(shape_path, margin, a, b, _fin_rays(a, b, margin, ray_count))


def _caudal_fin(p: FishParams, ped_top: Point2D, ped_bot: Point2D,
                origin: Tuple[float, float], scale: float) -> Fin:
    """Builds the caudal (tail) fin attached to the peduncle edge."""
    ox, oy = origin

    def pt(x: float, y: float) -> Point2D:
        return Point2D(ox + x * scale, oy + y * scale)

    ext = p.caudal_length
    span = max(p.caudal_span * p.body_depth, 1.2 * p.peduncle_depth * p.body_depth)
    half = span / 2

    if p.caudal_type == "pointed":
        tip = pt(1 + ext, 0)
        top_cp = Point2D(ox + (1 + 0.45 * ext) * scale, _lerp(ped_top.y, tip.y, 0.25))
        bot_cp = Point2D(ox + (1 + 0.45 * ext) * scale, _lerp(ped_bot.y, tip.y, 0.25))
        margin = Path2D([_quad(ped_top, tip, top_cp), _quad(tip, ped_bot, bot_cp)])
        shape = Path2D(list(margin.segments) + [Line2D(ped_bot, ped_top)], closed=True)
        return Fin(shape, margin, ped_top, ped_bot,
                   _fin_rays(ped_top, ped_bot, margin, CAUDAL_FIN_RAYS))

    fork_min, fork_max = FORK_RANGES[p.caudal_type]
    fork = _lerp(fork_min, fork_max, p.fork_tune)
    tip_top = pt(1 + ext, -half)
    tip_bot = pt(1 + ext, half)

    # Leading edges sag toward the axis; strongly for lunate lobes.
    sag = {"lunate": 0.3, "forked": 0.45}.get(p.caudal_type, 0.65)
    lead_x = ox + (1 + 0.45 * ext) * scale
    lead_top = _quad(ped_top, tip_top, Point2D(lead_x, _lerp(ped_top.y, tip_top.y, sag)))
    lead_bot = _quad(tip_bot, ped_bot, Point2D(lead_x, _lerp(ped_bot.y, tip_bot.y, sag)))

    if p.caudal_type in ("forked", "lunate", "emarginate"):
        notch = pt(1 + ext * (1 - fork), 0)
        trail_segments = [
            _quad(tip_top, notch, Point2D(_lerp(tip_top.x, notch.x, 0.55), _lerp(tip_top.y, notch.y, 0.45))),
            _quad(notch, tip_bot, Point2D(_lerp(notch.x, tip_bot.x, 0.45), _lerp(notch.y, tip_bot.y, 0.55))),
        ]
    else:  # truncate / rounded: single trailing edge, convex when fork < 0
        trail_cp = pt(1 + ext * (1 - 2 * fork), 0)
        trail_segments = [_quad(tip_top, tip_bot, trail_cp)]

    margin = Path2D(trail_segments)
    shape = Path2D([lead_top] + trail_segments + [lead_bot, Line2D(ped_bot, ped_top)], closed=True)
    return Fin(shape, margin, ped_top, ped_bot,
               _fin_rays(ped_top, ped_bot, margin, CAUDAL_FIN_RAYS))


def _pectoral_fin(p: FishParams, origin: Tuple[float, float], scale: float) -> Fin:
    """Builds the (near-side) pectoral fin, raked by pect_angle."""
    ox, oy = origin

    def pt(x: float, y: float) -> Point2D:
        return Point2D(ox + x * scale, oy + y * scale)

    base_x = p.head_length * 1.08
    base_y = 0.08 * p.body_depth
    base_half = 0.30 * p.pect_length
    bulge = 2.2 if p.pect_shape == "rounded" else 1.2

    base_center = pt(base_x, base_y)
    raw = {
        "a": pt(base_x, base_y - base_half),
        "b": pt(base_x, base_y + base_half),
        "tip": pt(base_x + p.pect_length, base_y),
        "lead_cp": pt(base_x + 0.5 * p.pect_length, base_y - base_half * bulge),
        "trail_cp": pt(base_x + 0.5 * p.pect_length, base_y + base_half * bulge),
    }
    # pect_angle is negative (degrees); on screen coordinates a positive
    # rotation is clockwise, so negate to rake the fin downward-backward.
    angle = math.radians(-p.pect_angle)
    r = {name: point.rotate_around(base_center, angle) for name, point in raw.items()}

    margin = Path2D([_quad(r["a"], r["tip"], r["lead_cp"]),
                     _quad(r["tip"], r["b"], r["trail_cp"])])
    shape = Path2D(list(margin.segments) + [Line2D(r["b"], r["a"])], closed=True)
    return Fin(shape, margin, r["a"], r["b"],
               _fin_rays(r["a"], r["b"], margin, PECTORAL_FIN_RAYS))


def layout_fish(params: FishParams, canvas_rect: Tuple[float, float, float, float],
                max_length_px: float = 520.0) -> Tuple[Tuple[float, float], float]:
    """Chooses origin and scale so the whole fish fits the given canvas.

    Estimates the fish extents from the parameters (profile depth plus fin
    heights) and centers the fish; the scale only shrinks below
    ``max_length_px`` for extreme bodies (e.g. very deep + very tall fins).

    Args:
        params: The fish parameters.
        canvas_rect: (x, y, width, height) of the drawing area in pixels.
        max_length_px: Upper bound for the standard length in pixels.

    Returns:
        ((origin_x, origin_y), length_px) for `build_fish`.
    """
    cx, cy, cw, ch = canvas_rect
    depth = params.body_depth
    up = params.dorsal_share * depth + params.d1_height * depth + 0.06
    down = (1 - params.dorsal_share) * depth + params.anal_height * depth + 0.06
    if params.pelvic_mode == "present":
        down = max(down, (1 - params.dorsal_share) * depth + params.pelvic_length + 0.06)
    span = max(params.caudal_span * depth, up + down) / 2
    up, down = max(up, span), max(down, span)
    width = 1.0 + params.caudal_length + 0.06

    scale = min(max_length_px, 0.94 * cw / width, 0.92 * ch / (up + down))
    origin_x = cx + (cw - width * scale) / 2 + 0.02 * scale
    origin_y = cy + ch / 2 + (up - down) * scale / 2
    return (origin_x, origin_y), scale


def build_fish(params: FishParams, origin: Tuple[float, float] = (0.0, 0.0),
               length_px: float = 1.0) -> FishGeometry:
    """Builds the complete fish geometry for the given parameters.

    Args:
        params: The fish parameters (clamped copy is not taken; pass sane values).
        origin: Pixel position of the snout-axis point (x=0, y=0 in fish space).
        length_px: Standard length in pixels (1.0 yields fish-space coords).

    Returns:
        FishGeometry: All named parts plus `render_list` in paint order.
    """
    p = params
    ox, oy = origin
    L = length_px

    def pt(x: float, y: float) -> Point2D:
        return Point2D(ox + x * L, oy + y * L)

    depth = p.body_depth
    dorsal_half = p.dorsal_share * depth
    ventral_half = (1 - p.dorsal_share) * depth
    ped_half = 0.5 * p.peduncle_depth * depth

    mouth_y = {"terminal": 0.0, "superior": -0.04 * depth, "inferior": 0.05 * depth}[p.mouth_type]

    snout = pt(0, mouth_y)
    head_top = pt(0.62 * p.head_length, -0.8 * dorsal_half)
    apex_d = pt(p.max_depth_pos, -dorsal_half)
    apex_v = pt(min(p.max_depth_pos * 1.05, 0.62), ventral_half)
    ped_top = pt(1.0, -ped_half)
    ped_bot = pt(1.0, ped_half)

    # Dorsal profile: snout -> head top -> apex -> peduncle. Control points at
    # apex height force a horizontal tangent at the deepest point.
    b1_cp = Point2D(0.45 * (head_top.x - ox) + ox,
                    _lerp(snout.y, head_top.y, 0.5 + 0.35 * p.snout_curve))
    b1 = _quad(snout, head_top, b1_cp)
    b2 = _quad(head_top, apex_d, Point2D(_lerp(head_top.x, apex_d.x, 0.6), apex_d.y))
    b3 = _quad(apex_d, ped_top,
               Point2D(_lerp(apex_d.x, ped_top.x, 0.35 + 0.4 * p.body_fullness), apex_d.y))
    dorsal_profile = Path2D([b1, b2, b3])

    # Ventral profile: snout -> belly apex -> peduncle.
    v1_cp = Point2D(_lerp(snout.x, apex_v.x, 0.3),
                    _lerp(snout.y, apex_v.y, 0.55 + 0.3 * p.body_fullness))
    v1 = _quad(snout, apex_v, v1_cp)
    v2 = _quad(apex_v, ped_bot,
               Point2D(_lerp(apex_v.x, ped_bot.x, 0.35 + 0.4 * p.body_fullness), apex_v.y))
    ventral_profile = Path2D([v1, v2])

    body = Path2D([b1, b2, b3, Line2D(ped_top, ped_bot),
                   _reversed_quad(v2), _reversed_quad(v1)], closed=True)

    dorsal_y = _ProfileLookup(dorsal_profile)
    ventral_y = _ProfileLookup(ventral_profile)

    def dorsal_base(pos: float, base: float, height: float, shape: str) -> Fin:
        a = Point2D(ox + pos * L, dorsal_y(ox + pos * L) + BASE_NUDGE * L)
        b = Point2D(ox + (pos + base) * L, dorsal_y(ox + (pos + base) * L) + BASE_NUDGE * L)
        return _median_fin(a, b, height * depth * L, -1, shape)

    dorsal_fins = []
    d1_end = min(p.d1_pos + p.d1_base, 0.95)
    dorsal_fins.append(dorsal_base(p.d1_pos, max(d1_end - p.d1_pos, 0.05), p.d1_height, p.d1_shape))
    if p.dorsal_mode == "two":
        d2_pos = d1_end + 0.03
        d2_base = min(p.d2_base, 0.95 - d2_pos)
        if d2_base >= 0.04:
            dorsal_fins.append(dorsal_base(d2_pos, d2_base, p.d2_height, "soft-rounded"))

    anal_base = max(min(p.anal_base, 0.97 - p.anal_pos), 0.04)
    anal_a = Point2D(ox + p.anal_pos * L, ventral_y(ox + p.anal_pos * L) - BASE_NUDGE * L)
    anal_b = Point2D(ox + (p.anal_pos + anal_base) * L,
                     ventral_y(ox + (p.anal_pos + anal_base) * L) - BASE_NUDGE * L)
    anal = _median_fin(anal_a, anal_b, p.anal_height * depth * L, 1, p.anal_shape)

    caudal = _caudal_fin(p, ped_top, ped_bot, origin, L)
    pectoral = _pectoral_fin(p, origin, L)

    pelvic = None
    if p.pelvic_mode == "present":
        pelvic_base = 0.45 * p.pelvic_length
        pv_a = Point2D(ox + p.pelvic_pos * L,
                       ventral_y(ox + p.pelvic_pos * L) - BASE_NUDGE * L)
        pv_b = Point2D(ox + (p.pelvic_pos + pelvic_base) * L,
                       ventral_y(ox + (p.pelvic_pos + pelvic_base) * L) - BASE_NUDGE * L)
        pelvic = _median_fin(pv_a, pv_b, 0.9 * p.pelvic_length * L, 1,
                             "spiny-triangular", ray_count=PELVIC_FIN_RAYS)

    # Head details.
    op_x = p.head_length
    op_top = Point2D(ox + op_x * L, dorsal_y(ox + op_x * L) + 0.01 * L)
    op_bot_x = 0.88 * p.head_length
    op_bot = Point2D(ox + op_bot_x * L, ventral_y(ox + op_bot_x * L) - 0.01 * L)
    op_cp = Point2D(_lerp(op_top.x, op_bot.x, 0.5) + (0.04 + 0.08 * p.operculum_bulge) * L,
                    _lerp(op_top.y, op_bot.y, 0.5))
    operculum = _quad(op_top, op_bot, op_cp)

    eye_x = ox + p.eye_pos_x * p.head_length * L
    local_top = dorsal_y(eye_x)
    eye_center = Point2D(eye_x, _lerp(oy, local_top, p.eye_height + 0.25))
    eye_radius = min(0.5 * p.eye_size * p.head_length * L, 0.45 * max(oy - local_top, 1e-9))
    pupil_radius = 0.55 * eye_radius
    highlight = Point2D(eye_center.x - 0.3 * pupil_radius, eye_center.y - 0.3 * pupil_radius)

    if p.mouth_type == "superior":
        mouth = Line2D(pt(0.005, mouth_y),
                       pt(0.9 * p.mouth_size * p.head_length, mouth_y + 0.05 * depth))
    elif p.mouth_type == "inferior":
        mouth = Line2D(pt(0.03, mouth_y + 0.01),
                       pt(p.mouth_size * p.head_length, mouth_y + 0.02))
    else:
        mouth = Line2D(pt(0.005, mouth_y),
                       pt(p.mouth_size * p.head_length, mouth_y + 0.015))

    lat_start_x = 1.1 * p.head_length
    lat_start = Point2D(ox + lat_start_x * L,
                        _lerp(oy, dorsal_y(ox + lat_start_x * L), 0.5))
    lateral_cp = Point2D(ox + 0.5 * L, _lerp(oy, dorsal_y(ox + 0.5 * L), 0.55))
    lateral_line = _quad(lat_start, pt(1.0, 0), lateral_cp)

    geometry = FishGeometry(
        params=p, origin=origin, length_px=L,
        body=body, dorsal_profile=dorsal_profile, ventral_profile=ventral_profile,
        dorsal_y=dorsal_y, ventral_y=ventral_y,
        caudal=caudal, dorsal_fins=dorsal_fins, anal=anal,
        pectoral=pectoral, pelvic=pelvic,
        eye_center=eye_center, eye_radius=eye_radius,
    )

    # Assemble paint order, back to front.
    render = geometry.render_list
    fill = {"width": 0, "color": FIN_COLOR, "outline_color": FIN_OUTLINE}
    rear_fins = dorsal_fins + [anal] + ([pelvic] if pelvic else []) + [caudal]
    for fin in rear_fins:
        render.append((fin.shape, dict(fill)))
        for ray in fin.rays:
            render.append((ray, {"color": RAY_COLOR, "width": 1}))

    render.append((body, {"color": BODY_COLOR, "width": 0}))
    render.append((dorsal_profile, {"color": BODY_OUTLINE, "width": 2}))
    render.append((ventral_profile, {"color": BODY_OUTLINE, "width": 2}))
    render.append((operculum, {"color": DETAIL_COLOR, "width": 2}))
    render.append((lateral_line, {"color": DETAIL_COLOR, "width": 1}))
    render.append((mouth, {"color": BODY_OUTLINE, "width": 2}))

    render.append((Circle2D(eye_center, eye_radius), {"color": EYE_IRIS, "width": 0}))
    render.append((Circle2D(eye_center, pupil_radius), {"color": EYE_PUPIL, "width": 0}))
    render.append((Circle2D(highlight, max(0.22 * eye_radius, 1e-9)),
                   {"color": EYE_HIGHLIGHT, "width": 0}))

    render.append((pectoral.shape, dict(fill)))
    for ray in pectoral.rays:
        render.append((ray, {"color": RAY_COLOR, "width": 1}))

    return geometry
