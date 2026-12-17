"""
Self-aligning secondary holder (v2).

The mirror is never glued straight onto the 45-degree body. It is bonded on the bench to a
flat CARRIER plate inside a GLUING JIG:

  * jig base: a pocket that matches the mirror outline; the mirror lies in it FACE DOWN on
    lens tissue, so its front surface is the reference and it cannot rotate or slide;
  * carrier: rests on the mirror's back on three 0.012" pads, with neutral-cure RTV in
    three wells (the pads set an even glue gap so the bond cannot tilt the glass);
  * jig bridge: a strip on two 1/2" standoffs whose two pins drop through the carrier's
    dowel holes, fixing the carrier's position and rotation relative to the mirror.

The carrier's dowel and screw pattern is centred on the HOLDER AXIS, which sits
OFF_MAJOR from the mirror centre along the major axis, so the diagonal offset is built
in. On the scope, the carrier bolts to the body's 45-degree face on the same two dowels
(one round hole, one slot), so it only fits one way and returns to the same place.
Carrier and body stay inside the mirror's shadow, so they add no obstruction.

Hub joint (2026-12-12, replaces three push + three pull screws + centre retainer; study: holder_joint_study.py):
  * the 1/4-20 centre bolt is the ONLY pull, on a disc-spring stack with a spherical washer pair, snugged once;
  * three 1/4-28 push screws in the spider hub (upper_cage.quad_spider) carry 1/4" hardened balls that sit in
    three radial 90-degree vees with flat hardened flanks (Kelvin clamp: locates the holder sideways and in
    rotation with no friction and nothing to lock); knobs above the hub top;
  * the vees are in a hardened O1 plate screwed to the body top through +/-4 deg arc slots: clocking is set
    once at first collimation;
  * the body top is 0.44" lower to make room, and pocketed from the top between the vee lands.

Frame: inches in, mm out. Origin = where the tube axis meets the mirror's front surface;
tube axis = +Y toward the sky; focuser on -X; mirror front faces -X-Y.
"""
import math

import cadquery as cq

IN = 25.4
P = dict(
    minor=3.5,            # secondary minor axis (v2: 3.5", decided after the review)
    thick=0.70,           # INPUT: secondary thickness (3.5" diagonals are typically ~0.7")
    focal_ratio=3.9,
    pad_h=0.012,          # three contact pads set the RTV gap
    inset=0.12,           # carrier inset from the mirror edge along the minor axis
    inset_major=0.30,     # ...and along the major axis (it sits deeper, so needs more to stay in the shadow)
    carrier_t=0.25,       # carrier plate (1/4" 6061)
    body_r=1.50,          # body cylinder radius: inside the mirror's shadow even with the offset
    body_top=2.2225,      # body top face height above the origin (along Y) = hub underside - gap - vee plate (see J)
    dowel_dy=1.10,        # dowels at the holder axis, +/- this along the MINOR axis (2026-12-17: at +/-1.35 along the major axis the
    #                       lower one missed the body, x 1.64 against r 1.50, and the upper one ran into the 1/4-20 centre tap)
    dowel_deep=0.25,      # 1/8 x 1/2 dowels pressed this deep in the body, slip fit in the carrier
    scr_r=0.75, scr_seat=0.30,   # three #8-32 x 1/2 SHCS from the BODY side into the tapped carrier (the mirror covers the carrier's front):
    #                       a D0.30 access hole square to the 45 deg face, head seat this far above that face, key from the body's round side
    jig_clear=0.010,      # jig pocket clearance per side
    jig_pocket=0.375,     # jig pocket depth (mirror sits face down in it)
)
# hub joint (2026-12-12). Angles in the x-z plane from +X toward +Z, as in upper_cage.py.
J = dict(
    hub_y0=2.66,          # underside of the spider hub's bottom plate (upper_cage.quad_spider)
    hub_plate=0.30,       # hub bottom plate thickness
    hub_top=3.70,         # hub top (just under the upper ring)
    gap=0.25,             # hub underside to vee-plate top (the screws' free length; tilt room)
    plate_t=0.1875,       # vee plate: 3/16" O1, hardened 58-60 HRC after milling
    plate_r=1.38, plate_flat_x=-0.80,     # D outline: the 45-degree face cuts the body top off at x = -0.86
    vee_depth=0.11, vee_r=(0.78, 1.32),   # 90-degree vee, radial, flat flanks
    ball_d=0.25,          # hardened chrome-steel ball bonded in a cone seat in the screw tip
    r_push=1.05, push_ang=(0, 120, 240),  # 1/4-28 push screws; 90/210/330 would put a vee off the body top
    knob_d=0.75, knob_h=0.25,             # stays inside the secondary's shadow (r 1.43 < 1.526); the centring gauge has pockets over the knobs
    knob_gap=0.12,        # knob underside above the hub top at nominal height: the travel toward the primary (was 0.02: no room to set the height)
    bolt_len=1.50,        # centre bolt under the head: 1/4-20 x 1-1/2 (the 1-3/4 on the buy list bottomed in the tap before it clamped)
    clock_deg=4, clamp_r=0.45, clamp_ang=(60, 180, 300),   # 3x #8-32 SHCS through arc slots into the body
    tap_depth=0.60,       # 1/4-20 centre tap (the 45-degree face is 0.86" below the top on the axis)
    spring=(0.551, 0.106), sph_washer=(0.56, 0.25),        # 3x DIN 2093 14 x 7.2 x 0.5 (OD, stack h); spherical pair: sizes ASSUMED
    pocket_r=(0.72, 1.30), pocket_floor=0.40, rib_w=0.50,  # body pockets from the top, floor >= 0.40" off the 45-deg face
)
MAJOR = P["minor"] * math.sqrt(2)
OFFSET = P["minor"] / (4 * P["focal_ratio"])          # per-axis offset (toward primary, away from focuser)
OFF_MAJOR = OFFSET * math.sqrt(2)                     # the same offset measured along the major axis

