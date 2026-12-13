"""
Tool-reach check (2026-12-13; item 4 of the "does it function" plan). For every drawn fastener and knob in
out/dob16_alt45.step: is there room to get a tool or a hand on it?

  screw / bolt / stud : a driver must reach ONE end along the fastener's axis. Tried in order:
                          "driver"    a 5/16 in shaft 4 in long (screwdriver, T-handle, socket extension)
                          "short key" 1.2 in of clear length (the short leg of a hex key, a stubby driver)
                          "side"      nothing along the axis, but 0.6 in clear all round the head (open-end spanner)
                          "BLOCKED"   none of these
  knob / lever        : a hand needs 0.45 in clear all round it over its whole length -> "hand" or "BLOCKED"

The fastener's own neighbours along its axis (the parts it passes through) do not count as obstructions: only solids
that the tool or the hand would have to pass through do. What this cannot see: fasteners that are not drawn (most
wood screws and many bolts are holes only: docs/joints.md says which), the ORDER parts go on in, and poses other than
altitude 45 deg. Run after dob_model.py:   .venv/bin/python reach_check.py   -> out/audit/reach.json (~2 min)
"""
import json
import os
import re
import sys
import time

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder

import motion_sweep as ms

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
SCREW = re.compile(r"screw|bolt|stud$|studs$|_pin$|pins$|anchor")
KNOB = re.compile(r"knob|lever|handle|gib_clamps")
SKIP = re.compile(r"pivot_stud|collimation_bolts|spigot_bolt|motor_screw|case_|dowel|board_pin|gib_pin|cam_pin|park_pin|foot_studs|"
                  r"pivot_plate_screws|electronics_bolts|az_brake_bracket_screws")     # see SKIP_WHY
SKIP_WHY = ("not hand-tool fasteners or fitted once on the bench before the neighbours exist: pivot post (pressed), "
            "collimation bolts and push screws (their knobs are checked), socket spigot bolts and motor screws (sub-assemblies), "
            "dowels and pressed pins, the retracted parking plunger, feet and under-floor screws (rocker upside down on the bench)")
# reviewed by hand: (name pattern) -> why a BLOCKED / side-only result is acceptable
ACCEPT = {
    "az_cam_lever": "lies 0.45 in off the wall in drive: hooked outward with a finger (the way it moves), pushed back with the palm",
}
DRIVER = (0.156, 4.0)
SHORT = (0.156, 1.2)


def axis_of(sol):
    """Axis (point, unit dir) and half-length of a mostly cylindrical solid: the cylinder face with the largest area."""
    best = None
    for f in sol.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        a = f.Area()
        if best is None or a > best[0]:
            ax = ad.Cylinder().Axis()
            best = (a, cq.Vector(ax.Location().X(), ax.Location().Y(), ax.Location().Z()),
                    cq.Vector(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()), ad.Cylinder().Radius())
    if best is None:
        return None
    _, p, d, r = best
    ts = [(cq.Vector(*v.toTuple()) - p).dot(d) for v in sol.Vertices()]
    return p, d, min(ts), max(ts), r


def clear(shape, others, bbs, ignore):
    bb = shape.BoundingBox()
    hit = []
    for i, (name, sol) in enumerate(others):
        if i in ignore:
            continue
        b = bbs[i]
        if bb.xmin > b.xmax or b.xmin > bb.xmax or bb.ymin > b.ymax or b.ymin > bb.ymax or bb.zmin > b.zmax or b.zmin > bb.zmax:
            continue
        d = BRepExtrema_DistShapeShape(shape.wrapped, sol.wrapped)
        if d.IsDone() and d.Value() < 1e-4:
            hit.append(name)
    return sorted(set(hit))


