"""
Upper cage, detailed for machining (v1).

Frame: inches in, millimetres out. Tube frame: optical axis = +Y (toward the
sky), focuser on -X, altitude axis along X. y=0 here is the SECONDARY CENTRE;
dob_model.py translates the assembly into place.

Every value in INPUTS marked INPUT is a placeholder until Nick confirms it.
"""
import math
import cadquery as cq

import secondary_holder as _sh       # hub joint geometry (push-screw circle and angles) lives with the holder

IN = 25.4

INPUTS = dict(
    plate=0.25,             # ring plate thickness: 1/4" 6061 (v3: the inverted-V diagonals carry the load, see cage_fe.py)
    board_t=0.25,           # focuser board plate
    lighten=True,           # v3: lightening slots back (cheap once the cage is triangulated)
    ring_id=17.5,
    ring_od=20.5,
    ring_gap=7.5,           # clear space between ring inner faces
    pole_od=1.0,            # INPUT: truss pole OD (reuse DobStuff pipes?)
    ft_clear_dia=2.75,      # Starlight BA20FL flat base (Nick's, 2026-12-13; Starlight's page): draw tube opening 2.75"
    ft_bolt_circle=2.75 * 2 ** 0.5,   # four holes on a 2.75" SQUARE, centre to centre (Starlight's page) = 3.889" bolt circle; was 3.0 ASSUMED
    ft_bolt_n=4,            # INPUT
    ft_bolt_tap="#8-32",    # INPUT
    vane_tip_hole=0.257,    # INPUT: Destiny vane-tip bolt (1/4" clearance assumed)
    endmill=0.25,           # INPUT: smallest end mill for aluminium profiles
)
I = INPUTS
T = I["plate"]
R_IN, R_OUT = I["ring_id"] / 2, I["ring_od"] / 2
R_BOLT = (R_IN + R_OUT) / 2          # 9.5"
CLR_14 = 0.257                       # 1/4-20 clearance
CLR_14_END, CLR_10_END = 0.281, 0.221   # ring holes over END-TAPPED bars and rods: their taps are drilled by hand (tolerance_study.py, 2026-12-17)
R_PAIR = 9.6                         # truss pair blocks centred at the model's truss_top_radius
PAIR_DOWEL_R = 0.35                  # truss_joints.PAIR_DOWEL_R (one dowel, radial offset)
TAP_14 = 0.201                       # 1/4-20 tap drill
CLR_10 = 0.201                       # #10 clearance
TAP_10 = 0.159                       # #10-32 tap drill

# angular layout (degrees from +X toward +Z, looking from the sky end)
TOPS = [0, 120, 240]                 # Destiny spider tower seats (upper ring)
DIAG_LO = [0, 90, 270]               # v3 diagonals: lower-ring nodes (mid-bay); each runs up to the two posts beside it
DIAG_OD = 0.50                       # solid 1/2" 6061 rod
APEX = [30, 150, 270]                # truss pair blocks (lower ring): bases at +/-60 land on the mirror cage's stub tubes at 90/210/330
STRUTS = [45, 135, 225, 315]         # 3/4" square posts between the rings; also the wire-spider anchors
CLOCK_DEG = 4                        # secondary clocking range (+/- deg): wire-spider hub's pull-screw slots (the quad hub clocks at the holder's vee plate)
STRUT_SQ = 0.75
QUAD = [0, 90, 180, 270]             # straight 4-vane spider blocks (0 deg shared with the curved set)
FINDER = 153                         # Waypoint finder (UniGuide 50) cradle, spanning both rings. Was 150 until 2026-12-13: on the lower
#                                      ring its two #10 holes (r 9.15, 9.85) then fell ON the 150 deg pair block's Helicoil (r 9.15) and
#                                      dowel (r 9.95) holes (found by reach_check.py's hole audit). 3 deg = 0.48 in of ring between them.
# Finder cradle (v3.2, lightened): a 1/4" x 1.0" 6061 bar outside the rings at FINDER, on a 1/2" angle block
# at each ring; a 1/4" tilt plate on the bar carries the finder shoe. The plate stands on three ball-point
# set screws: two side by side at the mirror end (the pitch hinge, so the plate cannot roll) and one at the
# sky end (pitch). A clamp screw at each end pulls it down (the sky one through a slot, for yaw); a yoke with
# two opposed screws sets yaw.
FC = dict(ring_screw_r=(9.15, 9.85),  # #10 FHCS through each ring into its angle block (radial line at FINDER)
          blk_x0=8.9, blk_x1=10.80, blk_leg_x0=10.35, blk_t=0.5, blk_leg_drop=1.5, blk_w=0.5,
          bar_t=0.25, bar_w=1.0, bar_screw_y=(2.85, 3.65),
          gap=0.12,                   # set-screw stand-off between bar and plate (pitch range ~ +/- gap/2)
          plate_t=0.25, plate_w=0.85, plate_len=6.0, hinge_z=0.3,
          pivot_y=-2.2, pull_y=2.0, push_y=2.45, yoke_y=(1.25, 1.75), yoke_w=1.6, yoke_base=0.35, yoke_top=0.165,
          shoe=(2.2, 1.25, 0.55),     # ASSUMED bought metal Synta-style finder shoe (long, wide, tall)
          shoe_holes=(-0.55, 0.55),   # ASSUMED #8-32 hole spacing along the axis: drill to the shoe you buy
          finder_len=10.43, finder_dia=2.4, cam_len=1.6, cam_dia=1.6, foot=0.25)
# 2026-12-13 (Nick: cut the top-end weight): the Waypoint is a plate-solving camera, so it does not need to be near the eye.
# The same cradle now spans the mirror box's two boards on the BELLY side (255 deg, under the tube, between the 240 and 270 deg spacer tubes): 1.8 lb leaves the cage,
# the altitude axis moves ~0.9 in toward the mirror, and its weight under the tube gives the nose-down bias at the zenith
# that balance_study.py found missing. "cage" restores the old position (ring holes, parts and all).
FINDER_ON = "box"
# 2026-12-17: on the new box the bar stands on two 1/2 x 1 x 1.5 in 6061 spacer blocks on the BACK WALL (mirror_box.M["finder_x"]
# off the centreline), each held by two #10-32 x 1-1/4 from inside through an 18 mm pad and the wall.
FCB = dict(FC, angle=270, blk_x0=9.668, blk_x1=10.168, blk_h=1.5, blk_w=1.0, blk_screw_dy=0.5,
           bar_screw_y=(5.57,),                       # = the middle of the two pads (dob_model.py sets it)
           finder_y=2.0)                              # finder slid 2 in toward the sky in its shoe: camera end clear of the rocker
FOCUSER = 180
RAIL_Z = 2.6                         # focuser board rails at z = +/-2.6
# Board mount (Nick, 2026-12-13: "I accept your recommendation"): "solid" = the board bolted flat to the rails on four
# 1/4-20 screws, the focuser squared with the BA20FL base's own levelling screws (focuser_board_fe.py: bending ~1/6 of the
# three-point board). "pushpull" = the old three push-pull pairs with a 0.06 in gap.
BOARD_MOUNT = "solid"
PP_GAP = 0.0 if BOARD_MOUNT == "solid" else 0.06   # gap between board and rails
# ballast (2026-12-17): 1 lb of brass on the focuser rail for every focuser load under ~2.5 lb (a bare 1.25 in eyepiece); off with the heavy 2 in ones
BALLAST = dict(yz=(1.75, 2.70), d=1.75, l=1.38)
BOARD_Y, BOARD_Z = 7.3, 6.4
PP = [(-3.0, +RAIL_Z), (-3.0, -RAIL_Z), (+3.0, +RAIL_Z)]   # board fixing points (y, z)
if BOARD_MOUNT == "solid":
    PP.append((+3.0, -RAIL_Z))

