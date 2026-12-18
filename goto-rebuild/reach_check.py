"""
Reach check (2026-12-13, rewritten the same day to close the gaps the first version listed). Three questions, asked of
out/dob16_alt45.step:

 1. DRAWN FASTENERS. Can a driver get onto each drawn screw, bolt and stud AT THE STAGE IT GOES IN? Only the parts of
    that stage and of the stages already in place (build_order.py) count as obstructions.
 2. HOLES WITH NO FASTENER DRAWN. Every fastener-size hole and slot in every solid (dia 0.08-0.42 in) is found from the
    geometry; coaxial holes in neighbouring parts are joined into one fastener line. A line with a drawn part in it
    is covered by 1. An empty line gets the same driver test from each open end, and a head (1.6 d x 1 d) is stood on
    the end the driver reaches: the head must not foul any part of the finished scope, and motion_sweep.py then sweeps
    every such head with the tube and the rocker. Holes that are not for fasteners are named in NOT_FASTENER.
 3. FIELD CONTROLS. Every knob and lever used at night must have 0.45 in of finger room on the FINISHED scope at every
    altitude from alt_min to 90 deg (was: 45 deg only).

Tools tried along the fastener axis, from either end:  "driver" = 4 in long,  "short key" = 1.2 in.  Shaft radius =
0.156 in for a drawn screw, 0.8 x hole radius for an empty hole (a hex key or a bit that fits down a counterbore).

Still outside this check: fasteners with neither a solid nor a hole in the model (docs/joints.md "Not drawn" rows:
glued-and-screwed wood joints, pulley set screws), nuts on the far end of an empty through hole, and the order of
work INSIDE one stage. Run after dob_model.py, before motion_sweep.py:
  .venv/bin/python reach_check.py        -> out/audit/reach.json (heads for the sweep included); exit 1 on a finding
"""
import json
import math
import os
import re
import sys
import time

import cadquery as cq
import rocker
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Cylinder

import build_order as bo
import motion_sweep as ms

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
SCREW = re.compile(r"screw|bolt|stud$|studs$|_pin$|pins$|anchor")
KNOB = re.compile(r"knob|lever|handle|push_screws")
# drawn parts that match SCREW but are not put in with a driver
SKIP = re.compile(r"pivot_stud|collimation_bolts|case_|dowel|cam_pin|park_pin|foot_studs")
SKIP_WHY = ("pressed or hand-fitted, no driver: pivot post, dowels and pins, the parking plunger, foot studs (turned by the foot); "
            "collimation bolts are snugged once by their heads under the mirror board with the box on its side")
HOLE_D = (0.08, 0.42)
# empty holes that are not waiting for a fastener: (part pattern, diameter or None) -> why
NOT_FASTENER = [
    ("pair_blocks", 0.25, "vent over each pole bore's floor, and the dowel's hole"),
    ("secondary_(carrier|body)$", 0.127, "dowel holes (carrier to body): pressed, no driver"),
    ("alt_bearing", 0.375, "3/8 dowels pressed into the D, running in drill bushings in the box side"),
    ("cage_ring_lower$", 0.25, "pair-block dowel holes"),
    ("corner_forks", 0.28, "the clamp plate's sliding slot: the clamp stud (drawn, tested on its own) stands at its end"),
]
# fasteners the design puts in from OUTBOARD where either end would do (docs/joints.md): the swept head must be on that side
FROM_OUTSIDE = [r"alt_roller_blocks \+ rocker_wall"]
# reviewed by hand: (part pattern, result) -> why it is acceptable
ACCEPT = [
    dict(part="arm_plate", dia=0.201, result="head fouls", blockers=["alt_base_plate", "alt_motor_flange", "az_motor_flange", "alt_arm_plate_A", "az_arm_plate_A",
                                                                         "alt_arm_plate_B", "az_arm_plate_B"],
         why="standoff screws are #10-32 FLAT HEADS countersunk flush in both plates' outer faces: plate A runs 0.1 in off the base plate and the "
             "motor flange lies over the +3.10 standoff on plate B. They go in before the motor and before the arm is hung on its pivot"),
    dict(part="cage_ring_lower", dia=0.257, result="head fouls", blockers=["pair_blocks"],
         why="270 deg diagonals: two 1/4-20 FLAT HEADS countersunk flush in the ring's underside, because the 270 deg pair block seats over them"),
    dict(part="cage_finder_cradle", result="head fouls", blockers=["pair_blocks"],
         why="cradle block screws are #10 FLAT HEADS countersunk flush in the rings' outer faces; under the lower ring the 150 deg pair block seats over them"),
    dict(part="cell_edge_posts", dia=0.136, result="head fouls", blockers=["primary_mirror"],
         why="#8-32 FLAT HEADS 0.02 under the Delrin face, put in on the bench before the mirror goes on the cell"),
    dict(part="cell_triangles", dia=0.201, result="head fouls", blockers=["primary_mirror", "cell_ribs"],
         why="pad screws are #10-32 FLAT HEADS countersunk flush in the triangle's underside (the arm bar is 0.12 in under it), put in on the bench"),
    dict(part="boxfinder_adjuster", dia=0.136, result="BLOCKED",
         why="the bought finder shoe is drawn as a solid block fused to the tilt plate: its two #8-32 are reached down the open dovetail channel "
             "with the finder slid out (shoe size and hole spacing ASSUMED)"),
]
CABLE = re.compile(r"cable_")
GLASS = re.compile(r"mirror$")
DRIVER, SHORT = 4.0, 1.2
FINGER = 0.45


