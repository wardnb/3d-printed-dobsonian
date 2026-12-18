"""
Truss joints: cone-ended plugs bonded in the carbon poles, corner blocks with one clamp plate and ratchet lever each on the mirror box's
top ring, bonded pair blocks under the cage's lower ring. Reads out/params.json (run dob_model.py first).
  .venv/bin/python truss_joints.py   -> out/truss_joints/ (GLBs + section.svg for the joints viewer, pair-block STEP, lengths.json)
Then build_site_joints.py bundles the viewer page. The corner blocks' shop files come from corner_clamp.py, the G-code from joint_machining.py.
(The stubs, socket blocks and gib clamps of 2026-11 are in the git history before 2026-12-17.)
"""
import json, math, os
import cadquery as cq

IN = 25.4
P = json.load(open("out/params.json"))
F, PR = P["frame"], P["params"]

# --- geometry from the model -------------------------------------------------------------
R_TOP = PR["truss_top_radius"]                                         # 9.6
STUB_XZ = {int(k): tuple(v) for k, v in F["stub_xz"].items()}            # stub positions from the STEP pilots


def base_xz(deg):
    d = deg % 360
    for a, xz in STUB_XZ.items():
        if abs((d - a + 180) % 360 - 180) < 1:
            return xz
    raise KeyError(deg)
TOPS = [30, 150, 270]
Y_RING_LO = F["y_ring_lo"]                     # cage lower ring, mirror-side face
Y_STUB_TOP = F["y_mcage_top"] + PR["stub_proud"]
Y_NODE = Y_STUB_TOP + PR.get("socket_node_above_stub", 0.6)   # cone apex (FE node) height
NODE_OFF = 0.8                                 # the two cups at a socket sit +/-0.8" tangentially
POLE_OD, POLE_WALL = PR["truss_pole_od"], 0.0575  # Rock West 45562: 1.125 ID x 1.24 OD (ordered 2026-11-03); measure before cutting plugs
BORE = PR.get("truss_pole_id", POLE_OD - 2 * POLE_WALL)   # measured tube ID (mean) when known: dob_model P["truss_pole_id"]
SHANK_D = PR.get("plug_shank_d", BORE - 0.006)             # plug shank: set from the MINIMUM measured bore (P["plug_shank_d"]), else bore - 0.006
HALF = math.radians(30)                        # 60 deg included cone
NOSE_D = 0.40
S_NOSE = (NOSE_D / 2) / math.tan(HALF)         # apex -> nose along the pole axis
S_SHOULDER = (POLE_OD / 2) / math.tan(HALF)    # apex -> full diameter
SHANK_L = 1.75
CUP_FLOOR = 0.22                               # the cup's flat floor, this far up the axis from the apex (plug nose at S_NOSE = 0.35)
# CORNER CLAMP (2026-12-17) replaces the gib clamps, stubs, collars and board pins: both plugs of a corner have a lip and a groove
# (positions along the pole axis from the cone's apex); one forked plate, captive on a 1/4-20 stud between the poles, slides outward
# into both grooves and one ratchet lever on the stud pulls both cones into their cups. Poles off: lift the lever, slide the plate in.
# The poles lean 13 deg and the plate is level, so the lip's upper face is a SPHERE centred on the pole axis: the slot is centred
# straight above the sphere, so it bears on both edges whatever the lean, and the pull stays on the axis (a flat lip would bear on one edge, 0.6 in off it).
LIP, GROOVE, SH_END, LIP_D, GRV_D = (1.35, 1.487), (1.487, 2.15), 2.40, 1.375, 0.75
LIP_SPHERE = (0.876, 0.92)      # centre along the axis, radius: tangent at 45 deg at r 0.65, so an ordinary 45 deg V-bit chamfer seats flat on it
FORK_CHAMFER = 0.05             # on the underside of the plate's slots
FORK_SLOT_R = 0.63
CORNER = dict(t=3.6, r=2.0, top=0.95, fork_t=0.375, fork_slide=0.80, stud_r=0.125, stud_in=0.55, trim_x=10.75, screw_tap=0.50, screw_l=1.0)
SHOULDER_L = SH_END - S_SHOULDER
# pair end (2026-10-31 detailing): the carbon tube runs 0.30" PAST the pair node into a blind bonded bore, so ~1.33" of
# tube is bonded (it was 0.43": the tube stopped 0.6" short of the node); the bore floor locates the tube length
TUBE_PAST_APEX = 0.05                          # was 0.30: trimmed 2026-11-03 so two poles come out of one 72" tube
PAIR_T, PAIR_R, PAIR_H = 3.6, 1.6, 1.6         # pair block under the ring
PAIR_STUD_R = -0.45                            # knob stud 0.45 inboard of the block centre: on the centre it broke into both bores
PAIR_DOWEL_R = 0.35                            # one 1/4 dowel 0.35 outboard (t = 0), 0.5 deep; dowels at +/-1.35 t hit the bores' high rims
PAIR_KNOB_DROP = 2.75                          # knob this far under the block on a 1/2" extension (clear of the poles)
PAIR_DOWEL = 0.0                               # (tangential position of the dowel)