TB = I["board_t"]
RAIL_X = -(R_IN + TB + PP_GAP + 0.25)
# Destiny 180 Professional: aluminium vanes 1.5" tall x 1/16" thick, each end has a
# built-in 1/4-20 clinch nut fed by a radial screw from outside the tube wall.
VANE_H = 1.5
SPIDER_BLK = dict(radial=0.75, tang=1.0, tall=1.75)   # cut from 3/4" 6061 plate
SPIDER_SEAT_R = R_IN + SPIDER_BLK["radial"] / 2      # seat bolt circle (block centre)
y_lo_in = -I["ring_gap"] / 2         # lower ring inner (sky-side) face
y_hi_in = +I["ring_gap"] / 2         # upper ring inner (mirror-side) face
POST_TAP = 0.60                      # 1/4-20 tap drill depth in the post and rail ends
VANE_Y = y_hi_in - 0.05 - 0.75       # middle of the quad vanes = the stud holes through the posts


def pol(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def ang_of(x, z):
    return math.degrees(math.atan2(z, x)) % 360


# ---------------------------------------------------------------- 2D profiles
def ring_holes(kind):
    """List of (x, z, dia, note) in the ring plane."""
    h = []
    for a in STRUTS:
        x, z = pol(R_BOLT, a)
        h.append((x, z, CLR_14_END, "strut 1/4-20"))
    if kind == "lower":
        for a_lo, _hi, _m in diag_holes():   # diagonal rods, one #10-32 each
            h.append((*pol(R_BOLT, a_lo), CLR_10_END, "diagonal #10-32"))
        for a in APEX:                       # truss pair block (truss_joints.pair_block): centre stud + two reamed dowels
            x, z = pol(R_PAIR - 0.45, a)
            # 2026-12-12: the stud is captive in the pair block (knob underneath) and screws UP into the ring. The ring is
            # 1/4" cast plate, so the thread is a stainless 1/4-20 Helicoil, 1 D long (STI tap, 17/64 drill): a setup
            # thread used every night must not be cut straight into ATP-5. The stud ends flush with the ring top.
            h.append((x, z, 0.266, "pair block stud: 1/4-20 Helicoil 1D (17/64 drill, STI tap), 0.45 inboard"))
            x, z = pol(R_PAIR + PAIR_DOWEL_R, a)
            h.append((x, z, 0.250, "pair block 1/4 dowel, ream"))
    else:
        for _lo, a_hi, _m in diag_holes():
            h.append((*pol(R_BOLT, a_hi), CLR_10_END, "diagonal #10-32"))
        for a in sorted(set(TOPS) | set(QUAD)):   # spider block seats: curved (0/120/240) + quad (0/90/180/270)
            for d in (-0.3, 0.3):
                x, z = pol(SPIDER_SEAT_R, a + math.degrees(d / SPIDER_SEAT_R))
                h.append((x, z, CLR_14, "spider block 1/4-20"))
    for r in (FC["ring_screw_r"] if FINDER_ON == "cage" else ()):   # finder cradle angle block: 2x #10-32 FHCS, countersunk on the outer face
        x, z = pol(r, FINDER)
        h.append((x, z, CLR_10, "finder cradle #10 FHCS, csk outer face"))
    rail_x = RAIL_X                          # rail centre (rails are 0.5" deep in x)
    for z in (RAIL_Z, -RAIL_Z):
        h.append((rail_x, z, CLR_14_END, "board rail 1/4-20"))
    return h


def lightening_slots(holes, r1=9.2, r2=9.8, land=0.45, max_span=22.0):
    """Arc slots in the gaps between features; returns (a_start, a_end) degree pairs."""
    w = (r2 - r1) / 2
    rc = (r1 + r2) / 2
    feats = sorted(ang_of(x, z) for x, z, d, _ in holes)
    margin = math.degrees((w + land + max(d for *_, d, _n in holes) / 2) / rc)
    slots = []
    for i, a in enumerate(feats):
        b = feats[(i + 1) % len(feats)] + (360 if i == len(feats) - 1 else 0)
        s, e = a + margin, b - margin
        if e - s < 6:
            continue
        n = max(1, math.ceil((e - s) / max_span))
        rib = math.degrees(0.6 / rc) + 2 * math.degrees(w / rc)
        seg = (e - s - (n - 1) * rib) / n
        for k in range(n):
            a0 = s + k * (seg + rib)
            slots.append((a0, a0 + seg))
    return slots, rc, w


def slot_wire(a0, a1, rc, w):
    """Closed arc-slot outline in the XY sketch plane (x, z mapped to X, Y)."""
    p = lambda r, a: (r * math.cos(math.radians(a)) * IN, r * math.sin(math.radians(a)) * IN)
    am = (a0 + a1) / 2
    wp = (cq.Workplane("XY").moveTo(*p(rc + w, a0))
          .threePointArc(p(rc + w, am), p(rc + w, a1))
          .threePointArc((p(rc, a1)[0] + w * IN * math.cos(math.radians(a1 + 90)),
                          p(rc, a1)[1] + w * IN * math.sin(math.radians(a1 + 90))),
                         p(rc - w, a1))
          .threePointArc(p(rc - w, am), p(rc - w, a0))
          .threePointArc((p(rc, a0)[0] - w * IN * math.cos(math.radians(a0 + 90)),
                          p(rc, a0)[1] - w * IN * math.sin(math.radians(a0 + 90))),
                         p(rc + w, a0))
          .close())
    return wp


# Light baffle (2026-12-12; it was a shell in dob_model.py with no fixing, cutting through two vanes and two diagonals):
# a 0.04" black Kydex/ABS sheet opposite the focuser, bent to r 8.38 (0.38 outside the 8.0" beam, 0.09 inside the
# 0-deg diagonals, which chord in to r 8.47), +/-65 deg, on four clips per ring. Each clip is a 0.5 x 0.4" block (printed
# ASA or 6061) on the ring's inner face, one #6-32 into the ring; the sheet is riveted or taped to the clip's end.
# Two slots from the sky edge let the sheet slide down over the 45 and 315 deg vanes.
BAFFLE = dict(r=8.38, t=0.04, half=65.0, end_gap=0.05, clip_deg=(-60, -18, 18, 60), clip_w=0.5, clip_h=0.4,
              clip_r1=9.15, screw_r=8.95, slot_w=0.12, slot_below_vane=0.1)


def baffle_holes():
    return [(*pol(BAFFLE["screw_r"], a), 0.107, "baffle clip #6-32 tap") for a in BAFFLE["clip_deg"]]


def baffle():
    """Baffle sheet, clips and clip screws in the cage frame."""
    b = BAFFLE
    h = I["ring_gap"] - 2 * b["end_gap"]
    sheet = (cq.Workplane("XZ").circle(b["r"] * IN).circle((b["r"] - b["t"]) * IN).extrude(-h * IN)
             .translate((0, (y_lo_in + b["end_gap"]) * IN, 0)))
    a = math.radians(b["half"])
    wedge = (cq.Workplane("XZ").moveTo(0, 0).lineTo(12 * IN * math.cos(a), 12 * IN * math.sin(a)).lineTo(12 * IN, 0)
             .lineTo(12 * IN * math.cos(a), -12 * IN * math.sin(a)).close().extrude(-(h + 1) * IN)
             .translate((0, (y_lo_in - 0.5) * IN, 0)))
    sheet = sheet.intersect(wedge)
    y_vane_bot = y_hi_in - 0.05 - QUAD_VANE["h"]
    for ang in (45, 315):                                   # vane slots, open at the sky edge
        d = y_hi_in - (y_vane_bot - b["slot_below_vane"])
        cut = (cq.Workplane("XY").box(1.0 * IN, d * IN, b["slot_w"] * IN).translate((b["r"] * IN, (y_hi_in - d / 2) * IN, 0))
               .rotate((0, 0, 0), (0, 1, 0), -ang))
        sheet = sheet.cut(cut)
    clips = screws = None
    L = b["clip_r1"] - b["r"]
    for y0, ys in ((y_lo_in, y_lo_in - T), (y_hi_in - b["clip_h"], y_hi_in - b["clip_h"])):
        for ang in b["clip_deg"]:
            c = (cq.Workplane("XY").box(L * IN, b["clip_h"] * IN, b["clip_w"] * IN)
                 .translate(((b["r"] + L / 2) * IN, (y0 + b["clip_h"] / 2) * IN, 0)).rotate((0, 0, 0), (0, 1, 0), -ang))
            c = c.cut(cq.Workplane("XZ").center(b["screw_r"] * IN, 0).circle(0.072 * IN).extrude(-2 * IN).translate((0, (y0 - 1) * IN, 0)).rotate((0, 0, 0), (0, 1, 0), -ang))
            q = (cq.Workplane("XY").add(cq.Solid.makeCylinder(0.069 * IN, (b["clip_h"] + T) * IN,
                 cq.Vector(b["screw_r"] * IN, ys * IN, 0), cq.Vector(0, 1, 0))).rotate((0, 0, 0), (0, 1, 0), -ang))
            clips = c if clips is None else clips.union(c)
            screws = q if screws is None else screws.union(q)
    return dict(baffle=sheet, baffle_clips=clips, baffle_screws=screws)


def ring_plate(kind):
    holes = ring_holes(kind)
    plate = (cq.Workplane("XY").circle(R_OUT * IN).circle(R_IN * IN).extrude(T * IN))
    for x, z, d, _ in holes + baffle_holes():
        plate = plate.cut(cq.Workplane("XY").center(x * IN, z * IN).circle(d / 2 * IN).extrude(T * IN))
    slots, rc, w = lightening_slots(holes) if I["lighten"] else ([], 0, 0)      # (clip holes sit inboard of the slots)
    holes = holes + baffle_holes()
    for a0, a1 in slots:
        plate = plate.cut(slot_wire(a0, a1, rc, w).extrude(T * IN))
    return plate, holes, slots


def board_plate():
    """Focuser board in its own XY sketch plane: X = tube Y (along axis), Y = tube Z."""
    b = cq.Workplane("XY").rect(BOARD_Y * IN, BOARD_Z * IN).extrude(TB * IN)
    b = b.edges("|Z").fillet(0.25 * IN)
    b = b.cut(cq.Workplane("XY").circle(I["ft_clear_dia"] / 2 * IN).extrude(TB * IN))
    for k in range(I["ft_bolt_n"]):
        a = 45 + k * 360 / I["ft_bolt_n"]
        x, y = pol(I["ft_bolt_circle"] / 2, a)
        b = b.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(0.136 / 2 * IN).extrude(TB * IN))  # #8-32 tap
    for yy, zz in PP:
        if BOARD_MOUNT == "solid":
            b = b.cut(cq.Workplane("XY").center(yy * IN, -zz * IN).circle(0.201 / 2 * IN).extrude(TB * IN))       # 1/4-20 tap drill (#7)
        else:
            b = b.cut(cq.Workplane("XY").center((yy - 0.3) * IN, -zz * IN).circle(TAP_10 / 2 * IN).extrude(TB * IN))  # pull (tapped)
    return b


