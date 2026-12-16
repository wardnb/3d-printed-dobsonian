"""
Parametric model of the 16" f/4 GoTo Dobsonian rebuild.

All inputs are in INCHES in the PARAMS block. Values marked ASSUMED are
placeholders until Nick measures the real parts; change them and re-run.

Outputs (in ./out):
  base.glb          ground board, rocker, az drive, alt drive (fixed frame)
  tube.glb          everything that tilts in altitude, modelled pointing
                    horizontally (+Y) with the altitude axis at the origin
  dob16_alt45.step  whole scope at 45 deg altitude, millimetres, for Fusion
  params.json       resolved dimensions + checks for the web viewer
"""
import json
import math
import os

import cadquery as cq

IN = 25.4  # mm per inch; the model is built in mm

# --------------------------------------------------------------------------
# PARAMS (inches, pounds)
# --------------------------------------------------------------------------
P = dict(
    # Optics (known)
    aperture=16.0,
    focal_ratio=3.9,          # Nick: mirror is about f/3.9 (confirm from Hubble test report ROC)
    secondary_minor=3.5,
    L_secondary_to_focus=13.2,    # PROVISIONAL 2026-12-13: the real Feather Touch stands 2.94 in above the board racked in (model had 1.4), so at 12.5 no corrector reached focus. 13.2 = mid-bracket for the ES HR, fine for a Paracorr 2, cone at the secondary 3.38 in (full aperture needs <= 13.65 with the 3.5 in mirror). FIX after the corrector is bought and measured; DO NOT CUT THE POLES before.
    #   was 12.5 from 2026-10-31 to 2026-12-13:     # 2026-10-31: was 11.9; moved out 0.6" so the ES HR corrector (focus ~35 mm outward, barrel 85 mm) has >= 13 mm of in-travel and its nose stays (nearly) out of the beam; Paracorr / no corrector need a 2" extension tube
    # Primary mirror (ASSUMED until measured)
    mirror_dia=16.0,          # Hubble Optics 16" f/4 sandwich: 406 mm
    mirror_thick=1.65,        # 42 mm (Hubble Optics spec)
    mirror_lb=23.0,           # MEASURED 2026-12-13, debonded, a little silicone left (Hubble spec 10.5 kg = 23.1)
    # Mirror cage as built by DobStuff (measured 2026-10-18, see docs/measurements.md)
    mirror_face_below_axis=None,  # None = solve for balance (the as-built axis is ~7" above the mirror face)
    alt_bearing_radius=14.0,      # DESIGN: rebuilt bearings (as-built DobStuff D is 12 3/16" radius)
    # Ring outline: from wooden_cage.step, which is the ORIGINAL UPPER RING (secondary cage), not the mirror box. The box's
    # rings share the 18" ID, the point and the 21.5" flats (tape); the back shape is ASSUMED the same until measured.
    mcage_ring_od=21.5,           # front quadrants are r 10.75 arcs; bearing-side flats at x = +/-10.75 (box taped 21 11/16 over the strips)
    mcage_flat_back_z=6.49,       # flats run from the bearing axis to 6.49" behind it (upper ring STEP; box ASSUMED)
    mcage_back_arc_r=15.706,      # back: one broad arc centred 4.96" ahead of the ring centre, corners at r 12.56 (upper ring STEP; box ASSUMED)
    mcage_back_arc_cz=4.96,
    mcage_point_radius=12.125,    # from Nick's wooden_cage.step (tip 12.125" from the ring centre); agrees with 10.25" hole + 1 13/16" to the tip
    mcage_flat_half_width=10.13,  # measured: 21 11/16" across the side strips' outer faces, minus the 18 mm strip
    mcage_ring_id=18.0,           # measured
    mboard_opening=10.0,          # ASSUMED (about 10" from a photo): the mirror board's central hole
    mcage_top_above_mirror=7.0,   # measured: top ring's top face above the mirror face
    mcage_height=12.8,            # measured: 11 3/8" between the boards + two 18 mm boards
    cell_depth=3.0,               # measured: mirror face down to the bottom of the cell triangle
    # Rocker / ground board (DESIGN, 2026-10-19: rebuild on the AltMill, see rocker.py)
    alt_pad_angle=30,             # alt rollers (were PTFE pads) +/-30 deg from the bottom of the bearing arc
    bearing_kind="rollers",       # "rollers" (R10 ball-bearing wheels on 6061 tracks, 2026-11-07) or "ptfe"
    alt_min_deg=15,               # lowest altitude with the front pad still under the arc (sets the D's chord offset)
    rocker_horn_angle=42,         # wall top follows the arc to here, then slopes to the end height
    rocker_inside_depth=26.0,     # between the end boards (box needs 22.9 tip to back + clearance)
    rocker_end_height=4.0,        # end boards, under the box's swing circle
    ground_ring_od=30.0,          # fixed az ring on the ground board: belt + tape on its rim, pads on its top
    ground_ring_id=23.0,
    ground_foot_radius=14.0,      # feet under the ring, on the three arms
    ground_pad_radius=12.75,      # az rollers (were PTFE pads) on the ring's 1/8 6061 track, under the rocker floor
    ply=0.709,                    # 18 mm Baltic birch
    # Upper cage (design)
    ring_id=17.5,
    ring_od=20.5,
    ring_thick=0.25,              # from upper_cage.py (v3: 1/4" slotted rings + inverted-V diagonals)
    ring_spacing=8.0,
    board_inner_from_axis=8.75,
    focuser_racked_in=2.9375,     # drawtube top above the BOARD, racked in: 3/16 base + 2.75 MEASURED 2026-12-13 (was 1.405 "spec")
    focuser_travel=2.0,           # MEASURED 2026-12-13 (2.75 -> 4.75 above the base); was 1.5
    focuser_drawtube_len=3.5,     # MEASURED 2026-12-13 by eye ("looks like 3.5"): its end is 3/4 in below the TOP of the base racked in (2.75 + 0.75), i.e. 0.56 below the board's outer face; was 4.49 from a spec guess
    # Truss (design)
    truss_pole_od=1.24,           # ORDERED 2026-11-03: Rock West 45562, 1.125 ID x 1.24 OD x 72", UD (was 1.25 x 0.062 nominal)
    truss_pole_id=1.117,          # MEASURED 2026-11-09 (tube 1: 1.10-1.12 around the bore, mostly 1.115-1.119; spec 1.125). Re-measure all 6 ends ≥ 1" deep
    plug_shank_d=1.100,           # plug shank: sized to the MINIMUM bore reading so it enters everywhere; 0-0.010" radial epoxy gap, the cone aligns
    truss_top_radius=9.6,
    truss_bottom_radius=10.68,    # narrow-pair layout only (historical); the stubs use mcage_tube_radii
    mcage_tube_od=1.772,          # measured 2026-10-19 (calipers): DobStuff struts 45 mm OD x 40 mm ID, ring holes 45 mm
    mcage_tube_wall=0.098,        # 2.5 mm wall
    mcage_tube_angles=(90, 210, 330),   # point hole at 90 (square to the bearings), back holes 30 deg off the bearing axis
    mcage_tube_radii=(10.25, 10.70, 10.70),     # front 10.25 MEASURED 2026-12-13 (= the STEP pilots); back 10.70: three readings 10.69-10.75 on the cage (the STEP said 10.625). Calipers or a photo survey before the poles are cut
    mcage_spacer_od=1.25,         # measured: seven short tubes between the two rings
    mcage_spacer_angles=(30, 60, 120, 150, 240, 270, 300),   # seven, read off the top-ring screws in the straight-down photo of 2026-12-13 (+/-4 deg; were 20 and 160 from an oblique photo): three across the back (270 side), two per side
    stub_proud=1.0,               # stub tubes stand this far above the top ring; sockets plug into them
    socket_node_above_stub=1.0,   # cone apex (truss node) above the stub top: room for the drawbolt thumbwheel pocket (2026-10-31)
    # Masses for balance (ASSUMED)
# BALANCE INPUTS, re-set 2026-12-13 from the solids (balance.py weighs every tube solid; run it after this script and
    # keep these lumps in step with its groups). The old list left out the focuser (3 lb), socket blocks, gib clamps,
    # collars, baffle, hub, cable and shroud and had the cell at 4.9 lb: the tube is ~93 lb, not 74, and was 137 in-lb top heavy.
    cell_lb=7.3, cell_cg_below_face=3.64,            # frame + bars + triangles + posts + hardware + fan
    mcage_lb_per_in=1.32, mcage_cg_below_mid=1.24,   # box 16.9 lb: 13.2 MEASURED 2026-12-13 (ply, 7 spacers, baffle, feet) + three stubs 2.0 + two back wings 1.9 - hooks 0.2; was 14.6 unweighed. CG ASSUMED
    bearings_lb=15.0, bearings_cg=-4.95,              # two SPOKED Ds (7.4 lb each since 2026-12-13) + track strips, CG from the axis (they move with the axis)
    sockets_lb=7.6, sockets_above_top=1.26,          # socket blocks + spigots + gib clamps + collars + board pins
    poles_lb=7.5, poles_cg_frac=0.577,               # poles, plugs, pair blocks + knobs, shroud 0.8 (ASSUMED), trunk cable; CG as a fraction from the box top to the cage
    upper_cage_lb=10.8, upper_cage_cg=0.26,          # rings, posts, diagonals, board, rails, spider, secondary + holder, baffle (finder and hub moved to the box 2026-12-13)
    finder_box_lb=2.2, finder_box_above_mid=0.9,     # Waypoint + cradle + USB hub on the belly side of the mirror box (upper_cage.FINDER_ON = "box")
    focuser_lb=2.15,                                 # Feather Touch + BA20FL base + screws: 974 g MEASURED 2026-12-13 (was 3.0)
    eyepiece_lb=3.3,                                 # HEAVIEST eyepiece + ES corrector (1.0)
    eyepiece_light_lb=2.5,                           # 1.5 lb (lightest 1.25 in eyepiece + corrector, ASSUMED) + a 1 lb BALLAST on the 2 in-1.25 in adapter (Nick 2026-12-13); the balance is solved with this one...
    balance_bias_in_lb=15.0,                         # ...to this much top-heavy, so every eyepiece keeps the alt train loaded one way (Backlash decision)
)

