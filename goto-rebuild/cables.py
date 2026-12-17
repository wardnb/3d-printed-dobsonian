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
    """Round cable through the points: cylinders with a ball at every point, fused in ONE boolean (2026-12-13: fusing them
    one at a time silently dropped whole segments for some coordinates). Raises if the run is not one solid."""
    parts = []
    for a, b in zip(pts[:-1], pts[1:]):
        d = _v(b) - _v(a)
        if d.Length > 1e-6:
            parts.append(cq.Solid.makeCylinder(r * IN, d.Length, _v(a), d.normalized()))
    parts += [cq.Solid.makeSphere(r * IN).moved(cq.Location(_v(p))) for p in pts]
    for tol in (None, 1e-4, 1e-3):
        out = parts[0].fuse(*parts[1:]) if tol is None else parts[0].fuse(*parts[1:], tol=tol)
        if len(out.Solids()) == 1:
            return cq.Workplane("XY").add(out.clean())
    raise RuntimeError(f"cable run came out in {len(out.Solids())} pieces: {pts}")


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
    # 2026-12-13 (Nick: "run most of the wire on the inside of the box"): the electronics lie on the rocker floor at the
    # two ends (rocker.G["elec"]); every cable runs on the floor or in the floor/wall corner and leaves through a
    # grommet hole (rocker.G["grommets"]) right where it is needed. On the drive-wall corner the cables are stacked
    # vertically against the wall (an az roller flange plate leaves only 0.4" of floor beside the wall), the one that
    # leaves first on top.
    E, wi = G["elec"], G["wall_in"]
    fz = lambda r_: ft + r_ + GAP                                  # lying on the floor
    yl, hl, _ = G["lead_hole"]
    assert abs(yl - y_tie) < 1e-6, "rocker.G['lead_hole'] is not under the horn tie"
    xin = lambda r_: -(wi - r_ - GAP)                              # on the plain wall's inner face
    pb = E["powerbox"]
    base["cable_rocker_lead"] = ([(pb[0] - r - GAP, 11.2, fz(r)), (xin(r), 11.2, fz(r)), (xin(r), y_tie, fz(r)), (xin(r), y_tie, ft + hl),
                                  (xw - r, y_tie, ft + hl), (xw - r, y_tie, z_post), horn_tie, axis_end], r)
    dz = za - 26.6915                                             # the alt drive hangs from the wall top: its points were set at z_alt 26.69
    st = E["sitech"]
    xs = st[1]                                                     # Servo II's face toward the drive wall
    (ya, ha, _), (yh2, hh2, _) = G["grommets"]["drive"]
    zh = ft + ha
    xdv = xo + GAP + R_MOTOR
    xl = xo + GAP + R_LEAD
    xwi = lambda r_: wi - r_ - GAP                                 # on the drive wall's inner face
    # stack against the drive wall, bottom to top: tray link, home switch, alt motor, az motor
    z1 = fz(R_MOTOR)
    z2 = z1 + R_MOTOR + R_LEAD + GAP
    z3 = z2 + R_LEAD + R_MOTOR + GAP
    z4 = z3 + 2 * R_MOTOR + GAP
    y0 = st[3] + 0.46                                              # az (joins first, highest) ... link (joins last, on the floor)
    r = R_MOTOR
    base["cable_az_motor"] = ([(xs + r + GAP, y0, fz(r)), (xwi(r), y0, fz(r)), (xwi(r), y0, z4), (xwi(r), ya, z4), (xwi(r), ya, zh), (xdv, ya, zh),
                               (xdv, ya, 8.6), (13.95, ya, 9.26 + r + GAP), (14.92, ya, 9.26 + r + GAP)], r)
    y1 = y0 + 2 * r + 0.03
    base["cable_alt_motor"] = ([(xs + r + GAP, y1, fz(r)), (xwi(r), y1, fz(r)), (xwi(r), y1, z3), (xwi(r), 5.0, z3), (xwi(r), 5.0, zh), (xdv, 5.0, zh),
                                (xdv, 5.0, 9.9 + dz), (xdv, 2.05, 9.9 + dz),
                                (18.6, 2.05, 10.6 + dz), (18.6, 2.05, 12.35 + dz), (18.32 + r + GAP, 2.05, 12.35 + dz)], r)
    r = R_LEAD
    y2 = y1 + R_MOTOR + r + 0.03
    xb, ys = 12.75, 5.2 - r - GAP                                 # beside the parking-lock block, below the switch
    base["cable_home_switch"] = ([(xs + r + GAP, y2, fz(r)), (xwi(r), y2, fz(r)), (xwi(r), y2, z2), (xwi(r), 5.35, z2), (xwi(r), 5.35, zh), (xl, 5.35, zh),
                                  (xl, 5.35, 10.4 + dz), (xb, ys, 12.1 + dz), (12.48, 5.0, G["cap_z"] + 1.7 - r - 0.15), (12.48, 5.0, G["cap_z"] + 1.7 - r)], r)      # up into the switch's lower end (its ear is behind it since 2026-12-16)
    r = R_MOTOR                                                    # 12 V pair + USB from the Servo II / boost end to the PC end
    y3 = y2 + R_LEAD + r + 0.03
    pd = E["pd_adapter"]
    base["cable_tray_link"] = ([(xs + r + GAP, y3, z1), (xwi(r), y3, z1), (xwi(r), 11.9, z1), (pd[1] + r + GAP, 11.9, z1)], r)
    r = R_LEAD
    zu = G["floor_z0"] - r - GAP
    ex, ey, _ = G["enc_hole"]
    base["cable_az_encoder"] = ([(-0.45 - r - GAP, 1.4, 3.1), (-0.45 - r - GAP, 3.0, zu), (-1.6, 3.0, zu), (-1.6, ey, zu), (ex, ey, zu), (ex, ey, fz(r)),
                                 (xs + r + GAP, ey, fz(r))], r)      # round the pivot under the floor, up beside the Servo II's connector edge
    r = R_BATT
    yb, hb, _ = G["grommets"]["plain"][0]
    bo = E["boost"]
    base["cable_battery"] = ([(-12.5, -10.56 - r - GAP, ft + hb), (xw - r, yb, ft + hb), (xin(r), yb, ft + hb), (xin(r), yb, fz(r)), (bo[0] - r - GAP, yb, fz(r))], r)
    # ---- tube frame (origin on the altitude axis, +y to the sky)
    r = R_TRUNK
    e, xi, ytop = G["chord_e"], -G["bearing_x_in"], F["y_mcage_top"]
    off = POST_R + r + GAP
    tube = {}
    xc = xi + r + GAP                                             # in the corner between the D's inner face and the box's top ring
    pts = [(x_tip, off, 0.0), (xd - r - GAP, off, 0.0), (xd - r - GAP, e - 0.3, 0.0), (xd - r - GAP, e + r + GAP, 0.0), (xc, e + r + GAP, 0.0),
           (xc, ytop + r + GAP, 0.0), (xc, ytop + r + GAP, -2.9), (xc, ytop + 2.5, -2.9)]      # follows the box top (was a fixed y -2.1: clipped the socket block when the axis moved 2026-12-13)
    # 2026-12-13: the finder and the USB hub moved to the mirror box (upper_cage.FINDER_ON = "box"). The hub sits on the
    # inner face of the cradle bar, under the tube; the trunk to the cage only carries the secondary heater and a camera lead.
    import upper_cage as uc
    c = uc.FCB
    ply = D["params"]["ply"]
    ymid, yu = (F["y_mcage_top"] + F["y_mcage_bot"]) / 2, F["y_mcage_top"] - ply     # box mid-height, top ring's underside
    rb = c["blk_x1"]                                               # cradle bar's inner face (radius, at the cradle's angle)
    ca, sa = math.cos(math.radians(c["angle"])), math.sin(math.radians(c["angle"]))
    loc = lambda rho, y, tz: (rho * ca - tz * sa, y, rho * sa + tz * ca)     # cradle frame (radial, y, tangential) -> tube frame
    hub = dict(rho=(rb - GAP - 0.8, rb - GAP), y=(ymid - 3.9, ymid - 2.7), t=(-1.75, 1.75), angle=c["angle"])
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
        s0, s1 = (ytop + 3.8 - B[1]) / d[1], (31.0 - B[1]) / d[1]
        ro = 10.25 + r + GAP                                       # outside the cage lower ring's edge
        a1, a2 = math.radians(164), math.radians(168)
        s1 = (29.0 - B[1]) / d[1]
        pts += [on(s0), on(s1), (ro * math.cos(a1), F["y_ring_lo"] - 0.6, ro * math.sin(a1)), (ro * math.cos(a2), F["y_ring_lo"] + 0.125, ro * math.sin(a2))]
    tube["cable_trunk"] = (pts, r)
    # finder cable (USB + 12 V): from the axis post down the outer face of the D's web, through the lightening window below
    # the back wing, along the underside of the box's top ring to the cradle, down the bar to the hub
    r = R_MOTOR
    xf_ = xd - r - GAP
    yr = yu - r - GAP
    ring = [(9.16 * math.cos(math.radians(a)), yr, 9.16 * math.sin(math.radians(a))) for a in (232, 240, 248)]   # inside the 240 deg spacer tube
    rc = rb - c["yoke_base"] - r - GAP                             # down the bar, inboard of the yaw yoke's base
    tz = -(c["blk_w"] / 2 + r + GAP)
    tube["cable_finder"] = ([(x_tip, -off, 0.0), (xf_, -off, 0.0), (xf_, -5.5, -1.0), (xf_, -8.0, -7.2), (-8.9, -8.0, -7.2), (-8.9, yr, -7.6)] + ring
                            + [loc(9.3, yr, tz), loc(rc, yr, tz), loc(rc, hub["y"][1] + r + GAP, tz)], r)
    r = R_LEAD                                                     # hub -> camera on the back of the Waypoint
    tl = hub["t"][1] + r + GAP
    rf = uc.finder_cradle("box")["info"]["finder_axis_r"]
    ycam = ymid + c["finder_y"] - c["finder_len"] / 2 - c["cam_len"]
    rh = sum(hub["rho"]) / 2
    tube["cable_finder_camera"] = ([loc(rh, sum(hub["y"]) / 2, tl), loc(rh, ycam - 0.5, tl), loc(rf, ycam - r - GAP, 0.0)], r)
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
    tube["box_usb_hub"] = (cq.Workplane("XY").box((h["rho"][1] - h["rho"][0]) * IN, (h["y"][1] - h["y"][0]) * IN, (h["t"][1] - h["t"][0]) * IN)
                           .translate(_v((sum(h["rho"]) / 2, sum(h["y"]) / 2, sum(h["t"]) / 2))).rotate((0, 0, 0), (0, 1, 0), -h["angle"]))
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
