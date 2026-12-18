"""
Machining package for the truss joint blocks. Run after truss_joints.py's inputs (out/params.json) are current:
  .venv/bin/python joint_machining.py        (~3 min; ends with a check of every G-code file against the finished solids)
2026-12-17: the corner blocks of the corner clamp replace the gib-clamp socket blocks; the pair blocks are unchanged.

Every cup in a corner block and every bonded bore in a pair block lies on its pole's axis, which leans ~13.5 deg on a compound angle.
CUPS (2026-12-18, Nick: "Yes"): cut with the block lying FLAT in the vise, top up, both cups in one program. A 60 deg cone leaning 13 deg
has no undercut (steepest wall 17 deg off vertical), so a 1/4 flat roughs it in level steps and a 1/8 ball finishes it in rings square
to the cone's own axis. No printed fixture; the angle is in the G-code. Zero = the block's top face, the corner at -t, -r.
BORES: a leaning straight bore does undercut, so each pair-block bore is still cut with the block on a small 3D-printed wedge fixture
(one per station) that stands its axis vertical; helical G-code.

Block frames (inches): t tangential (+ toward increasing angle), u up the tube, r radial outward.
  corner block: datum = centre of the underside (it stands on the box's top ring); stock 3.6 t x 2.0 r x 1.7 u.
  pair block:   datum = centre of the top face (against the cage ring); 3.6 t x 1.6 r x 1.6 u.
Station frame: the block's resting face lies on the fixture's sloped face ("plate"); the plate is rotated by beta about its normal and
tilted by tau about machine X so the feature axis comes out exactly vertical. Machine origin for the G-code = the top front-left corner of
the fixture's datum post (touch-plate XYZ zero on that corner).

The pole angles depend on L (secondary to focus). While L_FINAL is False every .nc starts with a PROVISIONAL line and a stop (M0).

Writes out/joint_machining/: report.json (angles, stations, op lists, checks), fixture_<station>.stl/.step, <station>.nc, DXFs, sheet.png.
"""
import json
import math
import os
import re

import numpy as np
import cadquery as cq

import dxf_ops as X
import mirror_box as MB
import truss_joints as T

IN = 25.4
OUT = os.path.join("out", "joint_machining")
os.makedirs(OUT, exist_ok=True)

L_FINAL = False                                                 # True only when the coma corrector is measured and L is fixed in dob_model.P
BLOCK_H = T.CORNER["top"] + T.Y_NODE - T.Y_STUB_TOP             # corner block height over the ring
SOCK_STOCK = (T.CORNER["t"], T.CORNER["r"], BLOCK_H)            # t, r, u
CUP_FLOOR = T.CUP_FLOOR                                         # flat floor of the cup, up the axis from the apex (truss_joints.cup_cutter)
PAIR_STOCK = (T.PAIR_T, T.PAIR_R, T.PAIR_H)
BORE_D = round(T.POLE_OD + 0.004, 3)                            # pair-block bore: tube OD + 0.002 radial epoxy gap
K30 = math.tan(T.HALF)                                          # cone wall: r = K30 * (z - apex)
FIX_WALL, FIX_WALL_H, FIX_MIN = 0.25, 0.45, 0.40                # fence wall thickness/height, fixture min thickness
POST = 0.75                                                     # datum post (square)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def to_block(deg, vec):
    rd, td = T.rad_tan(deg)
    return np.array([vec[0] * td[0] + vec[2] * td[2], vec[1], vec[0] * rd[0] + vec[2] * rd[2]])


def features():
    """Every machined pole feature in its block frame. The cups of 330 and 210 are the same (checked); their trims are mirror images."""
    out = []
    for b, name in ((90, "corner_point"), (210, "corner_back"), (330, "corner_back_check")):
        bx, bz = T.base_xz(b)
        for side in (-1, 1):
            t = (b - 60 * side) % 360
            A, B = T.node_points(t, side)
            a = to_block(b, unit(np.subtract(A, B)))                       # out of the cup = toward the apex
            p = to_block(b, np.subtract(B, (bx, T.Y_STUB_TOP, bz)))       # cup apex, datum = stub top centre
            out.append(dict(part=name, base=b, side=side, kind="cup", axis=a, point=p,
                            label=f"{name}_{'L' if side < 0 else 'R'}"))
    for t in T.TOPS:
        ax, az = T.polar(T.R_TOP, t)
        for side in (-1, 1):
            A, B = T.node_points(t, side)
            dn = unit(np.subtract(B, A))
            a = to_block(t, dn)                                           # out of the bore = down the pole
            node = to_block(t, np.subtract(A, (ax, T.Y_RING_LO, az)))
            floor = node - T.TUBE_PAST_APEX * a                           # bore floor centre (= tube end)
            out.append(dict(part=f"pair_{t}", base=t, side=side, kind="bore", axis=a, point=floor, node=node,
                            label=f"pair_{t}_{'L' if side < 0 else 'R'}"))
    return out


def plate_frame(f, p):
    """block (t, u, r) -> plate (x, y, z), z = out of the resting face."""
    t, u, r = p
    if f["kind"] == "cup":
        return np.array([t, r, u])                                        # block underside on the plate
    return np.array([t, -r, -u])                                          # pair block upside down (top face on the plate)


def plate_axis(f):
    t, u, r = f["axis"]
    return unit([t, r, u]) if f["kind"] == "cup" else unit([t, -r, -u])


def Rz(b):
    c, s = math.cos(b), math.sin(b)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def Rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def station(f):
    ap = plate_axis(f)
    tau = math.acos(ap[2])
    phi = math.atan2(ap[1], ap[0])
    beta = -math.pi / 2 - phi
    M = Rx(-tau) @ Rz(beta)
    assert np.allclose(M @ ap, [0, 0, 1], atol=1e-9)
    return dict(tau=tau, beta=beta, M=M)


def footprint(f):
    """Block footprint corners in plate xy (before beta), and the stock height above the plate."""
    if f["kind"] == "cup":
        T_, R_, H_ = SOCK_STOCK
    else:
        T_, R_, H_ = PAIR_STOCK
    return [(-T_ / 2, -R_ / 2), (T_ / 2, -R_ / 2), (T_ / 2, R_ / 2), (-T_ / 2, R_ / 2)], H_