ASSUMED = [k for k in P if k in (
    "mirror_dia", "mirror_thick", "mirror_lb", "mirror_face_below_axis",
    "mcage_flat_back_z", "mcage_back_arc_r")]

# --------------------------------------------------------------------------
# Derived geometry (inches)
# --------------------------------------------------------------------------
FL = P["aperture"] * P["focal_ratio"]
R = P["alt_bearing_radius"]
y_sec_rel = FL - P["L_secondary_to_focus"]          # secondary above mirror face


def net_moment(s_, eyepiece=None):
    """lb-in about the altitude axis for mirror face s_ below it (+ = top heavy), with the heaviest eyepiece unless given."""
    top = -s_ + P["mcage_top_above_mirror"]
    bot = top - P["mcage_height"]
    mc_len = top - bot
    ring_lo = y_sec_rel - s_ - 4.5
    ep = P["eyepiece_lb"] if eyepiece is None else eyepiece
    m = [
        (P["mirror_lb"], -s_ - P["mirror_thick"] / 2),
        (P["cell_lb"], -s_ - P["cell_cg_below_face"]),
        (P["mcage_lb_per_in"] * mc_len, (top + bot) / 2 - P["mcage_cg_below_mid"]),
        (P["bearings_lb"], P["bearings_cg"]),
        (P["sockets_lb"], top + P["sockets_above_top"]),
        (P["poles_lb"], top + P["poles_cg_frac"] * (ring_lo - top)),
        (P["upper_cage_lb"], y_sec_rel - s_ + P["upper_cage_cg"]),
        (P["finder_box_lb"], (top + bot) / 2 + P["finder_box_above_mid"]),
        (P["focuser_lb"] + ep, y_sec_rel - s_),
    ]
    return sum(a * b for a, b in m), sum(a for a, _ in m)