def v(*a):
    return cq.Vector(*[x * IN for x in a])


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def rad_tan(deg):
    a = math.radians(deg)
    return (math.cos(a), 0, math.sin(a)), (-math.sin(a), 0, math.cos(a))


def cyl(r, length, p0, d):
    d = cq.Vector(*d).normalized()
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, length * IN, v(*p0), d))


def cone(r0, r1, length, p0, d):
    d = cq.Vector(*d).normalized()
    return cq.Workplane("XY").add(cq.Solid.makeCone(r0 * IN, r1 * IN, length * IN, v(*p0), d))


def block(center, deg, t, h, r, fillet=0.2, top_round=0.0):
    """Box centred at `center`, t along the tangent, h vertical, r along the radius at angle deg.
    fillet = vertical corner radius; top_round = radius on the whole top perimeter (else a 0.06 chamfer)."""
    rd, td = rad_tan(deg)
    pl = cq.Plane(origin=v(*center), xDir=cq.Vector(*td), normal=cq.Vector(*rd))
    w = cq.Workplane(pl).box(t * IN, h * IN, r * IN)
    if fillet:
        w = w.edges("|Y").fillet(fillet * IN)
        try:                                                   # looks: crown or 0.06 chamfer on top, 0.06 chamfer below
            if top_round:
                w = w.faces(">Y").fillet(top_round * IN).faces("<Y").chamfer(0.06 * IN)
            else:
                w = w.faces(">Y or <Y").chamfer(0.06 * IN)
        except Exception:
            pass
    return w


def along(p, d, s):
    d = cq.Vector(*d).normalized()
    return (p[0] + d.x * s, p[1] + d.y * s, p[2] + d.z * s)


def ring_sector(y0, thick, rin, rout, deg, half_span):
    w = (cq.Workplane("XZ").circle(rout * IN).circle(rin * IN).extrude(-thick * IN).translate(v(0, y0, 0)))
    a0, a1 = math.radians(deg - half_span), math.radians(deg + half_span)
    big = 40 * IN
    wedge = (cq.Workplane("XZ").moveTo(0, 0).lineTo(big * math.cos(a0), big * math.sin(a0))
             .lineTo(big * math.cos(deg * math.pi / 180), big * math.sin(deg * math.pi / 180))
             .lineTo(big * math.cos(a1), big * math.sin(a1)).close()
             .extrude(-(thick + 2) * IN).translate(v(0, y0 - 1, 0)))
    return w.intersect(wedge)


