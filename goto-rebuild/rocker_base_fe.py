"""
Stiffening the rocker walls where they meet the floor (2026-12-15, Nick: "What can we do to stiffen"). rocker_wall_fe.py
holds the wall's bottom edge hinged or clamped to a RIGID floor; here the floor bends too, and the things that could tie
the two together are compared.

Both walls lean the same way in sway and in yaw, so the floor bends in an S and half of it is enough: two Kirchhoff
plates (Morley), one wall and half the floor (w = 0 on the centre line). The walls and end boards are deep beams in their own
planes, so the floor is held in w along all its edges. The bottom joint itself counts as a hinge (glue + screws from
below, no moment: conservative). Added parts:
  cleat  = square strip in the inside corner: ties wall and floor slopes together over its height, point by point
  gusset = 18 mm plate standing across the corner inside: rigid in its plane, ties a vertical line on the wall to a line on the floor
  rib    = 18 mm plate up the wall's outside face, not tied to the floor: holds a vertical line straight
RIGID: cleats, gussets and ribs, every glue line, az rollers and ground ring. ASSUMED: birch E 1.3e6 both ways, nu 0.1.
Units of the result: lb/in per roller block, as rocker_wall_fe.py. Run from goto-rebuild/ after dob_model.py:
  .venv/bin/python rocker_base_fe.py  -> out/rocker/base_fe.json
"""
import json
import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from shapely.geometry import box

import rocker_wall_fe as W
from plate_fe import Plate

G, T = W.G, W.G["ply"]
D_IN = G["wall_in"]                       # floor half width, inside
Y_IN = G["depth"] / 2
K = 2.0e5                                 # tie spring per point


def hold(pl, sel):
    d = pl.ib.nodal_dofs[0][np.where(sel)[0]]
    pl.K = (pl.K + sp.coo_matrix((np.full(len(d), 1e9), (d, d)), shape=pl.K.shape)).tocsr()


def run(cleat=None, gussets=(), ribs=(), t=T):
    w = Plate(W.outline(), t, 0.08)                              # x = y along the rocker, y = height
    x, y = w.m.p
    hold(w, (y < 1e-6) | ((np.abs(np.abs(x) - G["L"] / 2) < 1e-6) & (y <= G["end_h"] + 1e-6)))
    f = Plate(box(-Y_IN, 0, Y_IN, D_IN), T, 0.15)                # x = y along the rocker, y = distance in from the wall
    x, y = f.m.p
    hold(f, (y < 1e-6) | (y > D_IN - 1e-6) | (np.abs(np.abs(x) - Y_IN) < 1e-6))
    nw, nf, ng = w.K.shape[0], f.K.shape[0], len(gussets) + len(ribs)
    KK = sp.block_diag([w.K, f.K, sp.eye(max(ng, 1)) * 1e-6]).tocsr()
    rows = []

    def row(pw=None, pf=None, th=None, a=0.0):
        r = [w.probe([pw]) if pw else sp.csr_matrix((1, nw)), f.probe([pf]) if pf else sp.csr_matrix((1, nf)),
             sp.csr_matrix(([a], ([0], [th])), shape=(1, max(ng, 1))) if th is not None else sp.csr_matrix((1, max(ng, 1)))]
        rows.append(sp.hstack(r))
    if cleat:
        spans = cleat["spans"]
        for y0, y1 in spans:
            for yy in np.arange(y0 + 0.2, y1, 0.5):
                for c in (cleat["h"] / 2, cleat["h"]):            # outward lean of the wall = the floor lifting by the same angle
                    r = sp.hstack([w.probe([(yy, c)]), -f.probe([(yy, c)]), sp.csr_matrix((1, max(ng, 1)))])
                    rows.append(r)
    for i, g in enumerate(gussets):
        for c in np.linspace(0.6, g["h"], 10):
            row(pw=(g["y"], c), th=i, a=-c)
        for c in np.linspace(0.6, g["d"], 10):
            row(pf=(g["y"], c), th=i, a=-c)
    for i, g in enumerate(ribs):
        for c in np.linspace(0.4, g["h"], 12):
            row(pw=(g["y"], c), th=len(gussets) + i, a=-c)
    if rows:
        B = sp.vstack(rows).tocsr()
        KK = KK + K * B.T @ B
    lu = spl.splu(KK.tocsc())
    a = math.radians(W.ANG)
    pts = [(s * G["r_notch"] * math.sin(a), G["h_alt"] - G["r_notch"] * math.cos(a) - 0.02) for s in (1, -1)]
    Pm = sp.hstack([w.probe(pts), sp.csr_matrix((2, nf + max(ng, 1)))]).tocsr()
    C = np.array([Pm @ lu.solve(np.asarray(Pm[j].todense()).ravel()) for j in range(2)])
    return 2 / C.sum(), 2 / (C[0, 0] + C[1, 1] - C[0, 1] - C[1, 0])


if __name__ == "__main__":
    full = [(-Y_IN, Y_IN)]
    g = lambda y, h, d: [dict(y=s * y, h=h, d=d) for s in (1, -1)]
    cases = [("no stiffeners (until 2026-12-15)", {}), ("cleat 0.75 in, full length", dict(cleat=dict(h=0.75, spans=full))),
             ("outside ribs at the roller blocks, 6.5 tall", dict(ribs=g(7.7, 6.5, 0))),
             ("2 gussets/wall at y 6.2, 3 x 3 (DRAWN since 2026-12-17)", dict(gussets=g(6.2, 3.0, 3.0))),
             ("4 x 4 gussets at y 6.2 (until 2026-12-17)", dict(gussets=g(6.2, 4.0, 4.0))),
             ("2 gussets/wall at y 11.5, 4 x 4", dict(gussets=g(11.5, 4.0, 4.0))),
             ("cleat + outside ribs", dict(cleat=dict(h=0.75, spans=full), ribs=g(7.7, 6.5, 0))),
             ("cleat + gussets at 6.2", dict(cleat=dict(h=0.75, spans=full), gussets=g(6.2, 4.0, 4.0))),
             ("gussets at 6.2 + ribs", dict(gussets=g(6.2, 4.0, 4.0), ribs=g(7.7, 6.5, 0))),
             ("wall doubled, hinged", dict(t=2 * T)), ("wall doubled + cleat", dict(t=2 * T, cleat=dict(h=0.75, spans=full)))]
    out = []
    for name, kw in cases:
        ks, ky = run(**kw)
        r = dict(name=name, k_sway=round(ks), k_yaw=round(ky))
        out.append(r)
        print(f"{name:46s} sway {ks:6.0f}  yaw {ky:6.0f} lb/in per block")
    json.dump(dict(cases=out), open("out/rocker/base_fe.json", "w"), indent=1)
