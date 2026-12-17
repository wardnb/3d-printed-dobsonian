"""Rocker, ground board and the rebuilt 14" D bearings (design, 2026-10-19).

Inches in, mm solids out (IN = 25.4). World frame: ground z = 0, azimuth axis = Z, altitude axis along X at
z = z_alt, +Y = the direction the tube points at the horizon (front), -Y = mirror end at the horizon (back).
The drive side is +X; the focuser is on -X.

derive(P, R, swing, panel_x) -> G   all the numbers the rocker needs, from the model's params and the box
bearing_outline(G)                   D bearing as a 2D solid in the tube frame (for dob_model and the DXF)
build(G) -> (solids, flats)          world-frame solids for the base assembly and 2D flats for export_rocker.py
"""
import math
import cadquery as cq

IN = 25.4


def v(*a):
    return cq.Vector(*[x * IN for x in a])


def box(cx, cy, cz, sx, sy, sz):
    return cq.Workplane("XY").box(sx * IN, sy * IN, sz * IN).translate(v(cx, cy, cz))


def cyl_z(z0, length, r, x=0, y=0):
    return cq.Workplane("XY").circle(r * IN).extrude(length * IN).translate(v(x, y, z0))


def cyl_x(x0, length, r, y=0, z=0):
    return cq.Workplane("YZ").circle(r * IN).extrude(length * IN).translate(v(x0, y, z))


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


# --------------------------------------------------------------------------
def derive(P, R, swing, panel_x):
    """All rocker/bearing numbers (inches). P = dob_model params, R = bearing radius, swing = lower tube swing
    radius about the altitude axis, panel_x = inner face of the box's side strips."""
    ply = P["ply"]
    G = dict(ply=ply, R=R, swing=swing)
    # --- bearings: two laminated 18 mm layers bolted to the side strips' outer faces
    G["bearing_t"] = 2 * ply                                   # 1.418
    G["bearing_x_in"] = panel_x + ply                          # inner face = strip outer face (10.84)
    G["bearing_x_out"] = G["bearing_x_in"] + G["bearing_t"]    # 12.26
    G["bearing_x"] = G["bearing_x_in"] + G["bearing_t"] / 2    # mid-plane
    # straight edge pushed past the axis plane so the front pad stays under the arc down to alt_min
    G["pad_angle"] = P["alt_pad_angle"]
    G["alt_min"] = P["alt_min_deg"]
    G["chord_e"] = R * math.sin(math.radians(G["pad_angle"] - G["alt_min"]))   # 3.62 for 30/15
    G["rim_w"] = 2.6                                           # running rim width (radial)
    G["bar_w"] = 1.2                                           # bar along the straight edge
    G["web_w"] = 3.0                                           # vertical web on the box's side strip
    # box side the D bolts to: the existing 3" strip (z +/-1.5) + a new 18 mm back wing between the boards (2026-10-31)
    G["box_inside_h"] = P["mcage_height"] - 2 * ply            # 11.38 (measured 11 3/8)
    G["wing_z"] = (-6.4, -1.5)                                 # to the end of the boards' side flat (z -6.49, ASSUMED)
    # bearing kind (2026-11-07): "rollers" = R10 ball-bearing wheels on an aluminium track (adopted), "ptfe" = the
    # earlier PTFE-on-laminate pads (kept for comparison; Ebony Star is discontinued)
    G["kind"] = P.get("bearing_kind", "rollers")
    rollers = G["kind"] == "rollers"
    # drive-side rim bands, inboard -> outboard (x from the inner face); the running band is the roller track
    # (1/16 x 5/8 6061 strip bonded to the rim) or the Ebony Star laminate
    bands = ([("bare", 0.16), ("belt", 0.36), ("track", 0.63), ("tape", 0.26)] if rollers      # "tape" = spare band since 2026-11-08 (no alt encoder)
             else [("bare", 0.15), ("belt", 0.36), ("ebony", 0.64), ("tape", 0.26)])
    x = 0.0
    G["bands"] = {}
    for name, w in bands:
        G["bands"][name] = (x, x + w)
        x += w
    assert x <= G["bearing_t"] + 1e-6, "rim bands exceed the bearing thickness"
    eb = G["bands"]["track" if rollers else "ebony"]
    G["run_band"] = eb
    G["pad_x"] = G["bearing_x_in"] + (eb[0] + eb[1]) / 2          # running band (and wall) centre, ~11.675
    G["pad_w"] = 0.55                                              # PTFE pad width, inside the Ebony band
    # --- rocker walls sit centred under the pads
    G["wall_in"] = G["pad_x"] - ply / 2
    G["wall_out"] = G["wall_in"] + ply
    G["box_clearance"] = G["wall_in"] - G["bearing_x_in"]          # wall inner face to the box strip
    G["inside_w"] = 2 * G["wall_in"]
    # --- heights
    G["arm_t"] = ply                                               # ground board arms + hub: the same 18 mm birch (was 0.75: the lower
                                                                   # ring layer between the arms must be flush with them)
    G["foot_h"] = 0.75
    G["ring_z0"] = G["foot_h"] + G["arm_t"]                        # ground ring bottom, 1.5
    G["ground_top"] = G["ring_z0"] + ply                           # ring top (az running surface), 2.21
    # Az rim bands on the upper ring layer (2026-12-13): the BRAKE band is now on top and the belt under it. With the belt
    # on top and the pad just under it, lifting the rocker off its pivot post drove the pad into the belt
    # (motion_sweep.py setup move). The belt's lower edge stays 0.13 above the arm tops (the pinion passes over the arm ends).
    G["az_pad_z"] = (G["ground_top"] - 0.19, G["ground_top"] - 0.03)
    G["az_belt_z"] = (G["ground_top"] - 0.58, G["ground_top"] - 0.22)
    G["az_pad_t"] = 0.15
    # --- rollers (roller_study.py): R10 bearing 5/8 x 1-3/8 x 11/32 on a 5/8 shoulder bolt in a 6061 block
    G["roller_od"], G["roller_w"], G["axle_d"] = 1.375, 0.344, 0.625
    G["track_t"] = 0.0625                                          # alt: 1/16 x 5/8 strip on the rim
    G["az_track_t"] = 0.125                                        # az: 1/8 plate ring on the ground ring
    G["blk_w"], G["blk_l"] = 1.4, 2.0                              # block: across the roller axis x along it... see build()
    G["axle_from_top"] = 0.45                                      # roller protrudes od/2 - 0.45 = 0.24 past the block
    G["slot_w"] = 0.45
    G["slot_d"] = round(G["axle_from_top"] + G["roller_od"] / 2 + 0.05, 2)   # 1.19: the roller + 0.05 clearance
    G["blk_h_alt"], G["blk_h_az"] = 2.2, 1.5                       # az: 0.31 bridge over the slot (was 1.1: the slot cut it in two)
    G["blk_bolt_in"] = 0.25                                        # cross bolts mid-way down the saddle (was 0.30: 0.07 in of metal left to the cheek's edge)
    G["saddle_d"] = 0.5                                            # alt block straddles the wall top this deep
    G["tab_t"], G["tab_clear"] = 0.125, 0.05                       # 1/8 Al lateral tab + 1/16 PTFE, 0.05 off the D's face
    G["az_blk_below_floor"] = G["blk_h_az"] - ply                  # the az block hangs through a floor cutout, 0.39 below
    G["az_stack"] = G["az_track_t"] + G["az_blk_below_floor"] + (G["roller_od"] / 2 - G["axle_from_top"])
    G["floor_z0"] = G["ground_top"] + (G["az_stack"] if rollers else G["az_pad_t"])   # rocker floor underside
    G["floor_top"] = G["floor_z0"] + ply
    G["z_alt"] = G["floor_top"] + swing + 0.5                      # 0.5 under the box at the bottom of its swing
    G["h_alt"] = G["z_alt"] - G["floor_top"]                       # axis above the floor top
    # --- wall profile (h above the floor top)
    G["arc_r"] = R + 0.4                                           # wall top edge between the pads
    G["lam_t"] = 0.06                                              # Ebony Star laminate on the rim
    G["pad_seat_r"] = R + G["lam_t"] + 0.19                        # 3/16 PTFE pad: top on the laminate
    G["pad_len"] = 1.6
    # roller stations at +/-pad_angle: contact on the strip, axle od/2 further out, block below, saddle on the wall
    G["r_track"] = R + G["track_t"]
    G["r_axle"] = G["r_track"] + G["roller_od"] / 2
    G["r_blk_top"] = G["r_axle"] - G["axle_from_top"]              # R + 0.30: 0.2 under the belt teeth
    G["r_blk_bot"] = G["r_blk_top"] + G["blk_h_alt"]
    G["r_notch"] = G["r_blk_bot"] - G["saddle_d"]                  # wall top inside the notch, R + 2.0
    G["blk_bolt_r"] = G["r_notch"] + G["blk_bolt_in"]                          # two 1/4-20 cross bolts through block cheeks + wall
    G["horn_angle"] = P["rocker_horn_angle"]
    G["depth"] = P["rocker_inside_depth"]
    G["L"] = G["depth"] + 2 * ply                                  # walls run the full floor length
    G["end_h"] = P["rocker_end_height"]
    G["h_pad"] = G["h_alt"] - R * math.cos(math.radians(G["pad_angle"]))
    G["h_dip"] = G["h_alt"] - G["arc_r"]
    G["h_horn"] = G["h_alt"] - G["arc_r"] * math.cos(math.radians(G["horn_angle"]))
    G["y_horn"] = G["arc_r"] * math.sin(math.radians(G["horn_angle"]))
    # electronics on the floor (x0, x1, y0, y1, height), lids (x0, x1, y0, y1, underside), cable holes: see build()
    G["elec"] = dict(sitech=(0.6, 5.128, -12.0, -5.7, 0.83), boost=(-2.7, 0.2, -12.8, -9.9, 1.3),
                     minipc=(0.6, 5.76, 9.41, 12.6, 0.72), powerbox=(-2.2, 0.4, 8.7, 12.6, 1.0), pd_adapter=(6.25, 7.15, 10.4, 12.8, 0.8),
                     lids=[(0.2, 5.55, -13.0, -5.4, 1.125), (-2.7, 6.1, 8.4, 13.0, 1.25)])      # undersides = stock standoff lengths
    G["enc_hole"] = (5.9, -6.3, 0.25)                                               # az encoder lead up through the floor
    _slope = (G["h_horn"] - G["end_h"]) / (G["L"] / 2 - G["y_horn"])
    G["lead_hole"] = (G["y_horn"] + 0.4 - 0.1875 - 0.20 - 0.01, 1.5, 0.45)   # low, under the horn post: higher up the box passes 0.07 in from a cable on the wall (cables.py)
    G["grommets"] = dict(drive=[(4.12, 2.97, 0.375), (5.17, 2.97, 0.375)],          # az motor; alt motor + home switch
                         plain=[(-11.6, 2.47, 0.30), G["lead_hole"]])                # battery lead; lead to the altitude axis
    G["y_pad"] = R * math.sin(math.radians(G["pad_angle"]))
    # end boards must stay under the box's swing circle (0.3 clearance)
    d = G["depth"] / 2
    G["end_h_max"] = G["h_alt"] - math.sqrt(swing ** 2 - d ** 2) - 0.3
    # --- floor
    G["floor_w"] = 2 * G["wall_out"]
    G["floor_l"] = G["L"]
    # --- ground board
    G["ring_od"] = P["ground_ring_od"]
    G["ring_id"] = P["ground_ring_id"]
    G["foot_r"] = P["ground_foot_radius"]
    G["az_pad_r"] = P["ground_pad_radius"]
    G["ground_angles"] = (90, 210, 330)
    G["az_roller_angles"] = (45, 135, 225, 315)                    # four rollers at the floor's corners (clear of the end boards)
    G["pivot_d"] = 0.375
    # --- drives
    G["pinion_pd"] = 0.5
    G["cap_z"] = G["z_alt"] - R - 0.09 - G["pinion_pd"] / 2        # alt pinion axis, under the rim at theta = 0
    G["alt_head_angle"] = -50                                      # (unused since 2026-11-08: no alt tape head)
    G["lateral_stop_angle"] = G["pad_angle"] + 7                   # PTFE stop just ahead of the front pad
    G["az_y"] = 6.0                                                # az pinion station (drive.py): the arm's tail stays outboard of the drive wall
    G["az_pinion_r"] = G["ring_od"] / 2 + 0.09 + G["pinion_pd"] / 2
    G["az_pinion_xy"] = (math.sqrt(G["az_pinion_r"] ** 2 - G["az_y"] ** 2), G["az_y"])
    G["az_ratio"] = ((G["ring_od"] / 2 + 0.06) / (G["pinion_pd"] / 2)) * 2
    G["alt_ratio"] = ((R + 0.06) / (G["pinion_pd"] / 2)) * 2
    # overall
    G["rocker_top"] = G["floor_top"] + G["h_horn"]
    return G