# ---------------------------------------------------------------- 3D placement
def to_tube_ring(plate, y_face, facing_up):
    """Sketch XY (x, z) -> tube (x, y, z): rotate so sketch +Y -> tube +Z, thickness along Y."""
    s = plate.rotate((0, 0, 0), (1, 0, 0), 90)          # sketch Y -> Z, thickness Z -> -Y
    if facing_up:                                         # thickness should grow +Y from y_face
        s = s.translate((0, (y_face + T) * IN, 0))
    else:
        s = s.translate((0, y_face * IN, 0))
    return s


def spider_blocks(angles, tip_hole=None):
    """Spider towers on the sky face of the upper ring. Each is cut flat from 3/4" plate
    (1.0" tangential x 1.75" tall), stands on the ring with 2x 1/4-20 tapped into its foot,
    and presents a 1.75" tall face at the ring ID, standing in for the tube wall the Destiny
    vanes were made to screw against. A radial 1/4" screw passes through the tower into the
    vane's clinch nut at mid-vane height. The quad set uses the same tower with a through
    hole for a threaded tension rod and outside nut."""
    tip = tip_hole or I["vane_tip_hole"]
    b = SPIDER_BLK
    y_mid = y_hi_in + T + b["tall"] / 2
    y_hole = y_hi_in + T + 0.125 + VANE_H / 2            # vane sits 1/8" above the ring
    blocks = None
    for a in angles:
        x, z = pol(SPIDER_SEAT_R, a)
        blk = (cq.Workplane("XY").box(b["radial"] * IN, b["tall"] * IN, b["tang"] * IN)
               .rotate((0, 0, 0), (0, 1, 0), -a)
               .translate((x * IN, y_mid * IN, z * IN)))
        hx, hz = pol(R_IN - 0.05, a)
        hole = cq.Solid.makeCylinder(tip / 2 * IN, (b["radial"] + 0.1) * IN,
                                     cq.Vector(hx * IN, y_hole * IN, hz * IN),
                                     cq.Vector(math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        blk = blk.cut(cq.Workplane("XY").add(hole))
        blocks = blk if blocks is None else blocks.union(blk)
    return blocks


WIRE_SENSE = {45: +1, 135: -1, 225: +1, 315: -1}   # both wires of a post land on the same side; neighbours alternate
EXT_H = 2.3                                          # post extension blocks above the upper ring (wire anchors)
EXT_RAD = 1.0                                        # ...1.0" radial x 0.75" tangential, one 5/16-18 bolt into the post end


def post_extensions():
    """4 blocks, 1.0" radial x 3/4" tangential, standing on the sky face of the upper ring at
    the post angles, each held by one 5/16-18 x 3" through block + ring into the post's tapped
    end (plus a 1/8" dowel so it cannot rotate). They carry the upper wire anchors ~1.9" above
    the ring; the wire pull (~75 lb) puts ~140 in-lb on the joint, which a 5/16 preload of
    ~2500 lb holds with a 3x margin against the face lifting."""
    y0 = y_hi_in + T
    blocks = None
    for a in STRUTS:
        x, z = pol(R_BOLT, a)
        b = (cq.Workplane("XY").box(EXT_RAD * IN, EXT_H * IN, STRUT_SQ * IN)
             .rotate((0, 0, 0), (0, 1, 0), -a).translate((x * IN, (y0 + EXT_H / 2) * IN, z * IN)))
        b = b.cut(cq.Workplane("XZ").center(x * IN, z * IN).circle(0.332 / 2 * IN).extrude(-EXT_H * IN)
                  .translate((0, y0 * IN, 0)))
        blocks = b if blocks is None else blocks.union(b)
    return blocks


def wire_spider(wire_dia=0.025, hub_dia=2.4, hub_wall=0.25, hub_y0=2.66, hub_top=5.9,
                y_anchor_hi=None, y_anchor_lo=0.9, offset_deg=50, stud_tang=0.15, senses=None):
    """Wire spider v2: long hollow hub, wires in two planes 3" apart.

    Why v2: the v1 hub was 1.3" tall, so its two wire planes were only 1.1" apart while the
    secondary's weight hangs ~2.4" below the hub centre. Tilt stiffness was ~1900 in-lb/rad
    and the focal point wandered ~1.2 mm from horizon to zenith (cage_fe.py). The v2 hub is a
    2.4" OD tube from the holder's top plate up past the upper ring; the upper wires anchor on
    post-extension blocks above the ring, the lower wires on the posts between the rings.
    Each post's high anchor runs DOWN to the hub's low rim and its low anchor runs UP to the
    high rim (a V, for axial stiffness); both land on the same side of the hub, offset_deg
    round from the post (50 deg, so the two posts feeding one side of the hub land 0.2" apart),
    and neighbouring posts alternate sides so no gravity load twists
    the hub. The two studs of a post sit +/-stud_tang either side of its centre line so the
    V's two wires pass ~0.1" apart where they cross. Projected on the aperture the 8 wires
    lie in only 2 directions: a 4-spike star image (78/102 deg X).
    Wire ends: ball-end (guitar) or crimped stop inside the hub bore, through 8 radial holes
    in the wall; #10-32 studs through the posts/extensions with the nut outside.
    Heights from the secondary centre (y = 0). Hub bottom plate = holder top plate."""
    senses = senses or WIRE_SENSE
    hub_r = hub_dia / 2
    if y_anchor_hi is None:
        y_anchor_hi = y_hi_in + T + EXT_H - 0.4
    hub_h = hub_top - hub_y0
    plate_h = 0.3
    hub = (cq.Workplane("XZ").circle(hub_r * IN).extrude(-hub_h * IN).translate((0, hub_y0 * IN, 0)))
    bore = (cq.Workplane("XZ").circle((hub_r - hub_wall) * IN).extrude(-(hub_h - plate_h) * IN)
            .translate((0, (hub_y0 + plate_h) * IN, 0)))
    hub = hub.cut(bore)
    hub = hub.cut(cq.Workplane("XZ").circle(0.135 * IN).extrude(-hub_h * IN).translate((0, hub_y0 * IN, 0)))
    for k in range(3):
        a0 = 90 + 120 * k
        # push screws: #10-32 tapped through the bottom plate at r 1.0, tips bear on the body's top face
        hx, hz = pol(1.0, a0)
        hub = hub.cut(cq.Workplane("XZ").center(hx * IN, hz * IN).circle(0.159 / 2 * IN)
                      .extrude(-plate_h * IN).translate((0, hub_y0 * IN, 0)))
        # pull screws at r 0.7 pass through +/-CLOCK_DEG arc slots (clock the secondary, then lock)
        for d in [x * 0.5 for x in range(-2 * CLOCK_DEG, 2 * CLOCK_DEG + 1)]:
            hx, hz = pol(0.7, a0 + d)
            hub = hub.cut(cq.Workplane("XZ").center(hx * IN, hz * IN).circle(0.1 * IN)
                          .extrude(-plate_h * IN).translate((0, hub_y0 * IN, 0)))
    y_hub_lo, y_hub_hi = hub_y0 + plate_h + 0.15, hub_top - 0.15
    r_face = R_BOLT - STRUT_SQ / 2                       # post inner face radius
    wires = studs = None
    runs = []
    for a in STRUTS:
        ux, uz = math.cos(math.radians(a)), math.sin(math.radians(a))
        tx, tz = pol(1.0, a + 90)                        # tangential unit vector on the post face
        for y_anchor, y_hub, tg, rf in ((y_anchor_hi, y_hub_lo, +stud_tang, R_BOLT - EXT_RAD / 2),
                                        (y_anchor_lo, y_hub_hi, -stud_tang, r_face)):
            ax, az = rf * ux + tg * tx, rf * uz + tg * tz
            p0 = cq.Vector(ax * IN, y_anchor * IN, az * IN)
            hx, hz = pol(hub_r, a + senses[a] * offset_deg)
            p1 = cq.Vector(hx * IN, y_hub * IN, hz * IN)
            d = p1 - p0
            w = cq.Workplane("XY").add(cq.Solid.makeCylinder(wire_dia / 2 * IN, d.Length, p0, d.normalized()))
            wires = w if wires is None else wires.union(w)
            runs.append((a, y_anchor, round(d.Length / IN, 2)))
            # wire hole through the hub wall (ball end / stop sleeve sits inside the bore)
            hub = hub.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(
                0.02 * IN, (hub_wall + 0.2) * IN, cq.Vector((hx - 0.1 * hx / hub_r) * IN, y_hub * IN, (hz - 0.1 * hz / hub_r) * IN),
                cq.Vector(hx, 0, hz).normalized() * -1)))
            # #10-32 tension stud radially through the post / extension, nut + washer on the outside
            stud = cq.Workplane("XY").add(cq.Solid.makeCylinder(
                0.095 * IN, (R_BOLT + STRUT_SQ / 2 - rf + 0.6) * IN,
                cq.Vector((ax - 0.1 * ux) * IN, y_anchor * IN, (az - 0.1 * uz) * IN),
                cq.Vector(ux, 0, uz)))
            nx, nz = (R_BOLT + STRUT_SQ / 2) * ux + tg * tx, (R_BOLT + STRUT_SQ / 2) * uz + tg * tz
            nut = cq.Workplane("XY").add(cq.Solid.makeCylinder(
                0.19 * IN, 0.18 * IN, cq.Vector(nx * IN, y_anchor * IN, nz * IN), cq.Vector(ux, 0, uz)))
            sn = stud.union(nut)
            studs = sn if studs is None else studs.union(sn)
    return dict(hub=hub, wires=wires, studs=studs, extensions=post_extensions()), runs


