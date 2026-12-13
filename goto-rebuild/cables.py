"""
Cables as solids (2026-12-13). Until now the cables were a schedule of lengths (soft_parts.py); nothing could collide
with them. Here every cable is a polyline of round segments lying 0.01 in off the surfaces it is tied to, so the
attachment audit, the motion sweep and the clash check see them like any other part.

The altitude crossing. A 3/8 in standoff post 2 in long stands on the plain-side D's outer face ON the altitude axis
(trunk_post_axis, turns with the tube about its own centreline) and another on the plain wall just under the front horn
tip (trunk_post_horn). The rocker lead is tied to the horn post and ends in the connectors at the tip of the axis post,
so its free span joins a fixed point to a point on the axis: the span keeps its length at every altitude and only
twists. Both posts hold it 2 in off the D's face, clear of the lightening windows, the rim and the lateral tabs.
The tube trunk plugs in at the same post tip, runs down the post, over the D's straight edge, down its inner face to the
box's top ring, up the 210->150 pole (three hook-and-loop wraps, put on each night) and round the cage's lower ring to
a powered USB hub on the ring under the focuser.

envelopes() gives the space the free span can occupy with 2 % slack (a spindle 1.3 in in radius at mid-span): the
motion sweep keeps every moving part out of it.

Sizes: trunk bundle 0.40 in, motor cables 0.24, small leads 0.16-0.20 (ASSUMED). Hub 3.5 x 1.2 x 0.8 in (ASSUMED).
"""
import math

import cadquery as cq

IN = 25.4
GAP = 0.01
POST_R, POST_L = 0.1875, 2.0
R_TRUNK, R_MOTOR, R_LEAD, R_BATT = 0.20, 0.12, 0.08, 0.10
SLACK = 0.02


def _v(p):
    return cq.Vector(p[0] * IN, p[1] * IN, p[2] * IN)


def tube_run(pts, r):
    """Round cable through the points: cylinders with a ball at every point."""
    out = None
    for a, b in zip(pts[:-1], pts[1:]):
        d = _v(b) - _v(a)
        if d.Length < 1e-6:
            continue
        s = cq.Solid.makeCylinder(r * IN, d.Length, _v(a), d.normalized())
        out = s if out is None else out.fuse(s)
    for p in pts:
        out = out.fuse(cq.Solid.makeSphere(r * IN).moved(cq.Location(_v(p))))
    return cq.Workplane("XY").add(out.clean())


def length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:]))