def build(f):
    """Fixture solid (machine frame, inches -> mm), the block in place, and the machine coords of everything."""
    st = station(f)
    M = st["M"]
    corners, H = footprint(f)
    # plate polygon: footprint + fences + clamp lugs, rotated by beta
    pad = 0.75
    xs = [c[0] for c in corners]; ys = [c[1] for c in corners]
    plate_poly = [(min(xs) - pad, min(ys) - pad), (max(xs) + pad, min(ys) - pad),
                  (max(xs) + pad, max(ys) + pad), (min(xs) - pad, max(ys) + pad)]
    Rb = Rz(st["beta"])

    def mach(p):  # plate (x, y, z) in the block's own orientation -> machine
        return M @ Rz(0) @ (Rb @ np.asarray(p, float) * 0 + np.asarray(p, float)) if False else Rx(-st["tau"]) @ (Rb @ np.asarray(p, float))
    # fixture body: plate prism from z = -10 to 0 (plate frame, rotated by beta), tilted, then cut flat at the bottom
    pts = [mach((x, y, 0.0)) for x, y in plate_poly]
    zmin = min(p[2] for p in pts) - FIX_MIN
    prism = (cq.Workplane("XY").polyline([(x * IN, y * IN) for x, y in plate_poly]).close().extrude(-10 * IN))
    # fences: along the block's -r edge (y = min) and the t end NEXT TO THE FEATURE; the strap clamp goes on the other end, where the cutter
    # never comes (until 2026-12-17 it was always the +t end, on top of the right-hand cups and bores)
    sg = 1 if plate_frame(f, f["point"])[0] > 0 else -1
    #, FIX_WALL thick, outside the footprint
    w1 = cq.Workplane("XY").center(0, (min(ys) - FIX_WALL / 2) * IN).rect((max(xs) - min(xs) + 2 * FIX_WALL) * IN, FIX_WALL * IN).extrude(FIX_WALL_H * IN)
    w2 = cq.Workplane("XY").center(sg * (max(xs) + FIX_WALL / 2) * IN, 0).rect(FIX_WALL * IN, (max(ys) - min(ys)) * IN).extrude(FIX_WALL_H * IN)
    body = prism.union(w1).union(w2)
    # clamp inserts: two 1/4-20 heat-set holes on the free sides (strap clamps over the block)
    for cx, cy in ((-sg * (max(xs) + 0.4), 0.0), (0.0, max(ys) + 0.4)):
        body = body.cut(cq.Workplane("XY").center(cx * IN, cy * IN).circle(0.18 * IN).extrude(-0.9 * IN).translate((0, 0, 0.01)))
    # rotate into machine: beta about z, tilt about x
    body = body.rotate((0, 0, 0), (0, 0, 1), math.degrees(st["beta"])).rotate((0, 0, 0), (1, 0, 0), -math.degrees(st["tau"]))
    cut = cq.Workplane("XY").box(40 * IN, 40 * IN, 20 * IN).translate((0, 0, (zmin - 10) * IN))
    body = body.cut(cut)
    # datum post: machine-aligned square post at the fixture's front-left corner, top 0.1 above the highest fixture point
    bb = body.val().BoundingBox()
    x0, y0 = bb.xmin / IN, bb.ymin / IN
    top = bb.zmax / IN + 0.1
    post = cq.Workplane("XY").box(POST * IN, POST * IN, (top - zmin) * IN).translate(
        ((x0 - POST / 2 + 0.02) * IN, (y0 - POST / 2 + 0.02) * IN, ((top + zmin) / 2) * IN))
    base_web = cq.Workplane("XY").box((POST + 0.5) * IN, (POST + 0.5) * IN, FIX_MIN * IN).translate(
        ((x0 - POST / 2 + 0.25) * IN, (y0 - POST / 2 + 0.25) * IN, (zmin + FIX_MIN / 2) * IN))
    bb2 = body.val().BoundingBox()
    slab = cq.Workplane("XY").box((bb2.xmax / IN - (x0 - POST)) * IN, (bb2.ymax / IN - (y0 - POST)) * IN, FIX_MIN * IN).translate(
        (((bb2.xmax / IN + x0 - POST) / 2) * IN, ((bb2.ymax / IN + y0 - POST) / 2) * IN, (zmin + FIX_MIN / 2) * IN))
    body = body.union(post).union(base_web).union(slab)
    origin = np.array([x0 - POST + 0.02, y0 - POST + 0.02, top])            # WCS zero: post's top front-left corner
    # hold-down holes (2026-11-04, local session's request): three vertical 0.27" through-holes in the flat slab corners,
    # clear of the sloped body so a screw head seats on the flat slab top; positions verified below
    slab_top = zmin + FIX_MIN
    bb3 = body.val().BoundingBox()
    cand = [(bb3.xmax / IN - 0.45, bb3.ymin / IN + 0.45), (bb3.xmax / IN - 0.45, bb3.ymax / IN - 0.45),
            (bb3.xmin / IN + 0.45, bb3.ymax / IN - 0.45)]
    holes = []
    for hx, hy in cand:
        probe = cq.Workplane("XY").circle(0.40 * IN).extrude(30 * IN).translate((hx * IN, hy * IN, (zmin - 1) * IN))
        hit = body.intersect(probe)
        hz = hit.val().BoundingBox().zmax / IN if hit.val().Volume() > 0 else None
        if hz is not None and abs(hz - slab_top) < 0.01:
            body = body.cut(cq.Workplane("XY").circle(0.135 * IN).extrude(30 * IN).translate((hx * IN, hy * IN, (zmin - 1) * IN)))
            holes.append((hx, hy))
    # block in place (for the picture) and the feature in machine coordinates relative to the WCS
    blk = (cq.Workplane("XY").polyline([(x * IN, y * IN) for x, y in corners]).close().extrude(H * IN)
           .rotate((0, 0, 0), (0, 0, 1), math.degrees(st["beta"])).rotate((0, 0, 0), (1, 0, 0), -math.degrees(st["tau"])))
    feat = mach(plate_frame(f, f["point"])) - origin
    # highest point of the block's top face (for the start height)
    top_face = [mach((x, y, H)) - origin for x, y in corners]
    zbot = zmin - origin[2]
    # block references for touching off on the BLOCK instead of the printed post (ASA shrink ~0.5 %):
    #  - the top face is a plane; its Z directly above the feature XY is the Z touch-off (reading = top_z_at_feature)
    #  - the block's bottom corner in the fence angle (= fence inner corner) and the top face's highest vertex, for a
    #    caliper check of the printed post-to-fence distance against the model
    p0, p1, p2 = top_face[0], top_face[1], top_face[3]
    n = np.cross(np.subtract(p1, p0), np.subtract(p2, p0))
    top_z_at_feat = p0[2] - (n[0] * (feat[0] - p0[0]) + n[1] * (feat[1] - p0[1])) / n[2]
    fence_corner = mach((sg * max(xs), min(ys), 0.0)) - origin
    toe = 0.35                                                              # strap clamps: how far their toes reach over the block, 0.75 wide
    straps = [[mach((x, y, H)) - origin for x, y in c] for c in (
        [(-sg * (max(xs) - d), w) for d in (0, toe) for w in (-0.375, 0, 0.375)], [(w, max(ys) - d) for d in (0, toe) for w in (-0.375, 0, 0.375)])]
    high_vertex = max(top_face, key=lambda p: p[2])
    return dict(straps=straps, body=body, block=blk, feat=feat, top_z=max(p[2] for p in top_face), st=st, zbot=zbot,
                origin=origin, H=H, holes=[(hx - origin[0], hy - origin[1]) for hx, hy in holes],
                top_z_at_feat=top_z_at_feat, fence_corner=fence_corner, high_vertex=high_vertex)


