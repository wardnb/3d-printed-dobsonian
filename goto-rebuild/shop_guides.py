"""
Printed shop guides (2026-12-17, step 3 of "simulate the whole build"; Nick has a drill press and a rotary axis, no lathe).
-> out/shop_guides/*.stl + .step, views.png, report.json.   .venv/bin/python shop_guides.py   (exit 1 on a fault)

  saw_*     square sleeve split along the top, clamped round the rod by 1/4-20 bolts. Its END FACES are the cut planes: saw along them, then file.
  drill_*   pocket whose floor the sawn flat lies on (that also sets the rod's clocking) and a guide hole for the drill, square to the flat.
  end_*     caps: drill hole on the centre of a bar's end.    side_*  troughs with an end stop: cross holes in the cage posts and rails.
  wedge_*   holds the secondary body by its own tapped holes with the 45 deg face level.
Every guide is built from the part's own solid in the model and then checked against it: the part fits without touching, every guide hole is
on the axis of a hole of the same size in the part, each guide is one piece. Not checked: how the print comes out. Try each on scrap.
Print as exported (no supports). All in inches in, mm out.
"""
import json
import math
import os
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

import rocker
import secondary_holder as sh
import upper_cage as uc

IN = 25.4
OUT = "out/shop_guides"
FIT = 0.010                      # added to every pocket's size (diameter or width)
LAND = 0.80                      # length of the drill guide holes
DR = 0.004                       # guide hole over the drill: run the drill through by hand once
REP, FAULT, SHOW = {}, [], {}
V = cq.Vector


def cyl(p, d, r, h):
    """Cylinder radius r from point p (in) along d, length h (in)."""
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, h * IN, V(*p) * IN, V(*d)))


