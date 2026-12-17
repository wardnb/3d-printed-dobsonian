"""
Drive modules (2026-10-31): the same swing-arm on both axes.

    gearmotor (Pittman, 19.7:1) -> 16T GT2 -> 6 mm GT2 loop -> 32T (2:1) or 48T (3:1) on an 8 mm jackshaft
    -> 20T flangeless GT2 pinion meshing the 9 mm GT2 belt glued teeth-out on the rim.

The arm is two 1/4" 6061 plates (A next to the pinion, B carrying the motor) joined by three standoffs. It pivots on a
3/8" shoulder bolt placed ON THE RIM TANGENT through the pinion, so the drive force passes through the pivot (it
neither pulls the pinion in nor out); only the tooth separating force acts on the spring. The motor rides on the arm,
so the belt centre distance never changes with the swing; its mounting holes are slotted for tension and for the
2:1 / 3:1 swap (152 mm and 170 mm closed loops both fall at c ~ 52 mm).

Clutch: a compression spring under the arm's tail pushes the pinion into the belt (~25 lb at the pinion); a guide rod
through the tail carries an over-centre cam lever that pulls the tail back ~4 mm, lifting the pinion ~3 mm clear.

Local module frame (inches): origin at the pinion centre on the belt mid-plane; u along the rim tangent from the
pinion toward the pivot; w from the pinion toward the rim (the direction the spring pushes the pinion); s along the
shaft, from the pinion toward the arm stack. place(axis, G) maps it into the world.
"""
import math

import cadquery as cq
from shapely.geometry import Point
from shapely.ops import unary_union

IN = 25.4

# ---- bought parts (GT2 2 mm pitch)
PITCH = 2.0                                     # mm
PD = lambda n: n * PITCH / math.pi / IN         # pitch diameter, in
OD = lambda n: PD(n) - 0.508 / IN               # GT2 outside diameter
PINION_T = 20
MOTOR_T = 16                                    # 1/4" bore (the gearbox shaft is 1/4")
JACK_T = {"2:1": 32, "3:1": 48}
LOOP_MM = {"2:1": 152, "3:1": 170}              # standard GT2-6 mm closed loops
SHAFT_D = 8 / IN
MOTOR_SHAFT_L = 0.70                            # MEASURED 2026-11-08 flange face to tip (drawing said 0.75); dia 0.245 (1/4" bore pulley, set screw on the flat)
PULLEY_W = 0.55                                 # GT2 pulley hub + teeth width
S_PULLEY_FROM_B = 0.62                          # pulleys this far inboard of plate B: 16T engages the outer 0.38" of the 0.70" shaft (the flats), 0.07 clear of plate B
BRG_OD, BRG_W, BRG_FL = 22 / IN, 7 / IN, 25 / IN     # F608ZZ flanged
PLATE_T = 0.25
PLATE_GAP = 0.80                                # between plates A and B (pulleys live here)
# ---- arm layout along u (inches)
C_NOM = 52.0 / IN                               # motor-to-jackshaft centre distance
SLOT = 0.10                                     # +/- motor slot along u
U_PIVOT = 4.0
U_TAIL = -1.3                                   # spring / cam rod
R_LOBE = dict(jack=0.75, motor=1.40, pivot=0.50, tail=0.42)   # motor lobe takes the 1.63" square screw pattern (corner holes at r 1.15; 1.32 until 2026-12-16: the slots ended 0.06 from the edge)
# ---- motor (Pittman GM9000 family) -- ASSUMED until Nick measures the gearbox face
MOTOR_R, MOTOR_L = 0.80, 4.6
MOTOR_HOLES = [(sx * 0.815, sw * 0.815) for sx in (1, -1) for sw in (1, -1)]   # MEASURED 2026-11-08: four free, plain Ø0.15 holes
                                                # on a 1.63" square (the flange's countersunk set is taken by the gearbox screws) ->
                                                # #6-32 socket heads through the flange and plate B's slots, nyloc nuts between the plates
# ---- spring / clutch
PRELOAD_LB = 25.0                               # at the pinion (rim force ~12 lb; GT2 rack-style mesh needs ~2x)
LIFT = 0.12                                     # pinion lift when the cam is thrown (3 mm)


# ---- clutch lever, brake and parking lock (2026-12-12; were a placeholder block that ran through the 32T pulley)
# Clutch: the guide rod is fixed in the spring block and passes up through the tail block; a forked cam lever (two 1/8"
# cheeks, one each side of the rod, on a 1/4" cross pin) bears on the tail block's top. Drive: handle up, cam clear of the
# block. Hand: handle thrown 128 deg to horizontal, the cam pushes the tail down CAM_STROKE and sits 8 deg over centre.
CAM_RC, CAM_E, CAM_THROW_DEG, CAM_OVER_DEG = 0.42, 0.13, 120.0, 8.0
CAM_CLEAR = 0.03                                # cam to tail block with the pinion in mesh
CAM_HANDLE = 2.6
CAM_PIN_D = 0.125                               # alt: 1/8 x 5/8 hardened dowel through the 1/4 rod (2026-12-16; a 1/4 pin was drawn, as wide as the rod itself)
# Brake: a 1/4" rocker beside the D (in plate A's plane) on a 1/4" shoulder screw in an ear of the base plate. The arm's
# tail, going down, pushes the rocker's foot through a short stiff spring; the other end lifts a cork/rubber shoe onto
# the bare outer band of the rim (the old tape band, 0.23" wide, outboard of the wall). In drive the foot is free and
# the shoe hangs BRAKE_GAP off the rim.
BRAKE_PIVOT_DEG, BRAKE_PIVOT_DR = 9.0, 0.55      # rocker pivot: angle from the pinion along the rim, radial distance outside it
BRAKE_SHOE_DEG = (13.0, 18.5)                   # shoe span along the rim
BRAKE_GAP = 0.06
BRAKE_SHOE_BACK = 0.65                          # shoe block back edge, outside the rim (0.50 until 2026-12-16: its two tapped holes were 0.01 from that edge)
BRAKE_FOOT_W = -1.15                            # rocker foot centre, under the tail lobe
BRAKE_MU = 0.5                                  # cork or rubber on varnished birch -- ASSUMED
BRAKE_HOLD_INLB = dict(alt=140.0, az=120.0)     # alt raised from 100 on 2026-12-13 (Nick: "do both"): the heaviest eyepiece peaks at ~97 in-lb
_BRAKE_HOLD_WAS = dict(alt=100.0, az=120.0)     # hold torque wanted with the pinion out (Drives decision)
# Parking lock: hand-retractable 3/8-16 spring plunger (1/4" nose, lock-out type) in a block on the wall face, entering a
# drill bushing in the D's outer face at the zenith; a lever microswitch on the same block drops into a dimple = HOME.
PARK_U, PARK_W = 5.575, 2.1


# The az handle is clamped on its shaft so that it stands the same angle off the wall in both positions (2026-12-13: it
# lay ALONG the wall in drive, 0.45" off it, with no room for fingers behind it). 128 deg of throw -> 26 deg either side.
ALT_GRIP_OUT = 1.3
AZ_HANDLE_OUT_DEG = (180.0 - (CAM_THROW_DEG + CAM_OVER_DEG)) / 2


def belt_c(n1, n2, loop_mm):
    """Centre distance (mm) for a closed GT2 loop."""
    p1, p2 = n1 * PITCH / math.pi, n2 * PITCH / math.pi
    L = loop_mm
    b = L - math.pi * (p1 + p2) / 2
    return (b + math.sqrt(b * b - 2 * (p2 - p1) ** 2)) / 4


def numbers():
    out = {}
    for k, n in JACK_T.items():
        c = belt_c(MOTOR_T, n, LOOP_MM[k])
        out[k] = dict(jack_teeth=n, loop_mm=LOOP_MM[k], centre_mm=round(c, 2),
                      slot_offset_in=round(c / IN - C_NOM, 3))
    lever = (U_PIVOT - U_TAIL) / U_PIVOT
    out["spring_force_lb"] = round(PRELOAD_LB / lever, 1)
    out["tail_stroke_in"] = round(LIFT * lever, 3)
    out["cam"] = cam_numbers()
    return out