# ---------------------------------------------------------------- G-code
# AltMill spindle (Nick, 2026-11-09): 1.5 kW, ER20, 7,500-24,000 rpm, 120 V. Per-tool speeds, all 2-flute carbide for aluminium, mist/oil:
RPM = 10000        # 1/4" flat: 40 ipm = 0.002"/tooth, 650 SFM (3FL at 18k, the first version, was 0.0007"/tooth and would rub/weld)
RPM_EIGHTH = 18000 # 1/8" ball and flat: 35 ipm = 0.001"/tooth, 590 SFM (at 10k the chip would be 0.0018": too much for a long 1/8)


def g_header(title, g=None, rpm=None):
    L = [f"( {title} )", "( units inch, WCS zero = datum post top front-left corner; the block top is ABOVE Z0, rapids at block top + 0.5; check every number before cutting )"]
    if g is not None and g.get("zero_note"):
        L[1] = g["zero_note"]
    elif g is not None:
        fx, fy, fz = g["feat"]
        L += [f"( Z from the block, not the post: touch the block top face at X{fx:.4f} Y{fy:.4f}; set that reading to Z{g['top_z_at_feat']:.4f} )",
              f"( caliper check of the print: fence inner corner at X{g['fence_corner'][0]:.3f} Y{g['fence_corner'][1]:.3f} Z{g['fence_corner'][2]:.3f} from the post corner; shift G54 by any X/Y difference )"]
    if not L_FINAL:
        L += [f"( PROVISIONAL: L = {T.PR['L_secondary_to_focus']} in is not final. DO NOT CUT; regenerate after the coma corrector is measured )", "M0"]
    L += ["G20 G90 G17 G94", f"M3 S{rpm or RPM}", "G4 P3"]
    return L


SAFE_ABOVE_TOP = 0.50      # rapid height above the highest point of the block (fences, clamps and inserts are lower)


def safe_z(g):
    return round(g["top_z"] + SAFE_ABOVE_TOP, 3)


def g_footer(sz):
    return [f"G0 Z{sz:.3f}", "M5", "M30"]


def helix_ring(cx, cy, r, z_from, z_to, step, feed, pts=48):
    """Helix of radius r around (cx, cy) from z_from down to z_to, then one flat lap."""
    out = []
    if r <= 0.001:
        out.append(f"G1 X{cx:.4f} Y{cy:.4f} Z{z_to:.4f} F{feed / 3:.0f}")
        return out
    n_turns = max(1, math.ceil((z_from - z_to) / step))
    out.append(f"G0 X{cx + r:.4f} Y{cy:.4f}")
    out.append(f"G1 Z{z_from:.4f} F{feed / 2:.0f}")
    for k in range(n_turns * pts + 1):
        a = 2 * math.pi * k / pts
        z = z_from - (z_from - z_to) * min(1.0, k / (n_turns * pts))
        out.append(f"G1 X{cx + r * math.cos(a):.4f} Y{cy + r * math.sin(a):.4f} Z{z:.4f} F{feed:.0f}")
    for k in range(pts + 1):
        a = 2 * math.pi * k / pts
        out.append(f"X{cx + r * math.cos(a):.4f} Y{cy + r * math.sin(a):.4f}")
    return out


def cup_frame(axis):
    d = unit(axis)
    e1 = unit(np.cross(d, [1.0, 0.0, 0.0] if abs(d[0]) < 0.9 else [0.0, 1.0, 0.0]))
    return d, e1, np.cross(d, e1)


def cup_rough(apex, axis, top_z, r_tool=0.125, leave=0.010, dz=0.035, over=0.09):
    """Level passes of a flat end mill in a leaning cone. At each height the cone's section is an ellipse; the tool's centre stays inside
    it by its radius, and above the cup's floor. Sections only grow with height (the cone leans less than its half angle), so the tool's
    bottom edge is what limits it. Rings from the middle outward, every link inside the (convex) region."""
    from shapely.geometry import Polygon
    d, e1, e2 = cup_frame(axis)
    ap = np.asarray(apex, float) + 2 * leave * d                    # cone moved in by `leave`: same cone, apex up the axis by leave / sin 30
    cs, sn = math.cos(T.HALF), math.sin(T.HALF)
    ph = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    w = cs * d[:, None] + sn * (np.cos(ph) * e1[:, None] + np.sin(ph) * e2[:, None])     # unit vectors along the wall
    dxy = math.hypot(d[0], d[1])
    L, z, at = [], top_z + 0.05, None
    while True:
        z -= dz
        if z <= ap[2] + 1e-6:
            break
        sec = Polygon((ap[:2, None] + (z - ap[2]) / w[2] * w[:2]).T)
        c = CUP_FLOOR + leave - d[2] * (z - apex[2])                # floor: (p - apex) . d >= CUP_FLOOR + leave
        if dxy > 1e-9:
            n, t = np.array([d[0], d[1]]) / dxy, np.array([-d[1], d[0]]) / dxy
            p0 = np.asarray(apex[:2]) + n * c / dxy
            sec = sec.intersection(Polygon([p0 - 9 * t, p0 + 9 * t, p0 + 9 * t + 9 * n, p0 - 9 * t + 9 * n]))
        elif c > 0:
            break
        reg = sec.buffer(-r_tool)
        if reg.is_empty or reg.area < 1e-5:
            break
        rings, k = [], 0
        while True:
            q = reg.buffer(-over * k)
            if q.is_empty or q.geom_type != "Polygon" or q.area < 1e-5:
                break
            rings.append(list(q.exterior.coords)); k += 1
        c0 = reg.buffer(-over * (len(rings) - 1)).centroid
        L.append(f"G0 X{c0.x:.4f} Y{c0.y:.4f}" if at is None else f"G1 X{c0.x:.4f} Y{c0.y:.4f} F40")
        L.append(f"G1 Z{z:.4f} F15")
        for ring in reversed(rings):
            L += [f"G1 X{x:.4f} Y{y:.4f} F40" for x, y in ring]
        at = z
    return L


