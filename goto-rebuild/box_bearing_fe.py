"""D bearing on the new box's full side panel (concept, 2026-12-17): the in-plane and sideways models of bearing_fe.py / bearing_lateral_fe.py
with the panel z -9.5..+10.2, y -16.3..-3.7, no struts, no wings. Same RIGID / ASSUMED lists as those scripts. -> out/box_concept/bearing.json"""
import json

import bearing_fe as B
from shapely.geometry import box
B.Y_PANEL_TOP, B.Y_PANEL_BOT = -3.709, -16.34
B.panel_poly = lambda zr: box(B.Y_PANEL_BOT + B.OFF, zr[0], B.Y_PANEL_TOP + B.OFF, zr[1])
Z = (-9.3, 10.0)
F = [B._D(B.onrim(5.8), 5.8), B._D(B.onrim(-5.8), -5.8), B._B(B.onrim(8.0), 8.0), B._B(B.onrim(-8.0), -8.0), B._B(B.onrim(3.2), 3.2), B._B(B.onrim(-3.2), -3.2),
     B._B(-6.2, 0.9), B._B(-6.2, -0.9)]
import bearing_lateral_fe as L
res = {}
for label, fs in (("2 dowels + 6 bolts", F), ("2 dowels + 4 bolts", F[:4] + F[6:]), ("2 dowels + 4 rim bolts", F[:6])):
    for j in ("clamped", "slipped"):
        m = B.Model(joint=j, fasteners=fs, panel=Z)
        r = B.sweep(m); U = m.solve([(yz, 3 * f, s) for yz, f, s in B.pad_loads(15)])
        res[f"{label}, {j}"] = dict(windup15=round(r[0]["drive_pinion_as_per_inlb"], 4), windup45=round(r[2]["drive_pinion_as_per_inlb"], 4), shock3g_lb=round(max(x[3] for x in m.spring_forces(U))))
        print(label, j, res[f"{label}, {j}"], flush=True)
    b = [(f["y"], f["z"]) for f in fs if f["kind"] == "bolt"]
    for st in (0.0, L.K_STRUT):
        _, rows = L.report(f"{label}, strut {st:.0f}", edges="hinged", bolts=b, zr=Z, strut=st)
        res[f"{label}, sideways, strut {st:.0f}"] = rows
json.dump(res, open("out/box_concept/bearing.json", "w"), indent=1)