# --------------------------------------------------------------------------
# D-to-box joint (2026-10-31, bearing_fe.py): the D bolts to the box side = the existing 3" strip + a new 18 mm back
# wing (z -6.4 .. -1.5, between the boards). Tube-frame (y, z, dia, kind). Dowels: 3/8 steel pins pressed into the D,
# running in 3/8 ID x 1/2 OD steel drill bushings set blind in the panel. Bolts: 1/4-20 into threaded inserts in the
# panel (drill the panel through the D as a template). See bearing_fe.WING_FASTENERS for the FE copy.
def _rim_y(z, r=12.7):
    return -math.sqrt(r * r - z * z)


PANEL_EDGE = 0.75           # top holes at least this far below the side panel's top edge (the top ring's underside)


D_BOLT_HOLE = 0.281      # 1/4-20 clearance in the Ds (was 0.26): glued-in wood inserts wander ~0.015; the two 3/8 dowels locate, the bolts only clamp

def bearing_holes():
    """D-to-box holes in the tube frame (y, z, dia, kind), since the new box (2026-12-17) has full side panels: two dowels and four
    bolts on the rim, two bolts on the web. box_bearing_fe.py: windup 0.017 in/in-lb at 15 deg, 3 g bolt 116 lb."""
    return ([(_rim_y(5.8), z, 0.375, "dowel") for z in (5.8, -5.8)] + [(_rim_y(q), s * q, D_BOLT_HOLE, "bolt") for q in (8.0, 3.2) for s in (1, -1)]
            + [(-6.2, 0.9, D_BOLT_HOLE, "bolt"), (-6.2, -0.9, D_BOLT_HOLE, "bolt")])


BEARING_HOLES = bearing_holes()


D_CBORE = (0.625, 0.30)     # counterbore for the six D-to-box bolt heads, in the D's OUTER face (2026-12-13): the lateral tabs, the
#                             parking block, the home switch and arm plate A all run 0.05-0.16 in off that face, so no head may stand proud


# Spoked D (Nick 2026-12-13, antique look): a hub on the altitude axis and ONE spoke each side of the web at 38 deg, rim unchanged.
# The old box's 210/330 deg socket blocks and gib knobs stood (the new corner blocks are trimmed at x 10.75) through the D's plane at D-frame y -3.6..-1.7, z -6.7..-4.2
# (49-76 deg from the web, r 5.5-6.9): a spoke there (the first try, 38 + 70 deg) cut the knobs; nothing may go between
# ~45 and ~86 deg. bearing_fe.py spoked: windup 0.053 in/in-lb at 15 deg (two plain windows 0.058), 3 g bolt 160 lb (175),
# 7.4 lb per D (6.6).
D_SPOKES = dict(angles=(38,), w=1.0, hub_r=2.2, fillet=0.35)        # angles from the web (toward the mirror), deg; {} = two plain windows


# Side struts (2026-12-15, Nick: "What can we do to stiffen"): the D's belly-side tip carries the front roller at low altitude
# and hangs ~8 in past the box with nothing to hold it sideways. One solid 3/4 in 6061 rod per side (2026-12-17, no lathe; a 5/8 tube with
# turned, bonded plugs before) triangulates it to the box's top ring. Each end is sawn flat to the wood and tapped 1/4-20 square to the
# cut: one screw through the D (head in a counterbore), one up through the ring. bearing_lateral_fe.py "strut".
# Foot moved 2026-12-16 (Nick saw it "disconnected"): it was at (5.6, -10.25), 0.54 in OUTSIDE the ring's back arc, screw in air.
# The ring's wood at x 6.1 runs z -6.6..-9.51; the 300 deg spacer tube is 1.1 in away.
STRUT = dict(y=3.02, z=-12.15, ring_x=6.1, ring_z=-8.65, od=0.75, hole=0.266)
# per end (D, ring): the rod's axis crosses the screw's line `cross` inside the rod; thread and tap-drill depth; screw length
STRUT_END = (dict(cross=0.17, tap=0.35, drill=0.42, screw=1.375, washer=0.0), dict(cross=0.29, tap=0.50, drill=0.58, screw=1.25, washer=0.12))     # 2026-12-17 (tolerance_study.py): with 1-1/2 and one washer
#                          the screws bottomed in 17.5 mm birch and the D-end head stood 0.01 proud of its counterbore


def strut_axis(G, y_ring_top, sx):
    """Strut axis ends (on the wood faces) and direction. The ends are cut well off square, so a screw square to the cut wanders
    sideways through the rod: the axis crosses the screw's line part-way down the hole, not at its mouth."""
    S = STRUT
    qa, qb = v(sx * G["bearing_x_in"], S["y"], S["z"]), v(sx * S["ring_x"], y_ring_top, S["ring_z"])
    na, nb = cq.Vector(-sx, 0, 0), cq.Vector(0, 1, 0)
    ca, cb = (q + n * (e["cross"] * IN) for q, n, e in ((qa, na, STRUT_END[0]), (qb, nb, STRUT_END[1])))
    d = (cb - ca).normalized()
    a = ca - d * (STRUT_END[0]["cross"] * IN / d.dot(na))
    b = cb + d * (STRUT_END[1]["cross"] * IN / -d.dot(nb))
    for q, n, p, e in ((qa, na, a, STRUT_END[0]), (qb, nb, b, STRUT_END[1])):       # wall left beside the tap drill, at the mouth and at the bottom
        for t in (0.0, e["drill"]):
            w = S["od"] / 2 - 0.1005 - ((q + n * (t * IN) - p).cross(d)).Length / IN
            assert w > 0.05, f"strut: {w:.3f} in of wall beside the thread at depth {t}"
    return a, b, d


def strut_parts(G, y_ring_top, ply):
    """-> {name: Workplane} in the tube frame, both sides. Axis from the D's inner face to the ring's top face."""
    S = STRUT
    rods, screws = [], []
    for sx in (1, -1):
        a, b, d = strut_axis(G, y_ring_top, sx)
        L = (b - a).Length
        rod = cq.Workplane("XY").add(cq.Solid.makeCylinder(S["od"] / 2 * IN, L + 6 * IN, a - d * (3 * IN), d))
        for p, n, q, e in ((a, v(-sx, 0, 0), v(sx * G["bearing_x_in"], S["y"], S["z"]), STRUT_END[0]),      # n = wood face normal, toward the strut; q = screw
                           (b, v(0, 1, 0), v(sx * S["ring_x"], y_ring_top, S["ring_z"]), STRUT_END[1])):
            rod = rod.intersect(cq.Workplane(cq.Plane(origin=p.toTuple(), normal=n.normalized().toTuple())).rect(40 * IN, 40 * IN).extrude(20 * IN))
            rod = rod.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.1005 * IN, e["drill"] * IN, q, n)))
        rods.append(rod.val())
        for p, n, ln, wa in ((v(sx * (G["bearing_x_out"] - D_CBORE[1] + STRUT_END[0]["washer"]), S["y"], S["z"]), cq.Vector(-sx, 0, 0), STRUT_END[0]["screw"], STRUT_END[0]["washer"]),
                         (v(sx * S["ring_x"], y_ring_top - ply - STRUT_END[1]["washer"], S["ring_z"]), cq.Vector(0, 1, 0), STRUT_END[1]["screw"], STRUT_END[1]["washer"])):
            s_ = cq.Solid.makeCylinder(0.125 * IN, ln * IN, p, n).fuse(cq.Solid.makeCylinder(0.1875 * IN, 0.25 * IN, p, n * -1))
            screws.append(s_.fuse(cq.Solid.makeCylinder(0.28 * IN, wa * IN, p, n)) if wa else s_)
    wp = lambda lst: cq.Workplane("XY").add(cq.Compound.makeCompound(lst))
    return dict(d_strut_rods=wp(rods), d_strut_screws=wp(screws)), round(L / IN, 2)