QUAD_VANE = dict(t=0.020, h=1.5)                     # 0.5 mm stainless, 1.5" tall
QUAD_HUB_DIA = 2.6                                   # inside the 3.5" secondary's shadow with the offset
QUAD_HUB_BORE = 1.5                                  # hollow upper part; the centring gauge plug drops into it (was 2.0 until 2026-12-12: the wall now carries the three push screws at r 1.05)
QUAD_VANE_RELIEF_R = 1.75                            # vane lower corner cut away inside this radius (holder body r 1.5 + 0.25)
HUB_PIN = dict(r=1.17, y=(2.92, 3.40), past=0.11)     # vane pins: radius along the vane, heights, depth past the slot
QUAD_VANE_R0 = 1.05                                  # vane inner end (slot 0.25" into the hub wall)


def quad_spider(hub_y0=2.66):
    """Straight 4-vane spider anchored on the four posts BETWEEN the rings (45/135/225/315 deg).

    Vanes: 0.020" x 1.5" stainless strips from the hub to the posts, just under the upper ring
    (vane top 0.05" below the ring's inner face). Outer end: a 1/2" fold riveted to a #10-32
    stud that passes radially through the post, nut and washer outside = tension, so the
    pull lands on a beam bolted to both rings, not on a block cantilevered off one ring.
    Inner end: the vane enters a 0.025" saw slot in the hub wall and is pinned by two #4-40
    screws. Hub: 2.6" dia 6061 from the holder's top plate (y = 2.66) to just under the ring;
    the bottom 0.3" is the holder's top plate. Joint (2026-12-12, secondary_holder.J): a 1/4-20
    centre bolt on disc springs is the only pull; three 1/4-28 push screws at r 1.05, 0/120/240 deg,
    run the full height of the hub wall (tapped in the bottom 0.5", clearance above) with knobs
    above the hub top and 1/4" balls in the holder's vee plate. The 1.5" bore gives a socket
    room on the centre bolt. Spikes at 45 deg to the altitude axis. Cage FE: see cage_fe.py spider='quad'."""
    t, h = QUAD_VANE["t"], QUAD_VANE["h"]
    y_top = y_hi_in - 0.05                             # vane top just under the upper ring
    y_c = y_top - h / 2
    hub_r = QUAD_HUB_DIA / 2
    hub_h = y_top - hub_y0
    plate_h = 0.3
    hub = cq.Workplane("XZ").circle(hub_r * IN).extrude(-hub_h * IN).translate((0, hub_y0 * IN, 0))
    hub = hub.cut(cq.Workplane("XZ").circle(QUAD_HUB_BORE / 2 * IN).extrude(-(hub_h - plate_h) * IN)
                  .translate((0, (hub_y0 + plate_h) * IN, 0)))
    hub = hub.cut(cq.Workplane("XZ").circle(0.135 * IN).extrude(-hub_h * IN).translate((0, hub_y0 * IN, 0)))
    for a0 in _sh.J["push_ang"]:
        hx, hz = pol(_sh.J["r_push"], a0)
        hub = hub.cut(cq.Workplane("XZ").center(hx * IN, hz * IN).circle(0.213 / 2 * IN)      # 1/4-28 tap drill
                      .extrude(-0.5 * IN).translate((0, hub_y0 * IN, 0)))
        hub = hub.cut(cq.Workplane("XZ").center(hx * IN, hz * IN).circle(0.266 / 2 * IN)      # clearance above
                      .extrude(-(hub_h - 0.5) * IN).translate((0, (hub_y0 + 0.5) * IN, 0)))
    # access holes through the hub's bottom plate over the vee plate's three #8-32 clocking screws (2026-12-13,
    # reach_check.py: with the holder hung on the hub the screws sat under solid plate and could not be loosened to clock
    # the secondary). A 9/64 hex key goes down the 1.5" bore; 5/16 holes cover the +/-4 deg of clocking.
    for a0 in _sh.J["clamp_ang"]:
        hx, hz = pol(_sh.J["clamp_r"], a0)
        hub = hub.cut(cq.Workplane("XZ").center(hx * IN, hz * IN).circle(0.3125 / 2 * IN).extrude(-plate_h * IN).translate((0, hub_y0 * IN, 0)))
    r_face = R_BOLT - STRUT_SQ / 2
    # two 3/32 x 3/8 roll pins per vane across the slot (they carry the vane's pull), in blind holes from the side away from the push screws
    pins = None
    for a, sd in ((45, 1), (135, 1), (225, -1), (315, -1)):
        (ux, uz), (tx, tz) = pol(1.0, a), pol(1.0, a + 90 * sd)
        for y in HUB_PIN["y"]:
            o = cq.Vector(HUB_PIN["r"] * ux - HUB_PIN["past"] * tx, y, HUB_PIN["r"] * uz - HUB_PIN["past"] * tz) * IN
            hub = hub.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.047 * IN, 1 * IN, o, cq.Vector(tx, 0, tz))))
            q = cq.Workplane("XY").add(cq.Solid.makeCylinder(0.0465 * IN, 0.375 * IN, o, cq.Vector(tx, 0, tz)))
            pins = q if pins is None else pins.union(q)
    vanes = studs = None
    for a in STRUTS:
        ux, uz = pol(1.0, a)
        r0, r1 = QUAD_VANE_R0, r_face - 0.05               # slot 0.25" into the hub wall; ends just short of the post face
        L = r1 - r0
        v = (cq.Workplane("XY").box(L * IN, h * IN, t * IN)
             .translate(((r0 + L / 2) * IN, y_c * IN, 0)))
        # relief at the hub end (2026-12-12, assembly_audit.py): below the hub the 1.5" vane ran through the holder's vee
        # plate (r 1.38) and body top (r 1.5), which the hub joint put 0.25" under the hub. Cut the lower inner corner
        # away out to QUAD_VANE_RELIEF_R, up to the hub's underside; the vane is full height from there to the post.
        v = v.cut(cq.Workplane("XY").box((QUAD_VANE_RELIEF_R - r0 + 0.1) * IN, (hub_y0 - (y_c - h / 2) + 0.1) * IN, 1 * IN)
                  .translate(((r0 - 0.1 + (QUAD_VANE_RELIEF_R - r0 + 0.1) / 2) * IN,
                              (y_c - h / 2 - 0.1 + (hub_y0 - (y_c - h / 2) + 0.1) / 2) * IN, 0)))
        v = v.rotate((0, 0, 0), (0, 1, 0), -a)
        hub = hub.cut(cq.Workplane("XY").box(0.3 * IN, (h + 0.1) * IN, 0.025 * IN)
                      .translate(((hub_r - 0.125) * IN, y_c * IN, 0)).rotate((0, 0, 0), (0, 1, 0), -a))
        vanes = v if vanes is None else vanes.union(v)
        stud = cq.Workplane("XY").add(cq.Solid.makeCylinder(
            0.095 * IN, (STRUT_SQ + 0.7) * IN,
            cq.Vector(r1 * ux * IN, y_c * IN, r1 * uz * IN), cq.Vector(ux, 0, uz)))
        nut = cq.Workplane("XY").add(cq.Solid.makeCylinder(
            0.19 * IN, 0.18 * IN,
            cq.Vector((R_BOLT + STRUT_SQ / 2) * ux * IN, y_c * IN, (R_BOLT + STRUT_SQ / 2) * uz * IN),
            cq.Vector(ux, 0, uz)))
        sn = stud.union(nut)
        studs = sn if studs is None else studs.union(sn)
    vanes = vanes.cut(pins)
    return dict(hub=hub, vanes=vanes, studs=studs, pins=pins), dict(
        vane_len_in=round(L, 2), vane_centre_y=round(y_c, 3), hub_top_y=round(y_top, 3), vane_angles=STRUTS)