def cup_finish(apex, axis, top_z, rb=0.0625, ds=0.004, pts=72):
    """One continuous spiral of a ball end mill down the cone, in rings square to the CONE'S axis (so the step along the wall is even all
    round), then a spiral in over the floor. The ball's centre runs on the cone moved in by rb. G-code Z is the ball's TIP."""
    d, e1, e2 = cup_frame(axis)
    apex = np.asarray(apex, float)
    sn, cs, k = math.sin(T.HALF), math.cos(T.HALF), K30
    s_hi = (top_z + 0.03 - apex[2]) / (d[2] - k * math.hypot(d[0], d[1]))      # the whole contact ring is above the block's top
    s_lo = CUP_FLOOR + 0.002 + rb * (1 - sn)                                   # ball's lowest point 0.002 above the floor
    def centre(s, a):                                                          # ball centre when it touches the wall at axial s
        return apex + (s + rb * sn) * d + (s * k - rb * cs) * (math.cos(a) * e1 + math.sin(a) * e2)
    out, n = [], int(math.ceil((s_hi - s_lo) / ds)) * pts
    for i in range(n + pts + 1):
        s = max(s_hi - ds * i / pts, s_lo)
        out.append(centre(s, 2 * np.pi * i / pts))
    r0, h, i0 = s_lo * k - rb * cs, s_lo + rb * sn, n + pts
    m = int(math.ceil(r0 / 0.02)) * pts
    for i in range(1, m + 1):                                                  # floor: spiral in to the axis at the same height
        a = 2 * np.pi * (i0 + i) / pts
        out.append(apex + h * d + r0 * (1 - i / m) * (math.cos(a) * e1 + math.sin(a) * e2))
    out = np.array(out) - [0, 0, rb]
    L = [f"G0 X{out[0][0]:.4f} Y{out[0][1]:.4f}", f"G1 Z{out[0][2]:.4f} F15"]
    L += [f"G1 X{x:.4f} Y{y:.4f} Z{z:.4f} F35" for x, y, z in out[1:]]
    return L


def gcode_cups(title, cups, g):
    """Corner-block cups, block flat: every cup roughed with the 1/4 flat, ONE tool change, every cup finished with the 1/8 ball.
    cups = [(apex, axis)] in the program's coordinates, axis pointing out of the cup."""
    sz = safe_z(g)
    L = g_header(title, g)
    L += ["( T1 = 1/4 2FL carbide flat end mill for aluminium, rough; 0.002 in/tooth at 10k rpm )"]
    for apex, axis in cups:
        L += [f"G0 Z{sz:.3f}"] + cup_rough(apex, axis, g["top_z"])
    L += [f"G0 Z{sz:.3f}", "M5", "( T2 = 1/8 ball end mill, finish; stickout at least 0.9 )", "M0 (change to 1/8 ball, re-zero Z on the block's top face)", f"M3 S{RPM_EIGHTH}", "G4 P3"]
    for apex, axis in cups:
        L += [f"G0 Z{sz:.3f}"] + cup_finish(apex, axis, g["top_z"])
    return L + g_footer(sz)


def gcode_cup(f, g):
    """One cup (test_pieces.py: straight cups in the bench-test block)."""
    return gcode_cups(f"{f['label']}: 60 deg cup, flat floor {CUP_FLOOR:.2f} above the apex", [(np.array(g["feat"], float), np.array(g.get("axis", (0.0, 0.0, 1.0)), float))], g)


def flat(feats):
    """The corner block lying flat, top up: program zero = top face, the corner at -t, -r. Plate frame (t, r, u) = machine axes."""
    T_, R_, H_ = SOCK_STOCK
    o = np.array([-T_ / 2, -R_ / 2, H_])
    cups = [(plate_frame(f, f["point"]) - o, plate_axis(f)) for f in feats]
    return dict(st=dict(M=np.eye(3), tau=0.0, beta=0.0), origin=o, cups=cups, feat=cups[0][0], top_z=0.0, top_z_at_feat=0.0, body=None, straps=[], zbot=-H_,
                zero_note="( units inch. Block FLAT in the vise, TOP face up, long side along X, the OUTWARD side (r+) away from you. Zero = the top face, at the LEFT FRONT corner of the untrimmed 3.6 x 2.0 block. Rapids at Z0.5; check every number before cutting )")


BORE_TOOL_LOC = 1.5    # the 1/4" 2-flute long end mill's length of cut (GS Tooling/Sowa 101022: 1-1/2 x 4)


def gcode_bore(f, g):
    """Pair bore: Ø(tube OD + 0.004) blind bore by helical interpolation with the SAME 1/4" 2-flute long end mill as the
    cups (2026-11-09: the 1/2" tool was dropped, $86 and a 1/2" collet for one feature). Three concentric roughing
    helices (centre-path radii 0.10 / 0.29 / wall - 0.010: the tool covers the centre, 76 % radial engagement after the
    first) and one full-depth finish helix at the wall; flat floor at the tube end."""
    cx, cy, zf = g["feat"]
    z0 = g["top_z"] + 0.05
    sz = safe_z(g)
    r_tool = 0.125
    r_wall = BORE_D / 2 - r_tool
    assert z0 - zf <= BORE_TOOL_LOC - 0.05, f"bore {z0 - zf:.2f} deep exceeds the 1/4 tool's length of cut"
    L = g_header(f"{f['label']}: {BORE_D:.3f} blind bonded bore, {z0 - zf - 0.05:.2f} deep; fixture tilt {math.degrees(g['st']['tau']):.2f} deg", g)
    L += ["( T1 = 1/4 2FL carbide flat end mill for aluminium, LOC >= 1.5, 10000 rpm, 0.002 in/tooth, mist )", f"G0 Z{sz:.3f}"]
    for r in (0.10, 0.29, r_wall - 0.010):
        L += helix_ring(cx, cy, r, z0, zf + 0.005, 0.03, 40)
        L.append(f"G1 X{cx:.4f} Y{cy:.4f} F20")
        L.append(f"G0 Z{sz:.3f}")
    L += ["( finish pass, full depth )"] + helix_ring(cx, cy, r_wall, z0, zf, 0.06, 30)
    L.append(f"G1 X{cx:.4f} Y{cy:.4f} F20")
    L += g_footer(sz)
    return L


