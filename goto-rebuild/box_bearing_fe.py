"""D bearing on the mirror box's side panel: the in-plane and sideways models of bearing_fe.py / bearing_lateral_fe.py on the panel of
mirror_box.py (above the mirror board; the step, dado and cable hole left out). Same RIGID / ASSUMED lists as those scripts. -> out/mirror_box/bearing.json"""
import json

import bearing_fe as B
import mirror_box as mb
from shapely.geometry import box
_L = mb.levels(B.F["y_mirror"])
B.Y_PANEL_TOP, B.Y_PANEL_BOT = _L["ring_bot"], _L["board_top"]
B.panel_poly = lambda zr: box(B.Y_PANEL_BOT + B.OFF, zr[0], B.Y_PANEL_TOP + B.OFF, zr[1])
Z = (mb.M["z_back"] + mb.M["wall"], mb.M["z_front"] - mb.M["wall"])
F = [(B._D if k == "dowel" else B._B)(y, z) for y, z, _d, k in B.P["rocker"]["bearing_holes"]]
import bearing_lateral_fe as L
res = {}
for label, fs in (("as drawn", F),):
    for j in ("clamped", "slipped"):
        m = B.Model(joint=j, fasteners=fs, panel=Z)
        r = B.sweep(m); U = m.solve([(yz, 3 * f, s) for yz, f, s in B.pad_loads(15)])
        res[f"{label}, {j}"] = dict(windup15=round(r[0]["drive_pinion_as_per_inlb"], 4), windup45=round(r[2]["drive_pinion_as_per_inlb"], 4), shock3g_lb=round(max(x[3] for x in m.spring_forces(U))))
        print(label, j, res[f"{label}, {j}"], flush=True)
    b = [(f["y"], f["z"]) for f in fs if f["kind"] == "bolt"]
    for st in (0.0, L.K_STRUT):
        _, rows = L.report(f"{label}, strut {st:.0f}", edges="hinged", bolts=b, zr=Z, strut=st)
        res[f"{label}, sideways, strut {st:.0f}"] = rows
json.dump(res, open("out/mirror_box/bearing.json", "w"), indent=1)