ALIGN_BAR_X = (R_BOLT - STRUT_SQ / 2) * math.cos(math.radians(45))   # centre plane (in), opposite the focuser: the bar's cut ends land on the middle
#                            of the posts' inner faces (2026-12-17: at 6.0 they caught a 0.09 in sliver of each post, and nothing had a screw hole)
ALIGN_TAP = dict(d=0.159, deep=0.55, seat=0.20)   # #10-32 x 5/8 SHCS at y = 0, radial: tap in every post (all four alike), head seat 0.20 off the post face


def alignment_bar():
    """Removable tool for squaring the focuser: a 1/2" square 6061 bar at secondary height
    (y = 0) spanning the 45 and 315 degree posts, ends cut at 45 degrees to sit flat on the
    posts' inner faces, one #10-32 x 5/8 screw into each post. Bench tool: used before the baffle goes on. A 1/16" target hole on the X axis
    (the designed focuser axis) faces the focuser. Remove before observing: it sits in the beam."""
    r_face = R_BOLT - STRUT_SQ / 2
    z_end = (r_face - ALIGN_BAR_X * math.cos(math.radians(45))) / math.sin(math.radians(45))
    bar = cq.Workplane("XY").box(0.5 * IN, 0.5 * IN, 2 * (z_end + 0.6) * IN).translate((ALIGN_BAR_X * IN, 0, 0))
    for a in (45, 315):                                  # trim each end flush with the post face
        ux, uz = math.cos(math.radians(a)), math.sin(math.radians(a))
        cutter = (cq.Workplane("XY").box(4 * IN, 4 * IN, 4 * IN)
                  .translate(((r_face + 2) * IN, 0, 0))
                  .rotate((0, 0, 0), (0, 1, 0), -a))
        bar = bar.cut(cutter)
    target = cq.Workplane("YZ").circle(0.03125 * IN).extrude(0.5 * IN).translate(((ALIGN_BAR_X - 0.25) * IN, 0, 0))
    for a in (45, 315):
        d = cq.Vector(*(c for c in (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))))
        for rad, r0, r1 in ((CLR_10 / 2, r_face - 1, r_face + 0.1), (0.17, r_face - 1, r_face - ALIGN_TAP["seat"])):
            bar = bar.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(rad * IN, (r1 - r0) * IN, d * (r0 * IN), d)))
    return bar.cut(target)


GAUGE_ARMS = (45, 135)     # the two bars of the X gauge (deg), over the posts: clear of the quad vanes, towers and finder
GAUGE_PLUG = QUAD_HUB_BORE - 0.05   # drops into the quad hub's bore (the hub sits just under the ring); hollow, to clear the centre bolt and its spring stack


