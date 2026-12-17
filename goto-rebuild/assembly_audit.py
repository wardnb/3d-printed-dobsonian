"""
Attachment audit (2026-12-12, Nick: "things aren't always attached or things are floating").

The clash checks in the export scripts only test for parts OVERLAPPING. Nothing tested that every part is HELD by
something. This script loads the full-scope STEP of the chosen configuration (out/dob16_alt45.step, written by
dob_model.py) and builds a touch graph: two solids are joined when they are within TOL of each other (touching or
interpenetrating, e.g. a screw in its hole). Every solid must then be connected, through touching solids, to the
feet on the ground. Anything that is not is FLOATING: either its mount is not drawn, or it is drawn in the wrong
place. Exit code 1 if anything floats.

What this does NOT prove: that a touching pair is actually fastened (two parts that merely rest against each other
pass). docs/joints.md is the register of what holds each joint; `--pairs` lists every touching pair of named parts so
the register can be checked against the model, and measures the volume any two parts SHARE across the whole scope
(the export scripts only check inside one subsystem). Shared volume is a clash unless explained in BY_DESIGN / OPEN.

Run from goto-rebuild/ after dob_model.py:
  .venv/bin/python assembly_audit.py            gate: floating groups  -> out/audit/attachment.json   (~3 min)
  .venv/bin/python assembly_audit.py --pairs    also every touching pair of named parts (slower)
"""
import itertools
import json
import os
import sys
import time

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

IN = 25.4
TOL = 0.02 * IN                    # joined if closer than this (model round-off, thin washers not drawn)
HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(HERE, "out", "dob16_alt45.step")
GROUND = "feet"
# parts that are deliberately not attached to anything in the model, with the reason (keep this list short and honest)
ALLOWED = {
}


# Shared volume between two named parts is a clash unless it is explained here.
# 1. FASTENER: one of the two is a fastener, shaft or spring, drawn solid through a part whose hole is not drawn.
import re
FASTENER = re.compile(r"bolt|screw|stud|shaft|axle|pin|rod|dowel|knob|standoff|spacer|bushing|insert|spring|nut|anchor|boss|jack_bearing|gib")
# 2. pairs that share volume on purpose (sorted names) -> why
BY_DESIGN = {
    ("mirror_cage", "mirror_cage_tubes"): "stub and spacer tubes drawn solid through boards drawn without their holes",
    ("mirror_cage_tubes", "socket_blocks"): "socket spigot inside the stub, which is drawn as a solid bar",
    ("mirror_cage", "socket_blocks"): "spigot passes the top ring, which is drawn without its 45 mm holes",
    ("eyepiece", "feather_touch"): "eyepiece barrel in the drawtube",
    ("cage_diagonal_nodes", "cage_diagonal_tubes"): "tube ends seat in the node and clevis blocks",
    ("az_enc_disc", "az_enc_ring"): "magnetic ring on its disc",
    ("az_enc_reader", "rocker_floor"): "reader block in the floor's relief pocket (G az_enc_floor_pocket), which is not cut in the drawn floor",
    ("cell_pivots", "cell_triangles"): "pivot ball in its conical seat",
}
# 3. known, NOT solved: placeholders that overlap something. Listed on every run until they are designed.
OPEN = {
    ("cage_board_rails", "feather_touch"): "placeholder focuser: its knobs (z -1.9, r 0.75 ASSUMED) run into a board rail. Measure the FTF2015 knob "
                                           "position and diameter; the rails stand 0.56 in proud of the board at z +/-2.2 to 3.0",
}


# 4. fastener overlaps are accepted only for pairs that have been looked at (2026-12-13: the blanket rule let a screw in
#    the wrong part pass). audit_fasteners.json is the reviewed list; a pair that is not on it is reported as a clash
#    until someone checks it and runs `assembly_audit.py --pairs --accept-fasteners`.
REVIEWED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit_fasteners.json")
REVIEWED = set(tuple(p) for p in json.load(open(REVIEWED_FILE))) if os.path.exists(REVIEWED_FILE) else None