def cam_numbers():
    """Clutch cam: stroke, hand force (no brake term; brake_numbers adds it)."""
    th = math.radians(CAM_THROW_DEG)
    stroke = CAM_E * (1 - math.cos(th))                       # reach change between the two lever positions
    lever = (U_PIVOT - U_TAIL) / U_PIVOT
    return dict(stroke_in=round(stroke, 3), needed_in=round(LIFT * lever + CAM_CLEAR, 3),
                ok=stroke >= LIFT * lever + CAM_CLEAR - 1e-9)


def brake_numbers(Rr, w0, axis="alt", spring_tail_lb=22.0):
    """Statics of the brake rocker for a rim of radius Rr whose surface is w0 above the pinion centre.
    spring_tail_lb = the main spring's force at the tail with the cam thrown (19 lb + its rate x stroke, ASSUMED)."""
    pv, sh, n, t = _brake_geo(Rr, w0)
    arm_foot = abs(U_TAIL - pv[0])                            # the tail pushes straight along w
    r = (sh[0] - pv[0], sh[1] - pv[1])
    arm_n = abs(r[0] * n[1] - r[1] * n[0])
    arm_t = abs(r[0] * t[1] - r[1] * t[0])
    N = BRAKE_HOLD_INLB[axis] / (BRAKE_MU * Rr)
    foot = N * arm_n / arm_foot
    lever = (U_PIVOT - U_TAIL) / U_PIVOT
    stroke = cam_numbers()["stroke_in"]
    travel_free = BRAKE_GAP * arm_foot / arm_n                # foot travel before the shoe touches
    comp = stroke - CAM_CLEAR - 0.03 - travel_free            # 0.03 = foot spring cap to the tail lobe in drive
    cam_lb = spring_tail_lb + foot
    torque = cam_lb * (CAM_E + 0.15 * CAM_RC)
    return dict(shoe_normal_lb=round(N, 1), foot_lb=round(foot, 1), ratio_shoe_per_foot=round(arm_foot / arm_n, 2),
                self_energising_pct=round(100 * BRAKE_MU * arm_t / arm_n), spring_compression_in=round(comp, 3),
                spring_rate_lb_in=round(foot / comp), hold_change_per_0p01in_pct=round(100 * 0.01 / comp),
                cam_force_lb=round(cam_lb, 1), handle_lb=round(torque / CAM_HANDLE, 1),
                hold_inlb=BRAKE_HOLD_INLB[axis], mu_assumed=BRAKE_MU)


def _rim(Rr, w0, r, deg):
    """Point at radius r from the rim's centre, deg along the rim from the pinion toward the tail (-u)."""
    a = math.radians(deg)
    return (-r * math.sin(a), w0 + Rr - r * math.cos(a))


def _brake_geo(Rr, w0):
    pv = _rim(Rr, w0, Rr + BRAKE_PIVOT_DR, BRAKE_PIVOT_DEG)
    mid = sum(BRAKE_SHOE_DEG) / 2
    sh = _rim(Rr, w0, Rr, mid)
    a = math.radians(mid)
    n = (math.sin(a), math.cos(a))                           # toward the rim's centre
    t = (math.cos(a), -math.sin(a))
    return pv, sh, n, t


# hardware drawn so that every part touches what it mounts to (2026-11-08; all ASSUMED until the parts are in hand)
FLANGE_SQ, FLANGE_T = 2.0, 0.16                 # Pittman GM9000 gearbox face: 2.00" square x 0.16" thick, both MEASURED 2026-11-08
PILOT_R, PILOT_H = 0.0, 0.0                     # no pilot boss: the flange face is flat right up to the shaft (photo 2026-11-08)
PIVOT_SPACER_R = 0.35                           # turned 6061 spacer on the pivot bolt between the bracket and plate A/B
NUT_AF, NUT_T = 0.5625, 0.22                    # 3/8-16 nyloc on the pivot bolt
ROD_R = 0.125                                   # 1/4" guide rod through the tail
SPRING_R, SPRING_WIRE = 0.28, 0.06              # alt compression spring (19 lb at the working length)


def arm_poly():
    """Arm plate outline in (u, w) as a shapely polygon (convex hull of the four lobes)."""
    lobes = [Point(0, 0).buffer(R_LOBE["jack"], 64), Point(C_NOM, 0).buffer(R_LOBE["motor"], 64),
             Point(U_PIVOT, 0).buffer(R_LOBE["pivot"], 64), Point(U_TAIL, 0).buffer(R_LOBE["tail"], 64)]
    return unary_union(lobes).convex_hull


STANDOFFS = [(-0.75, 0.10), (U_PIVOT - 0.9, 0.45), (U_PIVOT - 0.9, -0.45)]   # third moved off the motor lobe 2026-11-08 (it sat on the #10-32 screw);
#   first moved 2026-12-16 from (-0.55, 0.55), where its hole ran 0.03 out through the plate's edge. A 48T (3:1) pulley would touch it: turn it down to 0.3 there


def arm_holes(plate):
    """(u, w, dia, kind) for plate 'A' (pinion side) or 'B' (motor side)."""
    h = [(0, 0, BRG_OD, "F608 bearing bore"), (U_PIVOT, 0, 0.500, "3/8 shoulder bolt in a 3/8 x 1/2 flanged bronze bushing"),
         (U_TAIL, 0, 0.281, "1/4 guide rod")]
    h += [(u, w, 0.201, "#10 standoff") for u, w in STANDOFFS]
    if plate == "B":
        h.append((C_NOM, 0, 0.55, f"motor shaft clearance, slot +/-{SLOT} (no pilot boss on the GM9000 flange)"))
        h += [(C_NOM + du, dw, 0.15, f"#6-32 motor screw (plain Ø0.15 flange holes; the countersunk set holds the gearbox), slot +/-{SLOT}") for du, dw in MOTOR_HOLES]
    return h


def arm_flat(plate, thick=0.1):
    p = arm_poly()
    for u, w, d, kind in arm_holes(plate):                     # every hole at least 0.1 inside the outline
        e = p.exterior.distance(Point(u, w)) - d / 2 - (SLOT if "slot" in kind else 0)
        assert p.contains(Point(u, w)) and e > 0.1, f"arm plate {plate}: {kind} at ({u}, {w}) is {e:.2f} from the edge"
    wp = cq.Workplane("XY").polyline([(x * IN, y * IN) for x, y in list(p.exterior.coords)[:-1]]).close().extrude(thick * IN)
    for u, w, d, kind in arm_holes(plate):
        if "slot" in kind:
            wp = wp.cut(cq.Workplane("XY").center(u * IN, w * IN).slot2D((2 * SLOT + d) * IN, d * IN).extrude(thick * IN))
        else:
            wp = wp.cut(cq.Workplane("XY").center(u * IN, w * IN).circle(d / 2 * IN).extrude(thick * IN))
    return wp


def arm_lb():
    return round(arm_poly().area * PLATE_T * 0.0975 * 2, 2)


# --------------------------------------------------------------------------
def frames(G):
    """Per-axis placement: origin, e_u, e_w, e_s (world, inches) and the s of plate A's inner face."""
    xi = G["bearing_x_in"]
    b = G["bands"]["belt"]
    alt = dict(O=(xi + (b[0] + b[1]) / 2, 0.0, G["cap_z"]), e_u=(0, 1, 0), e_w=(0, 0, 1), e_s=(1, 0, 0),
               sA=(G["bearing_x_out"] + 0.16) - (xi + (b[0] + b[1]) / 2))
    px, py = G["az_pinion_xy"]
    r = math.hypot(px, py)
    ew = (-px / r, -py / r, 0.0)
    eu = (py / r, -px / r, 0.0)                  # tangent, away from the drive wall
    zb = sum(G["az_belt_z"]) / 2                 # belt centre on the ring rim (the belt is the LOWER band since 2026-12-13)
    az = dict(O=(px, py, zb), e_u=eu, e_w=ew, e_s=(0, 0, 1), sA=(G["floor_z0"] + 0.04) - zb)
    return dict(alt=alt, az=az)