def main():
    t0 = time.time()
    items = [(n, s) for n, _t, s in ms.load(ms.STEP)]
    bbs = [s.BoundingBox() for _, s in items]
    rows = []
    for i, (name, sol) in enumerate(items):
        is_knob = bool(KNOB.search(name))
        if not (is_knob or SCREW.search(name)) or SKIP.search(name):
            continue
        ax = axis_of(sol)
        if ax is None:
            continue
        p, d, t0_, t1_, r = ax
        # what the fastener itself touches or passes through is not an obstruction to reaching it
        mine = {i} | {j for j, (n2, s2) in enumerate(items) if j != i and not (
            bbs[i].xmin > bbs[j].xmax + 0.5 or bbs[j].xmin > bbs[i].xmax + 0.5 or bbs[i].ymin > bbs[j].ymax + 0.5 or bbs[j].ymin > bbs[i].ymax + 0.5
            or bbs[i].zmin > bbs[j].zmax + 0.5 or bbs[j].zmin > bbs[i].zmax + 0.5) and BRepExtrema_DistShapeShape(sol.wrapped, s2.wrapped).Value() < 0.5}
        c = sol.Center()
        row = dict(part=name, at_in=[round(c.x / IN, 1), round(c.y / IN, 1), round(c.z / IN, 1)])
        if is_knob and ("lever" in name or "handle" in name):
            # a lever: room for a hand round the grip = a 0.9 in sphere at the vertex farthest from the lever's centroid
            far = max(sol.Vertices(), key=lambda v: (cq.Vector(*v.toTuple()) - c).Length)
            hand = cq.Solid.makeSphere(0.9 * IN).moved(cq.Location(cq.Vector(*far.toTuple())))
            hits = [h for h in clear(hand, items, bbs, {i})]
            row.update(kind="lever", result="hand" if not hits else "tight", blocked_by=hits)
        elif is_knob:
            # the knob itself = the widest cylinder of the solid (the rest is its stud): 0.45 in clear all round it
            best = None
            for f in sol.Faces():
                ad = BRepAdaptor_Surface(f.wrapped)
                if ad.GetType() == GeomAbs_Cylinder and (best is None or ad.Cylinder().Radius() > best[0]):
                    tt = [(cq.Vector(*v.toTuple()) - p).dot(d) for v in f.Vertices()]
                    best = (ad.Cylinder().Radius(), min(tt), max(tt))
            rk, k0, k1 = best
            hand = cq.Solid.makeCylinder(rk + 0.45 * IN, k1 - k0, p + d * k0, d).cut(cq.Solid.makeCylinder(rk + 0.02 * IN, k1 - k0, p + d * k0, d))
            hits = clear(hand, items, bbs, {i})
            row.update(kind="knob", result="hand" if not hits else "tight", blocked_by=hits)
        else:
            res, by = "BLOCKED", {}
            for label, (tr, tl) in (("driver", DRIVER), ("short key", SHORT)):
                for end, sgn in ((t1_, 1), (t0_, -1)):
                    tool = cq.Solid.makeCylinder(tr * IN, tl * IN, p + d * (end + sgn * 0.02 * IN), d * sgn)
                    hits = clear(tool, items, bbs, mine if label == "short key" else {i})
                    hits = [h for h in hits if h != name] if label == "driver" else hits
                    if label == "driver":
                        hits = clear(tool, items, bbs, mine)
                    if not hits:
                        res = label
                        break
                    by[f"{label} {'+' if sgn > 0 else '-'}"] = hits
                if res != "BLOCKED":
                    break
            row.update(kind="screw", result=res, blocked_by=by if res == "BLOCKED" else {})
        rows.append(row)
    summary = {}
    for r_ in rows:
        key = (r_["part"], r_["result"])
        summary[key] = summary.get(key, 0) + 1
    bad = [r_ for r_ in rows if r_["result"] in ("BLOCKED", "tight") and not any(re.search(k, r_["part"]) for k in ACCEPT)]
    out = dict(step=os.path.basename(ms.STEP), pose="altitude 45 deg", checked=len(rows), skipped=SKIP_WHY, accepted=ACCEPT,
               summary=[dict(part=k[0], result=k[1], count=v) for k, v in sorted(summary.items())],
               findings=bad, seconds=round(time.time() - t0), ok=not bad)
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "reach.json"), "w"), indent=1)
    print(f"{len(rows)} fasteners and knobs checked in {out['seconds']} s")
    for k, v in sorted(summary.items()):
        print(f"  {k[1]:10s} x{v:<3d} {k[0]}")
    for r_ in bad:
        print(f"  FINDING {r_['part']} at {r_['at_in']}: {r_['result']} {r_['blocked_by']}")
    print("OK" if not bad else f"{len(bad)} finding(s)")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
