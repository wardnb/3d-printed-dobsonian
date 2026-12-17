"""Mirror box (mirror_box.py) as glued panels (shell_fe.py) with the poles, cage, mirror and cell: focal-plane drift horizon -> zenith and
the truss's stiffness on the box. The 2026-12-17 comparison with the DobStuff box (0.23-0.25 mm) is in git, commit 6b6971a.
RIGID: cage, mirror + cell, pole ends, corner blocks, glue lines, the Ds (the side panel is held at the D's fasteners). Left out: cleats,
the skirt's belly-side strip. ASSUMED: birch E 1.3 Msi / G 0.11 Msi, cell bolts spread over a 1.4 in patch. -> out/mirror_box/fe.json
Run from goto-rebuild/ after dob_model.py."""
import json
import math
import os
import sys

import numpy as np

import mcage_fe as M
import truss_fe as tf
from shell_fe import Shell, lines
from cage_fe import RIGID

E_PLY, G_PLY, AL = 1.3e6, 0.11e6, (10.0e6, 3.8e6)
import mirror_box as mb
_L, _m = mb.levels(M.F["y_mirror"]), mb.M
B = dict(x=_m["xo"] - _m["ply"] / 2, zf=_m["z_front"] - _m["wall"] / 2, zb=_m["z_back"] + _m["wall"] / 2, y_bot=_L["bot"], step_z=_m["step_z"],
         y_board=_L["board_top"] - _m["ply"] / 2, y_top=_L["top"] - _m["ply"] / 2, open_top=_m["open_r"], open_board=_m["board_open"] / 2,
         t_side=_m["ply"], t_wall=_m["wall"], t_board=_m["ply"], t_ring=_m["ply"], ring_al=False, y_node=_L["top"] + 0.75)
D_PTS = [(y, z) for y, z, _d, _k in M.P["rocker"]["bearing_holes"]]
CELL = [(6.5, a) for a in (90, 210, 330)]


def bolt_lines(b):
    """grid lines through the cell bolts and the edges of both openings (without them the answer wandered 0.02-0.06 mm with the grid)"""
    xy = [M.pol(r, a) for r, a in CELL]
    o = [s * r for s in (1, -1) for r in (b["open_top"], b["open_board"])]
    return [p[0] for p in xy] + o, [p[1] for p in xy] + o