def _plane(F):
    O, eu, es = F["O"], F["e_u"], F["e_s"]
    pl = cq.Plane(origin=cq.Vector(*[c * IN for c in O]), xDir=cq.Vector(*eu), normal=cq.Vector(*es))
    ydir = pl.yDir
    sgn = 1.0 if (ydir.x * F["e_w"][0] + ydir.y * F["e_w"][1] + ydir.z * F["e_w"][2]) > 0 else -1.0
    return pl, sgn


def _cyl(pl, sgn, u, w, s0, length, r):
    return cq.Workplane(pl).center(u * IN, sgn * w * IN).circle(r * IN).extrude(length * IN).translate(
        pl.zDir.multiply(s0 * IN))


def _box(pl, sgn, u, w, s0, du, dw, ds):
    return cq.Workplane(pl).center(u * IN, sgn * w * IN).rect(du * IN, dw * IN).extrude(ds * IN).translate(
        pl.zDir.multiply(s0 * IN))


def _strip(pl, sgn, p0, p1, width, s0, ds):
    """A flat strip of the given width from local (u, w) p0 to p1, extruded along s."""
    (u0, w0), (u1, w1) = p0, p1
    L = math.hypot(u1 - u0, w1 - w0)
    nx, ny = -(w1 - w0) / L * width / 2, (u1 - u0) / L * width / 2
    pts = [(u0 + nx, w0 + ny), (u1 + nx, w1 + ny), (u1 - nx, w1 - ny), (u0 - nx, w0 - ny)]
    return (cq.Workplane(pl).polyline([(u * IN, sgn * w * IN) for u, w in pts]).close().extrude(ds * IN)
            .translate(pl.zDir.multiply(s0 * IN)))


def _poly(pl, sgn, pts, s0, ds):
    return (cq.Workplane(pl).polyline([(u * IN, sgn * w * IN) for u, w in pts]).close().extrude(ds * IN)
            .translate(pl.zDir.multiply(s0 * IN)))


def _arc(Rr, w0, r0, r1, d0, d1, n=12):
    """Ring-segment outline: radii r0..r1 about the rim centre, d0..d1 deg along the rim."""
    a = [d0 + (d1 - d0) * i / n for i in range(n + 1)]
    return [_rim(Rr, w0, r0, x) for x in a] + [_rim(Rr, w0, r1, x) for x in reversed(a)]


def cam_points(engaged, handle_offset_deg):
    """Cam pin P, cam centre C and handle end H in (u, w). The cam centre goes from 150 deg (drive) to 278 deg (hand:
    straight at the tail block, 8 deg over centre); the handle is fixed to the cam at handle_offset_deg from pin->centre."""
    P = (U_TAIL, 0.3 + CAM_CLEAR + CAM_RC - CAM_E * math.cos(math.radians(CAM_THROW_DEG)))     # tail block face is at w 0.3 in mesh
    c_deg = 270.0 + CAM_OVER_DEG - (CAM_THROW_DEG + CAM_OVER_DEG if engaged else 0.0)
    h_deg = c_deg + handle_offset_deg
    C = (P[0] + CAM_E * math.cos(math.radians(c_deg)), P[1] + CAM_E * math.sin(math.radians(c_deg)))
    H = (C[0] + CAM_HANDLE * math.cos(math.radians(h_deg)), C[1] + CAM_HANDLE * math.sin(math.radians(h_deg)))
    return P, C, H


def brake(F, pl, sgn, axis, Rr, w0, s_rock, s_rim, tw, s_ret):
    """Brake rocker (1/4" plate at s_rock), shoe, pad and foot spring. s_rim = (s0, s1) of the rim band the pad runs on."""
    S = {}
    pv, sh, n, t = _brake_geo(Rr, w0)
    d0, d1 = BRAKE_SHOE_DEG
    band = _poly(pl, sgn, _arc(Rr, w0, Rr + 0.2, Rr + 0.85, BRAKE_PIVOT_DEG - 2.0, d1), s_rock, PLATE_T)
    K = (pv[0] + 0.15, BRAKE_FOOT_W)
    A = (U_TAIL + 0.25, BRAKE_FOOT_W)
    rock = band.union(_strip(pl, sgn, pv, K, 0.45, s_rock, PLATE_T)).union(_strip(pl, sgn, (K[0] - 0.22, K[1]), A, 0.4, s_rock, PLATE_T))
    S[f"{axis}_brake_rocker"] = (rock, "ALU")
    lo, hi = min(s_rim), max(s_rim)
    S[f"{axis}_brake_shoe"] = (_poly(pl, sgn, _arc(Rr, w0, Rr + BRAKE_GAP + 0.125, Rr + BRAKE_SHOE_BACK, d0, d1), lo, s_rock - lo), "ALU")
    S[f"{axis}_brake_pad"] = (_poly(pl, sgn, _arc(Rr, w0, Rr + BRAKE_GAP, Rr + BRAKE_GAP + 0.125, d0, d1), lo, hi - lo), "BLACK")
    S[f"{axis}_brake_spring"] = (_cyl_w(F, U_TAIL, BRAKE_FOOT_W + 0.2, -R_LOBE["tail"] - 0.06 + tw, s_rock + PLATE_T / 2, 0.15), "BLACK")
    # adjustment: the shoe block's two #8 screws pass through radial slots in the rocker; set the pad 0.06" off the rim
    # with a feeler gauge in drive (0.01" of gap = 6 % of the hold). (A set screw under the foot spring was drawn first:
    # reach_check.py showed it buried between the tail and the spring block.)
    for i_, d_ in enumerate((14.5, 17.0)):
        q = _rim(Rr, w0, Rr + 0.42, d_)
        s_a, s_b = (min(s_rim), s_rock + PLATE_T + 0.12) if s_rock > max(s_rim) else (s_rock - 0.12, max(s_rim))
        S[f"{axis}_brake_shoe"] = (S[f"{axis}_brake_shoe"][0].cut(_cyl(pl, sgn, q[0], q[1], min(lo, s_rock) - 0.1, 2.0, 0.068)), "ALU")
        S[f"{axis}_brake_shoe_screw_{i_}"] = (_cyl(pl, sgn, q[0], q[1], s_a + 0.2, s_b - s_a - 0.2, 0.082), "BLACK")
    # return: a light torsion spring round the pivot screw's head holds the shoe off the rim in drive (on az gravity does
    # not act in the rocker's plane, so it cannot be left to the shoe's weight)
    S[f"{axis}_brake_return_spring"] = (_cyl(pl, sgn, pv[0], pv[1], s_ret, 0.08, 0.36).cut(_cyl(pl, sgn, pv[0], pv[1], s_ret - 0.01, 0.1, 0.27)), "BLACK")
    return S, pv


def _wpt(F, u, w, s):
    """Local (u, w, s) -> world cq.Vector in mm."""
    O, eu, ew, es = F["O"], F["e_u"], F["e_w"], F["e_s"]
    return cq.Vector(*[(O[i] + u * eu[i] + w * ew[i] + s * es[i]) * IN for i in range(3)])


def _cyl_w(F, u, w0, w1, s, r):
    """Cylinder along the local w axis from w0 to w1 (springs, guide rods)."""
    d = cq.Vector(*F["e_w"]) if w1 > w0 else cq.Vector(*F["e_w"]) * -1
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, abs(w1 - w0) * IN, _wpt(F, u, min(w0, w1) if w1 > w0 else max(w0, w1), s), d))


def _hex(pl, sgn, u, w, s0, length, af):
    """Hex nut / bolt head across-flats af, axis along s."""
    return cq.Workplane(pl).center(u * IN, sgn * w * IN).polygon(6, af / math.cos(math.pi / 6) * IN).extrude(length * IN).translate(
        pl.zDir.multiply(s0 * IN))


ALT_WALL_BOLTS = [(-0.75, -0.75), (-0.45, -1.85), (3.45, -0.75), (3.45, -1.85)]     # 1/4-20 FLAT heads flush in the plate (arm plate A runs 0.14 off it);
#                                          the lower left one moved from u -0.75 on 2026-12-16: its head sat under the spring block


