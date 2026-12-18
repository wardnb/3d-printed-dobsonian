"""MIRROR BOX (adopted 2026-12-17, Nick: "Ok, let's do it"; replaces the DobStuff box). Flat panels, square cuts, glue and screws.

  sides          18 mm, the Ds bolt straight onto them; a 1/4 in deep dado holds the mirror board
  mirror board   18 mm, in the dados, screwed through the sides and walls
  top ring       18 mm, lies on the sides and walls; 18 in opening (the cell lifts out through it); tongue at the 90 deg pole joint
  walls          6 mm, glued and screwed ONTO the sides' edges (front = sky side, back = belly side)
  skirt          the sides and front wall run on below the mirror board so the box stands on the floor with the knobs and fan inside.
                 On the belly side it steps in (a square notch, not a bevel): that corner swings over the rocker's gussets
  cleats, pads   18 mm strips: ring-to-wall glue area, finder cradle backing
  lid, foam ring, bottom cover: transport and storage only (own STEP, not in the scope model)
Everything is placed from the MIRROR FACE (y_mirror), so the balance solve can move the altitude axis without changing the box.
Tube frame, inches: +y to the sky, +z the sky side with the tube level. ASSUMED: ply 18 mm = 0.709 and 6 mm = 0.236 until measured.
CLI: writes out/mirror_box/ (case STEP, report)."""
import json
import math

import cadquery as cq

IN = 25.4
M = dict(top=8.25, board_top=-4.19, skirt=-6.05, foot=0.375,       # from the mirror face: ring top, mirror board top, skirt end; rubber feet
         ply=0.709, wall=0.236, xo=10.839, dado=0.25,
         z_front=10.368, z_back=-9.668, step_z=-7.3,               # outer faces; the skirt's belly-side end
         open_r=9.0, tongue=(2.6, 11.32), board_open=10.3,
         cleat=0.709, pad=(3.0, 1.5), finder_x=-3.7, cable_hole=0.5, cable_yz=(-8.0, -7.2), cable_x=-9.4)
# corner block screws, (tangential, radial) from the pole node; the outer back corner of each 210/330 block lies over the side panel
BLOCK_SCREWS = {90: [(-1.4, -0.55), (1.4, -0.55), (-1.4, 0.65), (1.4, 0.65)], 330: [(-1.4, -0.6), (-1.4, 0.6), (1.4, -0.6)], 210: [(1.4, -0.6), (1.4, 0.6), (-1.4, -0.6)]}
PUSH_HOLE = 0.375                # 3/8 through the mirror board: passes the push screw's 5/16 swivel tip (McMaster 91925A115); the screw threads into the steel plate below
PLATE_SCREW_D = 0.221            # #10 clearance with room for the plate used as the drilling template
import cell as _cell             # plate_screws(): the push plates' screw pattern
BLOCK_SCREW_D = 0.281            # was 0.266: 4 % of simulated builds had a screw that would not start (2026-12-17)


def v(*a):
    return cq.Vector(*[q * IN for q in a])


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    return cq.Workplane("XY").box((x1 - x0) * IN, (y1 - y0) * IN, (z1 - z0) * IN).translate(v((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cy(x, z, r, y0, y1):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, (y1 - y0) * IN, v(x, y0, z), cq.Vector(0, 1, 0)))


def cz(x, y, r, z0, z1):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, (z1 - z0) * IN, v(x, y, z0), cq.Vector(0, 0, 1)))


def block_screw_xz(b, stub):
    a = math.radians(b)
    x, z = stub
    return [(x - math.sin(a) * t + math.cos(a) * u, z + math.cos(a) * t + math.sin(a) * u) for t, u in BLOCK_SCREWS[b]]


def levels(ym):
    m = M
    yt, yb = ym + m["top"], ym + m["board_top"]
    return dict(top=yt, ring_bot=yt - m["ply"], board_top=yb, board_bot=yb - m["ply"], bot=ym + m["skirt"], mid=(yt - m["ply"] + yb) / 2)


def finder_pads_y(ym):
    L = levels(ym)
    return L["ring_bot"] - M["pad"][1] / 2, L["board_top"] + M["pad"][1] / 2


def swing(ym):
    """largest radius about the altitude axis of the box's own corners and feet"""
    L = levels(ym)
    return max(math.hypot(L["bot"], M["z_front"]), math.hypot(L["bot"] - M["foot"], M["z_front"] - 0.9), math.hypot(L["bot"] - M["foot"], M["step_z"] + 0.4),
               math.hypot(L["board_bot"], M["z_back"]))