def build(h=0.28, walls=True, d_pts=D_PTS, old=False, **kw):
    b = dict(B, **kw)
    fr = Shell()
    m0 = []
    # truss + cage exactly as mcage_fe
    tk = dict(od=1.24, wall=0.0575, E=13.3e6, G=1.0e6, pole_dens=0.057)
    props, A = tf.tube_props(tk["od"], tk["wall"], tk["E"], tk["G"])
    cage = fr.node(0, tf.Y_SEC, 0); eyep = fr.node(tf.X_FOC, tf.Y_SEC, 0); fr.beam(cage, eyep, RIGID)
    m0 += [(cage, tf.CAGE_LB), (eyep, tf.EYEPIECE_LB)]
    stub = {int(k): tuple(v) for k, v in M.F["stub_xz"].items()}
    sock = {a: fr.node(x, b["y_node"], z) for a, (x, z) in stub.items()}
    for t in (30, 150, 270):
        tx, tz = M.pol(M.PP["truss_top_radius"], t)
        apex = fr.node(tx, tf.Y_APEX, tz); fr.beam(cage, apex, RIGID)
        for c in (t - 60, t + 60):
            p0, p1 = np.array(fr.nodes[sock[c % 360]]), np.array(fr.nodes[apex])
            prev = sock[c % 360]
            for s in (.25, .5, .75, 1):
                nd = apex if s == 1 else fr.node(*(p0 + (p1 - p0) * s))
                fr.beam(prev, nd, props); m0.append((nd, tk["pole_dens"] * A * np.linalg.norm(p1 - p0) / 4)); prev = nd
    mir, cell = fr.node(0, M.MIR_CG, 0), fr.node(0, M.CELL_Y, 0); fr.beam(mir, cell, RIGID)
    m0 += [(mir, M.PP["mirror_lb"]), (cell, M.PP["cell_lb"])]
    # panels
    X, ZF, ZB = b["x"], b["zf"], b["zb"]
    fx, fz = bolt_lines(b)
    gx, gz = lines(-X, X, h, *fx), lines(ZB, ZF, h, b["step_z"], *fz)
    shield = lambda p, q: not old or math.hypot(p, q) < 12.4               # old boards: corners off (outline ASSUMED, as in dob_model)
    gy = lines(b["y_bot"], b["y_top"], h, b["y_board"])
    P_ = (E_PLY, G_PLY)
    lb = {}
    lb["sides"] = sum(fr.panel((s * X, 0, 0), (0, 1, 0), (0, 0, 1), gy, gz, b["t_side"], *P_, keep=lambda p, q: p > b["y_board"] or q > b["step_z"]) for s in (1, -1))
    if walls:
        lb["walls"] = sum(fr.panel((0, 0, z), (1, 0, 0), (0, 1, 0), gx, gy, b["t_wall"], *P_, keep=lambda p, q, z=z: z > 0 or q > b["y_board"]) for z in (ZF, ZB))
    lb["board"] = fr.panel((0, b["y_board"], 0), (1, 0, 0), (0, 0, 1), gx, gz, b["t_board"], *P_, keep=lambda p, q: math.hypot(p, q) > b["open_board"] and shield(p, q))
    rp = AL if b["ring_al"] else P_
    gz2 = gz if old else gz + [ZF + 1.0]                                             # the ring oversails the front wall a little
    lb["ring"] = fr.panel((0, b["y_top"], 0), (1, 0, 0), (0, 0, 1), gx, gz2, b["t_ring"], *rp, dens=0.0975 if b["ring_al"] else 0.0243,
                          keep=lambda p, q: math.hypot(p, q) > b["open_top"] and shield(p, q))
    used = {i for n, _ in fr.q for i in n}
    K = [(p, i) for p, i in fr.key.items() if i in used]
    if old:
        near = lambda y, x, z, r: [i for p, i in K if abs(p[1] - y) < 1e-3 and math.hypot(p[0] - x, p[2] - z) < r]
        st, spc = M.tube(M.PP["mcage_tube_od"], M.PP["mcage_tube_wall"]), M.tube(M.PP["mcage_spacer_od"], 0.058)
        for pts, pr, top in (([(a, *xz) for a, xz in stub.items()], st, True), ([(a, *M.pol(9.95, a)) for a in M.PP["mcage_spacer_angles"]], spc, False)):
            for a, x, z in pts:
                n0, n1 = fr.node(x, b["y_board"], z), fr.node(x, b["y_top"], z)
                fr.beam(n0, n1, pr)
                for nd, y in ((n0, b["y_board"]), (n1, b["y_top"])):
                    q = near(y, x, z, 0.95); assert q, (a, y)
                    for i in q:
                        if i != nd and fr.nodes[i] != fr.nodes[nd]:
                            fr.beam(nd, i, RIGID)
                if top:
                    fr.beam(n1, sock[a], pr)
                m0.append((n1, 0.0975 * pr["A"] * (b["y_top"] - b["y_board"])))
    # joint blocks: rigid on a 3.4 x 1.8 footprint
    for a, (x, z) in ({} if old else stub).items():
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        n = [i for p, i in K if abs(p[1] - b["y_top"]) < 1e-3 and abs((p[0] - x) * c + (p[2] - z) * s) < 0.95 and abs(-(p[0] - x) * s + (p[2] - z) * c) < 1.75]
        assert len(n) >= 3, (a, len(n))
        for i in n:
            fr.beam(sock[a], i, RIGID)
    for r, a in CELL:
        x, z = M.pol(r, a)
        n = [i for p, i in K if abs(p[1] - b["y_board"]) < 1e-3 and math.hypot(p[0] - x, p[2] - z) < 0.75]
        assert n
        for i in n:
            fr.beam(cell, i, RIGID)
    for sgn in (1, -1):
        for y, z in d_pts:
            n = [i for p, i in K if abs(p[0] - sgn * X) < 1e-3 and math.hypot(p[1] - y, p[2] - z) < 0.65]
            assert n, (y, z)
            for i in n:
                fr.fix(i, (0, 1, 2))
    lb["total"] = sum(lb.values())
    return fr, m0 + fr.masses, dict(cage=cage, sec=cage, eyep=eyep, mir=mir), lb


def metric(fr, masses, ids):
    res = [M.error_at(fr, masses, ids, a)[0] for a in (0, 30, 45, 60, 90)]
    fr.loads = {}
    fr.load(ids["cage"], (1, 0, 0, 0, 0, 0)); kx = 1 / fr.solve()[ids["cage"], 0]
    fr.loads = {}
    fr.load(ids["cage"], (0, 0, 1, 0, 0, 0)); kz = 1 / fr.solve()[ids["cage"], 2]
    return dict(drift_mm=round(1.0 * float(np.linalg.norm(res[0] - res[-1])) * 25.4, 4), after45_mm=round(1.0 * float(max(np.linalg.norm(e - res[2]) for e in res)) * 25.4, 4),
                cage_side_lbin=round(kx), cage_updown_lbin=round(kz))


if __name__ == "__main__":
    os.makedirs("out/mirror_box", exist_ok=True)
    out = {}
    for name, kw in (("as drawn", {}), ("mesh 0.35", dict(h=0.35)), ("mesh 0.22", dict(h=0.22)), ("12 mm walls", dict(t_wall=0.472)), ("birch 25 % softer", dict(soft=0.75))):
        k = kw.pop("soft", 1.0)
        E_PLY, G_PLY = 1.3e6 * k, 0.11e6 * k
        fr, ms, ids, lb = build(**kw)
        out[name] = dict(metric(fr, ms, ids), panel_lb=round(lb["total"], 1))
        print(f"{name:20s}", out[name], flush=True)
    json.dump(out, open("out/mirror_box/fe.json", "w"), indent=1)
