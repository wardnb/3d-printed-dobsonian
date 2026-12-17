"""
Corner clamp (truss_joints.corner, 2026-12-17): fit of the plate on the plugs, strength by hand, and the shop files.
  .venv/bin/python corner_clamp.py   -> out/corner_clamp/*.dxf, *.step, report.json
RIGID / not covered: the block on the birch ring (glue + screws), the plug's bond in the pole (the clamp force runs plug to block and never
crosses it), the stiffness of the preloaded cone. Friction 0.20 and hand force 15 lb ASSUMED. Bench-test one corner before cutting three.
"""
import json
import math
import os
import cadquery as cq
import dxf_ops as X
import truss_joints as T

IN = T.IN
OUT = os.path.join("out", "corner_clamp")
os.makedirs(OUT, exist_ok=True)
vol = lambda a, b: round(a.intersect(b).val().Volume() / IN ** 3, 5) if a.intersect(b).solids().vals() else 0.0
gap = lambda a, b: round(a.val().distance(b.val()) / IN, 3)
rep = dict(corners={})
for b in (90, 210, 330):
    c, r = T.corner(b), T.corner(b, released=True)
    pl = [T.pole_parts(*T.node_points((b - 60 * s) % 360, s))[:2] for s in (-1, 1)]
    rep["corners"][b] = dict(overlap_plate_plug=[vol(c["fork"], p[0]) for p in pl], seat_gap_in=[gap(c["fork"], p[0]) for p in pl],
                             overlap_block_plug=[vol(c["block"], p[0]) for p in pl], plate_to_pole_in=[gap(c["fork"], p[1]) for p in pl],
                             released_plate_to_plug_in=[gap(r["fork"], p[0]) for p in pl],
                             lever_to_pole_in=[min(gap(c["lever"], p[0]), gap(c["lever"], p[1])) for p in pl],
                             solids=dict(block=c["block"].solids().size(), fork=c["fork"].solids().size()))
    cq.exporters.export(c["block"], os.path.join(OUT, f"corner_block_{b}.step"))
# plate flattened, underside (chamfer side) up
c, (rd, td), (bx, bz) = T.corner(90), T.rad_tan(90), T.base_xz(90)
bb = c["fork"].val().BoundingBox()
flat = c["fork"].translate((-bx * IN, -(bb.ymin + bb.ymax) / 2, -bz * IN)).rotate((0, 0, 0), (1, 0, 0), 90)
X.write(flat, 0.0, os.path.join(OUT, "corner_clamp_plate_x3_three-eighths-6061.dxf"), ops=[],
        notes=["UNDERSIDE UP: 45 deg x %.2f chamfer along both plug slots (it seats on the plugs' rounded lips)" % T.FORK_CHAMFER, "Centre slot 0.28 wide: 1/4-20 stud"])
plug = T.pole_parts(*T.node_points(30, 1))[0]
cq.exporters.export(plug, os.path.join(OUT, "pole_plug_x6.step"))
# strength
for s in (-1, 1):
    A, B = T.node_points((90 - 60 * s) % 360, s)
    d = cq.Vector(*[a - q for a, q in zip(A, B)]).normalized()
    q = T.along(B, d, T.LIP_SPHERE[0])
    span = abs((q[0] - bx) * td[0] + (q[2] - bz) * td[2])
lean = math.degrees(math.acos(d.y))
torque = 15 * 2.5
P = torque / (0.20 * 0.25)
t = T.CORNER["fork_t"]
Z = (2.0 - 0.28) * t ** 2 / 6
w = P / 2 / (math.pi * 0.65 * 0.6) / math.cos(math.radians(45))              # lb per inch of chamfer, ~60 % of a half circle bearing... per side
p_h = math.sqrt(w * 5.5e6 / (math.pi * T.LIP_SPHERE[1]))
rep["strength"] = dict(lever_torque_in_lb=torque, stud_pull_lb=round(P), per_pole_lb=round(P / 2), pole_lean_deg=round(lean, 1),
                       stud_stress_ksi=round(P / 0.0318 / 1000, 1), plate_span_stud_to_plug_in=round(span, 2),
                       plate_bending_ksi=round(P / 2 * (span - 0.25) / Z / 1000, 1), lip_contact_ksi=round(p_h / 1000, 1),
                       note="6061-T6 yield 40 ksi bending; contact is fine below ~64 ksi. Largest uplift on one corner 46 lb at 1 g (truss_fe)")