# Corner gussets (2026-12-15, rocker_base_fe.py): two per wall, inside, standing across the wall/floor corner. They beat cleats
# and outside ribs: without them the wall hinges on its bottom edge. y 6.2 is the one station clear of the az flange plates (y 6.8 out)
# and the swinging box. Notch = cable pass and glue relief in the corner. Glue + two #8 x 1-1/2 from the wall, two up through the floor.
GUSSET = dict(y=6.2, leg=3.0, tip=0.7, sag=0.25, notch=0.5, wall_pilots=(1.0, 2.4), floor_pilots=(1.0, 2.4))    # 4 -> 3 in 2026-12-17: the box's skirt


def gusset_flat(G, thick=0.1):
    """XY solid: local x = distance in from the wall, y = height above the floor."""
    g = GUSSET
    a, t, n = g["leg"], g["tip"], g["notch"]
    m = (a + t) / 2 - g["sag"] / math.sqrt(2)
    return (cq.Workplane("XY").moveTo(n * IN, 0).lineTo(a * IN, 0).lineTo(a * IN, t * IN).threePointArc((m * IN, m * IN), (t * IN, a * IN))
            .lineTo(0, a * IN).lineTo(0, n * IN).lineTo(n * IN, n * IN).close().extrude(thick * IN))


def bearing_outline(G, thick=None, outer=0):
    """D bearing in the TUBE frame on a YZ workplane (local (Y, Z)): arc toward -Y (mirror), straight edge at
    y = +chord_e, rim + bar + a web at z = 0 that lands on the box's side strip; two lightening windows;
    the dowel and bolt holes of BEARING_HOLES. Extruded +X from x = 0."""
    R, e, t = G["R"], G["chord_e"], (thick or G["bearing_t"])
    c = math.sqrt(R ** 2 - e ** 2)
    solid = (cq.Workplane("YZ").moveTo(e * IN, -c * IN).threePointArc((-R * IN, 0), (e * IN, c * IN))
             .close().extrude(t * IN))
    r_in = R - G["rim_w"]
    sp = D_SPOKES
    for sz in (1, -1):
        win = cq.Workplane("YZ").circle(r_in * IN).extrude(t * IN)
        clip = (cq.Workplane("YZ").center(((e - G["bar_w"]) - r_in) / 2 * IN,
                                          sz * (r_in + G["web_w"] / 2) / 2 * IN)
                .rect((r_in + e - G["bar_w"]) * IN, (r_in - G["web_w"] / 2) * IN).extrude(t * IN))
        win = win.intersect(clip)
        if sp:
            win = win.cut(cq.Workplane("YZ").circle(sp["hub_r"] * IN).extrude(t * IN))
            for a in sp["angles"]:
                L = r_in + 0.5
                bar = (cq.Workplane("YZ").center(-L / 2 * IN, 0).rect(L * IN, sp["w"] * IN).extrude(t * IN)
                       .rotate((0, 0, 0), (1, 0, 0), -sz * a))
                win = win.cut(bar)
            for piece in win.solids().vals():                       # each opening, corners rounded
                if piece.Volume() / (t * IN) / IN ** 2 < 1.0:       # a sliver under 1 in^2 is left solid
                    continue
                for f in (sp["fillet"], sp["fillet"] / 2, 0.126):
                    try:
                        piece_f = cq.Workplane("YZ").add(piece).edges("|X").fillet(f * IN)
                        break
                    except Exception:
                        piece_f = None
                solid = solid.cut(piece_f if piece_f is not None else cq.Workplane("YZ").add(piece))
        else:
            solid = solid.cut(win)
    for y, z, d, _k in list(G.get("bearing_holes", BEARING_HOLES)) + [(STRUT["y"], STRUT["z"], STRUT["hole"], "bolt")]:
        solid = solid.cut(cq.Workplane("YZ").center(y * IN, z * IN).circle(d / 2 * IN).extrude(t * IN))
        if outer and _k == "bolt":                                 # outer = +1: the +x face is outboard (drive side); -1: the x = 0 face
            cb = cq.Workplane("YZ").center(y * IN, z * IN).circle(D_CBORE[0] / 2 * IN).extrude(D_CBORE[1] * IN)
            solid = solid.cut(cb.translate(((t - D_CBORE[1]) * IN, 0, 0)) if outer > 0 else cb)
    return solid


# ALTITUDE SCALE (2026-12-17): engraved on the plain D's OUTER face (the eyepiece side), read at a fixed brass pointer on the plain wall,
# on the rear side of the rollers: that part of the rim is past the pointer at every altitude. 1 deg = 0.24 in; read to about 1/4 deg.
# It is a rough finder and a check on the plate solve, not an encoder. Set the pointer against a digital level on the tube before its screws go in.
SCALE = dict(world_deg=-38.0, r0=13.85, minor=0.15, mid=0.25, major=0.35, digit_h=0.24, digit_w=0.14, step=1)
POINTER = dict(w=0.70, spacer=0.375, strip=0.0625, r_tip=13.50, r_shoulder=13.95, r_end=15.70, screw_r=(14.75, 15.35))
_DIGIT = {"0": [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], "1": [[(0.5, 0), (0.5, 2)]], "2": [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]],
          "3": [[(0, 2), (1, 2), (1, 0), (0, 0)], [(0.3, 1), (1, 1)]], "4": [[(0, 2), (0, 1), (1, 1)], [(1, 2), (1, 0)]], "5": [[(1, 2), (0, 2), (0, 1), (1, 1), (1, 0), (0, 0)]],
          "6": [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], "7": [[(0, 2), (1, 2), (0.4, 0)]], "8": [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]], "9": [[(1, 1), (0, 1), (0, 2), (1, 2), (1, 0), (0, 0)]]}


def alt_scale():
    """Engraving lines in the D's own frame: list of polylines [(y, z), ...], seen from outside the plain side (z to the right, y up)."""
    S, out = SCALE, []
    t = math.radians(S["world_deg"])
    for a in range(0, 91, S["step"]):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        yw, zw = math.sin(t), -math.cos(t)                                # where the pointer stands, seen from the axis (world y front, z up)
        u = (yw * c + zw * s_, -yw * s_ + zw * c)                          # the same direction on the D at altitude a
        L = S["major"] if a % 10 == 0 else S["mid"] if a % 5 == 0 else S["minor"]
        out.append([(u[0] * r, u[1] * r) for r in (S["r0"], S["r0"] - L)])
        if a % 10 == 0:                                                    # digits stand upright when they are at the pointer: up = toward the axis
            up = (-u[0], -u[1])
            rt = (-up[1], up[0])                                           # X x up, (y, z): to the right for a viewer outside the plain side
            txt, w = str(a), S["digit_w"]
            x0 = -(len(txt) * w + (len(txt) - 1) * 0.08) / 2
            base = S["r0"] - S["major"] - 0.06                             # foot of the digits, then inward
            for k, ch in enumerate(txt):
                for pl in _DIGIT[ch]:
                    out.append([tuple(u[i] * base + rt[i] * (x0 + k * (w + 0.08) + px * w) + up[i] * py * S["digit_h"] / 2 for i in (0, 1)) for px, py in pl])
    return out


def alt_scale_solid(G, w=0.03, t=0.006):
    """The engraving as thin raised lines for the 3D viewer only (tube frame, plain side)."""
    ss = []
    for pl in alt_scale():
        for (y0, z0), (y1, z1) in zip(pl, pl[1:]):
            L = math.hypot(y1 - y0, z1 - z0)
            ss.append(cq.Solid.makeBox(t * IN, (L + w) * IN, w * IN, cq.Vector(-t / 2 * IN, -(L + w) / 2 * IN, -w / 2 * IN))
                      .rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), math.degrees(math.atan2(z1 - z0, y1 - y0)))
                      .translate(v(-G["bearing_x_out"], (y0 + y1) / 2, (z0 + z1) / 2)))
    return cq.Workplane("XY").add(cq.Compound.makeCompound(ss))


def alt_pointer(G):
    """Brass pointer strip + spacer on the plain wall's outer face, and its two screws (world frame)."""
    K = POINTER
    def slab(x0, x1, pts):
        return (cq.Workplane("YZ").polyline([(a * IN, b * IN) for a, b in pts]).close().extrude((x1 - x0) * IN).translate(v(x0, 0, 0)))
    h = K["w"] / 2
    xw = -G["wall_out"]
    sp = slab(xw - K["spacer"], xw, [(-h, -K["r_end"]), (h, -K["r_end"]), (h, -14.50), (-h, -14.50)])
    st = slab(xw - K["spacer"] - K["strip"], xw - K["spacer"], [(-h, -K["r_end"]), (h, -K["r_end"]), (h, -K["r_shoulder"]), (0, -K["r_tip"]), (-h, -K["r_shoulder"])])
    scr = None
    for r in K["screw_r"]:
        hole = cyl_x(xw - 1, 2, 0.085).translate(v(0, 0, -r))
        sp, st = sp.cut(hole), st.cut(hole)
        q = cyl_x(xw - K["spacer"] - K["strip"], 1.0, 0.07).union(cyl_x(xw - K["spacer"] - K["strip"] - 0.10, 0.10, 0.15)).translate(v(0, 0, -r))
        scr = q if scr is None else scr.union(q)
    mv = lambda s: s.rotate((0, 0, 0), (1, 0, 0), SCALE["world_deg"]).translate(v(0, 0, G["z_alt"]))
    return mv(sp.union(st)), mv(scr)