s_dobstuff = 8.0
net_dobstuff, _ = net_moment(s_dobstuff)
if P["mirror_face_below_axis"] is None:
    lo, hi = 4.0, 30.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if net_moment(mid, P["eyepiece_light_lb"])[0] > P["balance_bias_in_lb"] else (lo, mid)
    s = round(lo, 2)
else:
    s = P["mirror_face_below_axis"]
y_mirror = -s
y_sec = FL - P["L_secondary_to_focus"] - s          # secondary centre
import upper_cage as _uc
y_ring_lo = y_sec - (_uc.I["ring_gap"] / 2 + _uc.T)   # lower ring outer face (7.5" gap + two 3/8" rings)
y_ring_hi = y_sec + (_uc.I["ring_gap"] / 2 + _uc.T)   # upper ring outer (sky) face
y_mcage_top = -s + P["mcage_top_above_mirror"]       # top ring's top face (below the axis in the rebuild)
y_mcage_bot = y_mcage_top - P["mcage_height"]          # mirror board's bottom face
mc_r = P["mcage_ring_od"] / 2

# swing radius of the lower tube and the altitude axis height that clears it
mcage_corner_r = math.hypot(P["mcage_ring_od"] / 2, P["mcage_flat_back_z"])          # back corners, 12.56"
swing = math.hypot(-y_mcage_bot, max(P["mcage_point_radius"], mcage_corner_r))
panel_x = P["mcage_flat_half_width"]              # side strip inner face, on the ring's flat
import rocker
G = rocker.derive(P, R, swing, panel_x)           # rocker, ground board and bearing numbers (rocker.py)
G["bearing_holes"] = rocker.bearing_holes(y_mcage_top - P["ply"])   # top holes follow the box side panel, not the axis
G["bearing_hole_span_in"] = round(max(h[0] for h in G["bearing_holes"]) - min(h[0] for h in G["bearing_holes"]), 2)
ground_top, rocker_floor_top, z_alt = G["ground_top"], G["floor_top"], G["z_alt"]
bearing_x = G["bearing_x"]                        # bearing mid-plane (two 18 mm layers on the strip's outer face)

# truss
tops = [30, 150, 270]             # pair blocks under the lower ring (upper_cage.APEX)
bots = [0, 60, 120, 180, 240, 300]


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)        # (x, z) around the tube axis


def base_xz(deg):
    """(x, z) of the stub tube at angle deg (the three socket positions, from the STEP)."""
    d = deg % 360
    for a, r in zip(P["mcage_tube_angles"], P["mcage_tube_radii"]):
        if abs((d - a + 180) % 360 - 180) < 1:
            return polar(r, a)
    return polar(P["truss_bottom_radius"], deg)


truss = []
for k, t in enumerate(tops):
    tx, tz = polar(P["truss_top_radius"], t)
    for b in (t - 30, t + 30):
        bx, bz = polar(P["truss_bottom_radius"], b)
        truss.append(((bx, y_mcage_top + P["stub_proud"] + P["socket_node_above_stub"], bz), (tx, y_ring_lo - 0.6, tz)))
pole_len = math.dist(*truss[0])

# alternative: zigzag (octahedral) truss, lower nodes shared by neighbouring pairs
zig_bots = list(P["mcage_tube_angles"])    # shared sockets on the three stub tubes
truss_zig = []
for t in tops:
    tx, tz = polar(P["truss_top_radius"], t)
    for b in (t - 60, t + 60):
        bx, bz = base_xz(b)
        truss_zig.append(((bx, y_mcage_top + P["stub_proud"] + P["socket_node_above_stub"], bz), (tx, y_ring_lo - 0.6, tz)))
pole_len_zig = math.dist(*truss_zig[0])

net, tube_lb = net_moment(s)
cw_arm = -(y_mcage_bot + 0.5)
counterweight = max(0.0, net / cw_arm)
cw_dobstuff = net_dobstuff / (s_dobstuff + P["cell_depth"] + 0.5)
eyepiece_zenith = z_alt + y_sec
nested_height = P["ply"] + (y_mcage_top - y_mcage_bot)

# drive ratios
# belt-on-rim drives (SiTech style): GT2 belt glued teeth-out round the bearing arc / ground ring,
# 20T pinion (0.5" pitch dia) on a 2:1 reduction from the gearbox (16:32)
PINION_PD, STAGE = 0.5, 2
alt_ratio = ((R + 0.06) / (PINION_PD / 2)) * STAGE
az_ratio = ((P["ground_ring_od"] / 2 + 0.06) / (PINION_PD / 2)) * STAGE


# --------------------------------------------------------------------------
# helpers (inputs in inches, output solids in mm)
# --------------------------------------------------------------------------
def v(*a):
    return cq.Vector(*[x * IN for x in a])


def box(cx, cy, cz, sx, sy, sz):
    return cq.Workplane("XY").box(sx * IN, sy * IN, sz * IN).translate(v(cx, cy, cz))