# --- node layout ---------------------------------------------------------------------------
# apex i (angle t) sends poles to bases at t-60 and t+60. At a base b the pole from apex b+60
# attaches at tangential offset +NODE_OFF, the pole from apex b-60 at -NODE_OFF (and the apex
# ends mirror that so each pole stays parallel to the ideal line).
def node_points(t, side):
    """side = -1: pole to base t-60; +1: pole to base t+60. Returns (apex_pt, base_pt)."""
    b = (t + 60 * side) % 360
    ax, az = polar(R_TOP, t); bx, bz = base_xz(b)
    _, tt = rad_tan(t); _, tb = rad_tan(b)
    # at the apex the pole toward +60 sits on the +tangent side, toward -60 on the -tangent side;
    # at the base the pole that came from the +60 apex (i.e. this base's "-side" neighbour) sits on -tangent
    A = (ax + tt[0] * NODE_OFF * side, Y_RING_LO - 0.6, az + tt[2] * NODE_OFF * side)
    B = (bx - tb[0] * NODE_OFF * side, Y_NODE, bz - tb[2] * NODE_OFF * side)
    return A, B


ALU = cq.Color(0.76, 0.78, 0.80)
CARBON = cq.Color(0.10, 0.10, 0.11)
BRASS = cq.Color(0.80, 0.62, 0.25)
KNOB = cq.Color(0.15, 0.15, 0.16)
BIRCH = cq.Color(0.86, 0.72, 0.50)
STUB = cq.Color(0.62, 0.63, 0.66)
CUTFACE = cq.Color(0.95, 0.45, 0.20)


def pole_parts(A, B, full_pole=True):
    """Carbon tube + two bonded plugs along the line A (apex) -> B (base). Base end is the cone."""
    d_up = cq.Vector(*[a - b for a, b in zip(A, B)]).normalized()      # base -> apex
    d_dn = d_up * -1
    L = math.dist(A, B)
    # cone plug at the base: nose at S_NOSE from the apex point B, growing toward the pole
    plug = cone(NOSE_D / 2, POLE_OD / 2, S_SHOULDER - S_NOSE, along(B, d_up, S_NOSE), d_up)
    for r, s0, s1 in ((POLE_OD / 2, S_SHOULDER, LIP[0]), (GRV_D / 2, LIP[0], GROOVE[1]), (POLE_OD / 2, GROOVE[1], SH_END)):
        plug = plug.union(cyl(r, s1 - s0, along(B, d_up, s0), d_up))
    ball = cq.Workplane("XY").sphere(LIP_SPHERE[1] * IN).translate(v(*along(B, d_up, LIP_SPHERE[0])))
    plug = plug.union(cyl(LIP_D / 2, 0.5, along(B, d_up, LIP[0]), d_up).intersect(ball))
    plug = plug.union(cyl(SHANK_D / 2, SHANK_L, along(B, d_up, S_SHOULDER + SHOULDER_L), d_up))
    tube_start = S_SHOULDER + SHOULDER_L
    tube_len = (L + TUBE_PAST_APEX - tube_start) if full_pole else 4.0
    tube = cyl(POLE_OD / 2, tube_len, along(B, d_up, tube_start), d_up)
    tube = tube.cut(cyl(BORE / 2, tube_len, along(B, d_up, tube_start), d_up))
    return plug, tube, d_up