def bearing_area_in2(G):
    return bearing_outline(G, 0.1).val().Volume() / (0.1 * IN) / IN ** 2


# --------------------------------------------------------------------------
def _rot_x(solid, deg, z0):
    """Rotate a solid about the altitude axis (line along X through (0, 0, z0))."""
    return solid.rotate(v(0, 0, z0), v(1, 0, z0), deg)


def drive_mod():
    import drive
    return drive


# Battery shelf (redrawn 2026-12-16): two cheeks standing on the shelf, one at each end of the battery, screwed from inside the rocker
# through the plain wall. The cleats drawn before hung BELOW the floor, where there is no wall to screw to.
SHELF_UP = (0.8, 2.4)
SHELF = dict(y=-7.0, len_y=8.2, depth=3.5, t=0.5, drop=0.6, cheek_y=3.835, cheek_d=3.0, cheek_h=2.0, screw_h=(0.45, 1.45), slot=(1.1, 0.2, 0.3))


def shelf_screws():
    return [(SHELF["y"] + s * SHELF["cheek_y"], h) for s in (1, -1) for h in SHELF["screw_h"]]


def cheek_flat(thick=0.1):
    """XY solid: x = out from the wall, y = height above the shelf's top face."""
    k = SHELF
    return (cq.Workplane("XY").polyline([(a * IN, b * IN) for a, b in [(0, 0), (k["cheek_d"], 0), (k["cheek_d"], 0.6), (1.0, k["cheek_h"]), (0, k["cheek_h"])]])
            .close().extrude(thick * IN))


def shelf_flat(thick=0.1):
    """XY solid: x = out from the wall (0 = wall edge), y along the wall, centred. Strap slot by the wall."""
    k = SHELF
    f = cq.Workplane("XY").center(k["depth"] / 2 * IN, 0).rect(k["depth"] * IN, k["len_y"] * IN).extrude(thick * IN)
    L, w_, x_ = k["slot"]
    f = f.cut(cq.Workplane("XY").center(x_ * IN, 0).slot2D(L * IN, w_ * IN, 90).extrude(thick * IN))
    for s in (1, -1):
        for x in SHELF_UP:
            f = f.cut(cq.Workplane("XY").center(x * IN, s * k["cheek_y"] * IN).circle(0.075 * IN).extrude(thick * IN))
    return f


def floor_fixings(G):
    """Electronics fixings through the floor: [(x, y, dia, note)]. Lid standoffs: #6-32 x 1 flat heads up from the underside; Servo II
    plate: pilots on its MEASURED 99 x 148 mm hole pattern, centred on its place in the layout."""
    out = []
    for x0, x1, y0, y1, _ in G["elec"]["lids"]:
        out += [(x, y, 0.150, "lid") for x in (x0 + 0.18, x1 - 0.18) for y in (y0 + 0.18, y1 - 0.18)]
    x0, x1, y0, y1, _ = G["elec"]["sitech"]
    out += [((x0 + x1) / 2 + a * 49.5 / 25.4, (y0 + y1) / 2 + b * 74 / 25.4, 0.11, "sitech") for a in (1, -1) for b in (1, -1)]
    return out


TAB = dict(hole=1.0, shoulder=0.30, bottom=-1.35, screw=(0.72, -1.10))    # lateral tab on the alt roller block (2026-12-16)


def tab_flat(G, thick=0.1):
    """1/8 6061 lateral tab, XY solid: x along the track, y = height above the block's top. Clears the axle's shoulder-bolt head."""
    k, h = TAB, G["r_blk_top"] - (G["R"] - 0.5)
    f = (cq.Workplane("XY").polyline([(a * IN, b * IN) for a, b in [(-1, k["bottom"]), (1, k["bottom"]), (1, k["shoulder"]), (0.5, k["shoulder"] + 0.2), (0.5, h), (-0.5, h), (-0.5, k["shoulder"] + 0.2), (-1, k["shoulder"])]])
         .close().extrude(thick * IN))
    f = f.cut(cq.Workplane("XY").center(0, -G["axle_from_top"] * IN).circle(k["hole"] / 2 * IN).extrude(thick * IN))
    for s in (1, -1):
        f = f.cut(cq.Workplane("XY").center(s * k["screw"][0] * IN, k["screw"][1] * IN).circle(0.0885 * IN).extrude(thick * IN))
    return f


def wall_flat(G, drive, thick):
    """Rocker wall profile as an XY solid: local X = y (front +), local Y = h above the floor top."""
    L, ha = G["L"], G["h_alt"]
    h_top = G["h_horn"]
    w = cq.Workplane("XY").center(0, h_top / 2 * IN).rect(L * IN, h_top * IN).extrude(thick * IN)
    # dip: the arc under the bearing
    w = w.cut(cq.Workplane("XY").center(0, ha * IN).circle(G["arc_r"] * IN).extrude(thick * IN))
    # slopes from each horn tip down to the end height
    for sy in (1, -1):
        yh, hh = sy * G["y_horn"], G["h_horn"]
        ye, he = sy * (L / 2 + 0.2), G["end_h"]
        pts = [(yh, hh + 0.001), (ye, he), (ye, hh + 1), (yh, hh + 1)]
        w = w.cut(cq.Workplane("XY").polyline([(a * IN, b * IN) for a, b in pts]).close().extrude(thick * IN))
    rollers = G["kind"] == "rollers"
    for ang in (G["pad_angle"], -G["pad_angle"]):
        if rollers:
            # roller notch: the wall top drops from arc_r to r_notch over the block length; the block's saddle sits on
            # the notch floor and two 1/4-20 cross bolts pass through its cheeks and the wall
            r_hi = G["arc_r"] - 0.3
            r_mid = (G["r_notch"] + r_hi) / 2
            notch = (cq.Workplane("XY").center(0, (ha - r_mid) * IN).rect((G["blk_l"] + 0.04) * IN, (G["r_notch"] - r_hi) * IN)
                     .extrude(thick * IN).rotate((0, ha * IN, 0), (0, ha * IN, 1), ang))
            w = w.cut(notch)
            # 2026-12-17: the block's square ends land on the notch floor, and a 1/4 bit leaves R 0.125 there: it would stand 0.06 high
            for s_ in (1, -1):
                q = CORNER_R / math.sqrt(2)
                w = w.cut(cq.Workplane("XY").center(s_ * (G["blk_l"] / 2 + 0.02 - q) * IN, (ha - G["r_notch"] + q) * IN).circle(CORNER_R * IN)
                          .extrude(thick * IN).rotate((0, ha * IN, 0), (0, ha * IN, 1), ang))
            for dy in (-0.6, 0.6):
                h_ = (cq.Workplane("XY").center(dy * IN, (ha - G["blk_bolt_r"]) * IN).circle(0.13 * IN)
                      .extrude(thick * IN).rotate((0, ha * IN, 0), (0, ha * IN, 1), ang))
                w = w.cut(h_)
        else:
            # pad seats: material back up to pad_seat_r over pad_len
            r_hi = G["arc_r"] + 0.3
            r_mid = (G["pad_seat_r"] + r_hi) / 2
            boss = (cq.Workplane("XY").center(0, (ha - r_mid) * IN).rect(G["pad_len"] * IN, (r_hi - G["pad_seat_r"]) * IN)
                    .extrude(thick * IN).rotate((0, ha * IN, 0), (0, ha * IN, 1), ang))
            w = w.union(boss)
    if drive:   # sprung pinion shaft passes over the wall top at theta = 0
        w = w.cut(cq.Workplane("XY").center(0, (ha - G["arc_r"] - 0.3) * IN).rect(1.0 * IN, 1.4 * IN).extrude(thick * IN))
    # bracket holes (1/4") through the wall, as (y, h) pairs
    holes = []
    if not rollers:                                                                  # lateral stop bracket (the roller blocks carry tabs)
        sa = G["lateral_stop_angle"]
        ys = G["arc_r"] * math.sin(math.radians(sa))
        h_edge = ha - G["arc_r"] * math.cos(math.radians(sa))
        holes += [(ys, h_edge - 2.0), (ys, h_edge - 1.0)]
    if drive:
        import drive
        holes += [(y_, z_ - G["floor_top"]) for y_, z_ in drive.wall_holes(G)]       # alt base plate + az bracket leg
    for y, h in holes:
        w = w.cut(cq.Workplane("XY").center(y * IN, h * IN).circle(0.13 * IN).extrude(thick * IN))
    if drive:                                                                        # pilots for the az spring anchor's #10 wood screws
        for y, z in drive_mod().spring_anchor(G)[2]:
            w = w.cut(cq.Workplane("XY").center(y * IN, (z - G["floor_top"]) * IN).circle(0.055 * IN).extrude(thick * IN))
    else:                                                                            # #8 x 1-1/2 from inside into the battery shelf's cheeks
        for y, h in shelf_screws():
            w = w.cut(cq.Workplane("XY").center(y * IN, h * IN).circle(0.085 * IN).extrude(thick * IN))
        _sl = (G["h_horn"] - G["end_h"]) / (G["L"] / 2 - G["y_horn"])
        w = w.cut(cq.Workplane("XY").center((G["y_horn"] + 0.4) * IN, (G["h_horn"] - _sl * 0.4 - 0.6) * IN).circle(0.1875 * IN).extrude(thick * IN))   # 1/4-20 insert: horn trunk post (cables.py)
        for r in POINTER["screw_r"]:                                                  # pilots for the altitude pointer
            t = math.radians(SCALE["world_deg"])
            w = w.cut(cq.Workplane("XY").center(r * math.sin(t) * IN, (ha - r * math.cos(t)) * IN).circle(0.055 * IN).extrude(thick * IN))
    for y, h, r_ in G["grommets"]["drive" if drive else "plain"]:                    # cable holes (2026-12-13: wiring inside the rocker)
        w = w.cut(cq.Workplane("XY").center(y * IN, h * IN).circle(r_ * IN).extrude(thick * IN))
    return w, holes