U = cq.Vector(1, -1, 0).normalized()                  # in-plane major axis (toward the primary)
NB = cq.Vector(1, 1, 0).normalized()                  # mirror-back normal


def holder_axis_local():
    """Holder (tube) axis point in the mirror-centred local frame."""
    return -OFF_MAJOR, 0.0


def carrier_screws():
    """(x, y) of the three carrier screws in the mirror-centred frame."""
    ax, _ = holder_axis_local()
    return [(ax + P["scr_r"] * math.cos(math.radians(120 * k)), P["scr_r"] * math.sin(math.radians(120 * k))) for k in range(3)]


def carrier_flat():
    """Carrier in a mirror-centred frame: X = major axis toward the primary, Y = minor axis,
    Z = thickness; the pads touch the mirror back at Z = 0, plate from Z = pad_h up."""
    a = MAJOR / 2 - P["inset_major"]
    b = P["minor"] / 2 - P["inset"]
    t, ph = P["carrier_t"], P["pad_h"]
    c = cq.Workplane("XY").ellipse(a * IN, b * IN).extrude(t * IN).translate((0, 0, ph * IN))
    for k in range(3):                                  # pads, 0.35" dia, at 120 deg
        ang = math.radians(90 + 120 * k)
        px, py = 0.55 * a * math.cos(ang), 0.55 * b * math.sin(ang)
        c = c.union(cq.Workplane("XY").center(px * IN, py * IN).circle(0.175 * IN).extrude(ph * IN))
    for k in range(3):                                  # RTV wells, 0.5" dia x 0.04" deep
        ang = math.radians(30 + 120 * k)
        wx, wy = 0.55 * a * math.cos(ang), 0.55 * b * math.sin(ang)
        c = c.cut(cq.Workplane("XY").center(wx * IN, wy * IN).circle(0.25 * IN)
                  .extrude(0.04 * IN).translate((0, 0, ph * IN)))
    ax, _ = holder_axis_local()
    for sx, sy in carrier_screws():                     # 3x #8-32 tap (screws come from the body), clear of pads and wells
        c = c.cut(cq.Workplane("XY").center(sx * IN, sy * IN).circle(0.136 / 2 * IN).extrude(1 * IN))
    c = c.cut(cq.Workplane("XY").center(ax * IN, -P["dowel_dy"] * IN).circle(0.0635 * IN).extrude(1 * IN))
    c = c.cut(cq.Workplane("XY").center(ax * IN, P["dowel_dy"] * IN)
              .slot2D(0.25 * IN, 0.127 * IN, 90).extrude(1 * IN))
    return c