def centering_gauge():
    """Removable plywood X-gauge for centring the wire-spider hub while the wires are tensioned:
    two 1/2" x 1.5" bars across the ring (along 30-210 and 90-270 deg, clear of every tower,
    bracket, extension block and wire), four 1/4" spigot feet that locate on the ring ID, and a
    2.45" centre bore that must slip freely over the 2.40" hub (centred to +/-0.025")."""
    y0 = y_hi_in + T
    g = None
    for a in GAUGE_ARMS:
        bar = (cq.Workplane("XY").box(2 * (R_OUT - 0.1) * IN, 0.5 * IN, 1.5 * IN)
               .rotate((0, 0, 0), (0, 1, 0), -a).translate((0, (y0 + 0.25) * IN, 0)))
        g = bar if g is None else g.union(bar)
        for sgn in (1, -1):                                   # spigot feet on the ring ID
            x, z = pol(sgn * (R_IN - 0.01 - 0.25), a)
            foot = (cq.Workplane("XY").box(0.5 * IN, 0.25 * IN, 1.5 * IN)
                    .rotate((0, 0, 0), (0, 1, 0), -a).translate((x * IN, (y0 - 0.125) * IN, z * IN)))
            foot = foot.intersect(cq.Workplane("XZ").circle((R_IN - 0.01) * IN).extrude(-1 * IN).translate((0, (y0 - 0.5) * IN, 0)))
            g = g.union(foot)
    for a in STRUTS:                                          # pockets over the post bolt heads
        x, z = pol(R_BOLT, a)
        g = g.cut(cq.Workplane("XY").box(1.0 * IN, 0.6 * IN, 1.6 * IN).rotate((0, 0, 0), (0, 1, 0), -a)
                  .translate((x * IN, y0 * IN, z * IN)))
    plug = (cq.Workplane("XZ").circle(GAUGE_PLUG / 2 * IN).extrude(0.9 * IN)
            .translate((0, y0 * IN, 0)))                  # hangs 0.9" below the bar bottom, 0.6" into the hub bore
    g = g.union(plug)
    for a in _sh.J["push_ang"]:                               # pockets in bars and plug round the secondary's push-screw knobs, at any height setting
        x, z = pol(_sh.J["r_push"], a)
        g = g.cut(cq.Workplane("XZ").center(x * IN, z * IN).circle((_sh.J["knob_d"] / 2 + 0.1) * IN).extrude(-0.65 * IN)
                  .translate((0, (y0 - 0.40) * IN, 0)))
    g = g.cut(cq.Workplane("XZ").circle(0.45 * IN).extrude(1.6 * IN).translate((0, (y0 + 0.5) * IN, 0)))   # over the centre bolt head and springs
    return g, None


# DIAGONALS (solid rods since 2026-12-17, Nick: no lathe). Six plain 1/2 in 6061 rods, both ends sawn flat to the rings (the two cuts are
# parallel: never turn the rod between them) and tapped #10-32 SQUARE TO THE CUT, one screw through the ring at each end. Before that: 5/8
# tubes with twelve turned, bonded plugs. "hole" = screw line from the node centre (lower) / post centre (upper), along the ring. The rod's
# axis crosses the screw line `cross` inside the rod, so the leaning hole stays in the middle of it; a deeper hole would break out.
DIAG = dict(hole_lo=0.68, hole_hi=1.02, cross=0.18, tap=0.30, drill=0.38, screw_l=0.50)


def diag_holes():
    """[(kind, angle of the screw hole, node/post)] on the bolt circle: one line per tube end, tube by tube (lower, upper)."""
    out = []
    for m in DIAG_LO:
        for sg in (1, -1):
            out.append((m + sg * math.degrees(DIAG["hole_lo"] / R_BOLT), m + sg * (45 - math.degrees(DIAG["hole_hi"] / R_BOLT)), m))
    return out


def diag_axis(a_lo, a_hi):
    """Axis crossings with the two ring faces, and the direction (up)."""
    c = DIAG["cross"]
    (x0, z0), (x1, z1) = pol(R_BOLT, a_lo), pol(R_BOLT, a_hi)
    q0, q1 = cq.Vector(x0, y_lo_in + c, z0), cq.Vector(x1, y_hi_in - c, z1)
    d = (q1 - q0).normalized()
    return (q0 - d * (c / d.y)) * IN, (q1 + d * (c / d.y)) * IN, d


def diagonals():
    """v3 triangulation (iOptron RC-style): six solid 1/2 in 6061 rods in inverted Vs from the lower ring at 0/90/270 deg up to the upper
    ring beside the neighbouring posts. The focuser bay (135-225) stays open. Returns dict(rods, screws) and the lengths along the axis."""
    D_, rods, screws, lens = DIAG, [], [], []
    Y = cq.Vector(0, 1, 0)
    for a_lo, a_hi, m in diag_holes():
        p0, p1, d = diag_axis(a_lo, a_hi)
        rod = cq.Workplane("XY").add(cq.Solid.makeCylinder(DIAG_OD / 2 * IN, (p1 - p0).Length + 4 * IN, p0 - d * (2 * IN), d))
        slab = cq.Workplane("XZ", origin=(0, p0.y, 0)).rect(60 * IN, 60 * IN).extrude(-(p1.y - p0.y))
        rod = rod.intersect(slab)
        for p, n, ang, yf in ((p0, Y, a_lo, y_lo_in), (p1, Y * -1, a_hi, y_hi_in)):
            x, z = pol(R_BOLT, ang)
            q = cq.Vector(x * IN, yf * IN, z * IN)
            for t in (0.0, D_["drill"]):                                        # wall beside the hole at its mouth and its bottom
                w = DIAG_OD / 2 - TAP_10 / 2 - ((q + n * (t * IN) - p).cross(d)).Length / IN
                assert w > 0.04, f"cage diagonal: {w:.3f} in of wall beside the thread at depth {t}"
            rod = rod.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(TAP_10 / 2 * IN, D_["drill"] * IN, q, n)))
            flush = m == 270 and n.y > 0                                        # flat head: the 270 deg pair block seats over it
            s_ = cq.Solid.makeCylinder(0.095 * IN, D_["screw_l"] * IN, q - n * (T * IN), n)
            if not flush:
                s_ = s_.fuse(cq.Solid.makeCylinder(0.156 * IN, 0.19 * IN, q - n * (T * IN), n * -1))
            screws.append(s_)
        rods.append(rod.val())
        lens.append(round((p1 - p0).Length / IN, 3))
    wp = lambda l: cq.Workplane("XY").add(cq.Compound.makeCompound(l))
    return dict(rods=wp(rods), screws=wp(screws)), lens


def _local(flat, origin, xdir, normal):
    """Place an XY sketch solid (thickness along +Z) into the finder's local frame
    (x radial out, y along the tube axis toward the sky, z tangential)."""
    pl = cq.Plane(origin=tuple(v * IN for v in origin), xDir=xdir, normal=normal)
    return cq.Workplane("XY").add(flat.val().moved(cq.Location(pl)))