def alt_base(G):
    """Alt drive base plate: shapely outline and holes [(u, w, dia, note)]; used by the solid AND the DXF."""
    from shapely.geometry import Polygon
    Rr, w0 = G["R"], G["z_alt"] - G["R"] - frames(G)["alt"]["O"][2]
    pv = _brake_geo(Rr, w0)[0]
    ear = w0 + Rr - math.sqrt(Rr ** 2 - (pv[0] + 0.5) ** 2) - 0.20      # 0.2 under the rim at the corner nearest the pinion
    out = Polygon([(pv[0] - 0.5, -2.2), (4.8, -2.2), (4.8, 0.45), (3.0, 0.45), (3.0, -0.3), (pv[0] + 0.5, -0.3), (pv[0] + 0.5, ear), (pv[0] - 0.5, ear)])
    h = [(u, w, 0.26, "1/4-20 FHCS to the wall, csk FRONT") for u, w in ALT_WALL_BOLTS]
    h += [(U_PIVOT, 0, 0.3125, "3/8-16 tap: arm pivot stud"), (pv[0], pv[1], 0.1495, "10-24 tap: brake pivot shoulder screw")]
    h += [(U_TAIL + du, -1.85, 0.201, "#10-32 FHCS into the spring block, csk BACK (wall side)") for du in (-0.25, 0.25)]
    return out, h