def parts(ym, stubs, holes, cell, strut=None):
    """-> {name: Workplane}. stubs {90: (x, z), ...} pole nodes; holes = D joint [(y, z, d, kind)]; strut = (x, z, d)."""
    m, L, p = M, levels(ym), {}
    xo, t, w = m["xo"], m["ply"], m["wall"]
    xi, zf, zb = xo - t, m["z_front"], m["z_back"]
    cyz, cx = m["cable_yz"], m["cable_x"]
    sides = None
    for s in (1, -1):
        q = box(s * xi, s * xo, L["bot"], L["ring_bot"], zb + w, zf - w)
        q = q.cut(box(s * xi, s * xo, L["bot"] - 1, L["board_bot"], zb - 1, m["step_z"]))                      # the step
        q = q.cut(box(s * (xi - 1), s * (xi + m["dado"]), L["board_bot"], L["board_top"], zb, zf))             # dado
        for y, z, d, kind in holes:                                                                           # bushings / inserts, blind 0.5 deep from outside
            r = 0.25 if kind == "dowel" else 0.1875
            q = q.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, 0.5 * IN, v(s * xo, y, z), cq.Vector(-s, 0, 0))))
        if s < 0:
            q = q.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(m["cable_hole"] / 2 * IN, 2 * IN, v(-xi + 0.5, *cyz), cq.Vector(-1, 0, 0))))
        sides = q if sides is None else sides.union(q)
    p["mirror_cage_sides"] = sides
    b = box(-xi - m["dado"], xi + m["dado"], L["board_bot"], L["board_top"], zb + w, zf - w).cut(cy(0, 0, m["board_open"] / 2, L["bot"], L["top"]))
    for a in cell["tri_angles"]:
        for r, d in ((cell["r_bolt"], 0.5), (cell["push_r"], PUSH_HOLE)):
            b = b.cut(cy(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), d / 2, L["bot"], L["top"]))
        for x, z in _cell.plate_screws(cell, a):                                                              # push-plate screws, from the top
            b = b.cut(cy(x, z, PLATE_SCREW_D / 2, L["bot"], L["top"]))
            b = b.cut(cq.Workplane("XZ").center(x * IN, z * IN).circle(0.1925 * IN).workplane(offset=0.105 * IN).circle(0.095 * IN).loft()
                      .translate((0, L["board_top"] * IN, 0)))                                                # 82 deg countersink
    p["mirror_cage_board"] = b
    ring = box(-xo, xo, L["ring_bot"], L["top"], zb, zf).union(box(-m["tongue"][0], m["tongue"][0], L["ring_bot"], L["top"], zf - 1, m["tongue"][1]))
    ring = ring.cut(cy(0, 0, m["open_r"], L["bot"], L["top"] + 1))
    for a, xz in stubs.items():
        for x, z in block_screw_xz(a, xz):
            ring = ring.cut(cy(x, z, BLOCK_SCREW_D / 2, L["bot"], L["top"] + 1))
    if strut:
        for s in (1, -1):
            ring = ring.cut(cy(s * strut[0], strut[1], strut[2] / 2, L["bot"], L["top"] + 1))
    p["mirror_cage_ring"] = ring
    front = box(-xo, xo, L["bot"], L["ring_bot"], zf - w, zf)
    back = box(-xo, xo, L["board_bot"], L["ring_bot"], zb, zb + w).cut(cz(cx, cyz[0], m["cable_hole"] / 2, zb - 1, zb + 1))
    c = m["cleat"]
    glue = [box(s * 2.2, s * (xi - 0.02), L["ring_bot"] - c, L["ring_bot"], zf - w - c, zf - w) for s in (1, -1)]
    glue.append(box(-xi, xi, L["bot"], L["board_bot"], m["step_z"], m["step_z"] + t))                        # skirt's belly-side end
    pads = []
    for y in finder_pads_y(ym):
        q = box(m["finder_x"] - m["pad"][0] / 2, m["finder_x"] + m["pad"][0] / 2, y - m["pad"][1] / 2, y + m["pad"][1] / 2, zb + w, zb + w + t)
        for dy in (-0.5, 0.5):
            h = cz(m["finder_x"], y + dy, 0.1005, zb - 1, zb + 2)
            q, back = q.cut(h), back.cut(h)
        pads.append(q)
    glue += pads
    for x0, x1 in ((-xi + 0.02, m["finder_x"] - m["pad"][0] / 2 - 0.02), (m["finder_x"] + m["pad"][0] / 2 + 0.02, xi - 0.02)):
        q = box(x0, x1, L["ring_bot"] - c, L["ring_bot"], zb + w, zb + w + c)
        if strut:
            for s in (1, -1):                                                                                # room for the strut's screw head and key
                q = q.cut(box(s * (strut[0] - 0.5), s * (strut[0] + 0.5), L["ring_bot"] - 1, L["ring_bot"] + 1, zb, 0))
        glue.append(q)
    p["mirror_cage_walls"] = front.union(back)
    p["mirror_cage_cleats"] = cq.Workplane("XY").add(cq.Compound.makeCompound([s for q in glue for s in q.solids().vals()]))
    feet = None
    for s in (1, -1):
        for z in (m["step_z"] + 0.9, zf - 1.4):
            q = cy(s * (xi + t / 2), z, 0.34, L["bot"] - m["foot"], L["bot"])
            feet = q if feet is None else feet.union(q)
    p["mirror_cage_feet"] = feet
    return p