def ring_y(y0, thick, rin, rout):
    """Annulus around the Y (optical) axis, from y0 to y0+thick."""
    w = cq.Workplane("XZ").circle(rout * IN)
    if rin:
        w = w.circle(rin * IN)
    # XZ workplane extrudes toward -Y; flip so it grows +Y from y0
    return w.extrude(-thick * IN).translate(v(0, y0, 0))


def shield_y(y0, thick, rin):
    """DobStuff ring outline (from the upper-ring STEP; the box rings are assumed to match): flats on the bearing
    sides, r 10.75 front arcs to a point at +Z, one broad arc across the back. Local XZ-workplane coords are (X, Z)."""
    fx, fz = P["mcage_ring_od"] / 2, P["mcage_flat_back_z"]
    tip = P["mcage_point_radius"]; ar, acz = P["mcage_back_arc_r"], P["mcage_back_arc_cz"]
    # front arc meets the point line where the STEP puts it: (4.97, 9.53) on the r 10.75 circle
    pa = math.atan2(9.53, 4.97); qx, qz = fx * math.cos(pa), fx * math.sin(pa)
    ma = (pa + 0) / 2; mx, mz = fx * math.cos(ma), fx * math.sin(ma)
    w = (cq.Workplane("XZ").moveTo(fx * IN, 0).lineTo(fx * IN, -fz * IN)
         .threePointArc((0, (acz - ar) * IN), (-fx * IN, -fz * IN))
         .lineTo(-fx * IN, 0).threePointArc((-mx * IN, mz * IN), (-qx * IN, qz * IN))
         .lineTo(0, tip * IN).lineTo(qx * IN, qz * IN).threePointArc((mx * IN, mz * IN), (fx * IN, 0)).close())
    if rin:
        w = w.moveTo(0, 0).circle(rin * IN)      # 2026-12-13: without the moveTo the hole was centred on the OUTLINE's centroid, not the tube axis
    return w.extrude(-thick * IN).translate(v(0, y0, 0))


def cyl_y(y0, length, r, x=0, z=0):
    return cq.Workplane("XZ").circle(r * IN).extrude(-length * IN).translate(v(x, y0, z))


def cyl_x(x0, length, r, y=0, z=0):
    return cq.Workplane("YZ").circle(r * IN).extrude(length * IN).translate(v(x0, y, z))


def cyl_z(z0, length, r, x=0, y=0):
    return cq.Workplane("XY").circle(r * IN).extrude(length * IN).translate(v(x, y, z0))


def rod(p0, p1, r):
    a, b = cq.Vector(*[c * IN for c in p0]), cq.Vector(*[c * IN for c in p1])
    d = b - a
    solid = cq.Solid.makeCylinder(r * IN, d.Length, a, d.normalized())
    return cq.Workplane("XY").add(solid)


BIRCH = cq.Color(0.86, 0.72, 0.50)
ALU = cq.Color(0.74, 0.76, 0.79)
BLACK = cq.Color(0.12, 0.12, 0.13)
EBONY = cq.Color(0.05, 0.05, 0.05)
PTFE = cq.Color(0.95, 0.95, 0.93)
MIRROR = cq.Color(0.70, 0.85, 0.95)
MOTOR = cq.Color(0.30, 0.31, 0.33)
STRIP = cq.Color(0.80, 0.45, 0.20)
ELEC = cq.Color(0.20, 0.35, 0.55)

# --------------------------------------------------------------------------
# TUBE assembly (tilts). Local frame: alt axis = X, optical axis = +Y.
# --------------------------------------------------------------------------
tube = cq.Assembly(name="tube")

# primary mirror + cell
tube.add(cyl_y(y_mirror - P["mirror_thick"], P["mirror_thick"], P["mirror_dia"] / 2),
         name="primary_mirror", color=MIRROR)
import cell as _cell                                     # new 9-point flotation cell (cell.py)
_cp, _ = _cell.build()
for _k, _col in (("frame", ALU), ("triangles", ALU), ("edge_posts", ALU), ("guard_posts", ALU),
                 ("pivots", BLACK), ("pads", cq.Color(0.95, 0.95, 0.9)), ("collimation_bolts", BLACK), ("fan", BLACK),
                 ("disc_springs", cq.Color(0.8, 0.5, 0.1)), ("push_pads", BLACK), ("push_screws", BLACK), ("ribs", ALU),
                 ("bushings", cq.Color(0.75, 0.55, 0.3)), ("push_inserts", cq.Color(0.8, 0.7, 0.3))):
    tube.add(_cp[_k].translate(v(0, y_mirror, 0)), name="cell_" + _k, color=_col)

# mirror cage as DobStuff built it (measured 2026-10-18): an 18 mm shield-shaped top ring and mirror board,
# seven 1.25" spacer tubes between them, a narrow 18 mm strip on each side that the bearings bolt to (no
# side panels, strips flush with the ring flats), and three 45 mm holes at the STEP pilot positions for the strut tubes. For the truss, short stubs
# of those tubes stay in place and the socket blocks plug into their tops.
mc = shield_y(y_mcage_bot, P["ply"], P["mboard_opening"] / 2)                            # mirror board (was drawn with the top
                                                                                         # ring's 18" hole: the cell had nothing to bolt to)
for _a in _cell.C["tri_angles"]:                                                         # holes for the bolt bushings and push-screw inserts
    for _r, _d in ((_cell.C["r_bolt"], 0.5), (_cell.C["push_r"], 0.375)):
        _x, _z = polar(_r, _a)
        mc = mc.cut(cyl_y(y_mcage_bot - 0.1, P["ply"] + 0.2, _d / 2, _x, _z))