def wall(G, side, drive):
    """One rocker wall as a world-frame solid. side = +1 (drive, +X) or -1."""
    w, holes = wall_flat(G, drive, G["ply"])
    # local (X, Y, Z) = (y, h, thickness) -> world (thickness, y, h)
    w = w.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90)
    x0 = G["wall_in"] if side > 0 else -G["wall_out"]
    return w.translate(v(x0, 0, G["floor_top"])), holes


def roller_block(G, h, saddle):
    """6061 roller block in its own frame: X = along the roller AXIS (block width blk_w),
    Y = tangential (blk_l), Z = radial with the roller side at +Z (top at z = 0, block extends to -h). Roller slot
    slot_w wide (X) x slot_d deep from the top, axle hole along X at -axle_from_top, saddle groove (ply + 0.02 wide in X)
    saddle_d deep from the bottom (alt only), two 1/4 cross holes along X through the saddle cheeks."""
    b = box(0, 0, -h / 2, G["blk_w"], G["blk_l"], h)
    # looks (2026-11-08): the roller-side face is an arch concentric-ish with the axle (R 0.9 centred 0.9 below the
    # top) so the cheeks fall away 0.33" at the corners, and the long edges carry a 0.06 chamfer
    arch = (cq.Workplane("XZ").circle(0.9 * IN).extrude(-(G["blk_l"] + 1) * IN, both=True)
            .translate((0, 0, -0.9 * IN)))
    keep = box(0, 0, -h / 2 - 0.5, G["blk_w"] + 1, G["blk_l"] + 1, h - 0.9 + 1.0)      # everything below the arch's centre line
    b = b.intersect(arch.union(keep))
    try:
        b = b.edges("|Y").chamfer(0.06 * IN)
    except Exception:
        pass
    b = b.cut(box(0, 0, -G["slot_d"] / 2, G["slot_w"], G["blk_l"] + 0.1, G["slot_d"]))
    b = b.cut(cyl_x(-1, 2 + G["blk_w"], G["axle_d"] / 2, 0, -G["axle_from_top"]))
    if saddle:
        b = b.cut(box(0, 0, -h + G["saddle_d"] / 2, G["ply"] + 0.02, G["blk_l"] + 0.1, G["saddle_d"]))
        for dy in (-0.6, 0.6):
            b = b.cut(cyl_x(-1, 2 + G["blk_w"], 0.13, dy, -h + G["saddle_d"] - G["blk_bolt_in"]))
        for s in (1, -1):                                          # #8-32 taps in the outboard cheek for the lateral tab
            b = b.cut(cyl_x(G["blk_w"] / 2 - 0.35, 0.4, 0.068, s * TAB["screw"][0], TAB["screw"][1]))
    else:
        # az: the block hangs roller-side DOWN; four #10-32 tapped 0.6 into the cheeks' upper face (-h) for the flange plate
        for dx in (-0.46, 0.46):
            for dy in (-0.6, 0.6):
                b = b.cut(cyl_z(-h - 0.01, 0.61, 0.08, dx, dy))
    roller = cyl_x(-G["roller_w"] / 2, G["roller_w"], G["roller_od"] / 2, 0, -G["axle_from_top"])
    # 5/8 x 1 shoulder bolt from the +X cheek (head 0.9 dia x 0.4 outside that face), 1/2-13 in the -X cheek
    axle = cyl_x(-G["blk_w"] / 2 + 0.2, G["blk_w"] - 0.2, G["axle_d"] / 2, 0, -G["axle_from_top"])
    axle = axle.union(cyl_x(G["blk_w"] / 2, 0.4, 0.45, 0, -G["axle_from_top"]))
    return b, roller, axle


def roller_parts(G):
    """Alt roller blocks on the wall notches (+ lateral tabs) and four az blocks hanging through the floor at its corners
    (2026-11-07). Four az rollers (not three): a block at 90/210/330 would sit under an end board; the ply floor flexes
    more than the track mismatch, so all four carry load."""
    R, za, ft, ply = G["R"], G["z_alt"], G["floor_top"], G["ply"]
    S = {}
    blocks = rollers = axles = tabs = None
    for sx in (1, -1):
        for ang in (G["pad_angle"], -G["pad_angle"]):
            b, r, a = roller_block(G, G["blk_h_alt"], True)
            # block frame -> world: block top at radius r_blk_top straight below the axis, then rotated about X by ang
            def place(p):
                if sx < 0:                                                 # bolt head outboard on both sides
                    p = p.mirror("YZ")
                p = p.translate(v(sx * G["pad_x"], 0, za - G["r_blk_top"]))
                return _rot_x(p, ang, za)
            # lateral tab: 1/8 6061 screwed flat on the block's outer face (two #8-32, round the shoulder bolt's head) with a 1/16 PTFE
            # strip bonded to the part that stands up beside the rim, face tab_clear off the D's outer face. Until 2026-12-16 it was
            # drawn standing on the block's top edge with nothing to hold it
            xf, h_tab = G["blk_w"] / 2, G["r_blk_top"] - (R - 0.5)
            tab = tab_flat(G, G["tab_t"]).rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90).translate(v(xf, 0, 0))
            x_in = G["bearing_x_out"] + G["tab_clear"] - G["pad_x"]
            tab = tab.union(box((x_in + xf) / 2, 0, (h_tab + 0.04) / 2, xf - x_in, 1.0, h_tab - 0.04))
            tab_w = place(tab)
            bw, rw, aw = place(b), place(r), place(a)
            blocks = bw if blocks is None else blocks.union(bw)
            rollers = rw if rollers is None else rollers.union(rw)
            axles = aw if axles is None else axles.union(aw)
            tabs = tab_w if tabs is None else tabs.union(tab_w)
    S["alt_roller_blocks"] = (blocks, "ALU")
    S["alt_rollers"] = (rollers, "STEEL")
    S["alt_axles"] = (axles, "STEEL")
    S["alt_lateral_tabs"] = (tabs, "PTFE")
    # (the rim track strips rotate with the D: dob_model.py draws them on the tube, not here)
    # az blocks: hang through the floor cutouts, roller axis radial, flange plate on the floor top
    blocks = rollers = axles = plates = None
    z_top = G["floor_z0"] + ply                                            # block's upper face flush with the floor top
    for a in G["az_roller_angles"]:
        x, y = polar(G["az_pad_r"], a)
        b, r, ax = roller_block(G, G["blk_h_az"], False)
        def place(p):
            # block frame has the roller side at z = 0 and the body at -z: flip it so the roller faces DOWN, then the
            # block's -h face (now up) sits flush with the floor top and the roller hangs below the floor onto the track
            # (turned about X, not Y, since 2026-12-13: about Y the shoulder bolt's head ended up INBOARD, 0.1" into the
            # floor, while the cutout's head pocket is outboard; found when the audit's fastener overlaps were reviewed)
            p = p.rotate((0, 0, 0), (1, 0, 0), 180).translate(v(0, 0, -G["blk_h_az"]))
            return p.rotate((0, 0, 0), (0, 0, 1), a).translate(v(x, y, z_top))
        bw, rw, aw = place(b), place(r), place(ax)
        pl = (box(0, 0, 0.0625, G["blk_w"] + 1.0, G["blk_l"] + 1.0, 0.125)                       # flange plate on the floor top
              .rotate((0, 0, 0), (0, 0, 1), a).translate(v(x, y, z_top)))
        blocks = bw if blocks is None else blocks.union(bw)
        rollers = rw if rollers is None else rollers.union(rw)
        axles = aw if axles is None else axles.union(aw)
        plates = pl if plates is None else plates.union(pl)
    S["az_roller_blocks"] = (blocks, "ALU")
    S["az_rollers"] = (rollers, "STEEL")
    S["az_axles"] = (axles, "STEEL")
    S["az_flange_plates"] = (plates, "ALU")
    return S


def pivot_housing(G):
    """6061 disc on the floor for the FR6 flanged bearing: three #6 flat-head wood screws, flush (the box passes 0.2 over it)."""
    z = G["floor_z0"] + G["ply"]
    h = cyl_z(z, 0.3, 0.75).cut(cyl_z(0, 9, 0.4375))
    for a in (30, 150, 270):
        h = h.cut(cyl_z(0, 9, 0.072, *polar(0.60, a)))
    return h


