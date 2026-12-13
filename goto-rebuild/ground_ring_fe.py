"""
Ground ring under the azimuth rollers (2026-12-12 audit): no model covered the rocker/ground board stiffness.

Since 2026-12-12 the ring is two glued 18 mm layers (the second in three segments between the arms): first case below.
The 18 mm birch ring (ring_od x ring_id) rests on the three arms/feet at 90/210/330 deg; the rocker rides on four
R10 rollers at r 12.75, 45 deg + k 90 deg, which travel round the ring as the scope turns in azimuth. Between feet
the ring is a 120 deg curved beam. This script: beam model of the ring (cage_fe.Frame, 2 deg elements, bending +
torsion), fixed at the feet; the rocker is a rigid body on four contact points (floor flex ignored); for each azimuth
solve the four roller loads and the rocker's plane. Result: how far the azimuth axis leans as the scope turns
(a pointing error that repeats every 30 deg of azimuth, and a tracking drift), and the ring's sag.

ASSUMED: rocker weight; birch E 1.3e6 psi, G 0.11e6 psi; the ring's twist at the feet either free or held by the arm
(both shown). The 1/8" aluminium track on top is included as bonded/screwed (transformed section) or not at all.

Run from goto-rebuild/:  .venv/bin/python ground_ring_fe.py  -> out/rocker/ground_ring_fe.json
"""
import json
import math

import numpy as np

from cage_fe import Frame, rect_props

P = json.load(open("out/params.json"))
G = P["rocker"]
TUBE_LB = P["checks"]["tube_weight_lb"]
ROCKER_LB = 30.0                                  # walls, floor, drives, electronics  ASSUMED
W = TUBE_LB + ROCKER_LB
E_PLY, G_PLY, E_AL = 1.3e6, 0.11e6, 10e6
R_O, R_I = G["ring_od"] / 2, G["ring_id"] / 2
R_C, R_ROLL = (R_O + R_I) / 2, G["az_pad_r"]
FEET = G["ground_angles"]
STEP = 2


def ring_props(t=0.709, layers=1, track=False, width=None):
    b = width or (R_O - R_I)
    h = t * layers
    A, I_b, I_h, J = rect_props(b, h)
    if track:                                      # 1/8 x 1.0 6061 on top, transformed to ply
        n = E_AL / E_PLY
        a1, a2 = b * h, n * 1.0 * 0.125
        y1, y2 = h / 2, h + 0.0625
        yb = (a1 * y1 + a2 * y2) / (a1 + a2)
        I_h = b * h ** 3 / 12 + a1 * (y1 - yb) ** 2 + n * 1.0 * 0.125 ** 3 / 12 + a2 * (y2 - yb) ** 2
    return dict(E=E_PLY, G=G_PLY, A=A, Iy=I_b, Iz=I_h, J=J)


# as drawn since 2026-12-12: two glued layers. The lower layer's segments butt the arm sides 1.75" (6.7-8.8 deg) from each
# foot; the upper thirds butt each other at mid-span, 60 deg from the feet. Each butt joint is modelled as ONE 2 deg element
# (0.46") of single-layer section, i.e. the joint carries nothing: pessimistic for a tight glued joint on the compression side.
JOINTS = ((6, 8), (58, 60))


def flexibility(props, twist_fixed, feet=FEET, joints=()):
    """Compliance (in/lb) of the ring at every 2 deg station for a unit downward load on the roller circle.
    joints = ((d0, d1), ...): elements whose middle is d0-d1 deg from the nearest foot get one-layer properties."""
    angs = list(range(0, 360, STEP))
    cols = {}
    def build():
        fr = Frame()
        nd = [fr.node(R_C * math.cos(math.radians(a)), R_C * math.sin(math.radians(a)), 0) for a in angs]
        one = ring_props()
        for i in range(len(nd)):
            d = min(abs((angs[i] + STEP / 2 - f + 180) % 360 - 180) for f in feet)
            pr = one if any(d0 < d < d1 for d0, d1 in joints) else props
            fr.beam(nd[i], nd[(i + 1) % len(nd)], pr, ref=np.array([0, 0, 1.0]))
        for a in feet:
            fr.fix(nd[angs.index(a)], (0, 1, 2, 3, 4, 5) if twist_fixed else (0, 1, 2))
        return fr, nd
    fr, nd = build()
    # assemble once by solving with unit loads one at a time (dense, 1080 dof: fast enough)
    C = np.zeros((len(angs), len(angs)))
    e = R_C - R_ROLL                               # roller inboard of the ring centreline: load + torque
    for j, a in enumerate(angs):
        fr.loads = {}
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        # downward force at the roller; moment = r x F with r = -e * radial, F = -z
        fr.load(nd[j], [0, 0, -1.0, e * sa, -e * ca, 0])
        u = fr.solve()
        # deflection at each roller point = node z + rotation contribution
        for i, b in enumerate(angs):
            cb, sb = math.cos(math.radians(b)), math.sin(math.radians(b))
            C[i, j] = -(u[nd[i], 2] + (u[nd[i], 3] * (-e * sb) - u[nd[i], 4] * (-e * cb)))
    return angs, C