def module(G, axis, ratio="2:1", engaged=True):
    """World-frame solids of one drive module: dict name -> (solid, colour key)."""
    F = frames(G)[axis]
    pl, sgn = _plane(F)
    dw = 0.0 if engaged else -LIFT
    sA = F["sA"]
    sB = sA + PLATE_T + PLATE_GAP
    # rotate the arm about the pivot for the lift (small angle): w offset proportional to (U_PIVOT - u)
    def wof(u):
        return dw * (U_PIVOT - u) / U_PIVOT
    S = {}
    # arm plates (outline extruded along s); the lift is drawn as a w shift at the pinion (rotation about the pivot)
    p = arm_poly()
    for name, s0 in (("A", sA), ("B", sB)):
        flat = arm_flat(name, PLATE_T)
        solid = cq.Workplane(pl).add(flat.val().transformShape(pl.rG)).translate(pl.zDir.multiply(s0 * IN))
        if sgn < 0:
            solid = cq.Workplane(pl).add(flat.mirror("XZ").val().transformShape(pl.rG)).translate(pl.zDir.multiply(s0 * IN))
        if not engaged:
            ang = math.degrees(math.atan2(LIFT, U_PIVOT)) * sgn
            piv = cq.Vector(*[c * IN for c in F["O"]]) + cq.Vector(*F["e_u"]).multiply(U_PIVOT * IN)
            solid = solid.rotate(piv, piv + cq.Vector(*F["e_s"]), -ang)
        S[f"{axis}_arm_plate_{name}"] = (solid, "ALU")
    j = JACK_T[ratio]
    parts = {
        "pinion_20T": (_cyl(pl, sgn, 0, wof(0), -0.20, 0.40, OD(PINION_T) / 2), "ALU"),
        # hub no bigger than the teeth (0.24 r): with the roller track strip on the rim (R + 1/16, 2026-11-07) a stock
        # 16 mm hub would touch it. Use a hubless/long-toothed 20T pinion or turn the hub down to <= 12.5 mm
        "pinion_hub": (_cyl(pl, sgn, 0, wof(0), 0.20, 0.28, 0.24), "ALU"),
        "jackshaft_8mm": (_cyl(pl, sgn, 0, wof(0), -0.22, sB + PLATE_T + 0.1 + 0.22, SHAFT_D / 2), "ALU"),
        # F608ZZ flanged bearings: flange on the inner face of each plate
        "jack_bearing_A": (_cyl(pl, sgn, 0, wof(0), sA + PLATE_T, 0.06, 0.43), "ALU"),
        "jack_bearing_B": (_cyl(pl, sgn, 0, wof(0), sB - 0.06, 0.06, 0.43), "ALU"),
        f"pulley_{j}T": (_cyl(pl, sgn, 0, wof(0), sB - S_PULLEY_FROM_B, PULLEY_W, OD(j) / 2 + 0.03), "BLACK"),
        "pulley_16T": (_cyl(pl, sgn, C_NOM, wof(C_NOM), sB - S_PULLEY_FROM_B, PULLEY_W, 0.26), "BLACK"),
        # gearmotor: 1/4" output shaft through plate B to the 16T, square gearbox face on plate B, body behind it
        "motor_shaft": (_cyl(pl, sgn, C_NOM, wof(C_NOM), sB + PLATE_T - MOTOR_SHAFT_L, MOTOR_SHAFT_L, 0.1225), "ALU"),
        "motor_flange": (_box(pl, sgn, C_NOM, wof(C_NOM), sB + PLATE_T, FLANGE_SQ, FLANGE_SQ, FLANGE_T), "MOTOR"),
        "motor_GM9000": (_cyl(pl, sgn, C_NOM, wof(C_NOM), sB + PLATE_T + FLANGE_T, MOTOR_L - FLANGE_T, MOTOR_R), "MOTOR"),
        # pivot: 3/8 shoulder bolt with a turned spacer between the plates and a nyloc on the far end
        "pivot_spacer_AB": (_cyl(pl, sgn, U_PIVOT, 0, sA + PLATE_T, PLATE_GAP, 0.30), "ALU"),
    }
    for i, (mu, mw) in enumerate(MOTOR_HOLES):                                  # #6-32 screws through the flange and plate B
        parts[f"motor_screw_{i}"] = (_cyl(pl, sgn, C_NOM + mu, mw + wof(C_NOM), sB - 0.12, 0.12 + PLATE_T + FLANGE_T, 0.11), "BLACK")
    for (u, w) in STANDOFFS:
        parts[f"standoff_{u:+.2f}"] = (_cyl(pl, sgn, u, w + wof(u), sA + PLATE_T, PLATE_GAP, 0.19), "ALU")
    for k, v_ in parts.items():
        S[f"{axis}_{k}"] = v_
    # spring + guide rod + cam lever at the tail; base = the axis-specific bracket below
    tw = wof(U_TAIL)
    if axis == "alt":
        # base plate on the wall's outer face (s between the wall and plate A): it carries the pivot (u 4.0, w 0, where
        # the wall top is 0.5 above it) and a spring block under the tail; its top edge stays 0.14 under the jackshaft
        s_wall = G["wall_out"] - F["O"][0]
        Rr, w0 = G["R"], G["z_alt"] - G["R"] - F["O"][2]
        pv = _brake_geo(Rr, w0)[0]
        _o, _h = alt_base(G)
        base = _poly(pl, sgn, list(_o.exterior.coords)[:-1], s_wall, PLATE_T)
        for u_, w_, d_, _n in _h:
            base = base.cut(_cyl(pl, sgn, u_, w_, s_wall - 0.1, PLATE_T + 0.2, d_ / 2))
        S["alt_base_plate"] = (base, "ALU")
        S["alt_pivot_spacer"] = (_cyl(pl, sgn, U_PIVOT, 0, s_wall + PLATE_T, sA - (s_wall + PLATE_T), PIVOT_SPACER_R), "ALU")
        S["alt_pivot_bolt"] = (_cyl(pl, sgn, U_PIVOT, 0, s_wall, sB + PLATE_T + NUT_T - s_wall, 0.1875), "BLACK")   # stud: 3/8 ground rod, 3/8-16 both ends
        S["alt_pivot_nut"] = (_hex(pl, sgn, U_PIVOT, 0, sB + PLATE_T, NUT_T, NUT_AF), "BLACK")
        # tail: a block between the plates that the spring pushes and the rod passes through
        s_blk = sB + PLATE_T - (s_wall + PLATE_T)
        S["alt_spring_block"] = (_box(pl, sgn, U_TAIL, -1.85, s_wall + PLATE_T, 0.9, 0.5, s_blk), "ALU")
        sm = (sA + sB + PLATE_T) / 2
        # shop features (2026-12-16): rod reamed into the spring block, locked by a #8-32 set screw from its outer end; two #10-32
        # from behind the base plate; tail block held by one 1/4-20 flat head through each arm plate, free to square itself to the cam
        blk_ = S["alt_spring_block"][0].cut(_cyl_w(F, U_TAIL, -2.3, -1.4, sm, 0.125)).cut(_cyl(pl, sgn, U_TAIL, -1.85, sm, 2.0, 0.068))
        for du_ in (-0.25, 0.25):
            blk_ = blk_.cut(_cyl(pl, sgn, U_TAIL + du_, -1.85, s_wall + PLATE_T, 0.6, 0.0795))
        S["alt_spring_block"] = (blk_, "ALU")
        tb_ = _box(pl, sgn, U_TAIL, tw, sA + PLATE_T, 0.6, 0.6, PLATE_GAP).cut(_cyl_w(F, U_TAIL, -0.5 + tw, 0.5 + tw, sm, 0.1405))
        for s0_ in (sA + PLATE_T, sB - 0.24):
            tb_ = tb_.cut(_cyl(pl, sgn, U_TAIL, tw, s0_, 0.24, 0.1005))
        S["alt_tail_block"] = (tb_, "ALU")
        S["alt_spring"] = (_cyl_w(F, U_TAIL, -1.6, -0.3 + tw, sm, SPRING_R)
                           .cut(_cyl_w(F, U_TAIL, -1.65, -0.25 + tw, sm, SPRING_R - SPRING_WIRE)), "BLACK")
        b = G["bands"]["tape"]
        s_rim = (G["bearing_x_in"] + b[0] + 0.07 - F["O"][0], G["bearing_x_in"] + b[1] - 0.01 - F["O"][0])   # clear of the wall face
        bk, pv = brake(F, pl, sgn, "alt", Rr, w0, sA, s_rim, tw, sA + PLATE_T)
        S.update(bk)
        # forked cam lever on the rod's cross pin: two 1/8" cheeks either side of the rod, handle up at 60 deg in drive,
        # thrown to horizontal (toward the mirror end) for hand pushing
        Pc, Cc, Hc = cam_points(engaged, -90.0)
        lev = None
        for s0 in (sm - 0.25, sm + 0.125):
            q = _cyl(pl, sgn, Cc[0], Cc[1], s0, 0.125, CAM_RC).union(_strip(pl, sgn, Cc, Hc, 0.4, s0, 0.125))
            lev = q if lev is None else lev.union(q)
        # grip: a 1/2" bar through both cheeks, standing ALT_GRIP_OUT outboard of them (2026-12-13: as a 1/2" spacer between
        # the cheeks it sat 0.8" from the D's web at the zenith, with no room for fingers behind it)
        S["alt_cam_lever"] = (lev.union(_cyl(pl, sgn, Hc[0], Hc[1], sm - 0.25, 0.5 + ALT_GRIP_OUT, 0.25)), "BLACK")
        S["alt_cam_pin"] = (_cyl(pl, sgn, Pc[0], Pc[1], sm - 0.3125, 0.625, CAM_PIN_D / 2), "ALU")
        pin_w = Pc[1]
        S["alt_guide_rod"] = (_cyl_w(F, U_TAIL, -2.1, pin_w + 0.2, sm, ROD_R), "ALU")
        S["alt_brake_pivot_screw"] = (_cyl(pl, sgn, pv[0], pv[1], s_wall, sA + PLATE_T + 0.15 - s_wall, 0.125)
                                      .union(_cyl(pl, sgn, pv[0], pv[1], sA + PLATE_T, 0.15, 0.2)), "BLACK")
        S["alt_brake_pivot_spacer"] = (_cyl(pl, sgn, pv[0], pv[1], s_wall + PLATE_T, sA - s_wall - PLATE_T, 0.25), "ALU")
        # parking lock + home switch: an L block on the wall face past the arm pivot, standing up beside the D's outer face
        sD = G["bearing_x_out"] - F["O"][0]
        blk = (_box(pl, sgn, PARK_U, 0.6, s_wall, 0.75, 0.8, 0.9)
               .union(_box(pl, sgn, PARK_U, PARK_W - 0.35, sD + 0.06, 0.75, 1.5, s_wall + 0.9 - sD - 0.06)))
        # ear behind the home switch (an SS-5 size microswitch, 2 x M2 at 9.5 mm: it had nothing to screw to), taps, plunger thread
        blk = blk.union(_box(pl, sgn, PARK_U - 0.575, PARK_W, sD + 0.28, 0.4, 0.8, 0.25))
        for w_ in (0.42, 0.82):
            blk = blk.cut(_cyl(pl, sgn, PARK_U, w_, s_wall, 0.6, 0.1005))
        for w_ in (-0.187, 0.187):
            blk = blk.cut(_cyl(pl, sgn, PARK_U - 0.575, PARK_W + w_, sD + 0.2, 0.5, 0.0315))
        blk = blk.cut(_cyl(pl, sgn, PARK_U, PARK_W, sD, 1.5, 0.15625))
        S["alt_park_block"] = (blk, "ALU")
        S["alt_park_pin"] = (_cyl(pl, sgn, PARK_U, PARK_W, sD + 0.03, s_wall + 0.9 + 0.7 - sD - 0.03, 0.1875), "BLACK")   # drawn retracted
        S["alt_park_knob"] = (_cyl(pl, sgn, PARK_U, PARK_W, s_wall + 1.6, 0.4, 0.3), "BLACK")
        S["alt_home_switch"] = (_box(pl, sgn, PARK_U - 0.375 - 0.2, PARK_W, sD + 0.03, 0.4, 0.8, 0.25), "MOTOR")
    else:
        # bracket: a 1/4" strip from the pivot (above plate B) back to an angle on the drive wall's outer face;
        # an extension spring from a post on the wall pulls the tail toward the ring (+w); the cam pushes it out
        sb = sB + PLATE_T + 0.35
        Ox, Oy = F["O"][0], F["O"][1]
        eu, ew = F["e_u"], F["e_w"]
        def loc(xw, yw):
            dx, dy = xw - Ox, yw - Oy
            return dx * eu[0] + dy * eu[1], dx * ew[0] + dy * ew[1]
        piv_w = (Ox + U_PIVOT * eu[0], Oy + U_PIVOT * eu[1])
        # strip from past the pivot to the wall face, under a 2 x 2 x 1/4 angle bolted to the wall (2026-12-16: it was drawn butted
        # against the edge of a loose plate, with no way to fasten the two)
        strip = cq.Workplane("XY").box((piv_w[0] + 0.45 - G["wall_out"]) * IN, 0.9 * IN, PLATE_T * IN).translate(cq.Vector(
            (piv_w[0] + 0.45 + G["wall_out"]) / 2 * IN, piv_w[1] * IN, (F["O"][2] + sb + PLATE_T / 2) * IN))
        strip = strip.cut(_cyl(pl, sgn, U_PIVOT, 0, sb - 0.1, 0.5, 0.1885))
        S["az_pivot_spacer"] = (_cyl(pl, sgn, U_PIVOT, 0, sB + PLATE_T, sb - (sB + PLATE_T), PIVOT_SPACER_R), "ALU")
        S["az_pivot_bolt"] = (_cyl(pl, sgn, U_PIVOT, 0, sA - 0.30, sb + PLATE_T + NUT_T - sA + 0.30, 0.1875), "BLACK")
        S["az_pivot_head"] = (_hex(pl, sgn, U_PIVOT, 0, sA - 0.30, 0.30, NUT_AF), "BLACK")
        S["az_pivot_nut"] = (_hex(pl, sgn, U_PIVOT, 0, sb + PLATE_T, NUT_T, NUT_AF), "BLACK")
        zb = F["O"][2] + sb
        zc_ = lambda x, r, z0, z1: cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, (z1 - z0) * IN, cq.Vector(x * IN, piv_w[1] * IN, z0 * IN)))
        xw_, z1_ = G["wall_out"], zb + PLATE_T
        ang = (cq.Workplane("XY").box(2.0 * IN, 1.0 * IN, 0.25 * IN).translate(cq.Vector((xw_ + 1.0) * IN, piv_w[1] * IN, (z1_ + 0.125) * IN))
               .union(cq.Workplane("XY").box(0.25 * IN, 1.0 * IN, 2.0 * IN).translate(cq.Vector((xw_ + 0.125) * IN, piv_w[1] * IN, (z1_ + 1.0) * IN))))
        for dx_ in AZ_ANGLE_X:
            ang = ang.cut(zc_(xw_ + dx_, 0.1005, z1_ - 0.1, z1_ + 0.35))
            strip = strip.cut(zc_(xw_ + dx_, 0.0795, zb - 0.1, z1_ + 0.1))
        for h_ in AZ_ANGLE_Z:
            ang = ang.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.1005 * IN, 0.5 * IN, cq.Vector((xw_ - 0.1) * IN, piv_w[1] * IN, (z1_ + h_) * IN), cq.Vector(1, 0, 0))))
        S["az_base_bracket"] = (strip, "ALU")
        S["az_bracket_leg"] = (ang, "ALU")
        tu, twl = loc(G["wall_out"], Oy + U_TAIL * eu[1])
        sm = sA + PLATE_T + PLATE_GAP / 2
        # spring anchor: a 3/4 x 3/4 x 1/8 angle on the wall face, the spring's hook in a hole in its level leg (2026-12-16: it was a loose
        # block standing 23 deg askew, half sunk in the wall). Two #10 x 3/4 flat heads into the wall; goes on BEFORE the arm
        xh, yh, ys_, zs_ = spring_anchor(G)
        post = (cq.Workplane("XY").box(0.5 * IN, 1.4 * IN, 0.125 * IN).translate(cq.Vector((xw_ + 0.25) * IN, yh * IN, zs_ * IN))
                .union(cq.Workplane("XY").box(0.125 * IN, 1.4 * IN, 0.69 * IN).translate(cq.Vector((xw_ + 0.0625) * IN, yh * IN, (zs_ - 0.0625 + 0.345) * IN))))
        post = post.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.0625 * IN, 1 * IN, cq.Vector(xh * IN, yh * IN, (zs_ - 0.5) * IN))))
        for y_, z_ in ys_:
            post = post.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.1005 * IN, 0.5 * IN, cq.Vector((xw_ - 0.1) * IN, y_ * IN, z_ * IN), cq.Vector(1, 0, 0))))
        S["az_spring_post"] = (post, "ALU")
        w_edge = (Ox + U_TAIL * eu[0] - xw_ - 0.5) / -ew[0] - 0.07                        # where the spring's line crosses the leg's edge
        S["az_spring"] = (_strip(pl, sgn, (U_TAIL, R_LOBE["tail"] + 0.05 + tw), (U_TAIL, w_edge), 0.35, sm - 0.17, 0.34), "BLACK")
        # clutch (2026-12-12): the tail is only 1.45" from the wall, so a lever on a rod has nowhere to swing. Instead a
        # vertical 3/8" shaft in a bracket on the wall carries an eccentric disc above plate B that pushes a block on the
        # tail outward; the handle on top of the shaft lies along the wall in drive and swings 128 deg outward for hand.
        sT = sB + PLATE_T
        sy = -1.0 if eu[1] > 0 else 1.0                                          # the wall runs along world y: lay the handle along it
        wall_deg = math.degrees(math.atan2(sy * ew[1], sy * eu[1])) % 360       # (the arm's tangent is ~23 deg off the wall)
        Pc, Cc, Hc = cam_points(engaged, wall_deg + AZ_HANDLE_OUT_DEG - (270.0 - CAM_THROW_DEG))
        S["az_tail_block"] = (_box(pl, sgn, U_TAIL, tw, sT, 0.6, 0.6, 0.35).cut(_cyl(pl, sgn, U_TAIL, tw, sT - 0.1, 1, 0.1005)), "ALU")
        S["az_cam"] = (_cyl(pl, sgn, Cc[0], Cc[1], sT + 0.03, PLATE_T, CAM_RC), "BLACK")
        foot = cq.Workplane("XY").box(0.6 * IN, CAM_FOOT[1] * IN, 0.75 * IN).translate(cq.Vector(
            (G["wall_out"] + 0.3) * IN, (Oy + U_TAIL * eu[1] + twl * ew[1] + CAM_FOOT[0]) * IN, (F["O"][2] + sT + 0.40 + 0.375) * IN))
        S["az_cam_bracket"] = (_box(pl, sgn, U_TAIL, (0.35 + twl - 0.25) / 2, sT + 0.40, 0.9, twl - 0.25 - 0.35, 0.75)
                               .union(foot), "ALU")                             # foot flat on the wall face, two 1/4-20 through the wall
        # one convex profile from 3/4 plate (the arm stands 23 deg off the foot: the sharp notches between them are filled)
        from shapely.geometry import MultiPoint
        cb_ = S["az_cam_bracket"][0]
        bb_ = cb_.val().BoundingBox()
        hull = list(MultiPoint([(v_.X, v_.Y) for v_ in cb_.vertices().vals()]).convex_hull.exterior.coords)[:-1]
        cb_ = cq.Workplane("XY").polyline(hull).close().extrude(bb_.zlen).translate((0, 0, bb_.zmin))
        cb_ = cb_.cut(_cyl(pl, sgn, Pc[0], Pc[1], sT, 2.0, 0.1885))
        for h_ in CAM_FOOT[2]:
            cb_ = cb_.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.1005 * IN, 0.5 * IN, cq.Vector(
                G["wall_out"] * IN, (Oy + U_TAIL * eu[1] + twl * ew[1] + h_) * IN, (F["O"][2] + sT + 0.40 + 0.375) * IN), cq.Vector(1, 0, 0))))
        S["az_cam_bracket"] = (cb_, "ALU")
        S["az_cam_shaft"] = (_cyl(pl, sgn, Pc[0], Pc[1], sT + 0.03, 0.40 + 0.75 + 0.27, 0.1875), "ALU")
        S["az_cam_lever"] = (_strip(pl, sgn, Pc, (Pc[0] + (Hc[0] - Cc[0]), Pc[1] + (Hc[1] - Cc[1])), 0.5, sT + 1.17, 0.25)
                             .union(_cyl(pl, sgn, Pc[0], Pc[1], sT + 1.17, 0.25, 0.3)), "BLACK")
        # brake: the same rocker as on alt, in a plane just under the floor, on a 3/16" strip screwed up into the floor;
        # the shoe hangs down to the bare top band of the upper ring layer's rim, ABOVE the belt, so the rocker can be
        # lifted straight off its pivot post without the pad catching the belt
        Rr = G["ring_od"] / 2
        w0 = math.hypot(*G["az_pinion_xy"]) - Rr
        s_fl = G["floor_z0"] - F["O"][2]
        s_rock = s_fl - 0.19 - 0.02 - PLATE_T
        s_rim = (G["az_pad_z"][0] - F["O"][2], G["az_pad_z"][1] - F["O"][2])
        bk, pv = brake(F, pl, sgn, "az", Rr, w0, s_rock, s_rim, tw, s_rock - 0.08)
        S.update(bk)
        # one 1/4-20 x 1-3/4 SHCS up the tail holds it all: striker (head sunk in it), plate A, spacer (the return spring's hook goes
        # round it), plate B, and the cam's block, which it threads into (2026-12-16; none of the three had a fastener)
        S["az_brake_striker"] = (_box(pl, sgn, U_TAIL, (0.30 - R_LOBE["tail"]) / 2 + tw, s_rock, 0.6, 0.30 + R_LOBE["tail"], sA - s_rock)
                                 .cut(_cyl(pl, sgn, U_TAIL, tw, s_rock - 0.1, 1.0, 0.133)).cut(_cyl(pl, sgn, U_TAIL, tw, s_rock - 0.1, 0.45, 0.205)), "ALU")
        S["az_tail_spacer"] = (_cyl(pl, sgn, U_TAIL, tw, sA + PLATE_T, PLATE_GAP, 0.1875).cut(_cyl(pl, sgn, U_TAIL, tw, sA, 2, 0.130)), "ALU")
        S["az_tail_bolt"] = (_cyl(pl, sgn, U_TAIL, tw, s_rock + 0.35, 1.75, 0.125).union(_cyl(pl, sgn, U_TAIL, tw, s_rock + 0.10, 0.25, 0.1875)), "BLACK")
        dxl = (-eu[0], -ew[0])                                                   # world -x (in under the floor) in (u, w)
        S["az_brake_bracket"] = (_strip(pl, sgn, (pv[0] - 0.35 * dxl[0], pv[1] - 0.35 * dxl[1]),
                                        (pv[0] + 2.3 * dxl[0], pv[1] + 2.3 * dxl[1]), 0.9, s_fl - 0.19, 0.19), "ALU")
        bb_ = S["az_brake_bracket"][0].cut(_cyl(pl, sgn, pv[0], pv[1], s_fl - 0.3, 0.4, 0.07475))
        for k_ in (1.5, 2.0):
            bb_ = bb_.cut(_cyl(pl, sgn, pv[0] + k_ * dxl[0], pv[1] + k_ * dxl[1], s_fl - 0.3, 0.4, 0.1005))
        S["az_brake_bracket"] = (bb_, "ALU")
        S["az_brake_pivot_screw"] = (_cyl(pl, sgn, pv[0], pv[1], s_rock - 0.15, s_fl - s_rock + 0.15, 0.125)
                                     .union(_cyl(pl, sgn, pv[0], pv[1], s_rock - 0.15, 0.15, 0.2)), "BLACK")
        bs = None
        for k_ in (1.5, 2.0):
            q = _cyl(pl, sgn, pv[0] + k_ * dxl[0], pv[1] + k_ * dxl[1], s_fl - 0.19, 0.19 + 0.5, 0.095)
            bs = q if bs is None else bs.union(q)
        S["az_brake_bracket_screws"] = (bs, "BLACK")
    return S