def build(G):
    """World-frame solids (dict name -> (solid, colour key)) and 2D flats for the DXFs."""
    ply, ft, za, R = G["ply"], G["floor_top"], G["z_alt"], G["R"]
    S = {}
    # ---- ground board
    gb = cyl_z(G["foot_h"], G["arm_t"], 4.0)
    for a in G["ground_angles"]:
        x, y = polar(G["ring_od"] / 4 + 1.0, a)
        arm = (cq.Workplane("XY").box((G["ring_od"] / 2 - 2.0) * IN, 3.5 * IN, G["arm_t"] * IN)
               .rotate((0, 0, 0), (0, 0, 1), a).translate(v(x, y, G["foot_h"] + G["arm_t"] / 2)))
        gb = gb.union(arm)
    gb = gb.cut(cyl_z(0, 2, G["pivot_d"] / 2 + 0.01))
    S["ground_board"] = (gb, "BIRCH")
    ring = cyl_z(G["ring_z0"], ply, G["ring_od"] / 2).cut(cyl_z(G["ring_z0"], ply, G["ring_id"] / 2))
    S["ground_ring"] = (ring, "BIRCH")
    # second ring layer (2026-12-12, ground_ring_fe.py: one 18 mm layer let the az axis lean 3.6'): three segments glued
    # under the ring BETWEEN the arms, at the arms' level, so nothing gets taller. Their ends butt the arm sides (glued tight:
    # that is the compression side over a foot); the upper ring's joints moved to mid-span (30/150/270) for the same reason.
    lower = cyl_z(G["foot_h"], G["arm_t"], G["ring_od"] / 2).cut(cyl_z(G["foot_h"], G["arm_t"], G["ring_id"] / 2)).cut(gb)
    S["ground_ring_lower"] = (lower, "BIRCH")
    feet = None
    for a in G["ground_angles"]:
        x, y = polar(G["foot_r"], a)
        f = cyl_z(0, G["foot_h"] - 0.2, 1.0, x, y)
        feet = f if feet is None else feet.union(f)
    S["feet"] = (feet, "BLACK")
    # feet (2026-12-12): three levelling feet, a 2" hard pad on a 3/8-16 stud into a threaded insert in the arm, locked by
    # a jam nut under the arm. Hard pads on purpose: rubber would add a soft spring under a GoTo base.
    fs = None
    for a in G["ground_angles"]:
        x, y = polar(G["foot_r"], a)
        q = cyl_z(0.3, 1.0, 0.1875, x, y).union(cyl_z(G["foot_h"] - 0.2, 0.2, 0.33, x, y))
        fs = q if fs is None else fs.union(q)
    S["foot_studs"] = (fs, "BLACK")
    rollers = G["kind"] == "rollers"
    if rollers:
        # az track: 1/8 6061 ring (four 90 deg segments, joints at 45+k90 off the birch ring's joints) on the ground ring
        ra = G["az_pad_r"]
        S["az_track"] = (cyl_z(G["ground_top"], G["az_track_t"], ra + 0.5).cut(cyl_z(G["ground_top"], G["az_track_t"], ra - 0.5)), "ALU")
        # pivot: 3/8 shoulder bolt in a flanged FR6 bearing housed in a 6061 disc on the floor top (zero play)
        S["pivot_housing"] = (pivot_housing(G), "ALU")   # FR6 is 9/32 wide; box passes 0.2 over
    else:
        pads = None
        for a in G["ground_angles"]:
            x, y = polar(G["az_pad_r"], a)
            p = box(x, y, G["ground_top"] + G["az_pad_t"] / 2, 1.5, 1.5, G["az_pad_t"])
            pads = p if pads is None else pads.union(p)
        S["az_ptfe"] = (pads, "PTFE")
        S["pivot_disc"] = (cyl_z(G["ground_top"], G["az_pad_t"], 1.5).cut(cyl_z(0, 3, G["pivot_d"] / 2)), "ALU")
    # pivot post (2026-12-12, how it is fixed): a 3/8" hardened precision shaft, 4-1/8" long, in a reamed hole in a
    # 3" x 1/2" 6061 plate screwed under the hub (four #10 x 1" into the ply), held by retaining compound and a #10-32
    # cross set screw on a flat. No head or nut on top: the box passes 0.2" over the bearing housing, so the rocker is
    # held down by gravity alone and lifts straight off (the az encoder plate comes off its disc boss with it).
    z_pp = G["foot_h"] - 0.5
    S["pivot_plate"] = (cyl_z(z_pp, 0.5, 1.5), "ALU")
    pps = None
    for a in (45, 135, 225, 315):
        x, y = polar(1.1, a)
        q = cyl_z(z_pp, 1.0, 0.095, x, y)
        pps = q if pps is None else pps.union(q)
    S["pivot_plate_screws"] = (pps, "BLACK")
    S["pivot_stud"] = (cyl_z(z_pp, ft - z_pp + 0.35, G["pivot_d"] / 2), "ALU")
    # belt (upper 0.36 of the ring rim, teeth out) on the ground ring; no az tape since 2026-11-08 (shaft encoder at the pivot)
    S["az_belt_on_rim"] = (cyl_z(G["az_belt_z"][0], G["az_belt_z"][1] - G["az_belt_z"][0], G["ring_od"] / 2 + 0.09)
                           .cut(cyl_z(G["az_belt_z"][0] - 0.05, 0.5, G["ring_od"] / 2)), "BLACK")
    # ---- rocker
    floor = box(0, 0, G["floor_z0"] + ply / 2, G["floor_w"], G["floor_l"], ply).cut(cyl_z(0, 5, G["pivot_d"] / 2 + 0.02))
    if rollers:
        for a in G["az_roller_angles"]:
            x, y = polar(G["az_pad_r"], a)
            # cutout = block + 0.02 each side, plus 0.5 radially outboard for the shoulder bolt's head
            cut = (cq.Workplane("XY").box((G["blk_w"] + 0.54) * IN, (G["blk_l"] + 0.04) * IN, 3 * IN).translate(v(0.25, 0, 0))
                   .rotate((0, 0, 0), (0, 0, 1), a).translate(v(x, y, G["floor_z0"] + ply / 2)))
            floor = floor.cut(cut)
    floor = floor.cut(cyl_z(0, 5, G["enc_hole"][2]).translate(v(G["enc_hole"][0], G["enc_hole"][1], 0)))
    for x, y, d_, _ in floor_fixings(G):
        floor = floor.cut(cyl_z(0, 5, d_ / 2, x, y))
    S["rocker_floor"] = (floor, "BIRCH")
    wd, holes_d = wall(G, +1, True)
    wp, holes_p = wall(G, -1, False)
    S["rocker_wall_drive"] = (wd, "BIRCH")
    S["rocker_wall_plain"] = (wp, "BIRCH")
    ends = None
    for sy in (1, -1):
        e = box(0, sy * (G["depth"] / 2 + ply / 2), ft + G["end_h"] / 2, 2 * G["wall_in"], ply, G["end_h"])
        ends = e if ends is None else ends.union(e)
    S["rocker_ends"] = (ends, "BIRCH")
    gus = []
    for sx in (1, -1):
        for sy in (1, -1):
            s_ = gusset_flat(G, ply).translate(v(0, 0, -ply / 2)).rotate((0, 0, 0), (1, 0, 0), 90)     # height -> z, thickness -> y
            s_ = s_.mirror("YZ") if sx > 0 else s_
            gus.append(s_.translate(v(sx * G["wall_in"], sy * GUSSET["y"], ft)).val())
    S["rocker_gussets"] = (cq.Workplane("XY").add(cq.Compound.makeCompound(gus)), "BIRCH")
    if rollers:
        S.update(roller_parts(G))
    else:
        # altitude PTFE pads on the seats, centred under the Ebony band
        apads = None
        for sx in (1, -1):
            for ang in (G["pad_angle"], -G["pad_angle"]):
                p = box(sx * G["pad_x"], 0, za - (R + G["lam_t"] + 0.095), G["pad_w"], G["pad_len"], 0.19)
                p = _rot_x(p, ang, za)
                apads = p if apads is None else apads.union(p)
        S["alt_ptfe_pads"] = (apads, "PTFE")
        # lateral stops: L-brackets on each wall's outer face, PTFE face 0.06 off the bearing's outer face
        stops = None
        for sx in (1, -1):
            sa = G["lateral_stop_angle"]
            y = G["arc_r"] * math.sin(math.radians(sa))
            h_edge = G["h_alt"] - G["arc_r"] * math.cos(math.radians(sa))        # wall top there
            xo = G["wall_out"]
            leg = box(sx * (xo + 0.45), y, ft + h_edge - 1.3, 0.9, 1.0, 2.4)
            xf = G["bearing_x_out"] + 0.06
            up = box(sx * ((xf + xo + 0.9) / 2), y, ft + h_edge + 1.2, (xo + 0.9) - xf, 1.0, 2.6)
            part = leg.union(up)
            stops = part if stops is None else stops.union(part)
        S["lateral_stops"] = (stops, "ALU")
    # ---- drive modules (drive.py, 2026-10-31): the same swing arm on both axes, 2:1 pulleys drawn
    import drive
    for _ax in ("alt", "az"):
        S.update(drive.module(G, _ax))
    xi = G["bearing_x_in"]
    # scope encoders (2026-11-08): NO tape heads. Plate solving (Waypoint) gives absolute position; the only scope
    # encoder is the owned Astro Devices HD azimuth assembly (RLS MR ring Ø48 on a carrier disc, 76 poles x 4096 =
    # 311,296 steps/rev; RLC2HD reader potted in a block on a 3 mm floating plate whose Ø6.2 bearing rides the disc's
    # boss). Mounted the way the kit is meant to be (Nick, 2026-11-08): the pivot bolt is fixed in the ground hub, the
    # ring disc is pressed onto it (kit's printed hub) and sits on the hub top, static with the ground; the plate hangs
    # under the rocker floor on the disc boss and the reader goes round WITH the rocker, so its cable stays on the
    # rocker with the SiTech (nothing crosses the az axis). The 15 mm reader block is pocketed up into the 18 mm floor;
    # one screw through the plate's slot into the floor stops it rotating. MEASURED: ring OD 48, plate 3, bearing bore
    # 6.2, block 18 incl. plate. ASSUMED: disc thickness 11 mm, boss Ø6 x 6 mm, plate 130 x 25 mm.
    PLATE_T, BLOCK_H, DISC_T, DISC_R, BOSS_H = 3 / 25.4, 15 / 25.4, 11 / 25.4, 24 / 25.4, 6 / 25.4
    z_disc0 = G["ground_top"] + 0.02                                 # disc on the hub top (0.02 washer)
    z_plate0 = z_disc0 + DISC_T + 0.02                                # plate rides the boss just above the disc
    S["az_enc_disc"] = (cyl_z(z_disc0, DISC_T, DISC_R), "BLACK")
    S["az_enc_ring"] = (cyl_z(z_disc0 + 0.05, DISC_T - 0.1, DISC_R + 0.01).cut(cyl_z(0, 9, DISC_R - 0.12)), "STRIP")
    S["az_enc_boss"] = (cyl_z(z_disc0 + DISC_T, BOSS_H, 3 / 25.4), "BLACK")
    # plate: bearing centre to anchor slot 130 mm MEASURED (overall ~150 x 25 mm); the anchor is a shoulder screw in the
    # floor underside fitting the slot closely + the kit's wire spring loading it one way: slot play reads straight
    # into azimuth (0.1 mm at 130 mm = 2.6')
    ANCHOR_R = 130 / 25.4
    S["az_enc_plate"] = (box(0, (ANCHOR_R + 0.75 - 0.6) / 2, z_plate0 + PLATE_T / 2, 1.0, ANCHOR_R + 0.75 + 0.6, PLATE_T)
                         .cut(cyl_z(0, 9, 0.25)).cut(box(0, ANCHOR_R, z_plate0 + PLATE_T / 2, 0.2, 0.9, 1.0)), "ALU")
    S["az_enc_reader"] = (box(0, DISC_R + 0.45, z_plate0 + PLATE_T + BLOCK_H / 2, 0.9, 0.8, BLOCK_H), "ELEC")
    S["az_enc_anchor"] = (cyl_z(z_plate0 - 0.1, G["floor_z0"] - z_plate0 + 0.5, 0.09, 0, ANCHOR_R), "ALU")   # #8 shoulder screw into the floor
    G["az_enc_anchor_y"] = ANCHOR_R
    G["az_enc_block_top"] = z_plate0 + PLATE_T + BLOCK_H
    G["az_enc_floor_pocket"] = max(0.0, G["az_enc_block_top"] - G["floor_z0"] + 0.05)   # pocket depth into the floor underside
    assert G["az_enc_floor_pocket"] <= ply - 0.3, "az encoder block would break through the floor"
    assert z_plate0 + PLATE_T <= G["floor_z0"] - 0.02, "az encoder plate hits the floor underside"
    # ---- electronics INSIDE the rocker, on the floor at the two ends (2026-12-13, Nick: "I like on the floor much
    # better"; was a 10.5 x 7.2" panel + cover on the plain wall's outer face). floor_map (scratch study, numbers in
    # docs/requests.md): the lowest thing over the floor is the box-mounted finder + camera, a strip x -4.7..-2.8 that
    # comes to 0.58" above the floor at the centre and 2.7" at y = +/-9.6; the mirror box itself is 1.5" at the centre
    # and >= 2.3" beyond |y| = 5.8 on the +x half. So: nothing on the finder strip inboard of |y| = 9, everything else
    # on the +x half, and a 1/4" ply lid on four 1/4" standoffs over each group (dew and dust fall on the lid; the
    # sides are open for the cables). Servo II 160 x 115 x 21 mm MEASURED (holes 99 x 148 mm); mini PC 131 x 81 x 18.3
    # from the listing; boost, Powerbox and PD adapter sizes ASSUMED. The Servo II's connectors are all on ONE long
    # edge (Nick 2026-12-13): it lies long side along y with that edge toward the drive wall (+x), 6" of floor for the plugs.
    E = G["elec"]
    def _fl(k):                                     # a component lying on the floor
        x0, x1, y0, y1, h_ = E[k]
        return box((x0 + x1) / 2, (y0 + y1) / 2, ft + h_ / 2, x1 - x0, y1 - y0, h_)
    for k in ("sitech", "boost", "minipc", "powerbox", "pd_adapter"):
        S["elec_" + k] = (_fl(k), "ELEC")
    lids = None
    for x0, x1, y0, y1, zu_ in E["lids"]:           # underside zu_ above the floor
        l_ = box((x0 + x1) / 2, (y0 + y1) / 2, ft + zu_ + 0.125, x1 - x0, y1 - y0, 0.25)
        for px in (x0 + 0.18, x1 - 0.18):
            for py in (y0 + 0.18, y1 - 0.18):
                l_ = l_.union(cyl_z(ft, zu_, 0.125).translate(v(px, py, 0)))
        lids = l_ if lids is None else lids.union(l_)
    S["electronics_lids"] = (lids, "BIRCH")
    xw = -G["wall_out"]
    # battery: 12.8 V 20 Ah LiFePO4 (181 x 77 x 170 mm ASSUMED, ~5.5 lb). NOT on the floor: motion_sweep.py found the
    # mirror box sweeps down to 1.5" above the floor at the centre and 3.0" at y = +/-9, so only a strip 3.8" long by the
    # end boards is 3" high (the bring-up plan said "floor, front"). It stands on a 1/2" shelf on the plain wall's outer
    # face, rear half (the panel is on the front half), on two cleats, held by a strap (not drawn).
    bx_ = xw - 0.05 - 3.03 / 2
    bd = 0.6                                                               # shelf dropped 0.6 (2026-12-13): with the measured cage weight the axis and the
    #                                                                        rear roller block came down 0.33 onto the battery top and its cross bolts sat behind it
    S["battery"] = (box(bx_, -7.0, ft - bd + 0.5 + 6.7 / 2, 3.03, 7.13, 6.7), "ELEC")
    S["alt_scale_pointer"], S["alt_scale_screws"] = [(q, c) for q, c in zip(alt_pointer(G), ("STRIP", "STEEL"))]
    k = SHELF
    z_sh = ft - k["drop"]                                                  # shelf underside; its inner edge bears on the floor's edge
    sh = shelf_flat(k["t"]).mirror("YZ").translate(v(xw, k["y"], z_sh))
    for s_ in (1, -1):
        ck = cheek_flat(k["t"]).translate(v(0, 0, -k["t"] / 2)).rotate((0, 0, 0), (1, 0, 0), 90).mirror("YZ").translate(v(xw, k["y"] + s_ * k["cheek_y"], z_sh + k["t"]))
        for h_ in k["screw_h"]:                                            # pilots in the cheek's edge
            ck = ck.cut(cyl_x(xw - 0.8, 0.8, 0.05, k["y"] + s_ * k["cheek_y"], ft + h_))
        sh = sh.union(ck)
    S["battery_shelf"] = (sh, "BIRCH")

    # ---- 2D flats for the DXFs (XY plane, inches -> mm, thickness 0.1 to section)
    F = {}
    F["rocker_floor"] = dict(solid=_flat_floor(G), stock="18 mm Baltic birch", qty=1,
                             size=(G["floor_w"], G["floor_l"]))
    F["rocker_wall_drive"] = dict(solid=wall_flat(G, True, 0.1)[0], stock="18 mm Baltic birch", qty=1,
                                  size=(G["L"], G["h_horn"]))
    F["rocker_wall_plain"] = dict(solid=wall_flat(G, False, 0.1)[0], stock="18 mm Baltic birch", qty=1,
                                  size=(G["L"], G["h_horn"]))
    for n_ in ("rocker_wall_drive", "rocker_wall_plain"):                              # pilots for the gusset screws (from outside)
        for sy in (1, -1):
            for h_ in GUSSET["wall_pilots"]:
                F[n_]["solid"] = F[n_]["solid"].cut(cq.Workplane("XY").center(sy * GUSSET["y"] * IN, h_ * IN).circle(WOOD_CLR / 2 * IN).extrude(0.1 * IN))
    F["battery_shelf"] = dict(solid=shelf_flat(), stock="1/2 in birch", qty=1, size=(SHELF["depth"], SHELF["len_y"]), thick="12mm")
    F["battery_shelf_cheek"] = dict(solid=cheek_flat(), stock="1/2 in birch", qty=2, size=(SHELF["cheek_d"], SHELF["cheek_h"]), thick="12mm")
    for n_, (x0, x1, y0, y1, _z) in zip(("rear", "front"), G["elec"]["lids"]):
        l_ = cq.Workplane("XY").rect((x1 - x0) * IN, (y1 - y0) * IN).extrude(0.1 * IN)
        for sx in (1, -1):
            for sy in (1, -1):
                l_ = l_.cut(cq.Workplane("XY").center(sx * ((x1 - x0) / 2 - 0.18) * IN, sy * ((y1 - y0) / 2 - 0.18) * IN).circle(0.075 * IN).extrude(0.1 * IN))
        F["electronics_lid_" + n_] = dict(solid=l_, stock="1/4 in birch ply", qty=1, size=(x1 - x0, y1 - y0), thick="6mm")
    F["rocker_gusset"] = dict(solid=gusset_flat(G), stock="18 mm Baltic birch", qty=4, size=(GUSSET["leg"], GUSSET["leg"]))
    F["rocker_end"] = dict(solid=cq.Workplane("XY").rect(2 * G["wall_in"] * IN, G["end_h"] * IN).extrude(0.1 * IN),
                           stock="18 mm Baltic birch", qty=2, size=(2 * G["wall_in"], G["end_h"]))
    F["ground_hub"] = dict(solid=cq.Workplane("XY").circle(4.0 * IN).circle(G["pivot_d"] / 2 * IN).extrude(0.1 * IN),
                           stock="18 mm Baltic birch", qty=1, size=(8.0, 8.0))
    arm_l = G["ring_od"] / 2 - 3.0
    arm = cq.Workplane("XY").rect(arm_l * IN, 3.5 * IN).extrude(0.1 * IN)
    for dx in (-arm_l / 2 + 1.0, arm_l / 2 - 1.5):
        arm = arm.cut(cq.Workplane("XY").center(dx * IN, 0).circle(0.1 * IN).extrude(0.1 * IN))
    F["ground_arm"] = dict(solid=arm, stock="18 mm Baltic birch", qty=3, size=(arm_l, 3.5))
    # ring in three 120-degree segments (a 30 x 15 half ring will not share an AltMill blank with anything);
    # since 2026-12-12 each third is CENTRED on an arm (joints at mid-span, 30/150/270, bridged by the lower layer),
    # screwed to the arm through four pilot holes at its middle
    ro, ri = G["ring_od"] / 2, G["ring_id"] / 2
    s60, c60 = math.sin(math.radians(60)), math.cos(math.radians(60))
    third = (cq.Workplane("XY").moveTo(-ro * s60 * IN, ro * c60 * IN).threePointArc((0, ro * IN), (ro * s60 * IN, ro * c60 * IN))
             .lineTo(ri * s60 * IN, ri * c60 * IN).threePointArc((0, ri * IN), (-ri * s60 * IN, ri * c60 * IN)).close()
             .extrude(0.1 * IN))
    for sgn in (-1, 1):
        for r_, da in ((12.3, 4.0), (14.2, 3.5)):          # pilots 0.86" either side of the arm centreline, on the arm
            a = math.radians(da)
            third = third.cut(cq.Workplane("XY").center(sgn * r_ * math.sin(a) * IN, r_ * math.cos(a) * IN)
                              .circle(WOOD_CLR / 2 * IN).extrude(0.1 * IN))
    F["ground_ring_third"] = dict(solid=third, stock="18 mm Baltic birch", qty=3, size=(2 * ro * s60, ro - ri * c60))
    # lower layer: the same sector with a half arm width (1.75") taken off each end, parallel to the arm's side
    low = (cq.Workplane("XY").moveTo(-ro * s60 * IN, ro * c60 * IN).threePointArc((0, ro * IN), (ro * s60 * IN, ro * c60 * IN))
           .lineTo(ri * s60 * IN, ri * c60 * IN).threePointArc((0, ri * IN), (-ri * s60 * IN, ri * c60 * IN)).close()
           .extrude(0.1 * IN))
    for sgn in (-1, 1):
        cutter = (cq.Workplane("XY").box(20 * IN, 3.5 * IN, IN).translate((10 * IN, 0, 0))
                  .rotate((0, 0, 0), (0, 0, 1), 90 - sgn * 60))
        low = low.cut(cutter)
    bb = low.val().BoundingBox()
    F["ground_ring_lower"] = dict(solid=low, stock="18 mm Baltic birch", qty=3, size=(bb.xlen / IN, bb.ylen / IN))
    bl = bearing_outline(G, 0.1)
    # bring the YZ-built D into the XY plane: (X, Y) = (z, y), straight edge at the top
    bl = bl.rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, 0.1 * IN))
    bl = cq.Workplane("XY").add(bl.val())          # re-home on XY so section()/DXF cut the flat, not the edge
    F["bearing_layer"] = dict(solid=bl, stock="18 mm Baltic birch", qty=4, size=(2 * R, R + G["chord_e"]))
    return S, F, dict(drive=holes_d, plain=holes_p)


