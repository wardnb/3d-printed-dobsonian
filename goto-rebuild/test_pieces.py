"""
Two bench tests before the metal is cut in quantity (2026-12-17, Nick: "Yes, for sure").
  .venv/bin/python test_pieces.py   -> out/tests/ (DXFs, G-code, drawings, report.json); exit 1 on a fault. After joint_stiffness.py.
T-A  corner clamp: a test block with both cups STRAIGHT UP. The clamp plate bears on spheres on the plugs, so the real plate fits plugs at any
     lean: no tilted fixture, no final pole length, and the same cup G-code as the real blocks gets its first run.
T-B  collimation joint: a strip of 1/2 plate pulled down by the real bolt and springs between two real push screws in scrap birch.
The pass limits come from the models (joint_stiffness.py, cell_joint_study.py): see report.json.
"""
import json
import math
import os
import sys

import cadquery as cq
import matplotlib.pyplot as plt

import cell_joint_study as cj
import dxf_ops as X
import joint_machining as jm
import truss_joints as T

IN, OUT = 25.4, "out/tests"
W, D = 3.20, 1.75                                         # the last 3.4 in of the 1-3/4 square bar
H = T.CORNER["top"] - (T.Y_STUB_TOP - T.Y_NODE)           # same height as the real blocks
APEX = T.Y_NODE - T.Y_STUB_TOP                            # cup apex above the underside
SCREWS = [(s * 1.25, q * 0.55) for s in (-1, 1) for q in (-1, 1)]
BOLT_X, STRIP = 1.20, (4.0, 1.5, 0.5)                     # T-B: push screws this far each side of the bolt (r 7.7 - 6.5 on the cell)
WT = 80.0                                                 # two full 5 gallon buckets on a board, lb


def cup_t():
    """tangential place of the plugs where the clamp plate grips them (mean of the three real corners)"""
    q = []
    for b in (90, 210, 330):
        bx, bz = T.base_xz(b)
        _, td = T.rad_tan(b)
        for s in (-1, 1):
            A, B = T.node_points((b - 60 * s) % 360, s)
            d = cq.Vector(*[a - c for a, c in zip(A, B)]).normalized()
            p = T.along(B, d, T.LIP_SPHERE[0])
            q.append(abs((p[0] - bx) * td[0] + (p[2] - bz) * td[2]))
    assert max(q) - min(q) < 0.01, q
    return sum(q) / len(q)


def plug_up(t):
    """a real plug standing in the test block (axis up +Y in truss_joints -> here +Z)"""
    p, _, _ = T.pole_parts((0, 40, 0), (0, 0, 0))
    return p.rotate((0, 0, 0), (1, 0, 0), 90).translate((t * IN, 0, APEX * IN))


def block_a(t):
    b = cq.Workplane("XY").box(W * IN, D * IN, H * IN, centered=(True, True, False)).edges("|Z").fillet(0.12 * IN)
    for s in (-1, 1):
        s0, top = 0.02 / jm.K30, H - APEX
        b = b.cut(cq.Workplane("XY").add(cq.Solid.makeCone(0.02 * IN, (top + 0.2) * jm.K30 * IN, (top + 0.2 - s0) * IN, cq.Vector(s * t * IN, 0, (APEX + s0) * IN))))
        b = b.cut(cq.Workplane("XY").center(s * t * IN, 0).circle(jm.APEX_D / 2 * IN).extrude(0.5 * IN).translate((0, 0, (APEX - 0.10) * IN)))
    b = b.cut(cq.Workplane("XY").circle(jm.STUD_TAP / 2 * IN).extrude(3 * IN).translate((0, 0, jm.STUD_FLOOR * IN)))
    for x, y in SCREWS:
        b = b.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(0.1005 * IN).extrude(0.42 * IN))
    return b