def plate_fe_run(t, per_pole):
    """Bending FE of the plate (6061): held under the lever's washer (r 0.31), the pull spread evenly along the inner half circle of both plug slots."""
    import numpy as np
    import scipy.sparse.linalg as sl
    from shapely.geometry import LineString, Point, box
    import plate_fe
    plate_fe.E, plate_fe.NU = 10.0e6, 0.33
    r, n = T.FORK_SLOT_R, T.CORNER["fork_slide"]
    poly = box(-span - 0.95, -1.1, span + 0.95, 0.9).union(box(-0.34, 0.5, 0.34, 1.15)).difference(LineString([(0, 0), (0, n)]).buffer(0.14))
    for s in (-1, 1):
        poly = poly.difference(Point(s * span, 0).buffer(r)).difference(box(s * span - r, 0, s * span + r, 3)).difference(box(*sorted((s * (span + 0.35), s * (span + 1.55)))[:1], 0.2, sorted((s * (span + 0.35), s * (span + 1.55)))[1], 3))
    pl = plate_fe.Plate(poly.simplify(0.004), t, 0.002)
    xy, ib = pl.m.p.T, pl.ib
    F = np.zeros(ib.N)
    for s in (-1, 1):
        arc = [(s * span + (r + 0.02) * math.cos(a), (r + 0.02) * math.sin(a)) for a in np.linspace(-math.pi + 0.05, -0.05, 41)]
        F += np.asarray(pl.probe(arc).sum(axis=0)).ravel() * per_pole / len(arc)
    held = ib.nodal_dofs[0, np.flatnonzero(np.hypot(xy[:, 0], xy[:, 1]) < 0.31)]
    free = np.setdiff1d(np.arange(ib.N), held)
    u = np.zeros(ib.N)
    u[free] = sl.spsolve(pl.K[free][:, free].tocsc(), F[free])
    h, k = ib.interpolate(u).hess, plate_fe.E * t ** 3 / 12 / (1 - 0.33 ** 2)
    mx, my, mxy = k * (h[0, 0] + 0.33 * h[1, 1]), k * (h[1, 1] + 0.33 * h[0, 0]), k * 0.67 * h[0, 1]
    vm = np.sort((6 / t ** 2 * np.sqrt(mx ** 2 + my ** 2 - mx * my + 3 * mxy ** 2)).ravel())
    return dict(t_in=t, stress_99pct_ksi=round(float(vm[int(0.99 * len(vm))]) / 1000, 1), peak_ksi=round(float(vm[-1]) / 1000, 1),
                lift_at_the_tips_in=round(float(np.abs(u[ib.nodal_dofs[0]]).max()), 4))


rep["plate_fe"] = [plate_fe_run(t_, P / 2) for t_ in (0.25, 0.375)]
rep["carbon_cut_in"] = [round(math.dist(*T.node_points(30, s)) + T.TUBE_PAST_APEX - T.SH_END, 2) for s in (1, -1)]
rep["ok"] = all(max(k["overlap_plate_plug"] + k["overlap_block_plug"]) < 1e-3 and max(k["seat_gap_in"]) < 0.004 and min(k["released_plate_to_plug_in"]) > 0.015
                for k in rep["corners"].values())
json.dump(rep, open(os.path.join(OUT, "report.json"), "w"), indent=1)
print(json.dumps(rep, indent=1))