# ---------------------------------------------------------------- 2.5D ops (Aspire DXFs)
def corner_dxfs():
    """Top and underside of each corner block, outline with its final trim, each drawn with the worked face UP."""
    T_, R_, H_ = SOCK_STOCK
    for b in (90, 210, 330):
        bx, bz = T.base_xz(b)
        rd, td = T.rad_tan(b)                                     # block frame -> sheet: x = t, y = r (top face up)
        pl = cq.Plane(origin=T.v(bx, T.Y_STUB_TOP, bz), xDir=cq.Vector(*td), normal=cq.Vector(0, 1, 0))
        y_out = 1                                                 # y of the sheet = normal x xDir = outward
        prof = cq.Workplane("XY").rect(T_ * IN, R_ * IN).extrude(0.1 * IN)
        if b != 90:
            s_ = 1 if b == 330 else -1
            trim = MB.box(s_ * T.CORNER["trim_x"], s_ * 14, -20, 20, -14, 2).val().moved(pl.location.inverse)
            prof = prof.cut(cq.Workplane("XY").add(trim))
        sr = stud_r(b)
        top = prof.cut(cq.Workplane("XY").center(0, y_out * sr * IN).circle(STUD_TAP / 2 * IN).extrude(0.1 * IN))
        X.write(top, 0.05, os.path.join(OUT, f"corner_{b}_op1_top_stud.dxf"), ops=[],
                notes=["TOP FACE UP, outward side " + ("up" if y_out > 0 else "down"),
                       f"1 x D{STUD_TAP:.3f} stud hole {H_ - STUD_FLOOR:.2f} deep (floor {STUD_FLOOR:.2f} above the underside): 1/4-20 thread insert (STI tap) in the bottom {T.CORNER['screw_tap']:.2f}",
                       "Cut the corner trim LAST: the cup program is zeroed on the untrimmed 3.6 x 2.0 block" if b != 90 else "No trim on this one"])
        und = prof
        for t, r in MB.BLOCK_SCREWS[b]:
            und = und.cut(cq.Workplane("XY").center(t * IN, y_out * r * IN).circle(0.1005 * IN).extrude(0.1 * IN))
        X.write(und, 0.05, os.path.join(OUT, f"corner_{b}_op2_underside_taps.dxf"), ops=[], mirror=True,
                notes=["UNDERSIDE UP (turned over left to right)", f"{len(MB.BLOCK_SCREWS[b])} x D0.201 (#7), {T.CORNER['screw_l'] - MB.M['ply'] + 0.12:.2f} deep, tap 1/4-20 at least {T.CORNER['screw_l'] - MB.M['ply']:.2f}"])


STUD_TAP = 0.266                                                 # 17/64 drill: STI tap for the 1/4-20 thread insert
STUD_FLOOR = T.Y_NODE - T.CORNER["stud_in"] - T.Y_STUB_TOP


def stud_r(b):
    """Radial place of the clamp stud in the block frame (from the solid)."""
    c = T.corner(b)["stud"].val().Center()
    bx, bz = T.base_xz(b)
    return float(to_block(b, (c.x / IN - bx, 0, c.z / IN - bz))[2])