def V(p):
    return cq.Vector(p.X(), p.Y(), p.Z())


def bb_near(a, b, d=0.0):
    return not (a.xmin > b.xmax + d or b.xmin > a.xmax + d or a.ymin > b.ymax + d or b.ymin > a.ymax + d or a.zmin > b.zmax + d or b.zmin > a.zmax + d)


def hits(shape, items, bbs, idx):
    """Names of the solids in idx that `shape` touches or enters."""
    bb, out = shape.BoundingBox(), set()
    for i in idx:
        if bb_near(bb, bbs[i]):
            d = BRepExtrema_DistShapeShape(shape.wrapped, items[i][1].wrapped)
            if d.IsDone() and d.Value() < 1e-4:
                out.add(items[i][0])
    return sorted(out)


def cyl_faces(sol, rmin, rmax):
    for f in sol.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        r = ad.Cylinder().Radius()
        if rmin <= r <= rmax:
            ax = ad.Cylinder().Axis()
            yield f, V(ax.Location()), V(ax.Direction()), r


def axis_of(sol):
    """Axis (point, unit dir), extent along it and radius of a mostly cylindrical solid: its largest cylinder face."""
    best = None
    for f, p, d, r in cyl_faces(sol, 0, 1e9):
        if best is None or f.Area() > best[0]:
            best = (f.Area(), p, d, r)
    if best is None:
        return None
    _, p, d, r = best
    ts = [(cq.Vector(*v.toTuple()) - p).dot(d) for v in sol.Vertices()]
    return p, d, min(ts), max(ts), r


def find_holes(sol):
    """Round holes and slots of fastener size in one solid -> [(point on axis, dir, t0, t1, radius, 'hole'|'slot')]."""
    groups = {}
    for f, p, d, r in cyl_faces(sol, HOLE_D[0] / 2 * IN, HOLE_D[1] / 2 * IN):
        if d.x < -1e-6 or (abs(d.x) < 1e-6 and (d.y < -1e-6 or (abs(d.y) < 1e-6 and d.z < 0))):
            d = d * -1
        ts = [cq.Vector(*v.toTuple()).dot(d) for v in f.Vertices()]
        t0, t1 = min(ts), max(ts)
        if t1 - t0 < 0.04 * IN:
            continue
        q = p - d * p.dot(d)                                       # the axis point nearest the origin
        key = (round(q.x, 1), round(q.y, 1), round(q.z, 1), round(d.x, 3), round(d.y, 3), round(d.z, 3), round(r, 2))
        groups.setdefault(key, []).append((t0, t1, f.Area() / (r * (t1 - t0)), q, d, r))   # 3rd = angle of arc this face covers
    holes, ends = [], []
    for faces in groups.values():
        faces.sort(key=lambda x: x[0])
        runs = []                                                  # two holes on one axis in the same solid stay two holes
        for t0, t1, th, q, d, r in faces:
            if runs and t0 < runs[-1][1] - 0.5 * (t1 - t0):        # same stretch of the axis: another piece of the same wall
                runs[-1][1] = max(runs[-1][1], t1)
                runs[-1][2] += th
            else:
                runs.append([t0, t1, th, q, d, r])
        for t0, t1, th, q, d, r in runs:
            if sol.isInside(q + d * ((t0 + t1) / 2), 1e-3):
                continue                                           # a pin or a rounded corner, not a hole
            if th > 6.0:
                holes.append((q, d, t0, t1, r, "hole"))
            elif 2.9 < th < 3.4:
                ends.append((q, d, t0, t1, r))
    used = set()
    for i, a in enumerate(ends):                                   # two half-round ends = one slot: the screw sits mid-slot
        for j, b in enumerate(ends):
            if j <= i or i in used or j in used or abs(a[4] - b[4]) > 0.01 or abs(abs(a[1].dot(b[1])) - 1) > 1e-4:
                continue
            sep = (b[0] - a[0]) - a[1] * (b[0] - a[0]).dot(a[1])
            mid = (a[0] + b[0]) * 0.5 + a[1] * ((a[2] + a[3]) / 2)
            if 0.01 * IN < sep.Length < 1.6 * IN and not sol.isInside(mid, 1e-3):
                holes.append(((a[0] + b[0]) * 0.5, a[1], min(a[2], b[2]), max(a[3], b[3]), a[4], "slot"))
                used |= {i, j}
    return holes


