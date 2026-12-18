"""
Whole-scope collimation drift with every assumption varied at once (2026-12-17).  .venv/bin/python error_budget.py -> out/audit/error_budget.json
Each term: (nominal, low, high) in mm at the focal plane, horizon to zenith, read from the models' own reports; low/high = the assumption behind it
at its good and bad end (triangular). 20,000 scopes. Terms add as arrows whose directions nobody knows, so two sums are given: straight (all one way,
the worst) and random direction. After collimating at 45 deg the models give 0.70 of the swing, NOT half.
NOT in here, no model: play in the focuser's drawtube, the corrector's and eyepiece's fit, glue joints in the cage rails, heat, wind.
"""
import json
import math

import numpy as np

N = 20000
LIMIT = 0.5
R = lambda f: json.load(open(f"out/{f}.json"))


def terms():
    js, bx, cj, hj = R("audit/joint_stiffness"), R("mirror_box/fe"), R("cell/joint_study"), R("secondary_holder/joint_study")
    cf, cell, fb = R("cell/frame_fe"), R("cell/fit_report"), R("upper_cage/focuser_board_fe")
    sw = sorted(s["spring_mm"] for s in cj["k_push_sweep"])            # stiff end, as drawn, bad end (glue line gone, soft thread and tip)
    h = next(o for o in hj["options"] if o["contact"].startswith("1/4 ball") and o["stack"].startswith("3 x"))
    fr = cf["cases"][0]["bushing"]["total_mm"]
    e = cell["mirror_shift_horizon_mm"]
    return {
        "cage, poles, corner clamps, pair blocks": (js["with_joints_mm"][0], js["rigid_mm"][0], js["sweep"]["corners 50000 lb/in"][0], "corner joint 50,000 lb/in (test A settles it)"),
        "cell frame and load posts": (fr, fr * 0.85, fr * 1.25, "bars slip a little on the plate"),
        "play of the collimation bolts in their bushings": (0.025, 0.0, 0.05, "bushings set in epoxy round the bolts"),
        "secondary's three push screws": (h["tilt_mm"], h["tilt_mm_k_screw_2e5"], h["tilt_mm"] * 1.7, "screws 30,000 lb/in"),
        "mirror box": (bx["as drawn"]["drift_mm"], bx["mesh 0.22"]["drift_mm"], bx["birch 25 % softer"]["drift_mm"], "birch 25 % softer"),
        "mirror on its two edge posts": (e, e * 0.8, e * 1.5, "posts bedded on paint or dirt"),
        "primary's push screws on their steel plates": (cj["chosen"]["tilt_mm"], sw[0], sw[-1], "plate's glue line gone, soft thread and tip"),
        "focuser board": (fb["cases"][0]["focal_plane_mm"], fb["cases"][0]["focal_plane_mm"] * 0.8, fb["cases"][0]["focal_plane_mm"] * 1.5, "heavier eyepiece"),
    }


def main():
    T = terms()
    js = R("audit/joint_stiffness")
    f45 = js["with_joints_mm"][1] / js["with_joints_mm"][0]
    rng = np.random.default_rng(45)
    v = np.array([rng.triangular(min(lo, nom), nom, max(hi, nom), N) for nom, lo, hi, _ in T.values()])
    a = rng.uniform(0, 2 * math.pi, v.shape)
    rand = np.hypot((v * np.cos(a)).sum(0), (v * np.sin(a)).sum(0))
    st = v.sum(0)
    q = lambda x: dict(p50=round(float(np.percentile(x, 50)), 3), p95=round(float(np.percentile(x, 95)), 3), worst=round(float(x.max()), 3))
    out = dict(terms={k: dict(nominal_mm=round(t[0], 4), low_mm=round(t[1], 4), high_mm=round(t[2], 4), bad_end_is=t[3]) for k, t in T.items()},
               nominal_straight_mm=round(sum(t[0] for t in T.values()), 3), all_bad_straight_mm=round(sum(t[2] for t in T.values()), 3),
               straight_mm=q(st), random_direction_mm=q(rand), factor_after_45=round(f45, 2), straight_after_45_mm=q(st * f45), random_after_45_mm=q(rand * f45),
               share_over_limit_pct=dict(straight=round(float((st > LIMIT).mean() * 100), 1), straight_after_45=round(float((st * f45 > LIMIT).mean() * 100), 1), random=round(float((rand > LIMIT).mean() * 100), 2)),
               biggest_spread=sorted(((k, round(t[2] - t[1], 3)) for k, t in T.items()), key=lambda x: -x[1]))
    out["all_bad_after_45_mm"] = round(out["all_bad_straight_mm"] * f45, 3)
    json.dump(out, open("out/audit/error_budget.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