def plate_up(t):
    """the real clamp plate (corner 90) laid in this frame, seated"""
    (rd, td), (bx, bz) = T.rad_tan(90), T.base_xz(90)
    f = T.corner(90)["fork"]
    pl = cq.Plane(origin=T.v(bx, T.Y_NODE, bz), xDir=cq.Vector(*td), normal=cq.Vector(0, 1, 0))
    g = cq.Workplane("XY").add(f.val().moved(pl.location.inverse))
    bb = g.val().BoundingBox()
    hole = [w for w in g.edges("%CIRCLE").vals() if abs(w.radius() / IN - T.FORK_SLOT_R) < 0.002]
    yc = sum(w.arcCenter().y for w in hole) / len(hole)
    want = (APEX + T.LIP_SPHERE[0] + T.LIP_SPHERE[1] * math.sqrt(2) - T.FORK_SLOT_R - T.FORK_CHAMFER) * IN
    return g.translate((0, -yc, want - bb.zmin))


def gcode(t):
    """both cups with jm.gcode_cup; zero = the middle of the block's TOP face"""
    keep, jm.L_FINAL = jm.L_FINAL, True                   # nothing here depends on the pole length
    out = []
    for s, nm in ((-1, "left"), (1, "right")):
        f = dict(label=f"corner test block, {nm} cup")
        g = dict(feat=(s * t, 0.0, APEX - H), top_z=0.0, top_z_at_feat=0.0, fence_corner=(0, 0, 0), st=dict(tau=0.0))
        L = [q for q in jm.gcode_cup(f, g) if "datum post" not in q and "Z from the block" not in q and "caliper check" not in q]
        L = [q.replace("re-zero Z on the post", "re-zero Z on the block's top face") for q in L]
        L[0] = L[0].replace("; fixture tilt 0.00 deg", "")
        L.insert(1, "( units inch, zero = MIDDLE OF THE BLOCK'S TOP FACE, 3.20 long side along X )")
        p = f"{OUT}/corner_test_cup_{nm}.nc"
        open(p, "w").write("\n".join(L) + "\n")
        out.append(p)
    jm.L_FINAL = keep
    return out


def check_cut(path, t, blk):
    """drive the ball's centre / the flat's tip through the file: how far inside the finished block does a tool get, how close does the ball come to the cone"""
    import re
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.TopAbs import TopAbs_IN
    from OCP.gp import gp_Pnt
    cl = BRepClass3d_SolidClassifier(blk.val().wrapped)
    cur, ball, bad, n = [0.0, 0.0, 9.0], False, 0, 0
    pts = []
    for ln in open(path):
        ball = ball or "ball end mill" in ln
        if ln.startswith("(") or not re.search(r"[XYZ]-?[\d.]", ln):
            continue
        w = dict(re.findall(r"([XYZ])(-?[\d.]+)", ln.split("(")[0]))
        new = [float(w.get(c, cur[i])) for i, c in enumerate("XYZ")]
        if ln.startswith("G0") and cur[2] < 0.3 and (abs(new[0] - cur[0]) + abs(new[1] - cur[1])) > 1e-4:
            bad += 1
        cur = new
        pts.append((ball, *cur))
    sg = 1 if sum(p[1] for p in pts) > 0 else -1
    for k, (ball, x, y, z) in enumerate(pts):
        if z > 0.02:
            continue
        zt = z + H                                        # block frame, the tool's tip
        rb = 0.0625 if ball else 0.125
        if ball:                                          # distance from the ball's centre to the cone wall
            zc = zt + rb
            rr = math.hypot(x - sg * t, y)
            gap = ((zc - APEX) * jm.K30 - rr) * math.cos(T.HALF) - rb
            if gap < -0.002:
                bad += 1
            n += 1
            continue
        if k % 3:
            continue
        for a in range(0, 360, 45):
            cl.Perform(gp_Pnt((x + (rb - 0.003) * math.cos(math.radians(a))) * IN, (y + (rb - 0.003) * math.sin(math.radians(a))) * IN, (zt + 0.004) * IN), 1e-4)
            bad += cl.State() == TopAbs_IN
            n += 1
    return dict(points=n, faults=bad)