# az cam bracket foot: (shift toward the front, length, bolt places) along y from the cam shaft line. Moved forward 2026-12-15: the
# rocker's corner gusset (y 5.85-6.55 inside the wall) covered the rear bolt
CAM_FOOT = (0.27, 1.64, (0.25, 0.80))


AZ_ANGLE_X, AZ_ANGLE_Z = (0.75, 1.45), (0.85, 1.55)           # 2 x 2 x 1/4 angle: #10-32 into the strip (from the wall); 1/4-20 up the wall (from the heel)


def spring_anchor(G):
    """Az spring anchor on the wall: hook hole (x, y), the two screws [(y, z)], height of the level leg (world)."""
    F = frames(G)["az"]
    (Ox, Oy, Oz), eu, ew = F["O"], F["e_u"], F["e_w"]
    xh = G["wall_out"] + 0.275
    yh = Oy + U_TAIL * eu[1] + (Ox + U_TAIL * eu[0] - xh) / -ew[0] * ew[1]
    zs = Oz + F["sA"] + PLATE_T + PLATE_GAP / 2
    return xh, yh, [(yh + d, zs + 0.37) for d in (-0.45, 0.45)], zs


def wall_holes(G):
    """1/4" bolt holes the drive brackets need in the drive wall, as (y, z_world)."""
    F = frames(G)
    cz = F["alt"]["O"][2]
    hol = [(u, cz + w) for u, w in ALT_WALL_BOLTS]                                 # alt base plate
    hol += [(PARK_U, cz + 0.42), (PARK_U, cz + 0.82)]                            # parking-lock block
    az = F["az"]
    sB = az["sA"] + PLATE_T + PLATE_GAP
    zb = az["O"][2] + sB + PLATE_T + 0.35
    py = az["O"][1] + U_PIVOT * az["e_u"][1]
    hol += [(py, zb + PLATE_T + h_) for h_ in AZ_ANGLE_Z]                        # az bracket angle (its heel stands on the strip)
    ty = az["O"][1] + U_TAIL * az["e_u"][1]
    twl_ = ((G["wall_out"] - az["O"][0]) * az["e_w"][0] + (ty - az["O"][1]) * az["e_w"][1])
    cy = ty + twl_ * az["e_w"][1]
    zc = az["O"][2] + sB + PLATE_T + 0.40 + 0.375
    hol += [(cy + h_, zc) for h_ in CAM_FOOT[2]]                                      # az cam bracket foot
    return hol