def block(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box((x1 - x0) * IN, (y1 - y0) * IN, (z1 - z0) * IN, centered=False).translate((x0 * IN, y0 * IN, z0 * IN))


def to_frame(s, origin, xdir, normal):
    """Solid s (mm) seen from a plane: origin -> 0, normal -> +Z, xdir -> +X."""
    pl = cq.Plane(origin=origin.toTuple(), xDir=xdir.toTuple(), normal=normal.toTuple())
    return s.moved(cq.Location(pl).inverse)


def surf(f):
    return BRepAdaptor_Surface(f.wrapped).Cylinder()


def holes(s):
    """[(axis point, unit direction, diameter in)] of the full round holes in a solid (concave cylinders)."""
    out = []
    for f in s.Faces():
        if f.geomType() != "CYLINDER":
            continue
        c = surf(f); a = c.Axis(); p, d = a.Location(), a.Direction()
        P, D = V(p.X(), p.Y(), p.Z()), V(d.X(), d.Y(), d.Z())
        q = f.Vertices()[0].Center()
        n = f.normalAt(q)
        if n.dot(q - P - D * (q - P).dot(D)) < 0:          # normal points to the axis: a hole
            out.append((P, D, round(2 * c.Radius() / IN, 3)))
    return out


def check(name, guide, part, drills):
    """part placed in the guide; drills = [(x, y, dia)] vertical guide holes."""
    v = guide.val().intersect(part).Volume() / IN ** 3
    if v > 1e-5:
        FAULT.append(f"{name}: the part cuts into the guide ({v:.4f} in3)")
    hs = holes(part)
    for x, y, d in drills:
        if not any(abs(abs(D.z) - 1) < 1e-4 and abs(dd - d) < 0.003 and math.hypot(P.x / IN - x, P.y / IN - y) < 0.002 for P, D, dd in hs):
            FAULT.append(f"{name}: guide hole D{d} at ({x:.3f}, {y:.3f}) is not over such a hole")
    if len(guide.val().Solids()) != 1:
        FAULT.append(f"{name}: {len(guide.val().Solids())} pieces")


def save(name, guide, use, wait="", part=None, **kw):
    g = guide.val()
    b = g.BoundingBox()
    g = guide.translate((-b.xmin, -b.ymin, -b.zmin))
    cq.exporters.export(g, f"{OUT}/{name}.stl", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(g, f"{OUT}/{name}.step")
    if max(b.xlen, b.ylen) > 290:
        FAULT.append(f"{name}: {b.xlen:.0f} x {b.ylen:.0f} mm, too big for the Trident")
    REP[name] = dict(size_mm=[round(b.xlen), round(b.ylen), round(b.zlen)], in3=round(g.val().Volume() / IN ** 3, 1), use=use, wait=wait, **kw)
    SHOW[name] = (guide.val(), part)


# ------------------------------------------------------------------ rods: saw sleeve + drill block
def rod_ends(rod, od):
    """The two sawn flats of a rod solid (mm): [(point where the axis meets the flat, normal into the rod)], and the axis direction 0 -> 1."""
    ax = next(f for f in rod.Faces() if f.geomType() == "CYLINDER" and abs(surf(f).Radius() / IN - od / 2) < 1e-3)
    a = surf(ax).Axis(); P = V(a.Location().X(), a.Location().Y(), a.Location().Z()); D = V(a.Direction().X(), a.Direction().Y(), a.Direction().Z())
    e = []
    for f in rod.Faces():
        if f.geomType() == "PLANE" and f.Area() / IN ** 2 > math.pi * od ** 2 / 4 * 0.9 - 0.04:
            n = f.normalAt() * -1; c = f.Center()
            e.append(((c - P).dot(n) / D.dot(n), n))
    e.sort(key=lambda t: t[0])
    assert len(e) == 2
    return [(P + D * t, n) for t, n in e], D


def saw_sleeve(name, od, L, n0, n1, use, wait="", leave=0.02):
    """Rod axis along +X from 0 to L (in, on the centreline); n0, n1 = flat normals into the rod, in this frame. Split at the top (+Z)."""
    r, w = od / 2 + FIT / 2, round(od + 1.0, 2)
    tz = r + 0.06 + 0.20                                                     # clamp bolts cross the split here
    top = tz + 0.36
    g = block(-4, L + 4, -w / 2, w / 2, -w / 2, top)
    for x, n, s in ((leave, n0, 1), (L - leave, n1, -1)):                   # the faces stand `leave` back from the finished flats, measured square to them
        p = V((0 if s > 0 else L), 0, 0) + n * leave
        g = g.intersect(cq.Workplane(cq.Plane(origin=(p * IN).toTuple(), normal=n.toTuple())).rect(40 * IN, 40 * IN).extrude(40 * IN))
    g = g.cut(cyl((-5, 0, 0), (1, 0, 0), r, L + 10)).cut(block(-5, L + 5, -0.05, 0.05, 0, top + 1))
    run = [0.5 * w * max(abs(n.y / n.x), 0) + max(tz * (n.z / n.x) * (1 if n is n0 else -1), 0) for n in (n0, n1)]      # how far each slanted face reaches in, at the bolts
    xs = [run[0] + 0.45, L - run[1] - 0.45]
    if xs[1] - xs[0] < 0.9:
        xs = [(xs[0] + xs[1]) / 2]
    grip = 1.0
    for x in xs:
        g = g.cut(cyl((x, -5, tz), (0, 1, 0), 0.135, 10)).cut(cyl((x, -5, tz), (0, 1, 0), 0.215, 5 - grip / 2))
        g = g.cut(cq.Workplane("XZ", origin=(x * IN, 5 * IN, tz * IN)).polygon(6, 0.447 / math.cos(math.pi / 6) * IN).extrude((5 - grip / 2) * IN))
    assert w / 2 > grip / 2 + 0.12 and w / 2 < 1.15
    part = cyl((-0, 0, 0), (1, 0, 0), od / 2, L)
    check(name, g, part.val(), [])
    save(name, g, use, wait, part.val(), bolts=f"{len(xs)} x 1/4-20 x 1-1/4 + nuts", leave=leave)
    return g


def drill_rod(name, rod, od, end, drill, depth, use, wait=""):
    """Pocket for one end of a rod: flat against the floor, guide hole square to it. Printed drill side down."""
    (p, n), D = rod_ends(rod, od)[0][end], rod_ends(rod, od)[1]
    d = D if D.dot(n) > 0 else D * -1
    q = next(P for P, A, dd in holes(rod) if abs(dd - drill) < 0.003 and abs(abs(A.dot(n)) - 1) < 1e-5)
    q = q + n * (p - q).dot(n)                                              # screw line meets the flat
    x = (d - n * d.dot(n)).normalized()
    s = to_frame(rod, q, x, n).translate(V(0, 0, LAND * IN))
    (p1, _n), d1 = min(((a, b) for a, b in rod_ends(s, od)[0]), key=lambda t: abs(t[0].z / IN - LAND)), rod_ends(s, od)[1]
    d1 = d1 if d1.z > 0 else d1 * -1
    px, r, H = p1.x / IN, od / 2 + FIT / 2, 1.15
    sl = d1.x / d1.z
    half = r / d1.z
    x0, x1 = px - half - 0.30, px + half + sl * H + 0.22
    x0 = min(x0, -0.42)
    y = r + 0.32
    g = block(x0, x1, -y, y, 0, LAND + H)
    bore = cyl((px - d1.x * 5, 0, LAND - d1.z * 5), d1.toTuple(), r, 12).intersect(block(-20, 20, -5, 5, LAND, 20))
    g = g.cut(bore).cut(cyl((0, 0, -1), (0, 0, 1), (drill + DR) / 2, LAND + 2)).cut(cyl((0, 0, LAND - 0.06), (0, 0, 1), drill / 2 + 0.06, 0.07))
    zs = LAND + 0.62                                                          # thumb screw from the side: self-tapped in the print
    xs = px + sl * 0.62
    g = g.cut(cyl((xs, 0, zs), (0, -1, 0), 0.081, 3))
    # clip the far top corner so that the block can be held in a vise by its flat sides
    if abs(y - r) < 0.05:
        FAULT.append(name + ": thin wall")
    check(name, g, s, [(0, 0, drill)])
    stop = LAND + depth
    save(name, g, use, wait, s, drill=drill, stop_collar=round(stop, 2), vise_width=round(2 * y, 2))


def rods():
    d, _L = uc.diagonals()
    rod = d["rods"].val().Solids()[0] if len(d["rods"].val().Solids()) else d["rods"].vals()[0]
    ends, D = rod_ends(rod, uc.DIAG_OD)
    L = (ends[1][0] - ends[0][0]).Length / IN
    n0 = ends[0][1]
    x = (n0 - D * n0.dot(D)).normalized()                                    # the tilt goes sideways (Y): end faces print as upright walls
    f = lambda n: V(n.dot(D), n.dot(x), n.dot(D.cross(x)))
    saw_sleeve("saw_cage_diagonal", uc.DIAG_OD, L, f(ends[0][1]), f(ends[1][1]), "Cage diagonals: saw both ends without loosening the rod")
    for k in (0, 1):                                                         # both ends must give the same block
        drill_rod("drill_cage_diagonal", rod, uc.DIAG_OD, k, 0.159, uc.DIAG["drill"], "Cage diagonals: #21 drill, both ends")
    P = json.load(open("out/params.json")); G = P["rocker"]
    st, _ = rocker.strut_parts(G, P["frame"]["y_mcage_top"], G["ply"])
    for rd, side in zip(st["d_strut_rods"].val().Solids(), ("right", "left")):
        ends, D = rod_ends(rd, rocker.STRUT["od"])
        if abs(ends[0][1].x) < 0.9:                                          # start at the D end
            ends, D = ends[::-1], D * -1
        L = (ends[1][0] - ends[0][0]).Length / IN
        n0 = ends[0][1]; x = (n0 - D * n0.dot(D)).normalized()
        z = D.cross(x)
        if ends[1][1].dot(z) < 0:                                            # ring-end face leans so that it faces up where it can
            x, z = x * -1, z * -1
        f = lambda n: V(n.dot(D), n.dot(x), n.dot(z))
        w = "the weighed tube and the birch thickness"
        saw_sleeve(f"saw_side_strut_{side}", rocker.STRUT["od"], L, f(ends[0][1]), f(ends[1][1]), f"{side.capitalize()} side strut: both cuts, 48 deg apart about the rod", w)
        if side == "right":
            for k, nm, dr in ((0, "D", rocker.STRUT_END[0]["drill"]), (1, "ring", rocker.STRUT_END[1]["drill"])):
                i = 0 if (rod_ends(rd, rocker.STRUT["od"])[0][0][0] - ends[k][0]).Length < 0.01 else 1
                drill_rod(f"drill_strut_{nm}_end", rd, rocker.STRUT["od"], i, 0.201, dr, f"Side struts, {nm} end: #7 drill", w)
    saw_sleeve("saw_carbon_pole", 1.240, 3.2, V(1, 0, 0), V(-1, 0, 0), "Carbon poles: square cut, blade along the end face", "the OD of your tubes (1.240 ASSUMED)", leave=0.0)


# ------------------------------------------------------------------ bar ends and cross holes
def ends():
    for nm, a, b, d, use in (("end_cage_post", 0.75, 0.75, 0.201, "Cage posts, both ends: #7 x 0.60 deep"), ("end_focuser_rail", 0.75, 0.50, 0.201, "Focuser rails, both ends: #7 x 0.60 deep")):
        A, B = (a + FIT) / 2, (b + FIT) / 2
        g = block(-A - 0.32, A + 0.32, -B - 0.32, B + 0.32, 0, LAND + 1.1).cut(block(-A, A, -B, B, LAND, 5)).cut(cyl((0, 0, -1), (0, 0, 1), (d + DR) / 2, 3))
        g = g.cut(cyl((0, 0, LAND - 0.06), (0, 0, 1), d / 2 + 0.06, 0.07)).cut(cyl((0, 0, LAND + 0.55), (0, -1, 0), 0.081, 3))
        p = uc_bar("struts" if "post" in nm else "rails")[0]
        check(nm, g, p.translate(V(0, 0, LAND * IN)), [(0, 0, d)])
        save(nm, g, use, "", p.translate(V(0, 0, LAND * IN)), drill=d, stop_collar=round(LAND + 0.60, 2), vise_width=round(2 * B + 0.64, 2))
    st = [(0.375, 0.159, "3/8 rod, #21: arm standoffs"), (0.375, 0.201, "3/8 rod, #7: trunk posts"), (0.5, 0.201, "1/2 rod, #7: cell pivot posts"), (0.5, 0.159, "1/2 rod, #21: alt grip"),
          (0.5, 0.25, "1/2 rod, 1/4: brake pivot spacer"), (0.625, 0.375, "5/8 rod, 3/8: arm pivot spacers"), (0.75, 0.375, "3/4 rod, 3/8: pivot spacers")]
    xs, x = [], 0.0
    for i, (od, _d, _n) in enumerate(st):
        x += od / 2 + 0.17 + (st[i - 1][0] / 2 + 0.0 if i else 0); xs.append(x)
    g = block(-0.15, xs[-1] + 0.375 + 0.25, -0.62, 0.62, 0, LAND + 0.8)
    for X, (od, d, _n) in zip(xs, st):
        g = g.cut(cyl((X, 0, LAND), (0, 0, 1), (od + FIT) / 2, 3)).cut(cyl((X, 0, -1), (0, 0, 1), (d + DR) / 2, 3))
        g = g.cut(cyl((X, 0, LAND + 0.4), (0, -1, 0), 0.081, 3))
    cut = None
    for X, (od, d, _n) in zip(xs, st):                                        # label in the top face, beside each pocket
        t = cq.Workplane("XY", origin=(X * IN, -0.53 * IN, (LAND + 0.8 - 0.02) * IN)).text({0.159: "#21", 0.201: "#7", 0.25: "1/4", 0.375: "3/8"}[d], 3.6, 1.0)
        cut = t if cut is None else cut.union(t)
    g = g.cut(cut)
    part = cq.Compound.makeCompound([cyl((X, 0, LAND), (0, 0, 1), od / 2, 1.2).cut(cyl((X, 0, 0), (0, 0, 1), d / 2, 3)).val() for X, (od, d, _n) in zip(xs, st)])
    check("end_round_rods", g, part, [(X, 0, d) for X, (od, d, _n) in zip(xs, st)])
    save("end_round_rods", g, "Round rods, hole on centre: " + "; ".join(n for _o, _d, n in st), "", part, drill="five sizes", stop_collar="0.80 + the hole's depth", vise_width=1.24)


def uc_bar(which):
    """Cage posts or rails from the model, each standing on its lower end on the axis: [solid], x = width, y = thickness; focuser/inner face toward -y."""
    b = uc.build()
    b = b[0] if isinstance(b, tuple) else b
    out = []
    for s in (b["struts"] if which == "struts" else b["board_rails"]).val().Solids():
        c = s.Center()
        bb = s.BoundingBox()
        r = V(c.x, 0, c.z).normalized() if which == "struts" else V(-1, 0, 0)
        o = V(c.x, bb.ymin, c.z) if which == "struts" else V((bb.xmin + bb.xmax) / 2, bb.ymin, (bb.zmin + bb.zmax) / 2)
        out.append(to_frame(s, o, r.cross(V(0, 1, 0)) if which == "struts" else V(0, 0, 1), V(0, 1, 0)))
    return out


def sides():
    """Troughs: bar lies in, one end against the stop, drill through the floor."""
    land = 0.60
    for nm, which, wid, th, use in (("side_cage_post", "struts", 0.75, 0.75, "Cage posts: the two holes in the inner face"), ("side_focuser_rail", "rails", 0.75, 0.50, "Focuser rails: two 1/4 clearance holes, and the ballast tap on ONE rail")):
        bars = uc_bar(which)
        if which == "rails":
            bars.sort(key=lambda s: -len([h for h in holes(s) if abs(h[1].y) > 0.9]))
        s = bars[0]
        # lay it down: bar's length -> x, chosen face -> -z (down, toward the drill)
        s = s.rotate(V(0, 0, 0), V(1, 0, 0), 90)
        s = s.rotate(V(0, 0, 0), V(0, 0, 1), 90)
        b = s.BoundingBox()
        s = s.translate(V(-b.xmin, -(b.ymin + b.ymax) / 2, land * IN - b.zmin))
        hs = {}
        for P, D, d in holes(s):
            if abs(abs(D.z) - 1) < 1e-4:
                hs[(round(P.x / IN, 3), round(P.y / IN, 3), d)] = 1
        W = (wid + FIT) / 2
        L = s.BoundingBox().xlen / IN
        g = block(-0.35, L + 0.1, -W - 0.28, W + 0.28, 0, land + 0.5).cut(block(0, 20, -W, W, land, 5))
        for x, y, d in hs:
            g = g.cut(cyl((x, y, -1), (0, 0, 1), (d + DR) / 2, 4)).cut(cyl((x, y, land - 0.06), (0, 0, 1), d / 2 + 0.06, 0.07))
        t = cq.Workplane("XY", origin=(-0.17 * IN, 0, (land + 0.5 - 0.02) * IN)).transformed(rotate=(0, 0, 90)).text("STOP", 4, 1.0)
        g = g.cut(t)
        check(nm, g, s, list(hs))
        save(nm, g, use, "", s, holes=[[x, y, d] for x, y, d in sorted(hs)], length=round(L, 3), stop_collar=round(land + 0.55, 2) if which == "struts" else "")


# ------------------------------------------------------------------ secondary body
def wedge():
    b = sh.build()
    body = b["body"].val()
    P, J = sh.P, sh.J
    nb = P["thick"] + P["pad_h"] + P["carrier_t"]
    fr = lambda s: to_frame(s, sh.NB * (nb * IN), sh.U, sh.NB * -1)            # 45 deg face at z = 0, facing up
    s = fr(body)
    at = lambda p: (fr(cq.Vertex.makeVertex(*(V(*p) * IN).toTuple())).Center())
    c, a = at((0, P["body_top"], 0)), (at((0, P["body_top"] + 1, 0)) - at((0, P["body_top"], 0))).normalized()      # centre of the end face, and out of the body
    low = s.BoundingBox().zmin
    Z = 0.5                                                                  # floor under the lowest corner
    up = V(0, 0, Z * IN - low)
    s, c = s.translate(up), c + up
    H = up.z / IN
    e = V(a.x, a.y, 0).normalized()
    assert abs(e.y) < 1e-6
    sx = e.x
    R = P["body_r"] + FIT / 2 + 0.005
    far = 2.6
    x_c = c.x / IN
    xa, xb = sorted((x_c - sx * 2.0, x_c + sx * far))
    g = block(xa, xb, -2.3, 2.3, 0, H - 0.35)
    ad = (a * -1).toTuple()
    seat = c                                                   # the body's end face lies here
    space = cyl((seat / IN).toTuple(), ad, R, 12)                            # the body's cylinder, from its end face outward
    g = g.cut(space)
    half = cq.Workplane(cq.Plane(origin=(seat + V(*ad) * (0.45 * IN)).toTuple(), normal=ad)).rect(60 * IN, 60 * IN).extrude(60 * IN)      # open everything more than 0.45 in from the seat
    g = g.cut(half)
    g = g.union(block(xa, xb, -2.3, 2.3, 0, 0.45))
    g = g.cut(space)
    scr = []
    for r, ang, clr, head, hl in ((0, 0, 0.266, 0.50, "1/4-20"), (J["clamp_r"], J["clamp_ang"][1], 0.180, 0.0, "#8-32")):
        x, z = sh._pol(r, ang)
        p = at((x, P["body_top"], z)) + up
        scr.append((p, clr, hl))
        g = g.cut(cyl((p / IN - a * 0.5).toTuple(), a.toTuple(), clr / 2, 12))
    # head recess: both screws reached from the back, 0.60 of plastic under the heads
    pm = (scr[0][0] + scr[1][0]) * 0.5
    g = g.cut(cyl((pm / IN + a * 0.60).toTuple(), a.toTuple(), 0.62, 12))
    for x in (xa + 0.35, xb - 0.35):
        for y in (-1.95, 1.95):
            g = g.cut(cyl((x, y, -1), (0, 0, 1), 0.135, 9)).cut(cyl((x, y, 0.45), (0, 0, 1), 0.30, 9))
    check("wedge_secondary_body", g, s, [])
    hv = [(P_.x / IN - xa, P_.y / IN + 2.3, d) for P_, D, d in holes(s) if abs(abs(D.z) - 1) < 1e-4]
    hv = sorted({(round(x, 3), round(y, 3), d) for x, y, d in hv if d in (0.125, 0.177)})
    top = g.val().BoundingBox().zmax / IN
    if top > H - 0.1:
        FAULT.append(f"wedge: stands {top:.2f}, the cut is at {H:.2f}")
    save("wedge_secondary_body", g, "Secondary holder body: mill the 45 deg face and drill the carrier holes in one clamping", "", s, face_height=round(H, 3),
         holes_from_left_front_corner=[list(h) for h in hv], screws="1/4-20 x 1-1/8 and #8-32 x 3/4, from the back, before the wedge goes on the table", cut=f"everything above {H:.3f} in from the table")


# ------------------------------------------------------------------ pictures
def render(items, path, flip=False, az=-58, el=28, size=(760, 600)):
    """Small z-buffer renderer (matplotlib cannot sort solids inside solids)."""
    import numpy as np
    from PIL import Image
    S = 2; W, H = size[0] * S, size[1] * S
    a, e = math.radians(az), math.radians(el)
    f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); r = np.array([-math.sin(a), math.cos(a), 0]); u = np.cross(f, r)
    B = np.stack([r, u, f]); light = np.array([0.35, 0.55, 0.76])
    T = []
    for s, c in items:
        vs, ts = s.tessellate(0.15, 0.15)
        v = np.array([(p.x, p.y, p.z) for p in vs]) * (np.array([1, -1, -1]) if flip else 1)
        T.append(((v @ B.T)[np.array(ts)], c))
    g = T[0][0].reshape(-1, 3); lo, hi = g.min(0), g.max(0)                 # frame on the guide, with room round it
    m = (lo + hi) / 2; k = min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1])) * 0.72
    zb = np.full((H, W), -1e9); im = np.full((H, W, 3), 255.0)
    for t, c in T:
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        n *= np.where(n[:, 2:] < 0, -1, 1)
        sh_ = 0.42 + 0.58 * np.clip(n @ light, 0, 1)
        q = t.copy(); q[:, :, 0] = (q[:, :, 0] - m[0]) * k + W / 2; q[:, :, 1] = H / 2 - (q[:, :, 1] - m[1]) * k
        for p, sd in zip(q, sh_):
            x0, x1 = max(int(p[:, 0].min()), 0), min(int(p[:, 0].max()) + 2, W); y0, y1 = max(int(p[:, 1].min()), 0), min(int(p[:, 1].max()) + 2, H)
            if x0 >= x1 or y0 >= y1:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            (ax, ay, az_), (bx, by, bz), (cx, cy, cz) = p
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9:
                continue
            w0 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d; w1 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d; w2 = 1 - w0 - w1
            z = w0 * az_ + w1 * bz + w2 * cz
            ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z > zb[y0:y1, x0:x1])
            zb[y0:y1, x0:x1][ok] = z[ok]; im[y0:y1, x0:x1][ok] = np.array(c) * sd * 255
    e1 = np.zeros((H, W), bool); dz = 0.35                                  # dark line where the depth jumps
    e1[1:] |= np.abs(np.diff(zb, axis=0)) > dz * 3; e1[:, 1:] |= np.abs(np.diff(zb, axis=1)) > dz * 3
    im[e1] *= 0.45
    Image.fromarray(np.clip(im, 0, 255).astype("uint8")).resize(size, Image.LANCZOS).quantize(96).save(path)


def views():
    for nm, (g, p) in SHOW.items():
        flip = nm.split("_")[0] in ("drill", "end", "side")                  # shown as used: drill side up
        render([(g, (0.95, 0.60, 0.24)), (p, (0.74, 0.79, 0.84))], f"{OUT}/{nm}.png", flip, -35 if "wedge" in nm else -58)
        if flip or "wedge" in nm:
            render([(g, (0.95, 0.60, 0.24))], f"{OUT}/{nm}_print.png", False, 35 if "wedge" in nm else -58, -30 if "wedge" in nm else 40)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rods(); ends(); sides(); wedge(); views()
    json.dump(dict(guides=REP, faults=FAULT), open(f"{OUT}/report.json", "w"), indent=1)
    print(json.dumps(REP, indent=1)); print("\n".join(FAULT)); print("FAULTS" if FAULT else "OK")
    sys.exit(bool(FAULT))