mc = mc.union(shield_y(y_mcage_top - P["ply"], P["ply"], P["mcage_ring_id"] / 2))         # top ring
import upper_cage
upper_cage.FCB.update(yh=(P["mcage_height"] - 2 * P["ply"]) / 2, T=P["ply"])
if upper_cage.FINDER_ON == "box":                                                        # finder cradle blocks: 2 x #10 FHCS through each board
    for _r in upper_cage.FCB["ring_screw_r"]:
        _x, _z = polar(_r, upper_cage.FCB["angle"])
        mc = mc.cut(cyl_y(y_mcage_bot - 0.1, P["mcage_height"] + 0.2, 0.201 / 2, _x, _z))
for sx in (-1, 1):                                                                       # side struts: 1/4-20 up through the top ring
    mc = mc.cut(cyl_y(y_mcage_top - P["ply"] - 0.1, P["ply"] + 0.2, rocker.STRUT["hole"] / 2, sx * rocker.STRUT["ring_x"], rocker.STRUT["ring_z"]))
for sx in (-1, 1):                                                                       # bearing side strips
    mc = mc.union(box(sx * (panel_x + P["ply"] / 2), (y_mcage_top + y_mcage_bot) / 2, 0,
                      P["ply"], y_mcage_top - y_mcage_bot, 3.0))
    # new back wing between the boards (2026-10-31, bearing_fe.py): widens the box side the D bolts to
    wz0, wz1 = G["wing_z"]; nz0, nz1, nd_ = G["wing_notch"]
    yb_, yt_ = y_mcage_bot + P["ply"], y_mcage_top - P["ply"]
    wing = box(sx * (panel_x + P["ply"] / 2), (yb_ + yt_) / 2, (wz0 + wz1) / 2, P["ply"], yt_ - yb_, wz1 - wz0)
    wing = wing.cut(box(sx * (panel_x + P["ply"] / 2), yt_ - nd_ / 2 + 0.05, (nz0 + nz1) / 2 - 0.05, P["ply"] + 0.1, nd_ + 0.1, nz1 - nz0 + 0.1))
    mc = mc.union(wing)
tubes = None
for a in P["mcage_spacer_angles"]:                                                       # seven short tubes
    x, z = polar(mc_r - 0.8, a)
    t_ = cyl_y(y_mcage_bot + P["ply"], y_mcage_top - y_mcage_bot - 2 * P["ply"], P["mcage_spacer_od"] / 2, x, z)
    tubes = t_ if tubes is None else tubes.union(t_)
for a in P["mcage_tube_angles"]:                                                         # three stub tubes
    x, z = base_xz(a)
    t_ = cyl_y(y_mcage_bot, y_mcage_top - y_mcage_bot + P["stub_proud"], P["mcage_tube_od"] / 2, x, z)
    tubes = t_ if tubes is None else tubes.union(t_)
tube.add(tubes, name="mirror_cage_tubes", color=cq.Color(0.72, 0.73, 0.75))
tube.add(mc, name="mirror_cage", color=BIRCH)
# light baffle: the kit's rolled plastic sheet (about 55 x 11.4 in). Its groove in the mirror board is 17.5 in across and
# 1/4 in wide, the lift-out cell is 17.5 in across: so since 2026-12-13 (Nick) the sheet stands at the groove's OUTER edge
# and is tacked round the inside of the top ring's 18 in hole (outer face r 9.0), 0.21 in clear of the cell. At 18 in it is
# ~1.5 in short of closing: a cover strip over the seam (not drawn). Thickness ASSUMED.
_lt = _cell.C["liner_t"]
_lin = cyl_y(y_mcage_bot + P["ply"], y_mcage_top - y_mcage_bot - P["ply"], P["mcage_ring_id"] / 2 - 0.01).cut(
    cyl_y(y_mcage_bot, y_mcage_top - y_mcage_bot + 1, P["mcage_ring_id"] / 2 - _lt))
tube.add(_lin, name="mirror_cage_liner", color=BLACK)

# trusses are separate assemblies so the viewer can swap them
def truss_assy(name, poles_list, bottom_angles, blk_w):
    a = cq.Assembly(name=name)
    blocks = None
    for b in bottom_angles:
        x, z = base_xz(b)
        # socket block: blk_w tangential x 1.6 radial x 1.2 tall, square to the radius, on the tube top
        y_top = y_mcage_top + P["stub_proud"]
        blk = (cq.Workplane("XY").box(1.6 * IN, 1.2 * IN, blk_w * IN)
               .rotate((0, 0, 0), (0, 1, 0), -b).translate(v(x, y_top + P["socket_node_above_stub"], z)))
        blk = blk.union(cyl_y(y_top - 1.5, 1.5, P["mcage_tube_od"] / 2 - P["mcage_tube_wall"] - 0.003, x, z))   # spigot into the stub bore
        blocks = blk if blocks is None else blocks.union(blk)
    a.add(blocks, name="truss_sockets_lower", color=ALU)
    poles = None
    for p0, p1 in poles_list:
        r_ = rod(p0, p1, P["truss_pole_od"] / 2)
        poles = r_ if poles is None else poles.union(r_)
    a.add(poles, name="truss_poles", color=BLACK)
    return a


truss_pairs = truss_assy("truss_pairs", truss, bots, 1.6)
truss_zigzag = truss_assy("truss_zigzag", truss_zig, zig_bots, 2.6)