def _cam_shape(P, C):
    """Cam disc about C with the detent flat: 0.006 deep where the cam bears on the tail block with the lever thrown, so
    the lever snaps 8 deg over centre and stops there. (P, C) as drawn in the drive position."""
    from shapely.geometry import Polygon
    from shapely import affinity
    disc = Point(C).buffer(CAM_RC, 96)
    a = math.radians(270.0 - (CAM_THROW_DEG + CAM_OVER_DEG))             # thrown contact direction, turned back to the drive pose
    d = CAM_RC - 0.006
    cut = Polygon([(d, -1), (d + 1, -1), (d + 1, 1), (d, 1)])
    cut = affinity.translate(affinity.rotate(cut, math.degrees(a), origin=(0, 0)), C[0], C[1])
    return disc.difference(cut)


def _extrude(shape, holes, thick=0.1):
    wp = cq.Workplane("XY").polyline([(x * IN, y * IN) for x, y in list(shape.exterior.coords)[:-1]]).close().extrude(thick * IN)
    for ring in shape.interiors:
        wp = wp.cut(cq.Workplane("XY").polyline([(x * IN, y * IN) for x, y in list(ring.coords)[:-1]]).close().extrude(thick * IN))
    for u, w, d in holes:
        wp = wp.cut(cq.Workplane("XY").center(u * IN, w * IN).circle(d / 2 * IN).extrude(thick * IN))
    return wp


def _bsize(shape):
    x0, y0, x1, y1 = shape.bounds
    return (round(x1 - x0, 2), round(y1 - y0, 2))


def detail_flats(G):
    """Shop-made clutch and brake plates as flats (2026-12-12/13): one DXF each, holes as noted."""
    from shapely.geometry import Polygon, LineString
    out = {}
    Fr = frames(G)
    rims = dict(alt=(G["R"], G["z_alt"] - G["R"] - Fr["alt"]["O"][2]),
                az=(G["ring_od"] / 2, math.hypot(*G["az_pinion_xy"]) - G["ring_od"] / 2))
    for axis, (Rr, w0) in rims.items():
        pv = _brake_geo(Rr, w0)[0]
        d1 = BRAKE_SHOE_DEG[1]
        K, A = (pv[0] + 0.15, BRAKE_FOOT_W), (U_TAIL + 0.25, BRAKE_FOOT_W)
        shp = unary_union([Polygon(_arc(Rr, w0, Rr + 0.2, Rr + 0.85, BRAKE_PIVOT_DEG - 2.0, d1)),
                           LineString([pv, K]).buffer(0.225, cap_style=2), LineString([(K[0] - 0.22, K[1]), A]).buffer(0.2, cap_style=2)])
        for d in (14.5, 17.0):                                       # radial slots for the shoe screws (gap adjustment)
            shp = shp.difference(LineString([_rim(Rr, w0, Rr + 0.36, d), _rim(Rr, w0, Rr + 0.48, d)]).buffer(0.085))
        holes = [(pv[0], pv[1], 0.3125)]
        out[f"brake_rocker_{axis}"] = dict(solid=_extrude(shp, holes), qty=1, size=_bsize(shp), stock="quarter-inch-6061",
                                           note="pivot 5/16 for a 1/4 x 5/16 bronze bushing; two radial #8 slots for the shoe block (pad gap adjustment)")
    base, bh = alt_base(G)
    out["alt_base_plate"] = dict(solid=_extrude(base, [h[:3] for h in bh]), qty=1, size=_bsize(base), stock="quarter-inch-6061",
                                 note="four 1/4-20 flat heads to the wall; 3/8-16 tap for the arm pivot stud; 10-24 tap for the brake rocker's shoulder screw; two #10 flat heads from the BACK into the spring block")
    # alt cam cheek (two, 1/8"): cam with detent flat + handle
    Pc, Cc, Hc = cam_points(True, -90.0)
    chk = unary_union([_cam_shape(Pc, Cc), LineString([Cc, Hc]).buffer(0.2, cap_style=2), Point(Hc).buffer(0.25, 32)])
    out["alt_cam_cheek"] = dict(solid=_extrude(chk, [(Pc[0], Pc[1], CAM_PIN_D), (Hc[0], Hc[1], 0.19)]), qty=2, size=_bsize(chk),
                                stock="eighth-inch-6061", note="1/8 cross-pin hole 0.13 off the cam centre; #10 for the grip screw")
    # az cam disc and handle (1/4")
    cam = _cam_shape(Pc, Cc)
    out["az_cam_disc"] = dict(solid=_extrude(cam, [(Pc[0], Pc[1], 0.375)]), qty=1, size=_bsize(cam), stock="quarter-inch-6061",
                              note="3/8 shaft hole 0.13 off centre, cross-pinned or set-screwed to the shaft")
    hdl = unary_union([LineString([(0, 0), (CAM_HANDLE, 0)]).buffer(0.25, cap_style=2), Point(0, 0).buffer(0.3, 32)])
    out["az_cam_handle"] = dict(solid=_extrude(hdl, [(0, 0, 0.375)]), qty=1, size=_bsize(hdl), stock="quarter-inch-6061",
                                note="3/8 shaft hole; clamp slot or set screw")
    return out


