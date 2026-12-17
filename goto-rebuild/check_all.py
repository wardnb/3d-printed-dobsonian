"""
Run the whole build check from a clean start: every script in order, then every result against its limit (check_limits.py).
  .venv/bin/python check_all.py            run everything (about 40 min), then judge
  .venv/bin/python check_all.py judge      judge the results already in out/
Logs: out/check/logs/<script>.log (git-ignored). Verdict: docs/check_report.md + exit code.
Scripts of the OLD mirror box (mcage_fe, bearing_fe, bearing_lateral_fe, cell_case) and the wire-spider studies are left out on purpose.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, "out", "check", "logs")
STEPS = [  # one tuple = may run side by side
    ("dob_model",), ("truss_joints",), ("dob_model",),                      # truss_joints reads params.json, dob_model draws with it: twice settles both
    ("truss_joints",),
    ("joint_machining", "corner_clamp", "export_cage", "export_holder", "export_rocker", "export_cell", "mirror_box"),
    ("drawings", "soft_parts", "balance"), ("roller_study", "finder_box_fe"), ("balance_study",),
    ("truss_fe", "cage_fe", "cage_truss_fe", "cell_frame_fe", "cell_joint_study", "holder_joint_study", "focuser_board_fe"),
    ("box_shell_fe", "rocker_wall_fe", "rocker_base_fe", "ground_ring_fe"), ("box_bearing_fe", "joint_stiffness"), ("error_budget", "test_pieces"),
    ("tolerance_study",), ("cut_plan",), ("build_cut_plan_page", "machining_review"), ("build_plan", "shop_guides"), ("build_shop_guide",),
    ("build_site", "build_site_joints"), ("assembly_audit --pairs", "reach_check"), ("motion_sweep",),
]


def run():
    os.makedirs(LOGS, exist_ok=True)
    res = {}
    for group in STEPS:
        ps = []
        for s in group:
            a = s.split()
            f = open(os.path.join(LOGS, a[0] + ".log"), "w")
            ps.append((a[0], time.time(), subprocess.Popen([sys.executable, a[0] + ".py", *a[1:]], cwd=HERE, stdout=f, stderr=subprocess.STDOUT)))
        for n, t, p in ps:
            res[n] = dict(exit=p.wait(), s=round(time.time() - t))
            print(f"{n:22s} exit {res[n]['exit']}  {res[n]['s']} s", flush=True)
            json.dump(res, open(os.path.join(HERE, "out", "check", "runs.json"), "w"), indent=1)


if __name__ == "__main__":
    if "judge" not in sys.argv:
        run()
    import check_limits
    sys.exit(check_limits.judge())