def limits():
    js = json.load(open("out/audit/joint_stiffness.json"))
    sw = js["sweep"]
    drift = {k: sw[f"corners {k} lb/in"][0] for k in (1000000, 300000, 100000, 50000, 20000)}
    unload = cj.loads()["bushing"]["unload_90_lb"]
    k_spring = json.load(open("out/cell/joint_study.json"))["chosen"]["k_lbin"]
    tb = {k: round(cj.tilt_mm(k + 1 / (1 / k_spring + 1 / cj.K_BOLT), unload), 3) for k in (30000, 50000, 100000)}
    return dict(A=dict(pull_lb=150, good_in=0.0005, pass_in=0.0015, pass_k=100000, drift_at_pass_mm=drift[100000], drift_stiff_mm=drift[1000000], expected_in=round(150 / js["by_hand"]["corner_lb_in"], 4)),
                B=dict(weight_lb=WT, pass_in=0.0010, pass_k=round(WT / 2 / 0.0010), good_in=0.0005, tilt_mm=tb, expected_in=round(WT / (2 * cj.K_PUSH + k_spring), 4)))


def picture(t, blk, plate):
    import drawings_small as ds
    fig = plt.figure(figsize=(17, 11))
    ds.title_block(fig, "TEST A: corner clamp test block", "6061, last 3.4 in of the 1-3/4 square bar", 1, "sheet 14", date="2026-12-17")
    wp = cq.Workplane("XY").add(blk.val())
    ds.view(fig, [0.04, 0.50, 0.44, 0.40], wp, (0, 0, 1), (0, 1, 0), "TOP",
            {jm.STUD_TAP: f"stud hole {H - jm.STUD_FLOOR:.2f} deep, 1/4-20 thread insert in the bottom 0.50", jm.APEX_D: "bottom of each cup"}, ignore=(0.201,))
    ds.view(fig, [0.52, 0.50, 0.44, 0.40], wp, (0, 0, -1), (0, 1, 0), "UNDERSIDE", {0.201: "#7 drill 0.42 deep, tap 1/4-20"}, ignore=(round(jm.STUD_TAP, 3), round(jm.APEX_D, 3)))
    ds.view(fig, [0.04, 0.12, 0.44, 0.34], wp, (0, -1, 0), (0, 0, 1), "FRONT")
    ds.text(fig, 0.53, 0.42, [f"Cups: 60 deg cones, {H - APEX:.2f} deep to the apex, at {t:.2f} each side of the middle.", "Cut them with corner_test_cup_left.nc and corner_test_cup_right.nc.",
                              "Zero: middle of the TOP face, long side along X.", "", "Use the real clamp plate, stud, ratchet lever and two real pole plugs."])
    fig.savefig("out/drawings/sheet14_corner_test_block.png", dpi=110); plt.close(fig)