# altitude bearings: drive side (+X) laminated, plain side (-X)
drive_b = rocker.bearing_outline(G, outer=1).translate(v(G["bearing_x_in"], 0, 0))      # rim + bar + web, chord past the axis
plain_b = rocker.bearing_outline(G, outer=-1).translate(v(-G["bearing_x_out"], 0, 0))
tube.add(drive_b, name="alt_bearing_drive", color=BIRCH)
tube.add(plain_b, name="alt_bearing_plain", color=BIRCH)
_st, G["strut_len"] = rocker.strut_parts(G, y_mcage_top, P["ply"])                        # side struts, D tip to the box's top ring
for _k, _s in _st.items():
    tube.add(_s, name=_k, color=BLACK if "screws" in _k else ALU)
# ebonystar running edges + encoder strip + cable groove on drive bearing
def rim(x_mid, width, r_out, r_in):
    w = (cq.Workplane("YZ").moveTo(0, -r_out * IN)
         .threePointArc((-r_out * IN, 0), (0, r_out * IN))
         .lineTo(0, r_in * IN).threePointArc((-r_in * IN, 0), (0, -r_in * IN)).close())
    return w.extrude(width * IN).translate(v(x_mid - width / 2, 0, 0))


_xi, _b = G["bearing_x_in"], G["bands"]
if G["kind"] == "rollers":        # 1/16 x 5/8 6061 roller track strips on both rims (2026-11-07)
    tube.add(rim(-(_xi + sum(G["run_band"]) / 2), 0.625, R + G["track_t"], R), name="track_plain", color=ALU)
    tube.add(rim(_xi + sum(G["run_band"]) / 2, 0.625, R + G["track_t"], R), name="track_drive", color=ALU)
else:
    tube.add(rim(-bearing_x, G["bearing_t"], R + 0.06, R), name="ebony_plain", color=EBONY)
    tube.add(rim(_xi + sum(_b["ebony"]) / 2, _b["ebony"][1] - _b["ebony"][0], R + 0.06, R), name="ebony_drive", color=EBONY)
# (no alt encoder tape since 2026-11-08: plate solving gives position; the "tape" rim band is spare)
tube.add(rim(_xi + sum(_b["belt"]) / 2, _b["belt"][1] - _b["belt"][0], R + 0.09, R), name="alt_belt_on_rim", color=BLACK)   # GT2 belt, 9 mm, teeth out

# upper cage: detailed parts from upper_cage.py (machining v1)
import upper_cage
cage_parts, _, _ = upper_cage.build()
cage_colors = dict(ring_lower=ALU, ring_upper=ALU, struts=ALU, board_rails=ALU, focuser_board=ALU,
                   spider_blocks=BLACK, pair_connectors_concept=cq.Color(0.85, 0.55, 0.25),
                   finder_cradle=ALU, finder_adjuster=ALU, finder_screws=BLACK, board_screws=BLACK, baffle=BLACK, baffle_clips=BLACK, baffle_screws=BLACK, waypoint_finder=cq.Color(0.55, 0.12, 0.12),
                   diagonal_tubes=cq.Color(0.6, 0.62, 0.65), diagonal_nodes=ALU)
for k, part in cage_parts.items():
    if k in ("spider_blocks", "pair_connectors_concept"):
        continue                                   # spider towers live in the spider assemblies; pair blocks in the truss (truss_joints.py)
    tube.add(part.translate(v(0, y_sec, 0)), name="cage_" + k, color=cage_colors[k])

if upper_cage.FINDER_ON == "box":                  # Waypoint cradle between the box's boards, under the tube (2026-12-13)
    _fc = upper_cage.finder_parts(upper_cage.finder_cradle("box"))
    for k, col in (("finder_cradle", ALU), ("finder_adjuster", ALU), ("finder_screws", BLACK), ("waypoint_finder", cq.Color(0.55, 0.12, 0.12))):
        tube.add(_fc[k].translate(v(0, (y_mcage_top + y_mcage_bot) / 2, 0)), name="box" + k.replace("waypoint_finder", "finder_waypoint"), color=col)

# (light baffle: upper_cage.baffle() since 2026-12-12, with its clips and vane slots)

# Feather Touch on the board (board inner face at x = -8.75)
bx = -(P["board_inner_from_axis"] + 0.125)
foc = cyl_x(bx - 0.125 - 0.1875, 0.1875, 1.85, y=y_sec)             # base: 3/16 in thick MEASURED 2026-12-13 (BA20FL; drawn round, really a 2.75 in-pattern square)
_bh = P["focuser_racked_in"] - 0.3 - 0.1875                             # body: from the base to the drawtube collar
foc = foc.union(box(bx - 0.125 - 0.1875 - _bh / 2, y_sec, 0, _bh, 3.3, 3.3))  # body
foc = foc.union(cyl_x(bx - 0.125 - P["focuser_racked_in"] - 0.3, 0.6, 1.2, y=y_sec))  # drawtube
KNOB_X = 0.1875 + 0.75 + 0.875   # knob shaft above the board: base (3/16 MEASURED) + 0.75 from the base to the coarse knob's lower edge (Nick 2026-12-13, confirmed) + knob radius
# knob shaft through the pinion housing on the body's side; 6-1/8 in tip to tip (Nick, by eye): coarse knob each end, fine knob outside one
foc = foc.union(cyl_y(y_sec - 2.8125, 5.625, 0.25, x=bx - 0.125 - KNOB_X, z=-1.45))
for yk in (y_sec - 2.8125, y_sec + 2.5125):                              # coarse knobs: 1.75 in dia MEASURED 2026-12-13 (were r 0.75 ASSUMED)
    foc = foc.union(cyl_y(yk, 0.3, 0.875, x=bx - 0.125 - KNOB_X, z=-1.45))