def jig_flat():
    """Jig base and bridge, flat, in the same mirror-centred frame."""
    a, b = MAJOR / 2 + P["jig_clear"], P["minor"] / 2 + P["jig_clear"]
    L, W = MAJOR + 1.4, P["minor"] + 1.8
    base = cq.Workplane("XY").rect(L * IN, W * IN).extrude(0.5 * IN)
    base = base.edges("|Z").fillet(0.25 * IN)
    base = base.cut(cq.Workplane("XY").ellipse(a * IN, b * IN).extrude(P["jig_pocket"] * IN)
                    .translate((0, 0, (0.5 - P["jig_pocket"]) * IN)))
    # finger notches at the major-axis ends to lift the mirror out (the bridge stands across the minor axis)
    for sy in (-1, 1):
        base = base.cut(cq.Workplane("XY").center(sy * a * IN, 0).circle(0.4 * IN)
                        .extrude(P["jig_pocket"] * IN).translate((0, 0, (0.5 - P["jig_pocket"]) * IN)))
    ax, _ = holder_axis_local()
    sy = W / 2 - 0.45
    for y in (-sy, sy):                                  # standoff holes (#8-32 tapped)
        base = base.cut(cq.Workplane("XY").center(ax * IN, y * IN).circle(0.136 / 2 * IN).extrude(0.5 * IN))
    bridge = cq.Workplane("XY").center(ax * IN, 0).rect(1.0 * IN, W * IN).extrude(0.25 * IN)
    bridge = bridge.edges("|Z").fillet(0.2 * IN)
    for y in (-P["dowel_dy"], P["dowel_dy"]):            # press-fit 1/8" pins
        bridge = bridge.cut(cq.Workplane("XY").center(ax * IN, y * IN).circle(0.1240 / 2 * IN).extrude(0.25 * IN))
    for y in (-sy, sy):
        bridge = bridge.cut(cq.Workplane("XY").center(ax * IN, y * IN).circle(0.177 / 2 * IN).extrude(0.25 * IN))
    return base, bridge


def place(solid_local, n0, mirror_centred=True):
    """Local frame -> tube frame. n0 = depth (in) of local Z=0 behind the mirror front along NB.
    Mirror-centred frames are shifted OFF_MAJOR along U (toward the primary)."""
    origin = NB * (n0 * IN) + (U * (OFF_MAJOR * IN) if mirror_centred else cq.Vector(0, 0, 0))
    plane = cq.Plane(origin=origin.toTuple(), xDir=U.toTuple(), normal=NB.toTuple())
    return cq.Workplane("XY").add(solid_local.val().moved(cq.Location(plane)))