# ---------------------------------------------------------------- check of the G-code against the finished solids
def verify(f, g, path):
    """Drives the tool through the file: (a) no point of a tool may lie inside the finished block by more than 0.003 (gouge), nor inside
    the fixture; (b) no rapid below the safe height except straight onto the start; (c) the finished feature's surface must be reached
    within 0.006 everywhere; (d) tool length needed below the block's highest point. The shank above the cutting end is tested too, as a
    cylinder of the tool's diameter 1.4 long (a leaning cup has walls the shank could rub). Corner blocks: g["cups"], no fixture."""
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.TopAbs import TopAbs_IN
    from OCP.gp import gp_Pnt
    from scipy.spatial import cKDTree
    M, o = g["st"]["M"], g["origin"]
    if f["kind"] == "cup":
        solid, base = T.corner(f["base"])["block"], (T.base_xz(f["base"])[0], T.Y_STUB_TOP, T.base_xz(f["base"])[1])
    else:
        ax, az = T.polar(T.R_TOP, f["base"])
        solid, base = T.pair_block(f["base"])["block"], (ax, T.Y_RING_LO, az)
    rd, td = T.rad_tan(f["base"])
    up = np.array([[td[0], 0, td[2]], [0, 1, 0], [rd[0], 0, rd[2]]])          # world -> (t, u, r)
    def to_world(P):
        q = (P + o) @ M                                                       # machine -> plate (M orthogonal: inverse = transpose)
        tur = np.c_[q[:, 0], q[:, 2], q[:, 1]] if f["kind"] == "cup" else np.c_[q[:, 0], -q[:, 2], -q[:, 1]]
        return tur @ up + np.array(base)
    pos, tool, cur, r, bad_rapid = [], [], np.array([0.0, 0.0, 9.0]), 0.125, 0
    sz = safe_z(g)
    ball = False
    for ln in open(path):
        if "ball end mill" in ln:
            r, ball = 0.0625, True
        if ln.startswith("("):
            continue
        w = dict((c, float(v)) for c, v in re.findall(r"([XYZIJ])(-?[\d.]+)", ln.split("(")[0]))
        if not {"X", "Y", "Z"} & set(w):
            continue
        new = np.array([w.get(c, cur[i]) for i, c in enumerate("XYZ")])
        if ln.startswith("G0") and min(cur[2], new[2]) < sz - 1e-3 and np.hypot(*(new - cur)[:2]) > 1e-4 and cur[2] < g["top_z"] + 0.04:
            bad_rapid += 1
        if ln.startswith("G2"):
            c = cur[:2] + [w["I"], w["J"]]
            a = np.linspace(0, 2 * np.pi, 49)
            rr = np.hypot(w["I"], w["J"])
            seg = np.c_[c[0] + rr * np.cos(a), c[1] + rr * np.sin(a), np.full(49, new[2])]
        else:
            n = max(1, int(np.ceil(np.linalg.norm(new - cur) / (0.02 if ball else 0.06)))) if not ln.startswith("G0") else 1
            seg = cur + (new - cur) * np.linspace(1 / n, 1, n)[:, None]
        pos.append(seg); tool += [(r, ball)] * len(seg)
        cur = new
    pos, tool = np.vstack(pos), np.array(tool, float)
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    surf, down = [], pos[:, 2] < g["top_z"] + 0.02
    for rr, is_ball in {tuple(t) for t in tool[down]}:
        P = pos[down & (tool[:, 0] == rr)]
        if is_ball:                                                           # G-code Z is the ball's tip
            pts = [(rr * np.cos(e) * np.cos(q), rr * np.cos(e) * np.sin(q), rr + rr * np.sin(e)) for e in np.radians((-90, -60, -30, 0)) for q in a]
        else:
            pts = [(rr * np.cos(q), rr * np.sin(q), 0.0) for q in a] + [(0.0, 0.0, 0.0)]
        pts += [(rr * np.cos(q), rr * np.sin(q), h) for h in (0.25, 0.5, 0.75, 1.0, 1.2, 1.4) for q in a]       # shank
        surf.append((P[:, None, :] + np.array(pts)[None]).reshape(-1, 3))
    S = np.vstack(surf)
    _, keep = np.unique(np.round(S / 0.03).astype(int), axis=0, return_index=True)      # thin to a 0.03 grid for the solid test
    W = to_world(S[keep]) * IN
    def depth_inside(shape, Q):
        worst = 0.0
        cl = BRepClass3d_SolidClassifier(shape)
        shell = cq.Shape.cast(shape).Shells()[0].wrapped
        for p in Q:
            cl.Perform(gp_Pnt(*p), 1e-4)
            if cl.State() == TopAbs_IN:
                d = BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(gp_Pnt(*p)).Vertex(), shell).Value() / IN
                worst = max(worst, d)
        return worst
    gouge = depth_inside(solid.val().Solids()[0].wrapped if hasattr(solid.val(), "Solids") else solid.val().wrapped, W)
    fixt = depth_inside(g["body"].val().Solids()[0].wrapped, (S[keep] + o) * IN) if g["body"] is not None else 0.0
    # reach: points on the feature (cup cone or bore wall/floor) against the cloud of the tool's cutting points
    q = np.linspace(0, 2 * np.pi, 60, endpoint=False)
    T_, R_, H_ = SOCK_STOCK if f["kind"] == "cup" else PAIR_STOCK
    lo, hi = (0.0, H_) if f["kind"] == "cup" else (-H_, 0.0)
    def in_block(ct):
        tur = (to_world(ct) - base) @ up.T
        return ct[(np.abs(tur[:, 0]) < T_ / 2) & (np.abs(tur[:, 2]) < R_ / 2) & (tur[:, 1] > lo) & (tur[:, 1] < hi)]
    if f["kind"] == "cup":                                                    # distance from the ball centre's path to each cone = its radius
        B = cKDTree(pos[(tool[:, 1] == 1) & down] + [0, 0, 0.0625])
        d = []
        for apex, axis in g["cups"]:
            dd, e1, e2 = cup_frame(axis)
            ct = in_block(np.array([apex + z * dd + K30 * z * (np.cos(k) * e1 + np.sin(k) * e2) for z in np.arange(CUP_FLOOR + 0.08, 2.2, 0.04) for k in q]))
            d.append(B.query(ct)[0] - 0.0625)
        d = np.concatenate(d)
    else:                                                                     # flat tool: wall reached where some path point at or below has its edge there
        ax_m = np.array(g["feat"])
        ct = in_block(np.array([(ax_m[0] + BORE_D / 2 * np.cos(k), ax_m[1] + BORE_D / 2 * np.sin(k), ax_m[2] + z) for z in np.arange(0.0, 1.5, 0.05) for k in q]))
        B = pos[down]
        edge = np.hypot(B[:, 0] - ax_m[0], B[:, 1] - ax_m[1]) + 0.125
        d = np.array([BORE_D / 2 - edge[B[:, 2] <= p[2] + 0.002].max() for p in ct])
    low = pos[:, 2] < g["top_z"] + 0.4
    strap = min([float(np.min(np.hypot(*(pos[low, :2] - c[:2]).T) - tool[low, 0])) for st in g["straps"] for c in st] or [9.0])
    cutp, cutr = pos[pos[:, 2] < g["top_z"]], tool[pos[:, 2] < g["top_z"], 0]              # the tool never leaves the block's footprint: the vise jaws are safe
    edge_in = float(min((cutp[:, 0] - cutr).min(), (T_ - cutp[:, 0] - cutr).min(), (cutp[:, 1] - cutr).min(), (R_ - cutp[:, 1] - cutr).min())) if f["kind"] == "cup" else 9.0
    return dict(tool_to_strap_clamp_in=round(strap, 3), tool_to_block_side_in=round(edge_in, 3), gouge_in=round(gouge, 4), into_fixture_in=round(fixt, 4), low_rapids=bad_rapid, surface_left_in=round(float(d.max()), 4),
                tool_below_block_top_in=round(float(g["top_z"] - pos[:, 2].min()), 2), points=int(len(keep)),
                ok=bool(gouge < 0.003 and fixt < 0.001 and bad_rapid == 0 and strap > 0.05 and edge_in > 0.05 and abs(d).max() < 0.006))


def pair_top_dxf(t, feats):
    T_, R_, H_ = PAIR_STOCK
    w = cq.Workplane("XY").rect(T_ * IN, R_ * IN).extrude(0.1 * IN)
    holes = [(0, T.PAIR_STUD_R, 0.281), (0, T.PAIR_DOWEL_R, 0.250)]
    for f in feats:
        if f["part"] == f"pair_{t}":
            holes.append((f["point"][0], f["point"][2], 0.25))                    # bond vent above the bore floor
    for x, y, d in holes:
        w = w.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(d / 2 * IN).extrude(0.1 * IN))
    cq.exporters.export(w.section(0.05 * IN), os.path.join(OUT, f"pair_{t}_op1_top_face_holes.dxf"))
    return holes