foc = foc.union(cyl_y(y_sec + 2.8125, 0.5, 0.625, x=bx - 0.125 - KNOB_X, z=-1.45))   # fine knob: 1.25 in dia MEASURED; knob lengths and sideways offset still ASSUMED
tube.add(foc, name="feather_touch", color=BLACK)
tube.add(cyl_x(bx - 0.125 - P["focuser_racked_in"] - 2.6, 2.3, 1.1, y=y_sec),
         name="eyepiece", color=MOTOR)

# secondary mirror (elliptical flat at 45 deg) + holder + spider
minor = P["secondary_minor"]
# self-aligning secondary holder (secondary_holder.py): mirror bonded to a carrier in a jig,
# carrier dowelled to a 45-degree body, offset built in
import secondary_holder as sh
sh.P["focal_ratio"] = P["focal_ratio"]
sh.P["minor"] = P["secondary_minor"]
hparts = sh.build()
tube.add(hparts["secondary_mirror"].translate(v(0, y_sec, 0)), name="secondary_mirror", color=MIRROR)
tube.add(hparts["carrier"].translate(v(0, y_sec, 0)), name="secondary_carrier", color=ALU)
tube.add(hparts["body"].translate(v(0, y_sec, 0)), name="secondary_body", color=BLACK)
for _k, _col in (("vee_plate", cq.Color(0.45, 0.47, 0.5)), ("balls", cq.Color(0.85, 0.86, 0.88)), ("push_screws", BLACK),
                 ("plate_screws", BLACK), ("centre_bolt", cq.Color(0.55, 0.57, 0.6)), ("bolt_stack", cq.Color(0.8, 0.5, 0.1))):
    tube.add(hparts[_k].translate(v(0, y_sec, 0)), name="secondary_" + _k, color=_col)   # hub joint (secondary_holder.J)
# Destiny option only: a 3/4" stalk from the holder body up to the spider hub (a 1/4" stalk
# this long would flex ~0.4 mm at the focal plane between horizon and zenith)
_stalk = cyl_y(y_sec + sh.P["body_top"], y_ring_hi + 0.875 - y_sec - sh.P["body_top"], 0.375)

vanes = cyl_y(y_ring_hi + 0.125, 1.5, 0.65)
for t in tops:
    tip = polar(P["ring_id"] / 2, t)
    hub = polar(0.6, t + 120)
    mid_ang = math.radians(t + 50)
    mid = (4.6 * math.cos(mid_ang), 4.6 * math.sin(mid_ang))
    arc = (cq.Workplane("XY").moveTo(hub[0] * IN, hub[1] * IN)
           .threePointArc((mid[0] * IN, mid[1] * IN), (tip[0] * IN, tip[1] * IN)))
    wire = arc.val()
    thick = cq.Workplane("XY").add(cq.Wire.assembleEdges([wire])).toPending().offset2D(0.03125 * IN)
    vane = thick.extrude(1.5 * IN)
    vane = vane.rotate((0, 0, 0), (1, 0, 0), 90)       # XY plane -> XZ, extrude -> -Y
    vanes = vanes.union(vane.translate(v(0, y_ring_hi + 1.625, 0)))
spider_curved = cq.Assembly(name="spider_curved")
spider_curved.add(vanes, name="destiny_curved_3vane", color=BLACK)
spider_curved.add(cage_parts["spider_blocks"].translate(v(0, y_sec, 0)), name="towers_curved", color=ALU)
spider_curved.add(_stalk, name="secondary_stalk", color=BLACK)

wire_parts, wire_runs = upper_cage.wire_spider()
spider_wire = cq.Assembly(name="spider_wire")
WIRE = cq.Color(0.85, 0.86, 0.88)
for k, col in (("hub", BLACK), ("wires", WIRE), ("studs", cq.Color(0.55, 0.57, 0.6)), ("extensions", ALU)):
    spider_wire.add(wire_parts[k].translate(v(0, y_sec, 0)), name="wire_" + k, color=col)

# quad spider (chosen): 0.020" stainless vanes on the quad towers, hub = holder top plate
quad_parts, quad_info = upper_cage.quad_spider()
spider_quad = cq.Assembly(name="spider_quad")
for k, col in (("hub", BLACK), ("vanes", WIRE), ("studs", cq.Color(0.55, 0.57, 0.6))):
    spider_quad.add(quad_parts[k].translate(v(0, y_sec, 0)), name="quad_" + k, color=col)

# --------------------------------------------------------------------------
# BASE assembly (fixed). World: ground at z=0, alt axis at (0,0,z_alt).
# --------------------------------------------------------------------------
base = cq.Assembly(name="base")

# rocker, ground board, drives and brackets from rocker.py (see its docstring for the layout)
_COL = dict(BIRCH=BIRCH, ALU=ALU, BLACK=BLACK, PTFE=PTFE, MOTOR=MOTOR, STRIP=STRIP, ELEC=ELEC, STEEL=cq.Color(0.45, 0.45, 0.5))
rocker_solids, rocker_flats, rocker_holes = rocker.build(G)
for _name, (_solid, _c) in rocker_solids.items():
    base.add(_solid, name=_name, color=_COL[_c])
bearing_lb_each = rocker.bearing_area_in2(G) * G["bearing_t"] * 0.0243

# --------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------
out = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(out, exist_ok=True)
base.save(os.path.join(out, "base.glb"))
tube.save(os.path.join(out, "tube.glb"))
truss_pairs.save(os.path.join(out, "truss_pairs.glb"))
truss_zigzag.save(os.path.join(out, "truss_zigzag.glb"))
spider_curved.save(os.path.join(out, "spider_curved.glb"))
spider_quad.save(os.path.join(out, "spider_quad.glb"))
spider_wire.save(os.path.join(out, "spider_wire.glb"))