def floor_screws(G):
    """#8 clearance holes in the floor, screwed from below: walls, end boards, gussets."""
    ply = G["ply"]
    pts = [(sx * (G["wall_in"] + ply / 2), y) for sx in (1, -1) for y in (-12, -6, 0, 6, 12)]
    pts += [(x, sy * (G["depth"] / 2 + ply / 2)) for sy in (1, -1) for x in (-7, 0, 7)]
    pts += [(sx * (G["wall_in"] - d_), sy * GUSSET["y"]) for sx in (1, -1) for sy in (1, -1) for d_ in GUSSET["floor_pilots"]]
    return pts


CORNER_R = 0.135                # relief circle through a square inside corner: one 1/4 bit can cut it
WOOD_CLR = 0.177                # #8 wood screw clearance in the first part (pilot 0.11 in the second); was drawn 0.14 in both


def _flat_floor(G):
    f = cq.Workplane("XY").rect(G["floor_w"] * IN, G["floor_l"] * IN).extrude(0.1 * IN)
    f = f.cut(cq.Workplane("XY").circle((G["pivot_d"] / 2 + 0.02) * IN).extrude(0.1 * IN))
    for x, y in floor_screws(G):
        f = f.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(WOOD_CLR / 2 * IN).extrude(0.1 * IN))
    for x, y, d_, _ in floor_fixings(G):
        f = f.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(d_ / 2 * IN).extrude(0.1 * IN))
    f = f.cut(cq.Workplane("XY").center(G["enc_hole"][0] * IN, G["enc_hole"][1] * IN).circle(G["enc_hole"][2] * IN).extrude(0.1 * IN))
    for p in az_cutouts(G):                                    # 2026-12-16: these were in the 3D floor but never in this outline
        f = f.cut(cq.Workplane("XY").polyline([(a * IN, b * IN) for a, b in list(p.exterior.coords)[:-1]]).close().extrude(0.1 * IN))
    for x, y in az_cutout_reliefs(G):
        f = f.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(CORNER_R * IN).extrude(0.1 * IN))
    return f