def main():
    for old in os.listdir(OUT):                                                     # gone with the gib clamps
        if old.startswith(("socket_", "fixture_socket_", "gib_", "fixture_corner_", "fixture_view")) or re.match(r"corner_(point|back)_[LR]\.nc", old):
            os.remove(os.path.join(OUT, old))
    feats = features()
    # the 330 cups must equal the 210 ones
    back = [f for f in feats if f["part"] == "corner_back"]
    chk = [f for f in feats if f["part"] == "corner_back_check"]
    same = all(np.allclose(a["axis"], b["axis"], atol=1e-6) and np.allclose(a["point"], b["point"], atol=1e-6) for a, b in zip(back, chk))
    feats = [f for f in feats if f["part"] != "corner_back_check"]
    rep = dict(cups_210_equal_330=bool(same), stations=[])
    def row(tag, f, g, code, **more):
        a = f["axis"]
        open(os.path.join(OUT, f"{tag}.nc"), "w").write("\n".join(code) + "\n")
        rep["stations"].append(dict(
            station=tag, part=f["part"], kind=f["kind"],
            axis_in_block_t_u_r=[round(x, 4) for x in a],
            tilt_deg=round(math.degrees(math.acos(abs(a[1]))), 2),
            lean_az_deg_from_t=round(math.degrees(math.atan2(a[2], a[0] * (1 if a[1] > 0 else 1))), 2),
            point_in_block_t_u_r=[round(x, 3) for x in f["point"]],
            fixture_tilt_deg=round(math.degrees(g["st"]["tau"]), 3), block_rotation_deg=round(math.degrees(g["st"]["beta"]), 2),
            feature_xyz_from_post_corner=[round(float(x), 4) for x in g["feat"]],
            block_top_highest_z=round(g["top_z"], 3), fixture_bottom_z=round(g["zbot"], 3), **more,
            gcode=f"{tag}.nc", gcode_lines=len(code), check=verify(f, g, os.path.join(OUT, f"{tag}.nc"))))
        print(tag, rep["stations"][-1]["check"], flush=True)
    for part in ("corner_point", "corner_back"):                                    # both cups of a block in one program, block flat
        fs = [f for f in feats if f["part"] == part]
        g = flat(fs)
        which = "the 90 deg block" if part == "corner_point" else "BOTH the 210 and the 330 block (same cups; their corner trims differ and are cut afterwards)"
        row(part, fs[0], g, gcode_cups(f"{part}: two 60 deg cups, block flat; for {which}", g["cups"], g),
            cups_apex_xyz_from_zero=[[round(float(x), 4) for x in c[0]] for c in g["cups"]], cups_axis_xyz=[[round(float(x), 5) for x in c[1]] for c in g["cups"]], fixture="none: vise, block flat")
    for f in feats:
        if f["kind"] == "cup":
            continue
        g = build(f)
        tag = f["label"]
        cq.exporters.export(g["body"], os.path.join(OUT, f"fixture_{tag}.stl"))
        g["body"].val().exportStep(os.path.join(OUT, f"fixture_{tag}.step"))
        row(tag, f, g, gcode_bore(f, g),
            block_top_z_at_feature_xy=round(float(g["top_z_at_feat"]), 4),
            block_fence_corner_xyz=[round(float(x), 4) for x in g["fence_corner"]],
            block_top_high_vertex_xyz=[round(float(x), 4) for x in g["high_vertex"]],
            holddown_holes_xy_0p27=[[round(float(x), 3) for x in h] for h in g["holes"]])
    corner_dxfs()
    pair_holes = {t: [(round(x, 3), round(y, 3), d) for x, y, d in pair_top_dxf(t, feats)] for t in T.TOPS}
    rep["pair_top_face_holes_t_r_dia"] = pair_holes
    rep["tube_bond_length_in"] = round((T.PAIR_H - 0.6 + T.TUBE_PAST_APEX * 0.972) / 0.972, 2)
    rep["ops"] = {
        f"corner block (x3: 90, 210, 330), stock 2-1/4 square bar cut 3.70 (faced to {SOCK_STOCK[0]:.1f} t x {SOCK_STOCK[1]:.1f} r x {BLOCK_H:.2f} u)": [
            f"Op1 vise, top up, block flat: square the stock; 17/64 stud hole {BLOCK_H - STUD_FLOOR:.2f} deep, STI tap and steel 1/4-20 insert in the bottom half inch (corner_<b>_op1 DXF); then, without unclamping, both cups: corner_point.nc for the 90 deg block, corner_back.nc for BOTH the 210 and the 330 one (zero = top face, left front corner). No fixture",
            "Op2 vise, underside up: #7 holes, tap 1/4-20 for the ring screws (corner_<b>_op2 DXF); this is where 210 and 330 become different blocks",
            "Op3 saw and face the outer corner of 210 and 330 (mirror images; outline in the Op1 DXF), then round the top edges R0.20"],
        "pair block (x3: 30, 150 mirror, 270), stock 1-3/4 square bar cut 3.70 (faced to 3.6 t x 1.6 r x 1.6 u)": [
            "Op1 vise, top (ring) face up: 0.281 stud hole through at r -0.45, 1 x 1/4 dowel hole reamed 0.50 deep at r +0.35 (1/4 x 3/4 dowel; stud + dowel locate it, rotation slop ±0.6° moves a node 0.008 in), 2 x 1/4 bond vents down to the bore floors (pair_<t> DXF)",
            f"Op2/Op3 printed fixture, block upside down, station L then R: {BORE_D:.3f} blind bore (tube OD + 0.004; re-run after measuring the tubes) to the tube-end floor (.nc files)",
            "Bond the tubes to the floor with a length jig (length follows from L, PROVISIONAL: see out/params.json)"],
    }
    json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
    for s in rep["stations"]:
        print(f"{s['station']:16s} tilt {s['tilt_deg']:6.2f}  fixture {s['fixture_tilt_deg']:6.2f}  rot {s['block_rotation_deg']:8.2f}  "
              f"feature {s['feature_xyz_from_post_corner']}  lines {s['gcode_lines']}")
    rep["ok"] = bool(same) and all(s["check"]["ok"] for s in rep["stations"])
    json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
    print("ALL G-CODE CHECKS OK" if rep["ok"] else "G-CODE CHECK FAILED", " L final:", L_FINAL)
    print("210 == 330:", same, " tube bond length", rep["tube_bond_length_in"])
    return rep, feats




