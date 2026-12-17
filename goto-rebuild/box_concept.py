"""NEW MIRROR BOX, CONCEPT (2026-12-17, not adopted; dob_model.py still draws the DobStuff box). Nick: simplify the connections, and
protect the mirror in transport and storage.

  * closed birch box: 18 mm sides (the Ds bolt straight on), mirror board and top ring; 6 mm front and back walls; a skirt it stands on;
  * a lid on top and a cover underneath: the box IS the mirror's case, the mirror and cell stay in it;
  * the pole joints stay where they are (same cups, angles and pole positions), so pole lengths and printed fixtures keep their geometry;
  * CORNER CLAMP instead of two gib clamps: both cone plugs get a lip and a groove; one forked plate, captive on a 5/16 stud between the
    poles, slides outward into both grooves and one ratchet lever pulls both cones into their cups.
Tube frame, inches: y = 0 on the altitude axis, +y to the sky, +z the sky side with the tube level. Needs out/params.json.
Writes out/box_concept/{box_concept.step, report.json, *.png}. ASSUMED: every bought size, birch density."""
import json
import math
import os

import cadquery as cq

import rocker
import truss_joints as T
from box_shell_fe import B

IN, OUT = 25.4, "out/box_concept"
v, cyl = T.v, T.cyl
PL, W6 = 0.709, 0.236
XO, XI = 10.839, 10.13
ZF_O, ZB_O = 10.25 + W6 / 2, -(9.55 + W6 / 2)
Y_TOP, Y_BOT, Y_BRD = -3.0, -18.2, -16.34                              # ring's top face, skirt's end, mirror board's top face (as now)
OPEN_R = 9.0
AL, STEEL, PLY = 0.0975, 0.284, 0.0243
# corner clamp, along the pole axis from the cone's apex
LIP = (1.35, 1.50); GROOVE = (1.50, 2.15); SH_END = 2.40; LIP_D, GRV_D = 1.375, 1.05
BLK_TOP = 0.95; FORK_T = 0.375


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box((x1 - x0) * IN, (y1 - y0) * IN, (z1 - z0) * IN).translate(v((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cy(x, z, r, y0, y1):
    return cyl(r, y1 - y0, (x, y0, z), (0, 1, 0))


def panels():
    import cell
    p = {}
    for n, s in (("side_drive", 1), ("side_plain", -1)):
        p[n] = box(min(s * XI, s * XO), max(s * XI, s * XO), Y_BOT, Y_TOP - PL, ZB_O, ZF_O)
    p["wall_front"] = box(-XI, XI, Y_BOT, Y_TOP - PL, ZF_O - W6, ZF_O)
    p["wall_back"] = box(-XI, XI, Y_BOT, Y_TOP - PL, ZB_O, ZB_O + W6)
    b = box(-XI, XI, Y_BRD - PL, Y_BRD, ZB_O + W6, ZF_O - W6).cut(cy(0, 0, 5.15, Y_BRD - 1, Y_BRD + 1))
    for a in cell.C["tri_angles"]:
        for r, d in ((cell.C["r_bolt"], 0.5), (cell.C["push_r"], 0.375)):
            x, z = T.polar(r, a)
            b = b.cut(cy(x, z, d / 2, Y_BRD - 1, Y_BRD + 1))
    p["mirror_board"] = b
    p["top_ring"] = (box(-XO, XO, Y_TOP - PL, Y_TOP, ZB_O, ZF_O + 0.95).cut(cy(0, 0, OPEN_R, Y_TOP - 1, Y_TOP + 1)))
    # corners of the overhang at the 90 deg joint taken off
    for s in (1, -1):
        p["top_ring"] = p["top_ring"].cut(box(min(s * 2.6, s * 12), max(s * 2.6, s * 12), Y_TOP - 1, Y_TOP + 1, ZF_O, 12))
    for k in ("side_drive", "side_plain", "wall_back", "mirror_board"):
        p[k] = p[k].cut(bevel())
    p["wall_bevel"] = bevel(W6).cut(bevel()).intersect(box(-XI, XI, Y_BOT, 0, ZB_O, 0))
    for k in ("mirror_board", "wall_back"):
        p[k] = p[k].cut(p["wall_bevel"])
    return p


BEV = 2.4                                                             # 45 deg bevel along the skirt's belly edge: clears the rocker's gussets


def bevel(off=0.0):
    """everything outside the bevel plane, pushed `off` into the box"""
    c = BEV + off * math.sqrt(2)
    pts = [(Y_BOT - 1, ZB_O + c + 1), (Y_BOT + c + 1, ZB_O - 1), (Y_BOT - 1, ZB_O - 1)]
    return cq.Workplane("YZ").polyline([(y * IN, z * IN) for y, z in pts]).close().extrude(30 * IN).translate(v(-15, 0, 0))


def lids():
    lid = cy(0, 0, 9.45, Y_TOP, Y_TOP + 0.472)
    for b in (90, 210, 330):                                                                        # notched round the joint blocks
        rd, td, at = frame(b)
        lid = lid.cut(T.block(at(0, 0, 0), b, 3.8, 4, 2.2, fillet=0))
    foam = cy(0, 0, 8.6, -11.08, Y_TOP).cut(cy(0, 0, 8.1, -12, Y_TOP + 1))
    cover = box(-XI + .02, XI - .02, Y_BOT, Y_BOT + W6, ZB_O + W6 + .02, ZF_O - W6 - .02).cut(bevel(W6 + .02))
    return dict(lid=lid, lid_foam_ring=foam, bottom_cover=cover)


def frame(b):
    rd, td = T.rad_tan(b)
    bx, bz = T.base_xz(b)
    at = lambda t, u, y: (bx + td[0] * t + rd[0] * u, T.Y_NODE + y, bz + td[2] * t + rd[2] * u)
    return rd, td, at


def corner(b, released=False):
    rd, td, at = frame(b)
    blk = T.block(at(0, 0, (BLK_TOP + Y_TOP - T.Y_NODE) / 2), b, 3.6, BLK_TOP - (Y_TOP - T.Y_NODE), 2.0, top_round=0.2)
    if b != 90:
        s = 1 if b == 330 else -1
        blk = blk.cut(box(min(s * 10.75, s * 14), max(s * 10.75, s * 14), -5, 0, -12, 0))          # stays inboard of the D
    plugs, cen = [], []
    yf = None
    for side in (-1, 1):
        A, P0 = T.node_points((b - 60 * side) % 360, side)
        d = cq.Vector(*[a - c for a, c in zip(A, P0)]).normalized()
        cup = T.cone(0.02, 3 * math.tan(T.HALF), 3 - 0.02 / math.tan(T.HALF), T.along(P0, d, 0.02 / math.tan(T.HALF)), d)
        blk = blk.cut(cup).cut(cyl(0.22, 0.5, T.along(P0, d, 0.40), d * -1))
        pl = T.cone(T.NOSE_D / 2, T.POLE_OD / 2, T.S_SHOULDER - T.S_NOSE, T.along(P0, d, T.S_NOSE), d)
        for r, s0, s1 in ((T.POLE_OD / 2, T.S_SHOULDER, LIP[0]), (LIP_D / 2, *LIP), (GRV_D / 2, *GROOVE), (T.POLE_OD / 2, GROOVE[1], SH_END), (T.SHANK_D / 2, SH_END, SH_END + 1.75)):
            pl = pl.union(cyl(r, s1 - s0, T.along(P0, d, s0), d))
        plugs.append(pl)
        s_mid = LIP[1] + 0.10 + FORK_T / 2
        q = T.along(P0, d, s_mid); yf = q[1] - T.Y_NODE
        bx, bz = T.base_xz(b)
        cen.append(((q[0] - bx) * td[0] + (q[2] - bz) * td[2], (q[0] - bx) * rd[0] + (q[2] - bz) * rd[2]))
    uc = sum(c[1] for c in cen) / 2
    back = -0.80 if released else 0.0
    fork = T.block(at(0, uc - 0.10 + back, yf), b, 2 * abs(cen[0][0]) + 1.9, FORK_T, 2.0, fillet=0.15)
    R6 = GRV_D / 2 + 0.08
    for t, u in cen:
        fork = fork.cut(cyl(R6, 2, at(t, u + back, yf - 1), (0, 1, 0)))
        fork = fork.cut(T.block(at(t, u + back + 1.0, yf), b, 2 * R6, 1, 2.0, fillet=0))
        # outer tines only as long as they need to be
        sg = 1 if t > 0 else -1
        fork = fork.cut(T.block(at(t + sg * 0.95, u + back + 1.2, yf), b, 1.2, 1, 2.0, fillet=0))
    slot = None
    for k in range(9):                                                                                # stud slot: 0.8 of slide
        c = cyl(0.175, 2, at(0, uc + back + k * 0.1, yf - 1), (0, 1, 0))
        slot = c if slot is None else slot.union(c)
    fork = fork.cut(slot)
    stud = cyl(0.127, yf + 0.55 + 0.55, at(0, uc, -0.55), (0, 1, 0))
    blk = blk.cut(cyl(0.128, 2, at(0, uc, -0.55), (0, 1, 0)))
    lever = cyl(0.36, 0.8, at(0, uc, yf + FORK_T / 2 + 0.07), (0, 1, 0)).union(cyl(0.36, 0.07, at(0, uc, yf + FORK_T / 2), (0, 1, 0))).cut(cyl(0.128, 3, at(0, uc, 0), (0, 1, 0)))
    ang = {90: 90, 330: 270, 210: 270}[b]                                                             # handle direction in the x-z plane
    hd = cq.Vector(math.cos(math.radians(ang)), 0.55, math.sin(math.radians(ang)))
    lever = lever.union(cyl(0.17, 2.4, at(0, uc, yf + FORK_T / 2 + 0.6), hd))
    return dict(block=blk, plug_a=plugs[0], plug_b=plugs[1], fork=fork, stud=stud, lever=lever)


def lb(s, dens):
    return sum(x.Volume() for x in s.vals()) / IN ** 3 * dens


def build():
    parts = dict(panels())
    for b in (90, 210, 330):
        for k, s in corner(b).items():
            parts[f"corner_{b}_{k}"] = s
    return parts


def swing(parts, cov, ms):
    """box, joints and (parked) levers through 15-90 deg against every rocker and ground solid: closest approach under 0.25"""
    P = json.load(open("out/params.json")); za = P["rocker"]["z_alt"] * IN
    fixed = [(n, s) for n, t, s in ms.load(ms.STEP) if not t]
    mv = [(k, x.translate(cq.Vector(0, 0, za))) for k, s in {**parts, "bottom_cover": cov["bottom_cover"]}.items() for x in s.vals()]
    g3 = [q for n, q in fixed if n == "rocker_gussets"]                  # tried with 3 in gussets (the drawn 4 in ones are hit)
    fixed = [(n, q) for n, q in fixed if n != "rocker_gussets"]
    for q in g3:
        bb = q.BoundingBox(); sx = 1 if bb.xmin > 0 else -1
        xw, z0 = (bb.xmax if sx > 0 else bb.xmin) / IN, bb.zmin / IN
        tri = cq.Workplane("XZ").polyline([(xw * IN, z0 * IN), ((xw - sx * 3) * IN, z0 * IN), (xw * IN, (z0 + 3) * IN)]).close().extrude(-bb.ylen).translate(cq.Vector(0, bb.ymin, 0))
        fixed.append(("gusset_3in", tri.val()))
    old = ms.NEAR; ms.NEAR = 0.45 * IN
    r = ms.sweep(mv, fixed, cq.Vector(0, 0, za), cq.Vector(1, 0, za), range(15, 91, 3), "box")
    ms.NEAR = old
    return dict(closest=sorted([(q["min_gap_in"], q["moving"], q["fixed"], q["at"]) for q in r])[:8])


def balance(parts, w):
    """new axis position if the old box, blocks, clamps, collars and plugs are swapped for these"""
    import motion_sweep as ms
    import re
    import balance as bal
    P = json.load(open("out/params.json")); za = P["rocker"]["z_alt"] * IN
    agg = {}
    for n, t, s in ms.load(ms.STEP):
        if t:
            s = s.translate(cq.Vector(0, 0, -za)).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -45)
            q = agg.setdefault(n, [0, 0.0, 0.0]); V = s.Volume() / IN ** 3; c = s.Center()
            q[0] += V; q[1] += V * c.y / IN; q[2] += V * c.z / IN
    out = ("mirror_cage", "mirror_cage_tubes", "mirror_cage_liner", "socket_blocks", "gib_clamps", "stub_collars", "head_screws_and_board_pins", "pole_plugs")
    tot = dict(old=[0.0] * 3, new=[0.0] * 3); swapped = 0.0
    for n, (V, my, mz) in agg.items():
        d, fx = next((r[1], r[2]) for r in bal.RULES if re.match(r[0], n) or re.search(r[0], n))
        lbs = fx if fx is not None else V * d
        for k in ("old", "new"):
            if k == "new" and n in out:
                swapped += lbs; continue
            tot[k][0] += lbs; tot[k][1] += lbs * my / V; tot[k][2] += lbs * mz / V
    for k, s in parts.items():
        V = sum(x.Volume() for x in s.vals()); c = [sum(x.Volume() * getattr(x.Center(), q) for x in s.vals()) / V / IN for q in "yz"]
        for i, q in enumerate((1, *c)):
            tot["new"][i] += w[k] * q
    extra = 1.5                                                       # handles, latches, bolts, glue, finish at the box: ASSUMED
    tot["new"][0] += extra; tot["new"][1] += extra * -10
    return dict(swapped_out_lb=round(swapped, 1), **{k: dict(lb=round(t[0] + 0.8, 1), along_inlb=round(t[1] + 0.8 * 17), across_inlb=round(t[2])) for k, t in tot.items()},
                axis_moves_toward_mirror_in=round(-(tot["new"][1] - tot["old"][1]) / tot["new"][0], 2))


def main():
    os.makedirs(OUT, exist_ok=True)
    parts, cov = build(), lids()
    a = cq.Assembly(name="box_concept")
    w, cg = {}, 0
    for k, s in {**parts, **cov}.items():
        assert all(x.isValid() for x in s.vals()), k
        dens = 0.002 if "foam" in k else STEEL if k.endswith(("stud", "lever")) else AL if "corner" in k else PLY
        w[k] = lb(s, dens); a.add(s, name=k)
    a.export(f"{OUT}/box_concept.step")
    # clashes inside the concept and with the cell, mirror, Ds
    import assembly_audit as A
    import motion_sweep as ms
    P = json.load(open("out/params.json")); za = P["rocker"]["z_alt"]
    back = lambda s: s.translate(cq.Vector(0, 0, -za * IN)).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -45)
    drop = ("mirror_cage", "socket", "gib", "stub", "head_", "pole_plug", "boxf", "box_usb", "cable", "d_strut", "truss_poles")
    tube = [(n, back(s)) for n, t, s in ms.load(ms.STEP) if t and not n.startswith(drop)]
    import balance as bal
    allp = [(k, s) for k, s in {**parts, **cov}.items()]
    hits = []
    for i, (k, s) in enumerate(allp):
        for n, o in tube + [(k2, s2.val() if len(s2.vals()) == 1 else cq.Compound.makeCompound(s2.vals())) for k2, s2 in allp[i + 1:]]:
            for x in s.vals():
                if not A.near(x.BoundingBox(), o.BoundingBox()):
                    continue
                vol = sum(q.Volume() for q in x.intersect(o).Solids()) / IN ** 3
                if vol > 1e-3:
                    hits.append((k, n, round(vol, 3)))
    grp = lambda *ks: round(sum(x for k, x in w.items() if any(q in k for q in ks)), 2)
    rep = dict(weight_lb=dict(panels=grp("side_", "wall_", "board", "ring") - grp("foam"), corner_blocks=grp("_block"), forks_studs_levers=grp("_fork", "_stud", "_lever"), plugs=grp("plug"),
                              lid_and_cover=grp("lid", "bottom_cover")),
               clashes=hits, height_with_Ds=round(G["chord_e"] - Y_BOT, 1), swing_belly=round(math.hypot(Y_BOT, ZB_O), 2), swing_old=round(G["swing"], 2))
    rep.update(swing(parts, cov, ms), balance=balance(parts, w))
    json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1)
    print(json.dumps(rep, indent=1))


G = json.load(open("out/params.json"))["rocker"]
if __name__ == "__main__":
    main()