def sweep(props, twist_fixed, feet=FEET, joints=()):
    angs, C = flexibility(props, twist_fixed, feet, joints)
    out = []
    for phi in range(0, 120, STEP):
        idx = [angs.index((phi + a) % 360 // STEP * STEP) for a in G["az_roller_angles"]]
        pts = np.array([[R_ROLL * math.cos(math.radians(angs[i])), R_ROLL * math.sin(math.radians(angs[i]))] for i in idx])
        Cs = C[np.ix_(idx, idx)] + 1e-7 * np.eye(4)             # + roller/track contact
        A = np.c_[np.ones(4), pts]
        p = np.linalg.solve(A.T @ np.linalg.solve(Cs, A), [W, 0, 0])
        f = np.linalg.solve(Cs, A @ p)
        out.append((phi, p[0], p[1], p[2], f.min(), f.max()))
    o = np.array(out)
    tilt = np.hypot(o[:, 2], o[:, 3])
    # the lean is a vector: its swing as the scope turns is what a pointing model cannot remove with a fixed tilt
    swing = max(np.hypot(o[i, 2] - o[j, 2], o[i, 3] - o[j, 3]) for i in range(len(o)) for j in range(len(o)))
    return dict(lean_max_arcmin=round(float(tilt.max()) * 3437.75, 2), lean_swing_arcmin=round(float(swing) * 3437.75, 2),
                sag_min_in=round(float(o[:, 1].min()), 4), sag_max_in=round(float(o[:, 1].max()), 4),
                roller_load_min_lb=round(float(o[:, 4].min()), 1), roller_load_max_lb=round(float(o[:, 5].max()), 1))


if __name__ == "__main__":
    res = []
    cases = [("AS DRAWN: two glued layers, butt joints carrying nothing", ring_props(layers=2), True, FEET, JOINTS),
             ("  the same, joints perfect (continuous 36 mm)", ring_props(layers=2), True, FEET, ()),
             ("  the same, twist free at the feet", ring_props(layers=2), False, FEET, JOINTS),
             ("one 18 mm layer (before 2026-12-12), twist free at the feet", ring_props(), False, FEET, ()),
             ("one layer, twist held by the arms", ring_props(), True, FEET, ()),
             ("one layer + track bonded and screwed (composite)", ring_props(track=True), True, FEET, ()),
             ("three layers (54 mm), glued", ring_props(layers=3), True, FEET, ()),
             ("18 mm ring on a full 18 mm disc under it (= 36 mm, full width ~ 2x)", ring_props(layers=2, width=7.0), True, FEET, ())]
    print(f"rocker + tube on the rollers: {W:.0f} lb ({ROCKER_LB:.0f} lb rocker ASSUMED)\n")
    print(f"{'case':<68}{'lean max':>9}{'swing':>8}{'sag in':>16}{'roller lb':>14}")
    for name, pr, tw, feet, jn in cases:
        r = sweep(pr, tw, feet, jn)
        r["name"] = name
        res.append(r)
        print(f"{name:<68}{r['lean_max_arcmin']:>8}'{r['lean_swing_arcmin']:>7}'{r['sag_min_in']:>8}-{r['sag_max_in']:<7}{r['roller_load_min_lb']:>6}-{r['roller_load_max_lb']}")
    json.dump(dict(inputs=dict(W_lb=W, rocker_lb=ROCKER_LB, E_ply=E_PLY, G_ply=G_PLY, feet=FEET), cases=res),
              open("out/rocker/ground_ring_fe.json", "w"), indent=1)