def pair_block(t):
    ax, az = polar(R_TOP, t)
    rd, td = rad_tan(t)
    centre = (ax, Y_RING_LO - PAIR_H / 2, az)
    blk = block(centre, t, PAIR_T, PAIR_H, PAIR_R)
    for side in (-1, +1):
        A, B = node_points(t, side)
        d_dn = cq.Vector(*[c - a for a, c in zip(A, B)]).normalized()
        blk = blk.cut(cyl(POLE_OD / 2 + 0.002, 3.0, along(A, d_dn, -TUBE_PAST_APEX), d_dn))   # blind bonded bore (floor = tube end)
        fl = along(A, d_dn, -TUBE_PAST_APEX)
        blk = blk.cut(cyl(0.125, 2.0, (fl[0], fl[1] - 0.05, fl[2]), (0, 1, 0)))              # 1/4" vertical vent from the floor up through the top
    # stud + knob under the block, two dowels into the ring
    sx, sz = ax + rd[0] * PAIR_STUD_R, az + rd[2] * PAIR_STUD_R
    blk = blk.cut(cyl(0.14, PAIR_H + 1, (sx, Y_RING_LO + 0.5, sz), (0, -1, 0)))
    # stud ends flush with the ring's top face (was 0.05 proud: it ran into the diagonal node block at 270 and the
    # finder's angle block at 150, found by assembly_audit.py 2026-12-12)
    # 2026-12-13 (reach_check.py): a knob straight under the block was pinched between the two poles (0.00-0.01" to each:
    # no room for fingers, barely room to turn). It now hangs PAIR_KNOB_DROP lower on a 1/2" extension, where the poles
    # have spread enough for a hand.
    yk = Y_RING_LO - PAIR_H - 0.05
    knob = (cyl(0.125, PAIR_H + 0.85, (sx, Y_RING_LO + 0.25, sz), (0, -1, 0))
            .union(cyl(0.25, PAIR_KNOB_DROP, (sx, yk, sz), (0, -1, 0)))
            .union(cyl(0.45, 0.5, (sx, yk - PAIR_KNOB_DROP, sz), (0, -1, 0))))
    p = (ax + rd[0] * PAIR_DOWEL_R, Y_RING_LO - 0.5, az + rd[2] * PAIR_DOWEL_R)
    blk = blk.cut(cyl(0.125, 0.5, p, (0, 1, 0)))
    dowels = cyl(0.125, 0.75, p, (0, 1, 0))
    return dict(block=blk, knob=knob, dowels=dowels)


def cage_ring_sector(t):
    return ring_sector(Y_RING_LO, PR["ring_thick"], PR["ring_id"] / 2, PR["ring_od"] / 2, t, 22)