def dxf_extras(G):
    """Countersinks, counterbores and pockets per flat: name -> dict(ops, notes, mirror) for dxf_ops.write (2026-12-16)."""
    import dxf_ops as X
    E = {}
    ops = [X.csk(x, y, "#8", why="wood screws up into walls, ends and gussets") for x, y in floor_screws(G)]
    ops += [X.csk(x, y, "#6", why="lid standoffs") for x, y, d, k in floor_fixings(G) if k == "lid"]
    ops.append(X.pocket(0, 24 / 25.4 + 0.45, 1.0, 0.9, round(G["az_enc_floor_pocket"], 2), why="az encoder reader; depth from an ASSUMED 11 mm disc, measure it first"))
    E["rocker_floor"] = dict(ops=ops, mirror=True, notes=["UNDERSIDE UP. 4 x D0.110 pilots: Servo II plate, #8 x 5/8 from the top face (99 x 148 mm MEASURED)"])
    gus = [(sy * GUSSET["y"], h) for sy in (1, -1) for h in GUSSET["wall_pilots"]]
    E["rocker_wall_drive"] = dict(ops=[X.csk(y, h, "#8", why="into the corner gussets, from outside") for y, h in gus],
                                  notes=["OUTER FACE UP. 2 x D0.110 pilots: az spring anchor, #10 x 3/4 from outside", "D0.260: 1/4-20 bolts for the drive brackets and roller blocks"])
    E["rocker_wall_plain"] = dict(ops=[X.csk(y, h, "#8", side="BOTTOM", why="into the corner gussets, from outside") for y, h in gus]
                                  + [X.csk(y, h, "#8", why="into the battery shelf cheeks, from inside") for y, h in shelf_screws()], notes=["INNER FACE UP"])
    E["ground_ring_third"] = dict(ops=[X.csk(sg * r * math.sin(math.radians(da)), r * math.cos(math.radians(da)), "#8", why="into the arm; flush, two lie under the az track")
                                       for sg in (-1, 1) for r, da in ((12.3, 4.0), (14.2, 3.5))])
    E["battery_shelf"] = dict(ops=[X.csk(x, s * SHELF["cheek_y"], "#6", why="#6 x 1-1/4 up into the cheeks, with glue") for s in (1, -1) for x in SHELF_UP],
                              notes=["UNDERSIDE UP. Slot: battery strap"])
    E["battery_shelf_cheek"] = dict(notes=["back edge (left) against the wall: two 0.10 pilots, 1 deep, %.2f and %.2f above the shelf's top" % tuple(h + SHELF["drop"] - SHELF["t"] for h in SHELF["screw_h"])])
    for n in ("rear", "front"):
        E["electronics_lid_" + n] = dict(notes=["4 x D0.150: #6-32 into the standoffs"])
    E["bearing_layer"] = dict(notes=["INNER layer of each D (next to the box): cut 2. Outer layers: bearing_outer_drive, bearing_outer_plain",
                                     "D0.375: dowels pressed here; D0.281/0.266: 1/4-20 to the box and the strut",
                                     "RIM: cut 0.03 oversize, glue the two layers on the 3/8 dowels, then take the rim to size through both layers in one pass"])
    return E


def bearing_outer(G, side):
    """Outer D layer for side 'drive' or 'plain': same outline as bearing_layer + counterbores (and the parking bushing, drive side).
    -> dict(solid, ops, notes, mirror); OUTER face up."""
    import dxf_ops as X
    import drive
    bl = cq.Workplane("XY").add(bearing_outline(G, 0.1).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, 0.1 * IN)).val())     # (X, Y) = (z, y)
    hs = [(z, y) for y, z, d, k in G.get("bearing_holes", BEARING_HOLES) if k == "bolt"]
    ops = [X.cbore(x, y, *D_CBORE, why="1/4-20 to the box") for x, y in hs] + [X.cbore(STRUT["z"], STRUT["y"], *D_CBORE, why="1/4-20 x 1-3/8 to the side strut, no washer")]
    notes = ["OUTER FACE UP, %s side, cut 1" % side]
    engrave = []
    if side == "plain":
        engrave = [[(z, y) for y, z in pl] for pl in alt_scale()]
        ops.append(X.blind(0, 0, 0.375, 0.60, why="1/4-20 threaded insert: trunk post, on the altitude axis"))
        notes.append("Altitude scale: layer TOP_ENGRAVE, V-bit 0.02-0.03 deep AFTER the rim is cut to size, before stain; after the varnish fill the lines with cream or gold paint and wipe the face; 0 to 90 deg, long marks every 10")
    if side == "drive":
        pk = drive.park_numbers(G)
        (yb, zb), (yh, zh) = pk["bushing_yz_in"], pk["home_dimple_yz_in"]
        ops += [X.blind(zb, yb, 0.5, 0.50, why="parking bushing 1/4 ID x 1/2 OD x 1/2: better drilled on the finished scope, tube plumb"),
                X.blind(zh, yh, 0.25, 0.06, why="home switch dimple: same")]
    # in this outline x = 0 is the face that is up: the OUTER face on the plain side, the inner one on the drive side (so mirror that)
    return dict(solid=bl, ops=ops, notes=notes, mirror=(side == "drive"), engrave=engrave)


def az_cutout_reliefs(G):
    """Corner reliefs (dog bones) of the az cutouts: the square block has 0.02 in of room and a 1/4 bit leaves R 0.125 in each corner."""
    out = []
    for p in az_cutouts(G):
        c = p.centroid
        for x, y in list(p.exterior.coords)[:-1]:
            # unit vectors along the two edges meeting here = diagonal of a unit square toward the inside
            pts = list(p.exterior.coords)[:-1]
            i = pts.index((x, y))
            (xa, ya), (xb, yb) = pts[i - 1], pts[(i + 1) % 4]
            la, lb = math.hypot(xa - x, ya - y), math.hypot(xb - x, yb - y)
            q = CORNER_R / math.sqrt(2)
            out.append((x + q * ((xa - x) / la + (xb - x) / lb), y + q * ((ya - y) / la + (yb - y) / lb)))
    return out


def az_cutouts(G):
    """Shapely polygons of the four az roller cutouts in the floor (world x, y), as cut in build()."""
    from shapely.geometry import box as sbox
    from shapely import affinity
    w, l = G["blk_w"] + 0.54, G["blk_l"] + 0.04
    out = []
    for a in G["az_roller_angles"]:
        p = affinity.rotate(sbox(0.25 - w / 2, -l / 2, 0.25 + w / 2, l / 2), a, origin=(0, 0))
        out.append(affinity.translate(p, *polar(G["az_pad_r"], a)))
    return out