def sheet():
    """One-page drawing: corner block (top, from outside), pair block top, station table, ops."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
    rep = json.load(open(os.path.join(OUT, "report.json")))
    fig = plt.figure(figsize=(17, 11))
    fig.suptitle("Truss joint blocks: machining sheet (inches; 6061-T6)  —  joint_machining.py, 2026-12-17" + ("" if L_FINAL else "  —  PROVISIONAL, DO NOT CUT (L not final)") + "", fontsize=13, x=0.02, ha="left")

    def dim(ax, x0, y0, x1, y1, txt, off=0.25, horiz=True):
        if horiz:
            ax.annotate("", (x0, y0 - off), (x1, y1 - off), arrowprops=dict(arrowstyle="<->", lw=0.7))
            ax.text((x0 + x1) / 2, y0 - off - 0.12, txt, ha="center", va="top", fontsize=7)
        else:
            ax.annotate("", (x0 - off, y0), (x1 - off, y1), arrowprops=dict(arrowstyle="<->", lw=0.7))
            ax.text(x0 - off - 0.08, (y0 + y1) / 2, txt, ha="right", va="center", fontsize=7, rotation=90)

    # corner block: top view and from outside, projected from the solid
    from drawings import corner_local, draw_view
    for k, (d, u, tt) in enumerate((((0, 1, 0), (0, 0, -1), "Corner block 330: top (outward side at the bottom)"), ((0, 0, 1), (0, 1, 0), "Corner block 330: from outside"))):
        ax = fig.add_axes([0.02 + 0.23 * k, 0.56, 0.22, 0.36])
        draw_view(ax, corner_local(330)[0], d, u, tt)
    # pair block top
    ax = fig.add_axes([0.48, 0.60, 0.22, 0.30]); ax.set_title("Pair block, top (ring) face, Op1 holes  [30 shown]", fontsize=9)
    Tp, Rp, Hp = PAIR_STOCK
    ax.add_patch(Rectangle((-Tp / 2, -Rp / 2), Tp, Rp, fill=False, lw=1.2))
    for x, y, d in rep["pair_top_face_holes_t_r_dia"]["30"]:
        ax.add_patch(Circle((x, y), d / 2, fill=False, lw=0.9))
        ax.text(x, y + 0.22, f"Ø{d:.3f}", ha="center", fontsize=6)
    for f in features():
        if f["part"] == "pair_30":
            ax.add_patch(Circle((f["point"][0], f["point"][2]), BORE_D / 2, fill=False, lw=0.6, ls="--"))
    dim(ax, -Tp / 2, -Rp / 2, Tp / 2, -Rp / 2, f"{Tp:.2f}")
    dim(ax, -Tp / 2, -Rp / 2, -Tp / 2, Rp / 2, f"{Rp:.2f}", horiz=False)
    ax.text(0, -Rp / 2 - 0.55, "stud r −0.45, dowel r +0.35, vents over the bore floors; bores (dashed) cut from below on the fixture", ha="center", fontsize=6)
    ax.set_xlim(-2.4, 2.4); ax.set_ylim(-1.6, 1.4); ax.set_aspect("equal"); ax.axis("off")
    # fixture picture
    import matplotlib.image as mpimg
    ax = fig.add_axes([0.72, 0.55, 0.27, 0.38]); ax.set_title("Pair-block fixture (printed), block in place: bore axis vertical", fontsize=9)
    pic = os.path.join(OUT, "fixture_view.png")
    if os.path.exists(pic):
        ax.imshow(mpimg.imread(pic))
    ax.axis("off")
    # station table
    ax = fig.add_axes([0.02, 0.05, 0.55, 0.45]); ax.axis("off")
    rows = []
    seen = {}
    for s in rep["stations"]:
        key = (s["fixture_tilt_deg"], s["block_rotation_deg"], tuple(s["feature_xyz_from_post_corner"]))
        shared = seen.get(key)
        seen.setdefault(key, s["station"])
        rows.append([s["station"], s["kind"], f"{s['fixture_tilt_deg']:.2f}", f"{s['block_rotation_deg']:.2f}",
                     "  ".join(f"{v:.3f}" for v in s["feature_xyz_from_post_corner"]),
                     s.get("fixture") or (f"same fixture as {shared}" if shared else f"fixture_{s['station']}")])
    tb = ax.table(cellText=rows, colLabels=["station", "feature", "fixture tilt °", "block rot °", "feature X Y Z from the program zero", "fixture"],
                  loc="upper left", cellLoc="left", colWidths=[0.14, 0.07, 0.07, 0.09, 0.30, 0.25])
    tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1, 1.35)
    ax.text(0, 0.02, f"Cups: 60 deg included, leaning; cut with the block FLAT, both in one program (first cup's apex shown), flat floor {CUP_FLOOR:.2f} up the axis. Bore: D{BORE_D:.3f} blind, floor at Z shown (= tube end).\n"
            "Tools (2-flute for aluminium, mist): 1/4 flat long (cup rough, pair bores; LOC >= 1.5), 1/8 ball (cup finish, stickout 0.9). Touch off on the TIP.\n"
            "Pair fixtures: strap clamps on the end AWAY from the feature and at the middle of the long side.", fontsize=7, va="bottom")
    # ops
    ax = fig.add_axes([0.60, 0.05, 0.39, 0.45]); ax.axis("off")
    y = 0.98
    for k, ops in rep["ops"].items():
        ax.text(0, y, k, fontsize=8, weight="bold", va="top", wrap=True); y -= 0.07
        for o in ops:
            ax.text(0.02, y, "• " + o, fontsize=7, va="top", wrap=True); y -= 0.075
        y -= 0.03
    ax.text(0, y, f"Bonded tube length into the pair block: {rep['tube_bond_length_in']} in.",
            fontsize=7, va="top")
    fig.savefig(os.path.join(OUT, "sheet.png"), dpi=110)
    plt.close(fig)


def fixture_view(label="pair_30_L"):
    """Small 3D picture of one fixture with its block, for the sheet."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    f = [x for x in features() if x["label"] == label][0]
    g = build(f)

    def tris(s):
        vs, ts = [], []
        for fc in s.val().Faces():
            v, t = fc.tessellate(0.2, 0.3)
            b = len(vs); vs += [(p.x / IN, p.y / IN, p.z / IN) for p in v]; ts += [(a + b, c + b, d + b) for a, c, d in t]
        vs = np.array(vs); return [vs[list(t)] for t in ts]
    fig = plt.figure(figsize=(5, 4.4)); ax = fig.add_subplot(111, projection="3d")
    ax.add_collection3d(Poly3DCollection(tris(g["body"]), facecolor="#e8a34a", edgecolor="#8a5a20", lw=0.05, alpha=0.9))
    ax.add_collection3d(Poly3DCollection(tris(g["block"]), facecolor="#c0c4ca", edgecolor="#666", lw=0.05, alpha=0.85))
    cx, cy, cz = g["feat"] + g["origin"]
    ax.plot([cx, cx], [cy, cy], [cz - 0.5, cz + 2.0], "r-", lw=1.5)
    bb = g["body"].val().BoundingBox()
    ax.set_xlim(bb.xmin / IN, bb.xmax / IN); ax.set_ylim(bb.ymin / IN, bb.ymax / IN); ax.set_zlim(bb.zmin / IN, bb.zmin / IN + 5)
    ax.set_box_aspect((bb.xlen, bb.ylen, 5 * IN)); ax.view_init(22, -60); ax.axis("off")
    ax.set_title(f"{label}: red = bore axis (vertical)", fontsize=8)
    fig.savefig(os.path.join(OUT, "fixture_view.png"), dpi=110, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    if not os.environ.get("SHEET_ONLY"):
        done = main()[0]["ok"]
    fixture_view()
    sheet()
    if not os.environ.get("SHEET_ONLY") and not done:
        raise SystemExit("G-code check failed: see report.json")