def cup_cutter(B, d):
    """60 deg cup, apex at B, axis d, ending in a flat floor CUP_FLOOR up the axis (the plug's nose stops at S_NOSE, above it). Until
    2026-12-18 a 0.44 relief hole ran down the axis below the apex; it leans with the cup, so it could only be cut on a tilted fixture."""
    k = math.tan(HALF)
    prof = cq.Workplane("XY").polyline([(x * IN, y * IN) for x, y in ((0, CUP_FLOOR), (CUP_FLOOR * k, CUP_FLOOR), (3 * k, 3), (0, 3))]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    d = cq.Vector(*d.toTuple()).normalized()
    x = cq.Vector(1, 0, 0).cross(d).normalized()                                 # prof's axis is +Y: put it on d
    return cq.Workplane("XY").add(prof.val().moved(cq.Plane(origin=v(*B), xDir=x, normal=x.cross(d)).location))


def corner(b, released=False):
    """The pole joint at corner b: dict(block, fork, stud, lever, screws)."""
    import mirror_box as mb
    C, (rd, td), (bx, bz) = CORNER, rad_tan(b), base_xz(b)
    y_ring = Y_STUB_TOP
    at = lambda t, u, y: (bx + td[0] * t + rd[0] * u, Y_NODE + y, bz + td[2] * t + rd[2] * u)
    blk = block(at(0, 0, (C["top"] + y_ring - Y_NODE) / 2), b, C["t"], C["top"] - (y_ring - Y_NODE), C["r"], top_round=0.2)
    if b != 90:                                                  # stays inboard of the D
        s = 1 if b == 330 else -1
        blk = blk.cut(mb.box(s * C["trim_x"], s * 14, -20, 20, -14, 2))
    cen, yf = [], None
    for side in (-1, 1):
        A, B = node_points((b - 60 * side) % 360, side)
        d = cq.Vector(*[a - c for a, c in zip(A, B)]).normalized()
        blk = blk.cut(cup_cutter(B, d))
        q = along(B, d, LIP_SPHERE[0])
        yf = q[1] - Y_NODE + LIP_SPHERE[1] * math.sqrt(2) - FORK_SLOT_R - FORK_CHAMFER + C["fork_t"] / 2
        cen.append(((q[0] - bx) * td[0] + (q[2] - bz) * td[2], (q[0] - bx) * rd[0] + (q[2] - bz) * rd[2]))
    uc = sum(c[1] for c in cen) / 2
    back, T_, R6 = (-C["fork_slide"] if released else 0.0), C["fork_t"], FORK_SLOT_R
    fork = block(at(0, uc - 0.10 + back, yf), b, 2 * abs(cen[0][0]) + 1.9, T_, 2.0, fillet=0.15)
    fork = fork.union(block(at(0, uc + 0.60 + back, yf), b, 0.68, T_, 1.1, fillet=0.15))      # tongue: keeps the stud slot closed, the plate cannot fall off
    for t, u in cen:
        sg = 1 if t > 0 else -1
        fork = (fork.cut(cyl(R6, 2, at(t, u + back, yf - 1), (0, 1, 0))).cut(block(at(t, u + back + 1.0, yf), b, 2 * R6, 1, 2.0, fillet=0))
                .cut(block(at(t + sg * 0.95, u + back + 1.2, yf), b, 1.2, 1, 2.0, fillet=0)))
        fork = fork.cut(cq.Workplane("XY").add(cq.Solid.makeCone((R6 + FORK_CHAMFER) * IN, R6 * IN, FORK_CHAMFER * IN, v(*at(t, u + back, yf - T_ / 2)), v(0, 1, 0))))
        fork = fork.cut(cq.Workplane("XY").polyline([((R6 + FORK_CHAMFER) * s_ * IN, 0) for s_ in (-1, 1)] + [(R6 * IN, FORK_CHAMFER * IN), (-R6 * IN, FORK_CHAMFER * IN)]).close()
                        .extrude(-1.0 * IN).val().moved(cq.Plane(origin=v(*at(t, u + back, yf - T_ / 2)), xDir=cq.Vector(*td), normal=cq.Vector(-rd[0], 0, -rd[2])).location))
    n = C["fork_slide"]
    sl = cyl(0.14, 2, at(0, uc + back, yf - 1), (0, 1, 0)).union(cyl(0.14, 2, at(0, uc + back + n, yf - 1), (0, 1, 0)))
    fork = fork.cut(sl.union(block(at(0, uc + back + n / 2, yf), b, 0.28, 2, n, fillet=0)))
    stud = cyl(C["stud_r"], yf + 1.10, at(0, uc, -C["stud_in"]), (0, 1, 0))
    blk = blk.cut(cyl(C["stud_r"], 2, at(0, uc, -C["stud_in"]), (0, 1, 0)))
    y1 = yf + T_ / 2
    lever = cyl(0.36, 0.87, at(0, uc, y1), (0, 1, 0)).cut(cyl(C["stud_r"], 3, at(0, uc, 0), (0, 1, 0)))
    a = math.radians({90: 90, 210: 252, 330: 288}[b])          # handle between the poles, clear of them and of the D
    lever = lever.union(cyl(0.17, 2.4, at(0, uc, y1 + 0.6), cq.Vector(math.cos(a), 0.55, math.sin(a)))).cut(cyl(C["stud_r"], 3, at(0, uc, 0), (0, 1, 0)))
    screws = None
    for x, z in mb.block_screw_xz(b, (bx, bz)):                  # 1/4-20 button heads up through the ring into the block
        y0 = y_ring - mb.M["ply"]
        s = cyl(0.125, C["screw_l"] - 0.04, (x, y0, z), (0, 1, 0)).union(cyl(0.22, 0.14, (x, y0, z), (0, -1, 0)))
        screws = s if screws is None else screws.union(s)
        blk = blk.cut(cyl(0.125, C["screw_l"] - mb.M["ply"] + 0.02, (x, y_ring, z), (0, 1, 0)))
    return dict(block=blk, fork=fork, stud=stud, lever=lever, screws=screws)


def build_viewer():
    """The chosen truss as the main 3D viewer and the STEP have it: poles, plugs, pair blocks with knobs and dowels, corner blocks with
    their clamp plate, stud, lever and screws."""
    a = cq.Assembly(name="truss_zigzag")
    U = lambda acc, s: s if acc is None else acc.union(s)
    poles = plugs = pblk = pk = dw = None
    for t in TOPS:
        pb = pair_block(t)
        pblk, pk, dw = U(pblk, pb["block"]), U(pk, pb["knob"]), U(dw, pb["dowels"])
        for side in (-1, 1):
            plug, tube, _ = pole_parts(*node_points(t, side))
            plugs, poles = U(plugs, plug), U(poles, tube)
    cs = {}
    for b in (90, 210, 330):
        for k, s in corner(b).items():
            cs[k] = U(cs.get(k), s)
    for name, part, color in (("truss_poles", poles, CARBON), ("pole_plugs", plugs, ALU), ("pair_blocks", pblk, ALU),
                              ("pair_knobs", pk, KNOB), ("pair_dowels", dw, BRASS), ("corner_blocks", cs["block"], ALU), ("corner_forks", cs["fork"], BRASS),
                              ("corner_studs", cs["stud"], STUB), ("corner_levers", cs["lever"], KNOB), ("corner_block_screws", cs["screws"], STUB)):
        a.add(part, name=name, color=color)
    return a


def corner_parts(b=90, released=False, pole=5.0):
    """[(name, solid, colour)] of one corner with short pole stubs and a piece of the box's top ring."""
    import mirror_box as mb
    c = corner(b, released)
    bx, bz = base_xz(b)
    ring = ring_sector(Y_STUB_TOP - PR["ply"], PR["ply"], PR["mcage_ring_id"] / 2, 12.0, b, 16)
    for s in c["screws"].solids().vals():
        bb = s.BoundingBox()
        ring = ring.cut(cyl(mb.BLOCK_SCREW_D / 2, 3, (bb.center.x / IN, Y_STUB_TOP - 2, bb.center.z / IN), (0, 1, 0)))
    out = [("box_ring", ring, BIRCH), ("corner_block", c["block"], ALU), ("clamp_plate", c["fork"], BRASS), ("stud", c["stud"], STUB),
           ("lever", c["lever"], KNOB), ("block_screws", c["screws"], STUB)]
    for side in (-1, 1):
        A, B = node_points((b - 60 * side) % 360, side)
        plug, tube, d = pole_parts(A, B, full_pole=False)
        out += [(f"plug_{side}", plug, ALU), (f"pole_{side}", tube.intersect(cyl(2, pole, along(B, d, 0), d)), CARBON)]
    return out


def pole_plane(b=90):
    """Plane through both pole axes of a corner (both poles lean inward by the same angle), x along the tangent, y up the poles."""
    A, B = node_points((b + 60) % 360, -1)
    d, td = cq.Vector(*[a - q for a, q in zip(A, B)]).normalized(), cq.Vector(*rad_tan(b)[1])
    bx, bz = base_xz(b)
    up = (d - td * d.dot(td)).normalized()
    return cq.Plane(origin=v(bx, Y_NODE, bz), xDir=td, normal=td.cross(up))


def section_svg(b=90):
    """Section of one corner in the plane of its two pole axes, as an SVG group in inches x 100 (cut faces straight from the solids)."""
    pl = pole_plane(b)
    col = dict(box_ring="var(--s-birch)", corner_block="var(--s-alu)", clamp_plate="var(--s-brass)", stud="var(--s-steel)", lever="var(--s-knob)", block_screws="var(--s-steel)")
    out = []
    for name, s, _c in corner_parts(b, pole=4.2):
        big = cq.Face.makePlane(20 * IN, 20 * IN, pl.origin, pl.zDir)
        d = ""
        for f in cq.Workplane("XY").add(s.val()).val().intersect(big).Faces():
            for w in [f.outerWire()] + f.innerWires():
                pts = []
                for e in cq.Wire.assembleEdges(w.Edges()).Edges() if False else w.Edges():
                    n = 1 if e.geomType() == "LINE" else 24
                    q = [pl.toLocalCoords(e.positionAt(i / n)) for i in range(n + 1)]
                    pts.append([(p.x / IN * 100, -p.y / IN * 100) for p in q])
                chain = pts.pop(0)                          # order the edges end to end
                while pts:
                    k, rev = min(((i, r) for i in range(len(pts)) for r in (0, 1)), key=lambda t: math.dist(chain[-1], pts[t[0]][-1 if t[1] else 0]))
                    nx = pts.pop(k)
                    chain += (nx[::-1] if rev else nx)[1:]
                d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in chain) + "Z"
        fill = col.get(name, "var(--s-plug)" if name.startswith("plug") else "var(--s-carbon)")
        if d:
            out.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="var(--s-edge)" stroke-width="1.2"/>')
    return "\n".join(out)