def park_numbers(G):
    """Where the parking bushing and the home dimple go in the drive-side D (D frame = tube frame y, z), and how far the
    bushing is from the D's own dowel and bolt holes."""
    import rocker
    Fr = frames(G)["alt"]
    def d_frame(u, w):                                      # at the zenith the tube frame is turned 90 deg about X
        return (Fr["O"][2] + w - G["z_alt"], -u)
    b = d_frame(PARK_U, PARK_W)
    h = d_frame(PARK_U - 0.575, PARK_W)
    near = min((math.hypot(b[0] - y, b[1] - z) - d / 2 - 0.25, k) for y, z, d, k in G.get("bearing_holes", rocker.BEARING_HOLES))
    return dict(bushing_yz_in=[round(b[0], 3), round(b[1], 3)], radius_from_axis_in=round(math.hypot(*b), 2),
                home_dimple_yz_in=[round(h[0], 3), round(h[1], 3)],
                wall_to_nearest_D_hole_in=round(near[0], 2), nearest_is=near[1], ok=near[0] > 0.25,
                note="1/4 ID x 1/2 OD drill bushing, outer face of the drive-side D only; drill with the tube locked plumb")


def flats(G=None):
    """2D flats for the DXFs: arm plates (per axis: the az arm is the mirror image of the alt one, so the countersinks fall on
    opposite faces of the same outline), clutch, brake and bracket plates. ops/mirror/notes: see dxf_ops.write."""
    import dxf_ops as X
    out = {}
    nts = ["outline D0.866 (22 mm) bores: F608 bearings, flange on the inner face; D0.500: 3/8 ID bronze bushing",
           "long slots on plate B: motor shaft and four #6-32 (belt tension)"]
    for pl_ in "AB":
        for ax in ("alt", "az"):
            ops = [X.csk(u, w, "#10", why="standoff screws, flush: OUTER face up") for u, w in STANDOFFS]
            if ax == "alt":
                ops.append(X.csk(U_TAIL, 0, "1/4", why="tail block screw"))
            out[f"drive_arm_plate_{pl_}_{ax}"] = dict(solid=arm_flat(pl_), qty=1, size=_size(), stock="quarter-inch-6061", ops=ops, notes=nts,
                                                      mirror=(pl_ == "A") == (ax == "alt"))
    if G is None:
        return out
    out.update(detail_flats(G))
    _, bh = alt_base(G)
    b = out["alt_base_plate"]
    b["ops"] = [X.csk(h[0], h[1], "1/4", why="bolts to the wall, nuts inside the rocker") for h in bh if "FRONT" in h[3]]
    b["ops"] += [X.csk(h[0], h[1], "#10", side="BOTTOM", why="into the spring block, from the wall side") for h in bh if "BACK" in h[3]]
    b["notes"] = X.hole_notes(bh)
    for nm in ("brake_rocker_alt", "brake_rocker_az", "alt_cam_cheek", "az_cam_disc", "az_cam_handle"):
        out[nm]["notes"] = [out[nm]["note"]]
    F = frames(G)["az"]
    L = F["O"][0] + U_PIVOT * F["e_u"][0] + 0.45 - G["wall_out"]                  # az strip: x from the wall face
    st = cq.Workplane("XY").center(L / 2 * IN, 0).rect(L * IN, 0.9 * IN).extrude(0.1 * IN)
    for x, d in [(L - 0.45, 0.377)] + [(x_, 0.159) for x_ in AZ_ANGLE_X]:
        st = st.cut(cq.Workplane("XY").center(x * IN, 0).circle(d / 2 * IN).extrude(0.1 * IN))
    out["az_base_bracket"] = dict(solid=st, qty=1, size=(round(L, 2), 0.9), stock="quarter-inch-6061", notes=["D0.377 arm pivot bolt; 2 x #10-32 tap for the wall angle. Square end against the wall"])
    bb = cq.Workplane("XY").center(0.975 * IN, 0).rect(2.65 * IN, 0.9 * IN).extrude(0.1 * IN)
    for x, d in ((0, 0.1495), (1.5, 0.201), (2.0, 0.201)):
        bb = bb.cut(cq.Workplane("XY").center(x * IN, 0).circle(d / 2 * IN).extrude(0.1 * IN))
    out["az_brake_bracket"] = dict(solid=bb, qty=1, size=(2.65, 0.9), stock="three-sixteenths-6061", notes=["D0.1495: 10-24 tap, brake pivot shoulder screw"],
                                   ops=[X.csk(x, 0, "#10", why="wood screws up into the floor; heads flush, the brake rocker runs 0.02 below") for x in (1.5, 2.0)])
    cb = module(G, "az")["az_cam_bracket"][0]                                     # plan profile (3/4 plate), seen from above
    v0 = cb.val().BoundingBox()
    cb = cb.translate(cq.Vector(-v0.xmin, -v0.ymin, -v0.zmin))
    for axis, t_ in (("alt", "cut 0.36 thick"), ("az", "cut 0.88 tall")):
        Rr = G["R"] if axis == "alt" else G["ring_od"] / 2
        pts = _arc(Rr, -Rr, Rr + BRAKE_GAP + 0.125, Rr + BRAKE_SHOE_BACK, *BRAKE_SHOE_DEG, n=24)        # rim centre far above: only the shape matters
        u0, w0_ = min(p[0] for p in pts), min(p[1] for p in pts)
        from shapely.geometry import Polygon as _P
        hs = [_rim(Rr, -Rr, Rr + 0.42, d_) for d_ in (14.5, 17.0)]
        sh = _P([(p[0] - u0, p[1] - w0_) for p in pts])
        out[f"brake_shoe_{axis}"] = dict(solid=_extrude(sh, [(q[0] - u0, q[1] - w0_, 0.136) for q in hs]), qty=1, size=_bsize(sh), stock="6061-bar",
                                         notes=["profile of the shoe block, " + t_ + "; 2 x #8-32 tap. Concave edge carries the pad"])
    out["az_cam_bracket"] = dict(solid=cb, qty=1, size=(round(v0.xlen / IN, 2), round(v0.ylen / IN, 2)), stock="three-quarter-6061",
                                 notes=["D0.377 reamed for the 3/8 cam shaft; two 1/4-20 x 0.5 deep in the wall face (edge): sheet 7"])
    return out


def _size():
    x0, y0, x1, y1 = arm_poly().bounds
    return (round(x1 - x0, 2), round(y1 - y0, 2))


if __name__ == "__main__":
    import json
    print(json.dumps(numbers(), indent=1), "arm plates (pair) lb", arm_lb(), "size", _size())
