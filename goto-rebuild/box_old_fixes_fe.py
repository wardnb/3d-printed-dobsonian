"""Cheapest fixes for the DobStuff box, in the same panel model as box_shell_fe.py (2026-12-17) -> out/box_concept/old_fixes.json
Added layers are taken as perfectly glued (RIGID glue) over the whole board; the model keeps the board's mid-plane where it was."""
import json
import box_shell_fe as S

import math
base = dict(y_bot=-16.6945, y_top=-4.6045, zf=11.6, zb=-10.5, y_node=-2.25, walls=False, old=True,
            d_pts=[(y, z) for y, z, _d, k in S.M.P["rocker"]["bearing_holes"]])
# bonded 1/4 in 6061 under 18 mm birch, as one layer of birch of equal bending stiffness
E1, t1, E2, t2 = 1.3, .709, 10.0, .25
yb = (E1 * t1 * t1 / 2 + E2 * t2 * (t1 + t2 / 2)) / (E1 * t1 + E2 * t2)
EI = E1 * (t1 ** 3 / 12 + t1 * (yb - t1 / 2) ** 2) + E2 * (t2 ** 3 / 12 + t2 * (t1 + t2 / 2 - yb) ** 2)
t_al = (12 * EI / E1) ** (1 / 3)
out = {}
for name, kw in (("as it is", {}), ("board + 12 mm birch layer", dict(t_board=.709 + .472)), ("board + 18 mm birch layer", dict(t_board=1.418)),
                 ("board + 1/4 aluminium plate", dict(t_board=t_al)), ("18 mm layer on the board AND the top ring", dict(t_board=1.418, t_ring=1.418))):
    r = []
    for h in (0.9, 0.7, 0.6):
        fr, ms, ids, lb = S.build(h=h, **{**base, **kw})
        r.append(dict(S.metric(fr, ms, ids), board_lb=round(lb["board"], 1)))
    out[name] = r
    print(f"{name:44s} drift", [q["drift_mm"] for q in r], "after 45", [q["after45_mm"] for q in r], "up/down lb/in", r[-1]["cage_updown_lbin"], "board lb", r[-1]["board_lb"])
json.dump(out, open("out/box_concept/old_fixes.json", "w"), indent=1)
