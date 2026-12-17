"""
The joints at both ends of the poles (2026-12-17): until now every model took them as rigid and nothing said how soft they may be.
  .venv/bin/python joint_stiffness.py   -> out/audit/joint_stiffness.json   (after dob_model.py, corner_clamp.py)
1. How soft may they be? cage_truss_fe with springs at the corners and under the pair blocks, swept until the drift moves.
2. How stiff should they be? By hand, from the softest thing in each load path.
3. Do the pair blocks stay shut? Their pull and moment at every altitude against one knob.
ASSUMED: cone angles differ enough that only a 0.1 in band carries; birch squeezed through its thickness E 1.0e5 psi; knob torque 8 in-lb
(K 0.2); surfaces meet with 0.0005 in of unevenness. RIGID: the 6061 blocks, the plug's bond, the box (box_shell_fe.py).
"""
import json
import math

import numpy as np

import cage_fe as cf
import cage_truss_fe as ct
import truss_joints as T

ALTS = (0, 15, 30, 45, 60, 75, 90)


def drift(**kw):
    fr, ms, ids = ct.build(**kw)
    e = np.array([cf.collimation_error(fr, ms, ids, a)["err_in"] for a in (0, 45, 90)]) * 25.4
    return round(float(np.linalg.norm(e[0] - e[2])), 4), round(float(max(np.linalg.norm(x - e[1]) for x in e)), 4)


def pair_loads(pair_k):
    """worst pull off the ring, side force and moments (about the radial and the tangential axis) at the pair blocks, 1 g"""
    fr, ms, ids = ct.build(pair_k=pair_k)
    rows = []
    for alt in ALTS:
        cf.collimation_error(fr, ms, ids, alt)
        u = fr.solve()
        for e, a in zip(fr.pair, cf.uc.APEX):
            i, j, pr, _ = fr.elems[e]
            xi, xj = np.array(fr.nodes[i]), np.array(fr.nodes[j])
            L = np.linalg.norm(xj - xi); ex = (xj - xi) / L
            ez = np.cross(ex, [1, 0, 0]); ez /= np.linalg.norm(ez)
            R = np.vstack([ex, np.cross(ez, ex), ez]); Tm = np.kron(np.eye(4), R)
            f = Tm.T @ (fr.k_local(L, *(pr[k] for k in ("E", "G", "A", "Iy", "Iz", "J"))) @ (Tm @ np.r_[u[i], u[j]]))
            F, M = -f[:3], -f[3:6]                                    # what the ring gets from the block
            rd, td = (np.array(q) for q in T.rad_tan(a))
            # the beam hangs from the ring at the block's middle; + pull = block away from the ring (down)
            rows.append(dict(alt=alt, block=a, pull_lb=round(float(-F[1]), 1), side_lb=round(float(np.hypot(F @ rd, F @ td)), 1), tip_about_tangent=round(float(M @ td), 1), tip_about_radius=round(float(M @ rd), 1),
                             twist=round(float(M[1]), 1)))
    return rows


def main():
    out = dict(sweep={})
    base = drift()
    out["rigid_mm"] = base
    for k in (5e6, 1e6, 3e5, 1e5, 5e4, 2e4):
        out["sweep"][f"corners {k:.0f} lb/in"] = drift(base_k=k)
    for k, kr in ((1e6, 1e6), (3e5, 3e5), (1e5, 1e5), (1e5, 3e4), (5e4, 1e4)):
        out["sweep"][f"pair blocks {k:.0f} lb/in, {kr:.0f} in-lb/rad"] = drift(pair_k=(k, kr))
    # by hand
    E_AL, P_LEVER = 10.0e6, json.load(open("out/corner_clamp/report.json"))["strength"]["per_pole_lb"]
    r = 0.5
    cone = 2 * math.pi * r * (E_AL / (2 * (1 - 0.33 ** 2)) / 3) * math.sin(T.HALF) ** 2     # line band, about E*/3 per inch, resolved along the axis
    rough = P_LEVER / 0.0005                                                                # unevenness closes over 0.0005 in
    ply = 1.0e5 * 3.6 * 2.0 * 0.9 / 0.709
    corner = 1 / (1 / cone + 1 / rough + 2 / ply)                                           # both poles press on one block
    knob = 8 / (0.2 * 0.25)
    k_pair = knob / 0.0005
    kr_pair = k_pair * 1.6 ** 2 / 12                                                        # the soft direction: 1.6 in wide, about the tangent
    out["by_hand"] = dict(cone_band=round(cone), clamp_unevenness=round(rough), birch_under_the_block=round(ply), corner_lb_in=round(corner), knob_pull_lb=round(knob), pair_lb_in=round(k_pair), pair_in_lb_per_rad=round(kr_pair))
    out["with_joints_mm"] = drift(base_k=corner, pair_k=(k_pair, kr_pair))
    out["joints_half_as_stiff_mm"] = drift(base_k=corner / 2, pair_k=(k_pair / 2, kr_pair / 2))
    rows = pair_loads((k_pair, kr_pair))
    # shut: the knob's pull minus the load, pushed off centre by the moment, stays inside the block's edge (stud 0.45 inboard of the middle)
    worst = []
    for q in rows:
        n = knob - max(q["pull_lb"], 0)
        er = (knob * T.PAIR_STUD_R + 0) / n                                                # the stud's own offset
        e_r, e_t = abs(q["tip_about_tangent"]) / n + abs(er), abs(q["tip_about_radius"]) / n
        worst.append((round(e_r, 2), round(e_t, 2), q))
    out["pair_resultant_off_centre_in"] = dict(radial=max(w[0] for w in worst), radial_edge=T.PAIR_R / 2, tangential=max(w[1] for w in worst), tangential_edge=T.PAIR_T / 2)
    out["pair_worst"] = dict(pull=max(rows, key=lambda q: q["pull_lb"]), side=max(rows, key=lambda q: q["side_lb"]), tip=max(rows, key=lambda q: abs(q["tip_about_tangent"])), turn=max(rows, key=lambda q: abs(q["tip_about_radius"])), twist=max(rows, key=lambda q: abs(q["twist"])))
    out["ok"] = bool(out["pair_resultant_off_centre_in"]["radial"] < T.PAIR_R / 2 and out["pair_resultant_off_centre_in"]["tangential"] < T.PAIR_T / 2)
    json.dump(out, open("out/audit/joint_stiffness.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