def explain(a, b):
    if (a, b) in OPEN:
        return "open", OPEN[(a, b)]
    if (a, b) in BY_DESIGN:
        return "by_design", BY_DESIGN[(a, b)]
    if FASTENER.search(a) or FASTENER.search(b):
        if REVIEWED is None or (a, b) in REVIEWED or "--accept-fasteners" in sys.argv:
            return "by_design", "fastener, shaft or spring through a part drawn without its hole (reviewed pair)"
        return "clash", "fastener overlap that is not on the reviewed list (audit_fasteners.json)"
    return "clash", None


def load(path):
    a = cq.Assembly.importStep(path)
    items = []
    for name, node in a.traverse():
        if node.obj is None:
            continue
        loc, p = node.loc, node.parent
        while p is not None:
            loc, p = p.loc * loc, p.parent
        shapes = node.obj.vals() if hasattr(node.obj, "vals") else [node.obj]
        k = 0
        for s in shapes:
            for sol in s.Solids():
                items.append((name.split("/")[-1], k, sol.moved(loc)))
                k += 1
    return items


def near(a, b):
    return not (a.xmin > b.xmax + TOL or b.xmin > a.xmax + TOL or a.ymin > b.ymax + TOL or b.ymin > a.ymax + TOL
                or a.zmin > b.zmax + TOL or b.zmin > a.zmax + TOL)