def join_lines(per_solid):
    """Coaxial holes in different solids, end to end or overlapping, are one fastener line."""
    H = [(i, h) for i, hs in per_solid.items() for h in hs]
    parent = list(range(len(H)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    cell = {}
    for k, (_, h) in enumerate(H):
        c = h[0] + h[1] * ((h[2] + h[3]) / 2)
        cell.setdefault((int(c.x // 40), int(c.y // 40), int(c.z // 40)), []).append(k)
    for (cx, cy, cz), ks in cell.items():
        near = [k2 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for k2 in cell.get((cx + dx, cy + dy, cz + dz), [])]
        for k in ks:
            a = H[k][1]
            for k2 in near:
                b = H[k2][1]
                if k2 <= k or abs(abs(a[1].dot(b[1])) - 1) > 2e-4:
                    continue
                off = (b[0] - a[0]) - a[1] * (b[0] - a[0]).dot(a[1])
                if off.Length < 0.08 * IN and min(a[3], b[3]) - max(a[2], b[2]) > -1.0 * IN:
                    parent[find(k)] = find(k2)
    lines = {}
    for k in range(len(H)):
        lines.setdefault(find(k), []).append(H[k])
    out = []
    for members in lines.values():
        q, d = members[0][1][0], members[0][1][1]
        out.append(dict(q=q, d=d, t0=min(h[2] for _, h in members), t1=max(h[3] for _, h in members),
                        r=min(h[4] for _, h in members), owners=sorted({i for i, _ in members}), slot=any(h[5] == "slot" for _, h in members)))
    return out


def tool_test(p, d, t0, t1, r_tool, items, bbs, obst, ignore):
    """Try driver then short key from the + end then the - end. -> (result, end sign, {attempt: blockers})."""
    by = {}
    for label, length in (("driver", DRIVER), ("short key", SHORT)):
        for end, sgn in ((t1, 1), (t0, -1)):
            tool = cq.Solid.makeCylinder(r_tool, length * IN, p + d * (end + sgn * 0.02 * IN), d * sgn)
            h = hits(tool, items, bbs, obst - ignore)
            if not h:
                return label, sgn, {}
            by[f"{label} {'+' if sgn > 0 else '-'}"] = h
    return "BLOCKED", 0, by


def related(sa, sb):
    return sa is None or sb is None or sa in bo.present_at(sb) or sb in bo.present_at(sa)


def through_covers(q, d, t, sgn, r, items, bbs, pool, own, stage):
    """A part lying over a hole's mouth is what the fastener clamps (it is drawn without its hole): carry the end of the
    line out through it. -> (new end, indices of the parts passed through) or (None, ...) if it never comes out."""
    passed = set()
    for _ in range(4):
        stub = cq.Solid.makeCylinder(0.5 * r, 0.05 * IN, q + d * (t + sgn * 0.01 * IN), d * sgn)
        bb = stub.BoundingBox()
        cov = {i for i in pool - own - passed if not GLASS.search(items[i][0]) and bb_near(bb, bbs[i]) and
               BRepExtrema_DistShapeShape(stub.wrapped, items[i][1].wrapped).Value() < 1e-4}
        own_st = {stage[i] for i in own}
        cov = {i for i in cov if any(related(stage[i], s_) for s_ in own_st)}   # a part of another assembly that only SEATS over the
        if not cov:                                                             # hole in the field is not clamped by this fastener
            return t, passed
        k = 1
        while k <= 60 and any(items[i][1].isInside(q + d * (t + sgn * k * 0.05 * IN), 1e-3) for i in cov):
            k += 1
        if k > 60:
            return None, passed | cov
        t += sgn * k * 0.05 * IN
        passed |= cov
    return t, passed


def knob_room(p, d, k0, k1, rk, items, bbs, idx, turn=None):
    """Finger room round a knob in twelve 30 deg sectors -> (clear fraction, True if two opposite 60 deg grips are free)."""
    u = d.cross(cq.Vector(1, 0, 0) if abs(d.x) < 0.9 else cq.Vector(0, 1, 0)).normalized()
    ring = cq.Solid.makeCylinder(rk + FINGER * IN, k1 - k0, p + d * k0, d).cut(cq.Solid.makeCylinder(rk + 0.02 * IN, k1 - k0, p + d * k0, d))
    if turn:
        ring = turn(ring)
    if not hits(ring, items, bbs, idx):
        return [True] * 12, []
    free, by = [], set()
    for k in range(12):
        sec = cq.Solid.makeCylinder(rk + FINGER * IN, k1 - k0, p + d * k0, d, 30).cut(cq.Solid.makeCylinder(rk + 0.02 * IN, k1 - k0, p + d * k0, d))
        sec = sec.rotate(p, p + d, k * 30)
        if turn:
            sec = turn(sec)
        h = hits(sec, items, bbs, idx)
        free.append(not h)
        by |= set(h)
    return free, sorted(by)


def main():
    t_start = time.time()
    P = json.load(open(os.path.join(HERE, "out", "params.json")))
    z_alt, alt_min = P["rocker"]["z_alt"] * IN, int(P["rocker"]["alt_min"])
    raw = ms.load(ms.STEP)
    raw = [x for x in raw if not CABLE.match(x[0])]               # cables are pushed aside by hand: never an obstruction
    items = [(n, s) for n, _t, s in raw]
    in_tube = [t for _n, t, _s in raw]
    bbs = [s.BoundingBox() for _, s in items]
    stage = [bo.stage_of(n) for n, _ in items]
    unstaged = sorted({n for (n, _), s in zip(items, stage) if s is None})
    by_stage = {}
    for i, s in enumerate(stage):
        by_stage.setdefault(s, set()).add(i)
    everything = set(range(len(items)))

    def obstructions(stages):
        st = set()
        for s in stages:
            st |= bo.present_at(s)
        return set().union(*(by_stage.get(s, set()) for s in st))

    def neighbours(i, sol):
        return {i} | {j for j in everything if j != i and bb_near(bbs[i], bbs[j], 0.5) and
                      BRepExtrema_DistShapeShape(sol.wrapped, items[j][1].wrapped).Value() < 0.5}

    rows, controls, heads = [], [], []
    # ---- 1. drawn fasteners, at their build stage
    for i, (name, sol) in enumerate(items):
        if not SCREW.search(name) or KNOB.search(name) or SKIP.search(name) or stage[i] is None:
            continue
        ax = axis_of(sol)
        if ax is None:
            continue
        p, d, t0, t1, _r = ax
        mine = neighbours(i, sol)                                  # what it passes through or touches is not in the tool's way
        res, _sgn, by = tool_test(p, d, t0, t1, 0.156 * IN, items, bbs, obstructions([stage[i]]), mine)
        in_place, _s2, by2 = tool_test(p, d, t0, t1, 0.156 * IN, items, bbs, everything, mine)
        c = sol.Center()
        rows.append(dict(part=name, kind="drawn screw", stage=stage[i], at_in=[round(c.x / IN, 1), round(c.y / IN, 1), round(c.z / IN, 1)],
                         result=res, blocked_by=by, on_finished_scope=in_place,
                         remove_first=sorted({b for v in by2.values() for b in v}) if in_place == "BLOCKED" else []))
    # ---- 2. holes
    per_solid = {i: find_holes(s) for i, (_, s) in enumerate(items)}
    per_solid = {i: h for i, h in per_solid.items() if h}
    lines = join_lines(per_solid)
    n_filled = 0
    for L in lines:
        q, d, t0, t1, r = L["q"], L["d"], L["t0"], L["t1"], L["r"]
        own = set(L["owners"])
        names = sorted({items[i][0] for i in own})
        core = cq.Solid.makeCylinder(0.3 * r, max(t1 - t0 - 0.04 * IN, 0.01), q + d * (t0 + 0.02 * IN), d)
        inside = hits(core, items, bbs, everything - own)
        c = q + d * ((t0 + t1) / 2)
        row = dict(part=" + ".join(names), kind="slot" if L["slot"] else "hole", dia_in=round(2 * r / IN, 3), length_in=round((t1 - t0) / IN, 2),
                   at_in=[round(c.x / IN, 1), round(c.y / IN, 1), round(c.z / IN, 1)])
        if inside:
            n_filled += 1
            continue
        why = next((w for pat, dia, w in NOT_FASTENER if re.search(pat, row["part"]) and (dia is None or abs(dia - row["dia_in"]) < 0.006)), None)
        if why:
            row.update(result="not a fastener", why=why)
            rows.append(row)
            continue
        ends = {}
        for sgn, t in ((1, t1), (-1, t0)):
            ends[sgn] = through_covers(q, d, t, sgn, r, items, bbs, everything, own, stage)
        clamped = set().union(*(pas for _t, pas in ends.values()))
        st = sorted({stage[i] for i in own | clamped if stage[i]}, key=lambda s_: bo.ORDER[s_])
        row["stage"] = st[-1] if st else None
        if clamped:
            row["clamps"] = sorted({items[i][0] for i in clamped})
        obst = obstructions(st)
        res, by, pick = "BLOCKED", {}, None
        first = (1, -1)
        if any(re.search(p, row["part"]) for p in FROM_OUTSIDE) and (q + d * t1).x * d.x < 0:
            first = (-1, 1)                                            # the end away from the middle of the scope
        for label, length in (("driver", DRIVER), ("short key", SHORT)):
            for sgn in first:
                t_end = ends[sgn][0]
                if t_end is None:
                    by[f"{label} {'+' if sgn > 0 else '-'}"] = ["buried in " + ", ".join(sorted({items[i][0] for i in ends[sgn][1]}))]
                    continue
                base = q + d * t_end
                tool = cq.Solid.makeCylinder(max(0.8 * r, 0.05 * IN), length * IN, base + d * (sgn * 0.02 * IN), d * sgn)
                h = hits(tool, items, bbs, obst)
                if h:
                    by[f"{label} {'+' if sgn > 0 else '-'}"] = h
                    continue
                rs = 0.125 * IN if abs(2 * r / IN - rocker.D_BOLT_HOLE) < 1e-3 else r      # the D's 0.281 holes are oversize on purpose: the screw is 1/4
                hr, hl = 1.6 * rs, 2 * rs
                head = cq.Solid.makeCylinder(hr, hl, base + d * (sgn * 0.01 * IN), d * sgn)
                foul = hits(head, items, bbs, everything - own - clamped)
                if foul:
                    by[f"head {'+' if sgn > 0 else '-'}"] = foul
                    if res == "BLOCKED":
                        res = "head fouls"
                    continue
                res, pick = label, dict(name="head:" + names[0], tube=any(in_tube[i] for i in own), at=[base.x, base.y, base.z],
                                        dir=[d.x * sgn, d.y * sgn, d.z * sgn], r=hr, h=hl)
                row["head_end"] = "+" if sgn > 0 else "-"
                break
            if pick:
                break
        row.update(result=res, blocked_by={} if pick else by)
        if pick:
            heads.append(pick)
        rows.append(row)
    # ---- 3. field controls on the finished scope, every altitude
    alts = sorted(set(list(range(alt_min, 91, 15)) + [90]))
    A0, A1 = cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt)
    tube_idx = {i for i in everything if in_tube[i]}
    base_idx = everything - tube_idx
    for i, (name, sol) in enumerate(items):
        if not KNOB.search(name):
            continue
        ax = axis_of(sol)
        if ax is None:
            continue
        p, d, _t0, _t1, _r = ax
        c = sol.Center()
        same, other = (tube_idx, base_idx) if in_tube[i] else (base_idx, tube_idx)
        same = {j for j in same - {i} if not CABLE.match(items[j][0])}
        other = {j for j in other if not CABLE.match(items[j][0])}
        sgn_t = 1 if in_tube[i] else -1
        turns = [(alt, (lambda sh, a=(alt - 45) * sgn_t: sh.rotate(A0, A1, a)) if alt != 45 else None) for alt in alts]
        blocked, frac = {}, 1.0
        if "lever" in name or "handle" in name:                    # room for a hand round the grip: a 0.9 in ball at the far end
            far = max(sol.Vertices(), key=lambda v: (cq.Vector(*v.toTuple()) - c).Length)
            hand = cq.Solid.makeSphere(0.9 * IN).moved(cq.Location(cq.Vector(*far.toTuple())))
            h0 = hits(hand, items, bbs, same)
            if h0:
                blocked["all"] = h0
            for alt, turn in turns:                                # turn the hand to the other frame instead of turning 180 solids
                h1 = hits(turn(hand) if turn else hand, items, bbs, other)
                if h1:
                    blocked[str(alt)] = h1
            ok = not blocked
        else:                                                      # a knob = the widest cylinder of the solid
            rk, k0, k1 = max(((r, min((cq.Vector(*v.toTuple()) - p).dot(d) for v in f.Vertices()), max((cq.Vector(*v.toTuple()) - p).dot(d) for v in f.Vertices()))
                              for f, _p, _d, r in cyl_faces(sol, 0, 1e9)), key=lambda x: x[0])
            free, by0 = knob_room(p, d, k0, k1, rk, items, bbs, same)
            if by0:
                blocked["all"] = by0
            for alt, turn in turns:
                f1, by1 = knob_room(p, d, k0, k1, rk, items, bbs, other, turn)
                if by1:
                    blocked[str(alt)] = by1
                    free = [a_ and b_ for a_, b_ in zip(free, f1)]
            frac = sum(free) / 12
            # thumb and finger: two opposite 60 deg windows free
            ok = any(free[k] and free[(k + 1) % 12] and free[(k + 6) % 12] and free[(k + 7) % 12] for k in range(12))
        controls.append(dict(part=name, kind="lever" if ("lever" in name or "handle" in name) else "knob",
                             at_in=[round(c.x / IN, 1), round(c.y / IN, 1), round(c.z / IN, 1)], clear_fraction=round(frac, 2),
                             result="hand" if ok and frac == 1 else ("two-finger grip" if ok else "tight"), blocked_by=blocked))
    def accepted(r_):
        for a in ACCEPT:
            if re.search(a["part"], r_["part"]) and a["result"] == r_["result"] and ("dia" not in a or abs(a["dia"] - r_.get("dia_in", 0)) < 0.006):
                got = {b_ for k_, v_ in r_["blocked_by"].items() for b_ in v_ if a["result"] != "head fouls" or k_.startswith("head")}
                if "blockers" not in a or got <= set(a["blockers"]):
                    r_["accepted"] = a["why"]
                    return True
        return False
    bad = [r_ for r_ in rows if r_["result"] in ("BLOCKED", "head fouls") and not accepted(r_)]
    bad += [r_ for r_ in controls if r_["result"] == "tight" and not accepted(r_)]
    summ = {}
    for r_ in rows + controls:
        k = (r_["kind"], r_["part"], r_.get("dia_in", ""), r_["result"])
        summ[k] = summ.get(k, 0) + 1
    service = sorted({(r_["part"], tuple(r_["remove_first"])) for r_ in rows if r_.get("remove_first")})
    out = dict(step=os.path.basename(ms.STEP), altitudes_deg=alts, drawn_screws=sum(r_["kind"] == "drawn screw" for r_ in rows),
               hole_lines=len(lines), lines_with_a_drawn_part=n_filled, empty_lines=len(lines) - n_filled, controls=len(controls),
               unstaged_parts=unstaged, skipped=SKIP_WHY, accepted=ACCEPT,
               summary=[dict(kind=k[0], part=k[1], dia_in=k[2], result=k[3], count=v) for k, v in sorted(summ.items(), key=lambda x: tuple(map(str, x[0])))],
               not_reachable_on_finished_scope=[dict(part=a, remove_first=list(b)) for a, b in service],
               findings=bad, heads=heads, seconds=round(time.time() - t_start), ok=not bad and not unstaged)
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "reach.json"), "w"), indent=1)
    print(f"{out['drawn_screws']} drawn screws, {len(lines)} hole lines ({n_filled} with a drawn part in them, {len(lines) - n_filled} empty), "
          f"{len(controls)} field controls at altitudes {alts}; {out['seconds']} s")
    for k, v in sorted(summ.items(), key=lambda x: tuple(map(str, x[0]))):
        print(f"  {k[3]:14s} x{v:<3d} {k[0]:11s} {k[1]} {('dia %.3f' % k[2]) if k[2] != '' else ''}")
    if unstaged:
        print("  NOT IN build_order.py:", unstaged)
    for r_ in bad:
        print(f"  FINDING {r_['kind']} {r_['part']} at {r_['at_in']}: {r_['result']} {r_['blocked_by']}")
    print("OK" if out["ok"] else f"{len(bad)} finding(s)")
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