checks = dict(
    focal_length_in=FL,
    z_alt_axis_in=round(z_alt, 2),
    lower_tube_swing_radius_in=round(swing, 2),
    secondary_y_in=round(y_sec, 2),
    truss_pole_length_in=round(pole_len, 2),
    truss_zigzag_pole_length_in=round(pole_len_zig, 2),
    eyepiece_height_zenith_in=round(eyepiece_zenith, 1),
    nested_transport_height_in=round(nested_height, 1),
    rocker_wall_height_at_pads_in=round(G["h_pad"], 2),
    rocker_wall_height_horns_in=round(G["h_horn"], 2),
    rocker_overall_height_in=round(G["rocker_top"], 2),
    rocker_inside_width_in=round(G["inside_w"], 2),
    rocker_box_clearance_in=round(G["box_clearance"], 2),
    rocker_floor_in=(round(G["floor_w"], 2), round(G["floor_l"], 2)),
    rocker_end_height_in=(G["end_h"], round(G["end_h_max"], 2)),
    bearing_chord_offset_in=round(G["chord_e"], 2),
    bearing_above_box_top_ring_in=round(-y_mcage_top + G["chord_e"], 2),
    bearing_lb_each=round(bearing_lb_each, 2),
    min_altitude_deg=G["alt_min"],
    mirror_face_below_axis_in=s,
    tube_weight_lb=round(tube_lb, 1),
    net_moment_lb_in=round(net, 0),
    net_moment_light_eyepiece_lb_in=round(net_moment(s, P["eyepiece_light_lb"])[0], 0),
    dobstuff_layout_counterweight_lb=round(cw_dobstuff, 1),
    counterweight_lb_at_mirror_end=round(counterweight, 1),
    counterweight_arm_in=round(cw_arm, 1),
    alt_external_ratio=round(alt_ratio, 0),
    az_external_ratio=round(az_ratio, 0),
)
# coma corrector fit at the focuser (2026-10-31): distances from the tube axis, inches
_L = P["L_secondary_to_focus"]
_rack_in = P["board_inner_from_axis"] + 0.25 + P["focuser_racked_in"]      # drawtube top, racked in
_rack_out = _rack_in + P["focuser_travel"]
_dt_len = P["focuser_drawtube_len"]                                          # MEASURED 2026-12-13 (was racked_in + 1.55, a spec figure)
_beam_r = P["mirror_dia"] / 2
_cc = {}
for _H in (57, 67, 76):          # ES HR: focal plane height above the barrel shoulder, mm (not published; bracketed)
    _sh = _L + 35 / 25.4 - _H / 25.4
    _cc[f"es_H{_H}"] = dict(spare_in_travel_mm=round((_sh - _rack_in) * 25.4, 1),
                            spare_out_travel_mm=round((_rack_out - _sh) * 25.4, 1),
                            nose_into_beam_in=round(max(0.0, _beam_r - (_sh - 85 / 25.4)), 2),
                            drawtube_into_beam_in=round(max(0.0, _beam_r - (_sh - _dt_len)), 2))
_sh = _L - 19 / 25.4             # Paracorr 2: ~19 mm in-travel vs a shoulder-plane eyepiece
_cc["paracorr"] = dict(spare_out_travel_mm=round((_rack_out - _sh) * 25.4, 1),
                       with_1in_extension_spare_out_mm=round((_rack_out - (_sh - 1.0)) * 25.4, 1))
_cc["no_corrector_spare_out_mm"] = round((_rack_out - _L) * 25.4, 1)
checks["coma_corrector_fit"] = _cc
rocker_json = {k: val for k, val in G.items() if isinstance(val, (int, float, str, tuple, list, dict))}
json.dump(dict(params=P, assumed=ASSUMED, checks=checks, rocker=rocker_json, rocker_holes=rocker_holes,
               frame=dict(z_alt=z_alt, y_sec=y_sec, y_mirror=y_mirror,
                          y_ring_hi=y_ring_hi, y_ring_lo=y_ring_lo,
                          y_mcage_top=y_mcage_top, y_mcage_bot=y_mcage_bot,
                          focuser_x=bx - 0.125 - P["focuser_racked_in"] - 1.0,
                          bearing_x=bearing_x, R=R, bearing_x_in=G["bearing_x_in"], bearing_x_out=G["bearing_x_out"],
                          stub_xz={str(a): base_xz(a) for a in P["mcage_tube_angles"]})),
          open(os.path.join(out, "params.json"), "w"), indent=2)
print(json.dumps(checks, indent=2))

# full-scope STEP of the CHOSEN configuration (four-vane spider, wide-pair truss with its real joints), written last
# because truss_joints reads params.json. assembly_audit.py tests it for parts that touch nothing.
import truss_joints as _tj
import cables as _cables
_D = json.load(open(os.path.join(out, "params.json")))
_cb, _ct = _cables.build(_D, _tj)                  # cables, the two trunk posts and the cage USB hub (2026-12-13): STEP only;
_CCOL = cq.Color(0.85, 0.45, 0.10)                 # build_site.py adds them to the viewer's GLBs
full = cq.Assembly(name="dob16")
for _k, _s in _cb.items():
    base.add(_s, name=_k, color=_CCOL if _k.startswith("cable_") else ALU)
base.save(os.path.join(out, "base.glb"))          # again, now with the rocker's cables (the tube's go into truss_zigzag.glb)
for _k, _s in _ct.items():
    tube.add(_s, name=_k, color=_CCOL if _k.startswith("cable_") else (ALU if "post" in _k else BLACK))
full.add(base, name="base")
tube.add(_tj.build_viewer(), name="truss")
tube.add(spider_quad, name="spider")
full.add(tube, name="tube", loc=cq.Location(v(0, 0, z_alt), (1, 0, 0), 45))
full.save(os.path.join(out, "dob16_alt45.step"))