def _pol(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def _ycyl(x, z, y0, h, r):
    """Cylinder along +Y from y0, height h."""
    return cq.Workplane("XZ").center(x * IN, z * IN).circle(r * IN).extrude(-h * IN).translate((0, y0 * IN, 0))


def vee_plate_flat():
    """Vee plate, sketch XY = tube (x, z), Z up from the plate's underside. Three radial 90-degree vees in the
    top face, centre clearance hole, three arc slots for the clamp screws (clocking +/- clock_deg)."""
    t = J["plate_t"]
    p = cq.Workplane("XY").circle(J["plate_r"] * IN).extrude(t * IN)
    p = p.intersect(cq.Workplane("XY").box(10 * IN, 10 * IN, 10 * IN).translate(((J["plate_flat_x"] + 5) * IN, 0, 0)))
    p = p.cut(cq.Workplane("XY").circle(0.281 / 2 * IN).extrude(t * IN))
    d, (r0, r1) = J["vee_depth"], J["vee_r"]
    for a in J["push_ang"]:
        # triangle in the (tangential, Z) plane, swept along the radius
        prism = (cq.Workplane("YZ").polyline([(-(d + 0.02) * IN, (t + 0.02) * IN), ((d + 0.02) * IN, (t + 0.02) * IN),
                                              (0, (t - d) * IN)]).close().extrude((r1 - r0) * IN)
                 .translate((r0 * IN, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a))
        p = p.cut(prism)
    for a0 in J["clamp_ang"]:
        for k in range(-2 * J["clock_deg"], 2 * J["clock_deg"] + 1):
            x, z = _pol(J["clamp_r"], a0 + k * 0.5)
            p = p.cut(cq.Workplane("XY").center(x * IN, z * IN).circle(0.177 / 2 * IN).extrude(t * IN))
    return p


def _flat_to_tube(flat, y0):
    """sketch (X, Y, Z up) -> tube (x, z, y up from y0). Mirrors Y so sketch +Y lands on tube +Z."""
    return flat.mirror("XZ").rotate((0, 0, 0), (1, 0, 0), -90).translate((0, y0 * IN, 0))


def ball_y():
    """Ball centre height: a ball of radius r in a 90-degree vee sits r*sqrt(2) above the apex."""
    return P["body_top"] + J["plate_t"] - J["vee_depth"] + J["ball_d"] / 2 * math.sqrt(2)


def height_range():
    """How far (in) the holder can be moved along the tube from nominal by turning all three push screws equally:
    up = toward the sky. Each limit by what stops it; the bolt keeps at least one diameter of thread going down."""
    r = J["ball_d"] / 2
    head = J["hub_y0"] + J["hub_plate"] + J["sph_washer"][1] + J["spring"][1]
    engaged = P["body_top"] - (head - J["bolt_len"])
    up = dict(ball_meets_tapped_hole=J["hub_y0"] - ball_y() - math.sqrt(r ** 2 - (0.213 / 2) ** 2),
              plate_screw_heads_meet_hub_if_clocked=J["gap"] - 0.164,
              bolt_bottoms_in_tap=J["tap_depth"] - engaged)
    down = dict(knob_meets_hub=J["knob_gap"], bolt_below_one_diameter_of_thread=engaged - 0.25)
    return dict(up_in=round(min(up.values()), 3), down_in=round(min(down.values()), 3), bolt_engaged_in=round(engaged, 3),
                up={k: round(v, 3) for k, v in up.items()}, down={k: round(v, 3) for k, v in down.items()})


def build():
    t = P["thick"]
    parts = {}
    m = cq.Workplane("XY").ellipse(MAJOR / 2 * IN, P["minor"] / 2 * IN).extrude(t * IN)
    parts["secondary_mirror"] = place(m, 0.0)
    parts["carrier"] = place(carrier_flat(), t)
    n_back = t + P["pad_h"] + P["carrier_t"]
    top = P["body_top"]
    cyl = (cq.Workplane("XZ").circle(P["body_r"] * IN).extrude(-(top + 4.0) * IN)
           .translate((0, -4.0 * IN, 0)))
    cutter = place(cq.Workplane("XY").box(30 * IN, 30 * IN, 30 * IN).translate((0, 0, -15 * IN)),
                   n_back, mirror_centred=False)
    body = cyl.cut(cutter)
    # pockets from the top between the vee lands; the floor follows the 45-degree face (step it when machining)
    r0, r1 = J["pocket_r"]
    ring = (cq.Workplane("XZ").circle(r1 * IN).circle(r0 * IN).extrude(-(top + 4.0) * IN).translate((0, -4.0 * IN, 0)))
    for a in J["push_ang"]:                               # solid lands under the three vees
        rib = (cq.Workplane("XY").box((r1 + 0.2) * IN, 20 * IN, J["rib_w"] * IN)
               .translate(((r1 + 0.2) / 2 * IN, 0, 0)).rotate((0, 0, 0), (0, 1, 0), -a))
        ring = ring.cut(rib)
    keep = place(cq.Workplane("XY").box(30 * IN, 30 * IN, 30 * IN).translate((0, 0, -15 * IN)),
                 n_back + J["pocket_floor"], mirror_centred=False)
    body = body.cut(ring.cut(keep))
    for a in J["clamp_ang"]:                              # #8-32 taps for the vee-plate clamp screws
        x, z = _pol(J["clamp_r"], a)
        body = body.cut(_ycyl(x, z, top - 0.25, 0.25, 0.136 / 2))
    body = body.cut(_ycyl(0, 0, top - J["tap_depth"], J["tap_depth"], 0.201 / 2))     # 1/4-20 centre tap
    nc = lambda x, y, n0, h, r: place(cq.Workplane("XY").center(x * IN, y * IN).circle(r * IN).extrude(h * IN), n0)   # square to the 45 deg face
    ax, _ = holder_axis_local()
    scr = dow = None
    for x, y in carrier_screws():
        body = body.cut(nc(x, y, n_back, P["scr_seat"], 0.177 / 2)).cut(nc(x, y, n_back + P["scr_seat"], 4.0, 0.15))
        s = nc(x, y, n_back + P["scr_seat"] - 0.5, 0.5, 0.082).union(nc(x, y, n_back + P["scr_seat"], 0.164, 0.135))
        scr = s if scr is None else scr.union(s)
    for y in (-P["dowel_dy"], P["dowel_dy"]):
        body = body.cut(nc(ax, y, n_back, P["dowel_deep"], 0.0625))
        d = nc(ax, y, n_back + P["dowel_deep"] - 0.48, 0.48, 0.0625)
        dow = d if dow is None else dow.union(d)
    parts["body"], parts["carrier_screws"], parts["carrier_dowels"] = body, scr, dow
    y_pt = top + J["plate_t"]                             # vee-plate top
    parts["vee_plate"] = _flat_to_tube(vee_plate_flat(), top)
    yb = ball_y()
    balls = screws = clamps = None
    for a in J["push_ang"]:
        x, z = _pol(J["r_push"], a)
        b = cq.Workplane("XY").sphere(J["ball_d"] / 2 * IN).translate((x * IN, yb * IN, z * IN))
        balls = b if balls is None else balls.union(b)
        y_tip = yb + 0.088                                # screw end face (ball seated in a 118-degree cone)
        sc = _ycyl(x, z, y_tip, J["hub_top"] + J["knob_gap"] - y_tip, 0.125).union(
            _ycyl(x, z, J["hub_top"] + J["knob_gap"], J["knob_h"], J["knob_d"] / 2))
        screws = sc if screws is None else screws.union(sc)
    for a in J["clamp_ang"]:
        x, z = _pol(J["clamp_r"], a)
        c = _ycyl(x, z, y_pt, 0.164, 0.135).union(_ycyl(x, z, top - 0.25, y_pt - top + 0.25, 0.082))   # head + shank into the body
        clamps = c if clamps is None else clamps.union(c)
    parts["balls"], parts["push_screws"], parts["plate_screws"] = balls, screws, clamps
    y_hp = J["hub_y0"] + J["hub_plate"]                   # top of the hub's bottom plate
    sw_d, sw_h = J["sph_washer"]
    sp_d, sp_h = J["spring"]
    bolt = (_ycyl(0, 0, y_hp + sw_h + sp_h - J["bolt_len"], J["bolt_len"], 0.125)
            .union(_ycyl(0, 0, y_hp + sw_h + sp_h, 0.25, 0.1875)))
    parts["centre_bolt"] = bolt
    parts["bolt_stack"] = (cq.Workplane("XZ").circle(sw_d / 2 * IN).circle(0.135 * IN).extrude(-sw_h * IN)
                           .translate((0, y_hp * IN, 0))
                           .union(cq.Workplane("XZ").circle(sp_d / 2 * IN).circle(0.142 * IN).extrude(-sp_h * IN)
                                  .translate((0, (y_hp + sw_h) * IN, 0))))
    return parts


DENS = dict(secondary_mirror=0.0806, carrier=0.0975, body=0.0975, vee_plate=0.283, balls=0.283, push_screws=0.283,
            plate_screws=0.283, carrier_screws=0.283, carrier_dowels=0.283, centre_bolt=0.283, bolt_stack=0.283)      # lb/in3 (glass 2.23 g/cc)
HUNG = ("secondary_mirror", "carrier", "body", "vee_plate", "plate_screws", "carrier_screws", "carrier_dowels", "centre_bolt")   # what hangs on the balls
EXTRA_LB = (0.04, 0.45, 1.0)   # heater, NTC, RTV: lb, x, y ASSUMED


def report(parts=None):
    """Weights (lb) and CG (x, y in the tube frame, y above the secondary centre) of each part and of what hangs
    on the balls; joint geometry for holder_joint_study.py."""
    parts = parts or build()
    rows = {}
    for k, p in parts.items():
        v = p.val()
        c = v.Center()
        rows[k] = dict(lb=round(v.Volume() / IN ** 3 * DENS[k], 3), cg_x=round(c.x / IN, 3), cg_y=round(c.y / IN, 3))
    items = [(rows[k]["lb"], rows[k]["cg_x"], rows[k]["cg_y"]) for k in HUNG] + [EXTRA_LB]
    w = sum(i[0] for i in items)
    return dict(parts=rows, hanging_lb=round(w, 3), hanging_cg_x=round(sum(i[0] * i[1] for i in items) / w, 3),
                hanging_cg_y=round(sum(i[0] * i[2] for i in items) / w, 3), extra_lb_assumed=EXTRA_LB[0],
                ball_plane_y=round(ball_y(), 4), r_push=J["r_push"], push_ang=list(J["push_ang"]),
                body_top_y=P["body_top"], vee_plate_top_y=round(P["body_top"] + J["plate_t"], 4))


def shadow_check(parts):
    """Project each part down the tube axis and compare with the mirror's shadow."""
    out = {}
    for k, p in parts.items():
        bb = p.val().BoundingBox()
        out[k] = dict(x=(round(bb.xmin / IN, 3), round(bb.xmax / IN, 3)),
                      z=(round(bb.zmin / IN, 3), round(bb.zmax / IN, 3)))
    return out


if __name__ == "__main__":
    parts = build()
    print(shadow_check(parts))
    print("mirror/carrier", round(parts["secondary_mirror"].intersect(parts["carrier"]).val().Volume(), 3),
          "carrier/body", round(parts["carrier"].intersect(parts["body"]).val().Volume(), 3))
    print("offset per axis", round(OFFSET, 3), "along major", round(OFF_MAJOR, 3))
    import json
    print(json.dumps(report(parts), indent=1))