def finder_cradle(where=None):
    """Adjustable Waypoint cradle: between the cage rings at FINDER (where="cage") or between the mirror box's boards
    (where="box", y = 0 at the box's mid-height). Returns dict(parts, flats, info);
    parts are in the tube frame, flats are XY sketches for the DXFs (thickness along Z).
    Local frame: x radial (out), y tube axis (+ sky), z tangential."""
    where = where or FINDER_ON
    c = FCB if where == "box" else FC
    yh = c.get("yh", y_hi_in)
    T = c.get("T", I["plate"])
    FINDER = c.get("angle", globals()["FINDER"])
    fy = c.get("finder_y", 0.0)
    x0, x1, lx0, bt, drop, bw = c["blk_x0"], c["blk_x1"], c["blk_leg_x0"], c["blk_t"], c["blk_leg_drop"], c["blk_w"]
    # angle block profile (upper one, in local x-y; the lower one is its mirror image in y)
    prof = [(x0, yh - bt), (lx0, yh - bt), (lx0, yh - drop), (x1, yh - drop), (x1, yh + T), (lx0, yh + T),
            (lx0, yh), (x0, yh)]
    blk_flat = (cq.Workplane("XY").polyline([(px * IN, (py - yh) * IN) for px, py in prof]).close()
                .extrude(bw * IN))
    blk_flat = blk_flat.edges("|Z").edges(">X").fillet(0.06 * IN)
    blocks = None
    for sgn in (1, -1):
        if where == "box":
            yc = sgn * c["bar_screw_y"][0]
            b = cq.Workplane("XY").box((x1 - x0) * IN, c["blk_h"] * IN, bw * IN).translate(((x0 + x1) / 2 * IN, yc * IN, 0))
            for y, d0, x_ in ((yc, -1, x1), (yc - c["blk_screw_dy"], 1, x0), (yc + c["blk_screw_dy"], 1, x0)):
                b = b.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.159 / 2 * IN, 0.4 * IN, cq.Vector(x_ * IN, y * IN, 0), cq.Vector(d0, 0, 0))))
            blocks = b if blocks is None else blocks.union(b)
            continue
        b = _local(blk_flat, (0, yh, -bw / 2), (1, 0, 0), (0, 0, 1))
        if sgn < 0:
            b = b.mirror("XZ")
        for r in c["ring_screw_r"]:                 # #10-32 taps for the ring screws, 0.4" deep
            y_face = sgn * yh
            b = b.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.159 / 2 * IN, 0.4 * IN,
                      cq.Vector(r * IN, y_face * IN, 0), cq.Vector(0, -sgn, 0))))
        for y in c["bar_screw_y"]:                  # #10-32 taps for the bar screws (radial, into the leg)
            b = b.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.159 / 2 * IN, 0.45 * IN,
                      cq.Vector(x1 * IN, sgn * y * IN, 0), cq.Vector(-1, 0, 0))))
        blocks = b if blocks is None else blocks.union(b)

    # bar: flat in (y, z), thickness along x
    L = 2 * (c["bar_screw_y"][0] + c["blk_h"] / 2) if where == "box" else 2 * (yh + T)
    bar_flat = cq.Workplane("XY").rect(L * IN, c["bar_w"] * IN).extrude(c["bar_t"] * IN)
    bar_flat = bar_flat.edges("|Z").fillet(0.12 * IN)
    holes = [(sy * y, 0, 0.201, "#10 FHCS to angle block, csk outer face") for y in c["bar_screw_y"] for sy in (1, -1)]
    holes += [(c["pivot_y"], 0, 0.159, "#10-32 tap: hinge clamp screw"), (c["pull_y"], 0, 0.159, "#10-32 tap: pitch pull screw"),
              (sum(c["yoke_y"]) / 2, 0, 0.201, "#10 FHCS to yaw yoke, csk outer face")]
    for y, z, d, _ in holes:
        bar_flat = bar_flat.cut(cq.Workplane("XY").center(y * IN, z * IN).circle(d / 2 * IN).extrude(c["bar_t"] * IN))
    bar = _local(bar_flat, (x1, 0, 0), (0, 1, 0), (1, 0, 0))

    # tilt plate: flat in (y, z), thickness along x, a gap above the bar
    xp = x1 + c["bar_t"] + c["gap"]
    pl_flat = cq.Workplane("XY").rect(c["plate_len"] * IN, c["plate_w"] * IN).extrude(c["plate_t"] * IN)
    pl_flat = pl_flat.edges("|Z").fillet(0.12 * IN)
    phole = [(c["pivot_y"], 0, 0.221, "hinge clamp: #10 clearance (Belleville stack under the head)"),
             (c["push_y"], 0, 0.159, "#10-32 tap: pitch push set screw (ball point, bears on the bar)")]
    phole += [(c["pivot_y"], s * c["hinge_z"], 0.159, "#10-32 tap: hinge set screw (ball point)") for s in (1, -1)]
    phole += [(y, 0, 0.136, "#8-32 tap: finder shoe (ASSUMED spacing)") for y in c["shoe_holes"]]
    for y, z, d, _ in phole:
        pl_flat = pl_flat.cut(cq.Workplane("XY").center(y * IN, z * IN).circle(d / 2 * IN).extrude(c["plate_t"] * IN))
    pl_flat = pl_flat.cut(cq.Workplane("XY").center(c["pull_y"] * IN, 0).slot2D(0.45 * IN, 0.2 * IN, 90)
                          .extrude(c["plate_t"] * IN))   # pull-screw slot along z: room for yaw
    plate = _local(pl_flat, (xp, 0, 0), (0, 1, 0), (1, 0, 0))

    # yaw yoke: U in (z, x) wrapping the bar, thickness along y
    yw, yb, yt = c["yoke_w"], c["yoke_base"], c["yoke_top"]
    xb0, xtop = x1 - yb, xp + c["plate_t"] + yt
    hw = c["bar_w"] / 2
    u = [(-yw / 2, xb0), (yw / 2, xb0), (yw / 2, xtop), (hw, xtop), (hw, x1), (-hw, x1), (-hw, xtop), (-yw / 2, xtop)]
    yk_flat = cq.Workplane("XY").polyline([(pz * IN, px * IN) for pz, px in u]).close().extrude((c["yoke_y"][1] - c["yoke_y"][0]) * IN)
    ys = (c["yoke_y"][1] - c["yoke_y"][0]) / 2
    yk_profile = yk_flat                              # DXF outline (the cross holes are drilled afterwards)
    yk_flat = yk_flat.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.159 / 2 * IN, yb * IN,
                          cq.Vector(0, xb0 * IN, ys * IN), cq.Vector(0, 1, 0))))      # #10-32 tap from the bar screw
    xm = xp + c["plate_t"] / 2
    for sz in (1, -1):                               # 10-32 yaw screws through each arm, along z
        yk_flat = yk_flat.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.159 / 2 * IN, (yw / 2 - hw) * IN,
                              cq.Vector(sz * yw / 2 * IN, xm * IN, ys * IN), cq.Vector(-sz, 0, 0))))
    yoke = _local(yk_flat, (0, c["yoke_y"][0], 0), (0, 0, 1), (0, 1, 0))

    # bought shoe + the finder (UniGuide 50 slide base + G3M662C)
    sl, sw, sh = c["shoe"]
    xs = xp + c["plate_t"]
    shoe = cq.Workplane("XY").box(sh * IN, sl * IN, sw * IN).translate(((xs + sh / 2) * IN, 0, 0))
    xf = xs + sh + c["foot"] + c["finder_dia"] / 2
    fl = c["finder_len"]
    scope = cq.Workplane("XY").add(cq.Solid.makeCylinder(c["finder_dia"] / 2 * IN, fl * IN,
                                   cq.Vector(xf * IN, (fy - fl / 2) * IN, 0), cq.Vector(0, 1, 0)))
    cam = cq.Workplane("XY").add(cq.Solid.makeCylinder(c["cam_dia"] / 2 * IN, c["cam_len"] * IN,
                                 cq.Vector(xf * IN, (fy - fl / 2 - c["cam_len"]) * IN, 0), cq.Vector(0, 1, 0)))
    foot = cq.Workplane("XY").box(c["foot"] * IN, 2.0 * IN, 1.0 * IN).translate(((xs + sh + c["foot"] / 2) * IN, 0, 0))
    finder = scope.union(cam).union(foot)

    # the screws that hold the tilt plate (2026-12-12: without them the plate, shoe and finder floated 0.12" off the bar):
    # three ball-point #10-32 set screws in the plate standing on the bar, a clamp screw at each end into the bar,
    # and the two opposed yaw screws through the yoke arms onto the plate's edges
    def _scr(r, h, p, d):
        return cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, h * IN, cq.Vector(*[q * IN for q in p]), cq.Vector(*d)))
    xbar = x1 + c["bar_t"]
    screws = None
    for y, z in [(c["pivot_y"], c["hinge_z"]), (c["pivot_y"], -c["hinge_z"]), (c["push_y"], 0)]:
        q = _scr(0.095, xp + c["plate_t"] - xbar, (xbar, y, z), (1, 0, 0))
        screws = q if screws is None else screws.union(q)
    for y in (c["pivot_y"], c["pull_y"]):
        screws = screws.union(_scr(0.095, xp + c["plate_t"] - x1, (x1, y, 0), (1, 0, 0)))
        screws = screws.union(_scr(0.156, 0.19, (xp + c["plate_t"], y, 0), (1, 0, 0)))             # head
    for sz in (1, -1):
        screws = screws.union(_scr(0.095, yw / 2 - c["plate_w"] / 2 + 0.3, (xm, sum(c["yoke_y"]) / 2, sz * (yw / 2 + 0.3)), (0, 0, -sz)))
    screws = screws.union(_scr(0.095, yb, (xb0, sum(c["yoke_y"]) / 2, 0), (1, 0, 0)))                # yoke to bar

    rot = lambda w: w.rotate((0, 0, 0), (0, 1, 0), -FINDER)
    parts = {k: rot(v) for k, v in dict(blocks=blocks, bar=bar, plate=plate, yoke=yoke, shoe=shoe, finder=finder,
                                        screws=screws).items()}
    arm_p = c["push_y"] - c["pivot_y"]
    arm_y = sum(c["yoke_y"]) / 2 - c["pivot_y"]
    info = dict(where=where, angle=FINDER, half_gap=yh, board_t=T, finder_y=fy, finder_axis_r=round(xf, 3), bar_len=round(L, 3), plate_x=(round(xp, 3), round(xp + c["plate_t"], 3)),
                pitch_arcmin_per_turn=round(math.degrees(0.03125 / arm_p) * 60, 1),
                yaw_arcmin_per_turn=round(math.degrees(0.03125 / arm_y) * 60, 1),
                pitch_range_deg=round(math.degrees(c["gap"] * 0.5 / arm_p), 2),
                yaw_range_deg=round(math.degrees((hw - c["plate_w"] / 2) / arm_y), 2),
                bar_holes=holes, plate_holes=phole)
    return dict(parts=parts, flats=dict(block=blk_flat, bar=bar_flat, plate=pl_flat, yoke=yk_profile), info=info)