def gap(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    return d.Value() if d.IsDone() else 1e9


SCREW = re.compile(r"screw|bolt|stud")
HALF_HELD = {     # drawn screws that may touch fewer than two other solids, with the reason
}


def lone_screws(items, bb):
    """A screw that touches fewer than two other solids joins nothing, even if it is "connected" (2026-12-16: the side
    struts' foot screws stood in air beside the box ring while the strut's foot grazed the ring's edge, and the audit passed)."""
    out = []
    for i, (name, k, s) in enumerate(items):
        if not SCREW.search(name) or name in HALF_HELD:
            continue
        got = []
        for j in range(len(items)):
            if j != i and near(bb[i], bb[j]) and gap(s, items[j][2]) <= TOL:
                got.append(items[j][0])
        if len(got) < 2:
            c = s.Center()
            out.append(dict(part=name, n=k, touches=got, at_in=[round(q / IN, 2) for q in (c.x, c.y, c.z)]))
    return out


def main():
    pairs_mode = "--pairs" in sys.argv
    t0 = time.time()
    items = load(STEP)
    bb = [s.BoundingBox() for _, _, s in items]
    par = list(range(len(items)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    touching, overlap = {}, {}
    order = sorted(itertools.combinations(range(len(items)), 2),
                   key=lambda ij: items[ij[0]][2].Volume() + items[ij[1]][2].Volume())      # cheap pairs first
    n = 0
    for i, j in order:
        if not near(bb[i], bb[j]):
            continue
        same = find(i) == find(j)
        if same and (not pairs_mode or items[i][0] == items[j][0]):
            continue
        n += 1
        d = gap(items[i][2], items[j][2])
        if d <= TOL:
            par[find(i)] = find(j)
            if items[i][0] != items[j][0]:
                key = tuple(sorted((items[i][0], items[j][0])))
                touching[key] = min(round(d / IN, 4), touching.get(key, 9))
                if pairs_mode and d < 1e-6:            # shared volume: a clash unless it is a screw in its thread etc.
                    try:
                        vol = items[i][2].intersect(items[j][2]).Volume() / IN ** 3
                    except Exception:
                        vol = -1.0
                    if abs(vol) > 2e-4:
                        overlap[key] = round(overlap.get(key, 0) + vol, 4)
    groups = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(i)
    ground = [g for g in groups.values() if any(items[i][0] == GROUND for i in g)]
    assert len(ground) == 1, "no solid named %r in the STEP" % GROUND
    floating = []
    for g in groups.values():
        if g is ground[0]:
            continue
        names = sorted(set(items[i][0] for i in g))
        # nearest solid outside the group: says what the part should probably be attached to, and how far off it is
        best = (1e9, None)
        for i in g:
            for j in range(len(items)):
                if find(j) != find(i) and near_box(bb[i], bb[j], best[0]):
                    d = gap(items[i][2], items[j][2])
                    if d < best[0]:
                        best = (d, items[j][0])
        c = items[g[0]][2].Center()
        floating.append(dict(parts=names, solids=len(g), volume_in3=round(sum(items[i][2].Volume() for i in g) / IN ** 3, 3),
                             at_in=[round(c.x / IN, 1), round(c.y / IN, 1), round(c.z / IN, 1)],
                             nearest_part=best[1], gap_in=round(best[0] / IN, 3),
                             allowed=next((ALLOWED[n_] for n_ in names if n_ in ALLOWED), None)))
    floating.sort(key=lambda f: -f["volume_in3"])
    bad = [f for f in floating if not f["allowed"]]
    out = dict(step=os.path.basename(STEP), solids=len(items), tol_in=TOL / IN, distance_checks=n,
               seconds=round(time.time() - t0), connected_to_ground=len(ground[0]), floating=floating, ok=not bad)
    out["lone_screws"] = lone_screws(items, bb)
    out["ok"] = out["ok"] and not out["lone_screws"]
    if pairs_mode:
        out["touching_pairs"] = [dict(a=a, b=b, gap_in=d, shared_in3=overlap.get((a, b), 0)) for (a, b), d in sorted(touching.items())]
        out["shared_volume"] = [dict(a=a, b=b, in3=v_, kind=explain(a, b)[0], why=explain(a, b)[1])
                                for (a, b), v_ in sorted(overlap.items(), key=lambda kv: -abs(kv[1]))]
        out["clashes"] = [o for o in out["shared_volume"] if o["kind"] == "clash"]
        out["open"] = [o for o in out["shared_volume"] if o["kind"] == "open"]
        out["ok"] = out["ok"] and not out["clashes"]
        if "--accept-fasteners" in sys.argv:
            fp = sorted([o["a"], o["b"]] for o in out["shared_volume"] if o["kind"] == "by_design" and (o["a"], o["b"]) not in BY_DESIGN)
            json.dump(fp, open(REVIEWED_FILE, "w"), indent=0)
            print(f"wrote {len(fp)} reviewed fastener pairs to {os.path.basename(REVIEWED_FILE)}")
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "attachment.json"), "w"), indent=1)
    print(f"{len(items)} solids, {n} distance checks, {out['seconds']} s: {len(ground[0])} connected to the ground, "
          f"{len(floating)} floating group(s)")
    for f in floating:
        tag = "allowed: " + f["allowed"] if f["allowed"] else "FLOATING"
        print(f"  {tag:10s} {f['solids']:3d} solids {f['volume_in3']:9.3f} in3 at {f['at_in']}  nearest: {f['nearest_part']} "
              f"({f['gap_in']} in away)\n             {', '.join(f['parts'])}")
    if pairs_mode:
        nd = sum(o["kind"] == "by_design" for o in out["shared_volume"])
        print(f"{len(out['touching_pairs'])} touching pairs of named parts; {len(out['shared_volume'])} share volume: "
              f"{nd} by design, {len(out['open'])} open, {len(out['clashes'])} CLASH")
        for o in out["clashes"] + out["open"]:
            print(f"  {o['kind'].upper():6s} {o['in3']:8.4f} in3  {o['a']} / {o['b']}" + (f"\n         {o['why']}" if o["why"] else ""))
        bad = bad + out["clashes"]
    for o in out["lone_screws"]:
        print(f"  SCREW JOINS NOTHING  {o['part']} #{o['n']} at {o['at_in']}: touches only {o['touches']}")
    bad = bad + out["lone_screws"]
    print("OK: everything is attached" + (", no unexplained clash" if pairs_mode else "") if not bad
          else "FAIL: %d floating group(s), lone screw(s) or unexplained clash(es)" % len(bad))
    return 0 if not bad else 1


def near_box(a, b, d):
    d = min(d, 40 * IN)
    return not (a.xmin > b.xmax + d or b.xmin > a.xmax + d or a.ymin > b.ymax + d or b.ymin > a.ymax + d
                or a.zmin > b.zmax + d or b.zmin > a.zmax + d)


if __name__ == "__main__":
    sys.exit(main())