def setups(lim):
    """sheets 15 and 16: how the two tests are set up (sketches, not to scale)"""
    from matplotlib.patches import Circle, Polygon, Rectangle
    (fa, a), (fb, b) = plt.subplots(figsize=(11, 7)), plt.subplots(figsize=(11, 7))
    R_ = lambda ax, x, y, w, h, c, **k: ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="#1b2328", lw=1.2, **k))
    say = lambda ax, x, y, t, xy=None: ax.annotate(t, xy or (x, y), (x, y), fontsize=14, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#b91c1c", lw=1.2) if xy else None)
    R_(a, 0, 0, 50, 2, "#d6d3cd"); say(a, 25, 1, "bench")
    R_(a, 2, 2, 12, 1, "#d9b77e"); say(a, 27, 3.6, "scrap 18 mm birch,\nclamped to the bench", (14, 2.5))
    R_(a, 5, 3, 5.5, 2.6, "#c3c8cc"); say(a, 7.75, 4.2, "test block")
    for x in (6.2, 9.3):
        a.add_patch(Polygon([(x - .25, 4.9), (x + .25, 4.9), (x + .75, 6.1), (x + .75, 8.3), (x - .75, 8.3), (x - .75, 6.1)], fc="#aeb5ba", ec="#1b2328", lw=1.2))
    R_(a, 5.2, 6.7, 5.1, .5, "#caa14a"); say(a, 1.9, 8.6, "clamp plate\nand lever", (5.3, 7.0))
    a.plot([9.3, 9.3], [8.3, 12], color="#1b2328", lw=2.5); say(a, 27, 10.4, "eye bolt in the plug,\nchain up to the 2 x 4", (9.4, 9.8))
    R_(a, 7, 12, 42, 1.2, "#e3c48f"); say(a, 28, 12.6, "2 x 4 on edge")
    R_(a, 16.6, 2, 1.6, 10, "#b9a27a"); 
    a.annotate("", (9.3, 14.4), (17.4, 14.4), arrowprops=dict(arrowstyle="<->")); say(a, 13.3, 15.2, "8 in")
    a.annotate("", (17.4, 14.4), (47.5, 14.4), arrowprops=dict(arrowstyle="<->")); say(a, 32, 15.2, "40 in")
    a.annotate("", (47.5, 7.6), (47.5, 12), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#b91c1c")); say(a, 42.5, 6.6, "luggage scale: pull DOWN\n30 lb here = 150 lb on the plug")
    say(a, 26, 7, "post: the pivot", (18.2, 7))
    a.plot([3.2, 3.2, 5.3], [3, 11, 11], color="#b91c1c", lw=1.6); a.plot([5.3, 8.5], [11, 8.3], color="#b91c1c", lw=1.6); say(a, 0.6, 13.2, "indicator: foot on the BIRCH,\ntip on the pulled plug", (3.2, 11))
    a.set_xlim(-4, 51); a.set_ylim(-.5, 17); a.set_title("TEST A: corner clamp", fontsize=20, loc="left", fontweight="bold")
    R_(b, 0, 0, 2, 5, "#d6d3cd"); R_(b, 14, 0, 2, 5, "#d6d3cd"); say(b, 15, 2.5, "block"); say(b, 1, 2.5, "block")
    R_(b, 0, 5, 16, 1.6, "#d9b77e"); say(b, 2.6, 5.8, "18 mm birch")
    R_(b, 3.5, 8, 9, 1.2, "#c3c8cc"); say(b, 5.2, 8.6, "1/2 in plate")
    R_(b, 7.65, 2.7, .7, 6, "#8d969c"); R_(b, 7.2, 1.9, 1.6, .8, "#8d969c")
    for y, f in ((3.95, 1), (3.3, 0)):                                        # cupped faces toward each other: in series
        b.add_patch(Polygon([(6.9, y), (9.1, y), (8.6, y + .55), (7.4, y + .55)] if f else [(7.4, y), (8.6, y), (9.1, y + .55), (6.9, y + .55)], fc="#e8a33d", ec="#1b2328"))
    say(b, 8, .9, "bolt, 2 disc springs with their hollow\nsides facing, hardened washers", (8, 1.9))
    for x in (5, 11):
        R_(b, x - .3, 3.3, .6, 4.4, "#8d969c"); b.add_patch(Circle((x, 7.75), .3, fc="#fff", ec="#1b2328")); R_(b, x - 1, 2.6, 2, .7, "#39424a"); R_(b, x - .6, 5.4, 1.2, 1.3, "#caa14a"); 
    say(b, 1.0, 8.4, "push screw in a\nbrass insert,\nflange on top", (4.6, 6.4))
    b.annotate("", (8, 9.3), (8, 11.6), arrowprops=dict(arrowstyle="-|>", lw=3, color="#b91c1c")); say(b, 8, 12.2, f"{lim['B']['weight_lb']:.0f} lb: two full 5 gallon buckets on a board")
    b.plot([13.4, 13.4, 12.2], [6.6, 10.2, 9.3], color="#b91c1c", lw=1.6); say(b, 14.4, 11, "indicator: foot on the birch,\ntip on the strip", (13.4, 10.2))
    b.set_xlim(-1.5, 17.5); b.set_ylim(0, 13); b.set_title("TEST B: one collimation bolt", fontsize=20, loc="left", fontweight="bold")
    for ax in (a, b):
        ax.axis("off")
    for fig, f in ((fa, "sheet15_bench_test_a"), (fb, "sheet16_bench_test_b")):
        fig.tight_layout(); fig.savefig(f"out/drawings/{f}.png", dpi=110); plt.close(fig)


def flat_b():
    s = cq.Workplane("XY").rect(STRIP[0] * IN, STRIP[1] * IN).extrude(0.1 * IN).cut(cq.Workplane("XY").circle(0.136 * IN).extrude(0.1 * IN))
    X.write(s, 0.05, f"{OUT}/test_b_strip_half-inch-plate.dxf", ops=[], notes=["1 x D0.272: 5/16-24, tapped straight for this test", "1/2 plate offcut. Dimple or rest button under each push screw at 1.20 from the bolt"])
    w = cq.Workplane("XY").rect(10 * IN, 7 * IN).extrude(0.1 * IN)
    for x, d in ((0, 0.515), (BOLT_X, 0.375), (-BOLT_X, 0.375)):
        w = w.cut(cq.Workplane("XY").center(x * IN, 0).circle(d / 2 * IN).extrude(0.1 * IN))
    X.write(w, 0.05, f"{OUT}/test_b_board_18mm-birch.dxf", ops=[], notes=["D0.515: bronze bushing in epoxy", "2 x D0.375: brass inserts, flange on the side the strip is on (check your insert's own drill size)"])


def main():
    os.makedirs(OUT, exist_ok=True)
    t = cup_t()
    blk, plate, plugs = block_a(t), plate_up(t), [plug_up(-t), plug_up(t)]
    vol = lambda a, b: round(a.intersect(b).val().Volume() / IN ** 3, 5) if a.intersect(b).solids().vals() else 0.0
    gap = lambda a, b: round(a.val().distance(b.val()) / IN, 4)
    r = dict(block_in=[W, D, round(H, 3)], cup_at_in=round(t, 3), cup_wall_at_the_end_in=round(W / 2 - t - (H - APEX) * jm.K30, 3), metal_between_cups_in=round(2 * (t - (H - APEX) * jm.K30), 3),
             plate_on_plugs=dict(overlap_in3=[vol(plate, p) for p in plugs], gap_in=[gap(plate, p) for p in plugs]), block_on_plugs=dict(overlap_in3=[vol(blk, p) for p in plugs]),
             plate_above_block_in=gap(plate, blk), screw_to_cup_in=round(min(math.hypot(x - s * t, y) for x, y in SCREWS for s in (-1, 1)) - 0.125 - max(0, 0.42 + 0.06 - APEX) * jm.K30, 3))
    r["gcode"] = {os.path.basename(p): check_cut(p, t, blk) for p in gcode(t)}
    r["limits"] = limits()
    flat_b(); picture(t, blk, plate); setups(r["limits"])
    cq.exporters.export(blk, f"{OUT}/corner_test_block.step")
    bad = []
    if max(r["plate_on_plugs"]["overlap_in3"] + r["block_on_plugs"]["overlap_in3"]) > 1e-3: bad.append("parts overlap")
    if max(r["plate_on_plugs"]["gap_in"]) > 0.004: bad.append("the plate does not seat on both plugs")
    if min(r["cup_wall_at_the_end_in"], r["screw_to_cup_in"]) < 0.08 or r["plate_above_block_in"] < 0.05: bad.append("thin wall or plate on the block")
    if any(v["faults"] for v in r["gcode"].values()): bad.append("G-code")
    r["faults"] = bad
    json.dump(r, open(f"{OUT}/report.json", "w"), indent=1)
    print(json.dumps(r, indent=1)); print("FAULTS" if bad else "OK")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