def build_corner(b=90, released=False, section=False):
    a = cq.Assembly(name="corner")
    half = cq.Workplane(pole_plane(b)).rect(60 * IN, 60 * IN).extrude(30 * IN) if section else None
    for name, s, c in corner_parts(b, released):
        if half is not None:
            s = s.cut(half)
        if s.solids().vals():
            a.add(s, name=name, color=c)
    return a


def build_pair_detail(t=30):
    a = cq.Assembly(name="pair_detail")
    pb = pair_block(t)
    a.add(pb["block"], name="pair_block", color=ALU)
    a.add(pb["knob"], name="knob", color=KNOB)
    a.add(pb["dowels"], name="dowels", color=BRASS)
    a.add(cage_ring_sector(t), name="cage_ring", color=ALU)
    for side in (-1, 1):
        A, B = node_points(t, side)
        d_dn = cq.Vector(*[c - x for x, c in zip(A, B)]).normalized()
        tube = cyl(POLE_OD / 2, 6.0, along(A, d_dn, -TUBE_PAST_APEX), d_dn)
        tube = tube.cut(cyl(BORE / 2, 6.0, along(A, d_dn, -TUBE_PAST_APEX), d_dn))
        a.add(tube, name=f"pole_{side}", color=CARBON)
    return a


if __name__ == "__main__":
    out = "out/truss_joints"
    os.makedirs(out, exist_ok=True)
    full = build_viewer()
    for t in TOPS:
        full.add(cage_ring_sector(t), name=f"cage_ring_{t}", color=ALU)
    for b in (90, 210, 330):
        full.add(corner_parts(b)[0][1], name=f"box_ring_{b}", color=BIRCH)
    full.save(f"{out}/joints_full.glb")
    build_corner().save(f"{out}/corner.glb")
    build_corner(section=True).save(f"{out}/corner_section.glb")
    build_corner(released=True).save(f"{out}/corner_open.glb")
    build_pair_detail().save(f"{out}/pair_detail.glb")
    open(f"{out}/section.svg", "w").write(section_svg())
    pair_block(30)["block"].val().exportStep(f"{out}/pair_block_30.step")
    lens = {f'{t}->{(t + 60 * s_) % 360}': round(math.dist(*node_points(t, s_)), 3) for t in TOPS for s_ in (-1, 1)}
    rep = dict(L_secondary_to_focus=PR["L_secondary_to_focus"], pole_node_to_node_in=lens, carbon_cut_in={k: round(q + TUBE_PAST_APEX - SH_END, 2) for k, q in lens.items()},
               plug_shank_in=SHANK_D, cup_depth_in=round(S_SHOULDER, 3), node_offset_in=NODE_OFF)
    json.dump(rep, open(f"{out}/lengths.json", "w"), indent=1)
    print(json.dumps(rep, indent=1))
