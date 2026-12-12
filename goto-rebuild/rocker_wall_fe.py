"""
Sideways stiffness of the rocker walls (2026-12-12 audit): no model covered it.

Gravity never loads the walls sideways on level ground (it lies in the plane the tube swings in), so this is not a
collimation or static pointing term. It sets how the tube shakes: side-to-side sway, and yaw of the tube on the
rocker (the azimuth drive turns the rocker; the tube follows through the four alt rollers, i.e. through the walls
bending sideways).

Kirchhoff plate (scikit-fem Morley) of one wall's real outline (rocker.derive numbers from out/params.json), 18 mm
birch, held in w along the floor edge and along the end boards (simply supported = conservative; "clamped" also
shown as a penalty on the bottom edge slope). Unit sideways load at each roller block.

ASSUMED: birch E 1.3e6 psi; the tube's yaw inertia (uniform 60 in long bar of the tube weight); rollers pass the
sideways load without slipping.

Run from goto-rebuild/:  .venv/bin/python rocker_wall_fe.py  -> out/rocker/wall_fe.json
"""
import json
import math

import numpy as np
import scipy.sparse.linalg as spl
from shapely.geometry import Point, Polygon, box
from skfem import Basis, BilinearForm, ElementTriMorley, asm
from skfem.helpers import dd, ddot, eye, trace

from cell_frame_fe import mesh

P = json.load(open("out/params.json"))
G = P["rocker"]
TUBE_LB = P["checks"]["tube_weight_lb"]
E, NU = 1.3e6, 0.1
ANG = P["params"]["alt_pad_angle"]


def outline():
    L, ha, hh = G["L"], G["h_alt"], G["h_horn"]
    w = box(-L / 2, 0, L / 2, hh).difference(Point(0, ha).buffer(G["arc_r"], 180))
    for s in (1, -1):
        yh, ye = s * G["y_horn"], s * (L / 2 + 0.2)
        w = w.difference(Polygon([(yh, hh + 0.001), (ye, G["end_h"]), (ye, hh + 1), (yh, hh + 1)]))
    return w


def run(t=0.709, clamp=False):
    m = mesh(outline(), 0.05)
    ib = Basis(m, ElementTriMorley())

    @BilinearForm
    def bilin(u, v, w):
        cc = lambda T: (1 - NU) * T + NU * eye(trace(T), 2)
        return E * t ** 3 / (12 * (1 - NU ** 2)) * ddot(cc(dd(u)), dd(v))

    K = asm(bilin, ib).tolil()
    x, y = m.p
    held = np.where((y < 1e-6) | ((np.abs(np.abs(x) - G["L"] / 2) < 1e-6) & (y <= G["end_h"] + 1e-6)))[0]
    for d in ib.nodal_dofs[0][held]:
        K[d, d] += 1e10
    if clamp:                                            # normal-slope dofs on the bottom edge facets
        fx = m.p[:, m.facets].mean(axis=1)
        for f in np.where(fx[1] < 1e-6)[0]:
            d = ib.facet_dofs[0][f]
            K[d, d] += 1e10
    lu = spl.splu(K.tocsc())
    pts = [(s * G["r_notch"] * math.sin(math.radians(ANG)), G["h_alt"] - G["r_notch"] * math.cos(math.radians(ANG))) for s in (1, -1)]
    Pm = ib.probes(np.array(pts).T).tocsr()
    C = np.array([Pm @ lu.solve(np.asarray(Pm[j].todense()).ravel()) for j in range(2)])
    k_same = 1 / (C[0, 0] + C[0, 1])                     # both blocks pushed the same way (sway), per block
    k_opp = 1 / (C[0, 0] - C[0, 1])                      # pushed opposite ways (yaw), per block
    z = abs(pts[0][0])
    sway = math.sqrt(4 * k_same * 386.1 / TUBE_LB) / (2 * math.pi)
    inertia = TUBE_LB / 386.1 * 60.0 ** 2 / 12
    yaw = math.sqrt(4 * k_opp * z ** 2 / inertia) / (2 * math.pi)
    return dict(t_in=t, clamped_floor_edge=clamp, block_height_in=round(pts[0][1], 2), k_sway_lbin=round(k_same), k_yaw_lbin=round(k_opp),
                sway_hz=round(sway, 1), yaw_hz=round(yaw, 1))


if __name__ == "__main__":
    res = []
    for name, kw in (("18 mm wall, floor edge hinged", {}), ("18 mm wall, floor edge clamped", dict(clamp=True)),
                     ("36 mm wall, hinged", dict(t=1.418))):
        r = run(**kw)
        r["name"] = name
        res.append(r)
        print(f"{name:<34} per block: sway {r['k_sway_lbin']} lb/in, yaw {r['k_yaw_lbin']} lb/in -> sway ~{r['sway_hz']} Hz, yaw ~{r['yaw_hz']} Hz"
              f"  (block {r['block_height_in']} in above the floor)")
    json.dump(dict(inputs=dict(E=E, tube_lb=TUBE_LB), cases=res), open("out/rocker/wall_fe.json", "w"), indent=1)