def routes(D, tj=None):
    """-> dict(base={name: (points, r)}, tube={...}, posts=..., hub=...) in inches; base frame / tube frame."""
    G, F = D["rocker"], D["frame"]
    xo, za, ft = G["wall_out"], G["z_alt"], G["floor_top"]
    xw = -(xo + GAP)                                              # plain wall outer face
    y_post = G["y_horn"] + 0.4                                    # just past the horn tip, on the slope to the front end board
    slope = (G["h_horn"] - G["end_h"]) / (G["L"] / 2 - G["y_horn"])
    z_post = ft + G["h_horn"] - slope * 0.4 - 0.6                 # 0.6 under the wall's top edge there
    x_tip = -(max(xo, G["bearing_x_out"]) + POST_L)               # both post tips in one plane
    xd = -G["bearing_x_out"]
    r = R_TRUNK
    y_tie = y_post - POST_R - r - GAP                             # tied on the side of the post that faces the altitude axis
    horn_tie = (x_tip + 0.3, y_tie, z_post)
    axis_end = (x_tip - r - GAP, 0.0, za)
    base = {}
    # every cable starts in the 1/2 in gap behind the panel (through a grommet in the panel) and runs on the wall face
    base["cable_rocker_lead"] = ([(xw - r, y_tie, 9.4), (xw - r, y_tie, z_post), horn_tie, axis_end], r)
    r = R_MOTOR
    zc, xdv, yf = 7.0, xo + GAP + r, G["floor_l"] / 2 + GAP + r   # height of the run round the front end board; drive wall face; front face
    zc2 = zc + 2 * r + GAP
    base["cable_az_motor"] = ([(xw - r, 6.0, zc), (xw - r, yf, zc), (xdv, yf, zc), (xdv, 4.12, zc), (xdv, 4.12, 9.45), (14.92, 4.12, 9.75),
                               (14.92, 4.12, 9.26 + r + GAP)], r)
    base["cable_alt_motor"] = ([(xw - r, 6.0, zc2), (xw - r, yf, zc2), (xdv, yf, zc2), (xdv, 5.0, zc2), (xdv, 5.0, 9.9), (xdv, 2.05, 9.9),
                                (18.6, 2.05, 10.6), (18.6, 2.05, 12.35), (18.32 + r + GAP, 2.05, 12.35)], r)
    r = R_LEAD
    zc3, xl = zc2 + R_MOTOR + r + GAP, xo + GAP + r
    xb, ys = 12.75, 5.2 - r - GAP                                 # on the parking-lock block's side face, below the switch
    base["cable_home_switch"] = ([(xw - r, 6.0, zc3), (xw - r, yf - R_MOTOR + r, zc3), (xl, yf - R_MOTOR + r, zc3), (xl, 5.35, zc3), (xl, 5.35, 10.4),
                                  (xb, ys, 12.3), (xb, ys, 14.45), (12.54 + r + GAP, 5.0, 14.45)], r)
    zu = G["floor_z0"] - r - GAP
    base["cable_az_encoder"] = ([(-0.45 - r - GAP, 1.4, 3.1), (-0.45 - r - GAP, 3.0, zu), (xw - r, 3.0, zu), (xw - r, 3.0, 4.7)], r)
    r = R_BATT
    base["cable_battery"] = ([(-12.5, -3.44 + r + GAP, 6.5), (xw - r, -3.0, 6.5), (xw - r, 3.5, 6.5)], r)
    # ---- tube frame (origin on the altitude axis, +y to the sky)
    r = R_TRUNK
    e, xi, ytop = G["chord_e"], -G["bearing_x_in"], F["y_mcage_top"]
    off = POST_R + r + GAP
    tube = {}
    xc = xi + r + GAP                                             # in the corner between the D's inner face and the box's top ring
    pts = [(x_tip, off, 0.0), (xd - r - GAP, off, 0.0), (xd - r - GAP, e - 0.3, 0.0), (xd - r - GAP, e + r + GAP, 0.0), (xc, e + r + GAP, 0.0),
           (xc, ytop + r + GAP, 0.0), (xc, ytop + r + GAP, -2.9), (xc, -2.1, -2.9)]
    hub = dict(x=(-10.25, -9.05), y=(F["y_ring_lo"] + 0.25, F["y_ring_lo"] + 0.25 + 0.8), z=(-1.75, 1.75))
    if tj is not None:
        A, B = tj.node_points(150, 1)                              # apex end, base end of the pole from the 210 stub to the 150 block
        d = [a - b for a, b in zip(A, B)]
        L = math.sqrt(sum(c * c for c in d))
        d = [c / L for c in d]
        mid = [(a + b) / 2 for a, b in zip(A, B)]
        n = [mid[0], 0.0, mid[2]]
        k = sum(a * b for a, b in zip(n, d))
        n = [a - k * b for a, b in zip(n, d)]
        ln = math.sqrt(sum(c * c for c in n))
        n = [c / ln for c in n]                                    # outward, square to the pole
        o = tj.POLE_OD / 2 + r + GAP
        on = lambda s: tuple(B[i] + d[i] * s + n[i] * o for i in range(3))
        s0, s1 = (-0.8 - B[1]) / d[1], (31.0 - B[1]) / d[1]
        ro = 10.25 + r + GAP                                       # outside the cage lower ring's edge
        a1, a2 = math.radians(164), math.radians(168)
        s1 = (29.0 - B[1]) / d[1]
        pts += [on(s0), on(s1), (ro * math.cos(a1), F["y_ring_lo"] - 0.6, ro * math.sin(a1)), (ro * math.cos(a2), hub["y"][0] + 0.4, ro * math.sin(a2)),
                (-9.65, hub["y"][0] + 0.4, hub["z"][1] + r + GAP)]
    tube["cable_trunk"] = (pts, r)
    posts = dict(horn=((-(xo), y_post, z_post), (x_tip, y_post, z_post)), axis=((xd, 0.0, 0.0), (x_tip, 0.0, 0.0)))
    return dict(base=base, tube=tube, posts=posts, hub=hub, free_span=(horn_tie, axis_end))


def build(D, tj=None):
    """-> (base parts, tube parts): {name: Workplane}, in the base frame and the tube frame."""
    R = routes(D, tj)
    base = {k: tube_run(p, r) for k, (p, r) in R["base"].items()}
    tube = {k: tube_run(p, r) for k, (p, r) in R["tube"].items()}
    for key, where in (("horn", base), ("axis", tube)):
        a, b = R["posts"][key]
        d = _v(b) - _v(a)
        where["trunk_post_" + key] = cq.Workplane("XY").add(cq.Solid.makeCylinder(POST_R * IN, d.Length, _v(a), d.normalized()))
    h = R["hub"]
    tube["cage_usb_hub"] = (cq.Workplane("XY").box((h["x"][1] - h["x"][0]) * IN, (h["y"][1] - h["y"][0]) * IN, (h["z"][1] - h["z"][0]) * IN)
                            .translate(_v((sum(h["x"]) / 2, sum(h["y"]) / 2, sum(h["z"]) / 2))))
    return base, tube


def envelopes(D):
    """Where the free span can be with SLACK of extra length: two cones base to base (base frame, mm solids)."""
    a, b = routes(D)["free_span"]
    L = math.dist(a, b)
    sag = L * math.sqrt(3 * SLACK / 8) + R_TRUNK                  # shallow-arc sag for a given slack, + the cable itself
    va, vb = _v(a), _v(b)
    mid, d = (va + vb) * 0.5, (vb - va).normalized()
    half = (vb - va).Length / 2
    s = cq.Solid.makeCone(R_TRUNK * IN, sag * IN, half, va, d).fuse(cq.Solid.makeCone(sag * IN, R_TRUNK * IN, half, mid, d))
    return [("cable_free_span_envelope", s)], dict(span_in=round(L, 1), slack_in=round(L * SLACK, 2), sag_in=round(sag, 2))


def schedule(D, tj=None, allow=1.10):
    R = routes(D, tj)
    out = {k: round(length(p) * allow) for grp in ("base", "tube") for k, (p, r) in R[grp].items()}
    out["free_span_in"] = round(math.dist(*R["free_span"]), 1)
    return out
