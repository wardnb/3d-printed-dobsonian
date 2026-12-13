"""
Bending of the focuser board (2026-12-12 audit): cage_fe.py carries the board as a RIGID body on its three
push-pull points, so its own bending was in no model.

Kirchhoff plate (scikit-fem Morley) of upper_cage's board (BOARD_Y x BOARD_Z x board_t, 6061) with the drawtube hole,
pinned in w at the three push-pull points. Gravity is always in the board's plane, so the only out-of-plane load is
the moment of the focuser + eyepiece + corrector (focuser_lb at focuser_arm from the board, as in cage_fe.py) hanging
off it: about the z axis at the zenith, about the tube axis at the horizon. It goes in as forces at the four base
screws (pattern ASSUMED: FTF2015 base not measured); the stiffening by the focuser's own base is ignored
(conservative). Result: the board's slope under the focuser x the focal plane's distance outboard of the board
(2.65", as in cage_fe.py) = focal-plane shift, horizon -> zenith.

Run from goto-rebuild/:  .venv/bin/python focuser_board_fe.py  -> out/upper_cage/focuser_board_fe.json
"""
import json
import os

import numpy as np
import scipy.sparse.linalg as spl
from shapely.geometry import Point, box
from skfem import Basis, BilinearForm, ElementTriMorley, asm
from skfem.helpers import dd, ddot, eye, trace

import upper_cage as uc
from cell_frame_fe import mesh

E, NU, IN = 10e6, 0.33, 25.4
import json as _json
FOCUSER_LB, ARM = 6.0, 3.5                          # as cage_fe.py
FP_OUT = _json.load(open("out/params.json"))["params"]["L_secondary_to_focus"] - (uc.R_IN + uc.TB)   # focal plane above the board (was a fixed 2.65)
BOLT_SQ = uc.I["ft_bolt_circle"] / 2 ** 0.5          # focuser base screw square: 2.75 in, Starlight BA20FL (2026-12-13; was 3.0 ASSUMED)
PP = [(y, z) for y, z in uc.PP]


def run(t=uc.TB, pts=PP, bolt_sq=BOLT_SQ, strip=None):
    """strip = (w, h): a bar of width w, height h bonded along both long edges (u direction), as equivalent thickness."""
    poly = box(-uc.BOARD_Y / 2, -uc.BOARD_Z / 2, uc.BOARD_Y / 2, uc.BOARD_Z / 2).difference(
        Point(0, 0).buffer(uc.I["ft_clear_dia"] / 2, 48))
    m = mesh(poly, 0.01)
    ib = Basis(m, ElementTriMorley())

    def tf(x, z):
        return np.full_like(x, t)

    @BilinearForm
    def bilin(u, v, w):
        d = E * tf(w.x[0], w.x[1]) ** 3 / (12 * (1 - NU ** 2))
        cc = lambda T: (1 - NU) * T + NU * eye(trace(T), 2)
        return d * ddot(cc(dd(u)), dd(v))

    K = asm(bilin, ib).tocsc()
    P = lambda q: ib.probes(np.array(q, float).T).tocsr()
    S = P(pts)
    lu = spl.splu((K + 1e9 * (S.T @ S)).tocsc())
    h = bolt_sq / 2
    bolts = [(h, h), (h, -h), (-h, h), (-h, -h)]
    Pb = P(bolts)
    M = FOCUSER_LB * ARM
    out = {}
    for name, axis in (("zenith", 0), ("horizon", 1)):      # moment gradient along u (tube axis) or v (z)
        f = np.array([M / (4 * h) * np.sign(b[axis]) for b in bolts])
        u = lu.solve(Pb.T @ f)
        w = Pb @ u
        A = np.c_[np.ones(4), np.array(bolts)]
        c = np.linalg.lstsq(A, w, rcond=None)[0]
        out[name] = c[1:]                                    # slope (du, dv) of the base plane
    shift = (out["horizon"] - out["zenith"]) * FP_OUT * IN
    return dict(t_in=t, slope_zenith_urad=[round(float(v) * 1e6) for v in out["zenith"]],
                slope_horizon_urad=[round(float(v) * 1e6) for v in out["horizon"]],
                focal_plane_mm=round(float(np.linalg.norm(shift)), 4))


if __name__ == "__main__":
    res = []
    four = PP[:3] + [(3.0, -uc.RAIL_Z)]
    three = PP[:3]
    SOLID = uc.BOARD_MOUNT == "solid"
    for name, kw in ((("as drawn: 1/4 in bolted at 4 points", dict(pts=four)) if SOLID else ("as drawn: 1/4 in, 3 points", {})),
                     ("1/4 in, 3 push-pull points (old)", dict(pts=three)), ("3/8 in, 3 points", dict(t=0.375, pts=three)), ("1/2 in, 3 points", dict(t=0.5, pts=three)),
                     ("1/4 in, base screws on a 3.5 in square", dict(bolt_sq=3.5, pts=three)),
                     ("1/4 in, a 4th point at the empty corner", dict(pts=four)),
                     ("3/8 in, 4 points", dict(t=0.375, pts=four))):
        r = run(**kw)
        r["name"] = name
        res.append(r)
        print(f"{name:<42} zenith {r['slope_zenith_urad']} horizon {r['slope_horizon_urad']} urad -> {r['focal_plane_mm']} mm")
    json.dump(dict(inputs=dict(focuser_lb=FOCUSER_LB, arm_in=ARM, focal_plane_out_in=FP_OUT, bolt_sq_in=BOLT_SQ,
                               board=(uc.BOARD_Y, uc.BOARD_Z), points=PP), cases=res),
              open(os.path.join("out", "upper_cage", "focuser_board_fe.json"), "w"), indent=1)