def finder_parts(fc):
    p = fc["parts"]
    return dict(finder_cradle=p["blocks"].union(p["bar"]), finder_adjuster=p["plate"].union(p["yoke"]).union(p["shoe"]),
                finder_screws=p["screws"], waypoint_finder=p["finder"])


def build():
    parts = {}
    lower, lower_holes, lower_slots = ring_plate("lower")
    upper, upper_holes, upper_slots = ring_plate("upper")
    parts["ring_lower"] = to_tube_ring(lower, y_lo_in - T, True)      # occupies y_lo_in-T .. y_lo_in
    parts["ring_upper"] = to_tube_ring(upper, y_hi_in, True)          # occupies y_hi_in .. y_hi_in+T

    # struts: 3/4" square 6061 posts, ends tapped 1/4-20, square to the radius
    struts = None
    for a in STRUTS:
        x, z = pol(R_BOLT, a)
        s = (cq.Workplane("XY").box(STRUT_SQ * IN, I["ring_gap"] * IN, STRUT_SQ * IN)
             .rotate((0, 0, 0), (0, 1, 0), -a).translate((x * IN, 0, z * IN)))
        for ye, dy in ((y_lo_in, 1), (y_hi_in, -1)):                  # end taps; the vane stud's cross hole is 0.80 below the upper ring
            s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(TAP_14 / 2 * IN, POST_TAP * IN, cq.Vector(x * IN, ye * IN, z * IN), cq.Vector(0, dy, 0))))
        ux, uz = pol(1.0, a)
        s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(CLR_10 / 2 * IN, 2 * IN, cq.Vector(x * IN, VANE_Y * IN, z * IN) - cq.Vector(ux, 0, uz) * IN, cq.Vector(ux, 0, uz))))
        s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(ALIGN_TAP["d"] / 2 * IN, (ALIGN_TAP["deep"] + 0.1) * IN,
                  cq.Vector(ux, 0, uz) * ((R_BOLT - STRUT_SQ / 2 - 0.1) * IN), cq.Vector(ux, 0, uz))))       # alignment bar screw
        struts = s if struts is None else struts.union(s)
    parts["struts"] = struts
    dg, _ = diagonals()
    parts["diagonal_rods"], parts["diagonal_screws"] = dg["rods"], dg["screws"]

    # board rails: 0.5 (x) x 0.75 (z) 6061 bar between the rings
    rails = None
    rx = RAIL_X
    for z in (RAIL_Z, -RAIL_Z):
        r = (cq.Workplane("XY").box(0.5 * IN, I["ring_gap"] * IN, 0.75 * IN)
             .translate((rx * IN, 0, z * IN)))
        for ye, dy in ((y_lo_in, 1), (y_hi_in, -1)):
            r = r.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(TAP_14 / 2 * IN, POST_TAP * IN, cq.Vector(rx * IN, ye * IN, z * IN), cq.Vector(0, dy, 0))))
        for yy, zz in PP:
            if zz == z:                                               # board screws: clearance through the rail
                r = r.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(CLR_14 / 2 * IN, 1 * IN, cq.Vector((rx - 0.5) * IN, yy * IN, z * IN), cq.Vector(1, 0, 0))))
        rails = r if rails is None else rails.union(r)
    sx, (sy, sz) = -(rx - 0.25), BALLAST["yz"]                        # removable ballast: a brass weight screwed by hand onto a stud in the +z rail
    X1 = cq.Vector(-1, 0, 0)
    P0 = lambda x: cq.Vector(-x * IN, sy * IN, sz * IN)
    rails = rails.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.1005 * IN, 0.5 * IN, P0(sx - 0.5), X1)))
    parts["ballast_stud"] = cq.Workplane("XY").add(cq.Solid.makeCylinder(0.125 * IN, 1.10 * IN, P0(sx - 0.45), X1))
    w = cq.Workplane("XY").add(cq.Solid.makeCylinder(BALLAST["d"] / 2 * IN, BALLAST["l"] * IN, P0(sx), X1)).faces("<X").edges().fillet(0.12 * IN)
    parts["ballast_weight"] = w.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.125 * IN, 0.75 * IN, P0(sx), X1)))
    parts["board_rails"] = rails
    # push-pull screws (2026-12-12: not drawn before, so the board, focuser and eyepiece hung in the 0.06" gap): at each of
    # the three points a 1/4-20 pull screw from the rail's outer face into the board, and a push set screw beside it
    bs = None
    for yy, zz in PP:
        for dy, r_, x_in in (((0.0, 0.125, R_IN),) if BOARD_MOUNT == "solid" else ((0.0, 0.125, R_IN), (0.45, 0.095, R_IN + TB))):
            q = cq.Workplane("XY").add(cq.Solid.makeCylinder(r_ * IN, (-(rx - 0.25) - x_in) * IN,
                                       cq.Vector((rx - 0.25) * IN, (yy + (dy if yy < 0 else -dy)) * IN, zz * IN), cq.Vector(1, 0, 0)))
            bs = q if bs is None else bs.union(q)
        bs = bs.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.19 * IN, 0.13 * IN,
                      cq.Vector((rx - 0.25 - 0.13) * IN, yy * IN, zz * IN), cq.Vector(1, 0, 0))))       # pull-screw head
    parts["board_screws"] = bs

    # focuser board: inner face at R_IN, outer face at R_IN + T
    b = board_plate()
    b = b.rotate((0, 0, 0), (0, 1, 0), -90)               # sketch Z (thickness) -> tube -X ... check below
    bb = b.val().BoundingBox()
    b = b.translate((-(R_IN * IN) - bb.xmax, 0, 0))       # inner face flush at x = -R_IN
    # sketch X was along the tube axis: turn it onto tube Y
    cx = -(R_IN + TB / 2) * IN
    parts["focuser_board"] = b.rotate((cx, 0, 0), (cx + 1, 0, 0), -90)

    parts["spider_blocks"] = spider_blocks(TOPS)

    fc = finder_cradle()
    if FINDER_ON == "cage":
        parts.update(finder_parts(fc))
    parts.update(baffle())

    # pair connectors under the lower ring (concept: needs an angle fixture to drill pole bores)
    conns = None
    for a in APEX:
        x, z = pol(R_BOLT, a)
        c = (cq.Workplane("XY").box(1.6 * IN, 1.25 * IN, 1.6 * IN)
             .rotate((0, 0, 0), (0, 1, 0), -a)
             .translate((x * IN, (y_lo_in - T - 0.625) * IN, z * IN)))
        conns = c if conns is None else conns.union(c)
    parts["pair_connectors_concept"] = conns

    info = dict(lower_holes=lower_holes, upper_holes=upper_holes,
                lower_slots=lower_slots, upper_slots=upper_slots, finder_cradle=fc["info"])
    return parts, info, dict(lower=lower, upper=upper, board=board_plate(), **{"finder_" + k: v for k, v in fc["flats"].items()})


if __name__ == "__main__":
    parts, info, flats = build()
    for k, v in parts.items():
        bb = v.val().BoundingBox()
        print(f"{k:26s} x {bb.xmin/IN:6.2f}..{bb.xmax/IN:6.2f}  y {bb.ymin/IN:6.2f}..{bb.ymax/IN:6.2f}  z {bb.zmin/IN:6.2f}..{bb.zmax/IN:6.2f}")