def case(ym, stubs):
    """lid, foam ring and bottom cover (transport and storage)"""
    m, L = M, levels(ym)
    foam = cy(0, 0, 8.6, ym + 0.17, L["top"]).cut(cy(0, 0, 8.1, ym - 1, L["top"] + 1))
    (z0, z1), xc = cover_z(), m["xo"] - m["ply"] - 0.03
    return dict(case_lid=lid_solid(stubs, L["top"], 0.472), case_foam_ring=foam, case_bottom_cover=box(-xc, xc, L["bot"], L["bot"] + m["wall"], z0, z1))


def cover_z():
    return M["step_z"] + M["ply"] + 0.03, M["z_front"] - M["wall"] - 0.03


def lid_solid(stubs, y, t):
    lid = cy(0, 0, 9.45, y, y + t)
    for b, (x, z) in stubs.items():
        lid = lid.cut(box(-2.0, 2.0, -20, 20, -1.1, 1.1).rotate((0, 0, 0), (0, 1, 0), 90 - b).translate(v(x, 0, z)))
    return lid


def flats(ym, stubs, holes, cell, strut):
    """name -> dict(solid, stock, qty, size, thick, ops, notes, mirror) for dxf_ops.write. Flat X = z or x, Y = y or z of the tube frame."""
    import dxf_ops as X
    m, L, T = M, levels(ym), 0.1
    xo, t, w, zf, zb = m["xo"], m["ply"], m["wall"], m["z_front"], m["z_back"]
    xi, edge, ybm = xo - t, xo - t / 2, (L["board_top"] + L["board_bot"]) / 2
    poly = lambda pts: cq.Workplane("XY").polyline([(a * IN, b * IN) for a, b in pts]).close().extrude(T * IN)
    hole = lambda s, x, y, d: s.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(d / 2 * IN).extrude(T * IN))
    rect = lambda a0, a1, b0, b1: poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
    z0, z1 = zb + w, zf - w
    F = {}
    def add(name, solid, size, qty=1, thick="18mm", **k):
        F[name] = dict(solid=solid, size=size, qty=qty, thick=thick, stock=thick.replace("mm", " mm") + " Baltic birch", **k)
    # sides: INNER face up (the dado); screws into the board come from outside
    zs = (-8.2, -4.0, 0.0, 4.0, 8.2)
    for side in ("drive", "plain"):
        s = poly([(m["step_z"], L["bot"]), (z1, L["bot"]), (z1, L["ring_bot"]), (z0, L["ring_bot"]), (z0, L["board_bot"]), (m["step_z"], L["board_bot"])])
        ops = [X.pocket((z0 + z1) / 2, ybm, z1 - z0, t, m["dado"], why="dado for the mirror board: cut to the board's MEASURED thickness, run it out at both ends")]
        for z in zs:
            s = hole(s, z, ybm, 0.177)
            ops.append(X.csk(z, ybm, "#8", side="BOTTOM", why="#8 x 1-1/2 into the mirror board's edge, from outside"))
        ops += [X.blind(z, y, 0.5 if k == "dowel" else 0.375, 0.5, side="BOTTOM", why=("drill bushing 3/8 ID" if k == "dowel" else "1/4-20 insert") + " for the D, from outside: AFTER the tube is weighed, through the D as a template")
                for y, z, _d, k in holes]
        if side == "plain":
            s = hole(s, m["cable_yz"][1], m["cable_yz"][0], m["cable_hole"])
        add("box_side_" + side, s, (z1 - z0, L["ring_bot"] - L["bot"]), ops=ops, mirror=(side == "plain"), notes=["INNER FACE UP", "WAIT: do not cut the D0.500 and D0.375 BOTTOM layers with the panel. Weigh the finished tube, set the axis, then drill them through the D"])
    xb = xi + m["dado"] - 0.01
    s = hole(rect(-xb, xb, z0 + 0.01, z1 - 0.01), 0, 0, m["board_open"])
    bops = []
    for a in cell["tri_angles"]:
        for r, d in ((cell["r_bolt"], 0.515), (cell["push_r"], PUSH_HOLE)):
            s = hole(s, r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), d)
        for x, z in _cell.plate_screws(cell, a):
            s = hole(s, x, z, PLATE_SCREW_D)
            bops.append(X.csk(x, z, "#10", side="TOP", why="#10-32 x 1 flat head down into the steel push plate under the board"))
    add("box_mirror_board", s, (2 * xb, z1 - z0), ops=bops, notes=["TOP = the mirror side", "3 x D0.515 for the 1/2 OD flanged bushings (collimation bolts), flange on TOP: set them in epoxy with the three bolts through the cell frame, frame as the jig", f"3 x D{PUSH_HOLE} clearance for the 1/4-20 push screws (they thread into the steel plates underneath, not into the wood)", f"12 x D{PLATE_SCREW_D}, countersunk on top: push-plate screws"])
    tx, tz = m["tongue"]
    s = hole(poly([(-xo, zb), (xo, zb), (xo, zf), (tx, zf), (tx, tz), (-tx, tz), (-tx, zf), (-xo, zf)]), 0, 0, 2 * m["open_r"])
    for a, xz in stubs.items():
        for x, z in block_screw_xz(a, xz):
            s = hole(s, x, z, BLOCK_SCREW_D)
    for sx in (1, -1):
        s = hole(s, sx * strut[0], strut[1], strut[2])
    rs = [(sx * edge, z) for sx in (1, -1) for z in (-8.8, -1.0, 2.5, 6.0, 9.2)]
    for x, z in rs:
        s = hole(s, x, z, 0.177)
    add("box_top_ring", s, (2 * xo, tz - zb), ops=[X.csk(x, z, "#8", why="#8 x 1-1/2 down into the sides") for x, z in rs],
        notes=["TOP FACE UP. D0.281: corner blocks (1/4-20 x 1 from below); D0.266: side struts"])
    for name, y0, ys in (("front", L["bot"], (-0.6, 2.4, 5.4, 8.4, 11.4)), ("back", L["board_bot"], (1.3, 4.3, 7.3, 10.3))):
        s = rect(-xo, xo, y0, L["ring_bot"])
        hs = [(sx * edge, L["board_top"] + q) for sx in (1, -1) for q in ys] + [(x, ybm) for x in (-8, -4, 0, 4, 8)]
        for x, y in hs:
            s = hole(s, x, y, 0.150)
        if name == "back":
            s = hole(s, m["cable_x"], m["cable_yz"][0], m["cable_hole"])
            for y in finder_pads_y(ym):
                for dy in (-0.5, 0.5):
                    s = hole(s, m["finder_x"], y + dy, 0.201)
        add(f"box_wall_{name}", s, (2 * xo, L["ring_bot"] - y0), thick="6mm", ops=[X.csk(x, y, "#6", why="#6 x 1 into the sides' and mirror board's edges, with glue") for x, y in hs],
            mirror=(name == "back"), notes=["OUTER FACE UP"])
    (c0, c1), xc = cover_z(), xi - 0.03
    add("case_bottom_cover", rect(-xc, xc, c0, c1), (2 * xc, c1 - c0), thick="6mm")
    ld = lid_solid(stubs, 0.0, T).rotate((0, 0, 0), (1, 0, 0), -90)                        # (x, z) -> (x, y)
    add("case_lid", cq.Workplane("XY").add(ld.val().translate(cq.Vector(0, 0, -ld.val().BoundingBox().zmin))), (18.9, 18.9), thick="12mm")
    return F


def main():
    import os
    P = json.load(open("out/params.json"))
    F = P["frame"]
    stubs = {int(k): tuple(q) for k, q in F["stub_xz"].items()}
    os.makedirs("out/mirror_box", exist_ok=True)
    c = case(F["y_mirror"], stubs)
    a = cq.Assembly(name="case")
    for k, s in c.items():
        assert s.val().isValid(), k
        a.add(s, name=k)
    a.export("out/mirror_box/case.step")
    L = levels(F["y_mirror"])
    rep = dict(levels={k: round(q, 3) for k, q in L.items()}, swing=round(swing(F["y_mirror"]), 2),
               height_with_Ds=round(P["rocker"]["chord_e"] - L["bot"] + M["foot"], 1), outside=(round(2 * M["xo"], 2), round(M["z_front"] - M["z_back"], 2), round(L["top"] - L["bot"], 2)),
               lid_cover_lb=round(sum(c[k].val().Volume() for k in ("case_lid", "case_bottom_cover")) / IN ** 3 * 0.0243, 1))
    json.dump(rep, open("out/mirror_box/report.json", "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
