"""
Motion sweep (2026-12-12; item 3 of the "does it function" plan). The attachment audit looks at one pose. This script
moves the scope and looks for collisions and near misses between parts that move relative to each other:

  1. ALTITUDE: every solid of the tube (box, bearings, truss, cage, finder, focuser, eyepiece) is rotated about the
     altitude axis from alt_min to 90 deg and checked against every solid of the base (rocker, drives, levers, brakes,
     parking lock, electronics, battery, ground board).
  2. AZIMUTH: every solid that turns with the rocker is rotated through 360 deg against the ground board, ring, feet,
     track and pivot hardware. (The tube is left out: it never reaches below the rocker floor.)

A pair is reported when the two solids come closer than NEAR at any step. Pairs that are meant to touch (rollers on
their tracks, pinions on their belts, the pivot) are listed in EXPECTED with the reason; anything else closer than NEAR
is a finding, and anything at zero gap is a collision.

  3. HAND POSITION: both sweeps again for the two drive modules with the clutch levers thrown and the arms dropped
     (the brake rockers are drawn in one position: their pads are then 0.06 in nearer the rims than drawn).

  4. CABLES AND UNDRAWN HEADS (2026-12-13). The cables are solids now (cables.py) and are swept like any part; the free
     span across the altitude axis is swept as the spindle it can occupy with 2 % slack. reach_check.py stands a head on
     every empty fastener hole and writes them to out/audit/reach.json: they are swept too ("head:<part>").
  5. SETUP MOVES. The five things that are put together in the field or on the bench by sliding one assembly onto
     another: rocker onto the pivot post, mirror box onto the rollers, each pole pair into its cups, cage onto the pair
     blocks, cell up out of the box. The moving group is translated along its way in and must not make a NEW contact
     (one that does not exist when seated), nor bite deeper into a part it already touches.

OPEN (printed every run, like the audit's): what is known to fail and is waiting for a design decision.

Limits: a cable is checked where it is drawn, tied down; the heads are where reach_check.py put them, not where a
builder might; the setup moves are straight translations. Run after dob_model.py and reach_check.py (~6 min):
  .venv/bin/python motion_sweep.py        -> out/audit/motion_sweep.json, exit 1 on a collision or an unexplained near miss
"""
import json
import os
import sys
import time

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(HERE, "out", "dob16_alt45.step")
NEAR = 0.10 * IN
ALT_STEP, AZ_STEP = 3, 5
GROUND = {"ground_board", "ground_ring", "ground_ring_lower", "feet", "foot_studs", "az_track", "az_belt_on_rim",
          "pivot_stud", "pivot_plate", "pivot_plate_screws", "az_enc_disc", "az_enc_ring", "az_enc_boss"}
# (tube or rocker part, fixed part) -> why they are allowed to touch or run close
EXPECTED = {
    ("track_", "alt_rollers"): "alt rollers run on the track strips",
    ("alt_bearing", "alt_rollers"): "alt rollers under the D rims",
    ("alt_bearing", "alt_lateral_tabs"): "PTFE-faced tabs 0.05 in off the D's outer faces: the tube's sideways location",
    ("alt_belt_on_rim", "alt_pinion_20T"): "pinion in the rim belt",
    ("alt_belt_on_rim", "alt_pinion_hub"): "pinion hub beside the belt band",
    ("alt_belt_on_rim", "alt_jackshaft"): "jackshaft through the pinion, beside the belt",
    ("alt_bearing", "alt_pinion"): "pinion and hub under the rim",
    ("track_drive", "alt_pinion"): "pinion hub 0.04 in under the track strip (hub turned to <= 12.5 mm)",
    ("alt_bearing", "alt_brake_pad"): "brake pad hangs 0.06 in off the rim in drive",
    ("track_drive", "alt_brake_pad"): "brake pad runs beside the track strip, on the rim's bare outer band",
    ("alt_bearing", "alt_park_pin"): "parking plunger, retracted 0.03 in off the D's outer face",
    ("alt_bearing", "alt_home_switch"): "home switch roller rides the D's outer face",
    ("head:alt_bearing", "alt_home_switch"): "D bolt heads sit 0.05 in below the D's outer face in their counterbores, under the switch that rides that face",
    ("alt_bearing", "alt_park_block"): "parking-lock block stands 0.06 in off the D's outer face",
    ("az_pinion", "az_belt_on_rim"): "pinion in the ring belt",
    ("az_pinion", "ground_ring"): "pinion beside the ring rim",
    ("az_jackshaft", "az_belt_on_rim"): "jackshaft through the pinion, beside the belt",
    ("az_jackshaft", "ground_ring"): "jackshaft end beside the ring rim",
    ("az_rollers", "az_track"): "az rollers run on the track ring",
    ("pivot_housing", "pivot_stud"): "pivot bearing on its post",
    ("rocker_floor", "pivot_stud"): "pivot post through the floor",
    ("az_enc", "az_enc"): "az encoder plate on its disc boss; reader over the ring",
    ("az_enc", "pivot_stud"): "az encoder on the pivot post",
    ("az_brake_pad", "ground_ring"): "brake pad hangs 0.06 in off the ring rim in drive",
    ("az_brake_pad", "az_belt_on_rim"): "brake pad on the band just above the belt",
    ("az_brake_shoe", "az_belt_on_rim"): "brake shoe 0.03 in above the belt and 0.1 in outside it",
    ("az_cam_bracket", "rocker_wall_drive"): "cam bracket foot bolted to the wall",
    ("az_cam_shaft", "rocker_wall_drive"): "cam shaft in its bracket beside the wall",
    ("alt_bearing", "alt_arm_plate"): "arm plates 0.16 in off the D's outer face (nearer by the arm's swing with the lever thrown)",
    ("alt_bearing", "alt_jack_bearing"): "jackshaft bearing flange beside the D",
    ("trunk_post_axis", "cable_"): "the rocker lead ends in the connectors at the tip of the post on the altitude axis",
    ("cable_trunk", "cable_rocker_lead"): "trunk plugs into the rocker lead at the tip of the axis post",
    ("cable_finder", "cable_rocker_lead"): "finder cable plugs in beside the trunk at the tip of the axis post",
    ("cable_finder", "cable_free_span_envelope"): "finder cable plugs in beside the trunk at the tip of the axis post",
    ("cable_trunk", "cable_free_span_envelope"): "trunk plugs into the rocker lead at the tip of the axis post",
}
# Known and NOT solved: listed on every run until the design changes. (moving, fixed, sweep) -> what is wrong
OPEN = {
}
SETUP_STEPS = [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]


def explain(a, b):
    for (pa, pb), why in EXPECTED.items():
        if (a.startswith(pa) and b.startswith(pb)) or (b.startswith(pa) and a.startswith(pb)):
            return why
    return None


def load(path):
    asm = cq.Assembly.importStep(path)
    out = []
    for name, node in asm.traverse():
        if node.obj is None:
            continue
        loc, p, in_tube = node.loc, node.parent, False
        while p is not None:
            in_tube = in_tube or p.name == "tube"
            loc, p = p.loc * loc, p.parent
        shapes = node.obj.vals() if hasattr(node.obj, "vals") else [node.obj]
        for s in shapes:
            for sol in s.Solids():
                out.append((name.split("/")[-1], in_tube, sol.moved(loc)))
    return out


def near(a, b, d):
    return not (a.xmin > b.xmax + d or b.xmin > a.xmax + d or a.ymin > b.ymax + d or b.ymin > a.ymax + d
                or a.zmin > b.zmax + d or b.zmin > a.zmax + d)


def sweep(movers, fixed, axis0, axis1, angles, label):
    found = {}
    fbb = [s.BoundingBox() for _, s in fixed]
    for ang in angles:
        for name, sol in movers:
            m = sol.rotate(axis0, axis1, ang) if ang else sol
            bb = m.BoundingBox()
            for (fname, fs), fb in zip(fixed, fbb):
                if not near(bb, fb, NEAR):
                    continue
                d = BRepExtrema_DistShapeShape(m.wrapped, fs.wrapped)
                if not d.IsDone() or d.Value() > NEAR:
                    continue
                key = (name, fname)
                g = d.Value() / IN
                rec = found.setdefault(key, dict(moving=name, fixed=fname, min_gap_in=9.0, at=None, angles=[]))
                rec["angles"].append(ang)
                if g < rec["min_gap_in"]:
                    rec["min_gap_in"], rec["at"] = round(g, 3), ang
    out = []
    for (a, b), rec in found.items():
        rec["sweep"] = label
        ang_ = rec.pop("angles")
        rec["from_to"] = [min(ang_), max(ang_)]
        rec["why"] = explain(a, b)
        rec["kind"] = "expected" if rec["why"] else ("COLLISION" if rec["min_gap_in"] < 1e-4 else "near miss")
        out.append(rec)
    return out


def slide(movers, fixed, vec, steps, label, allow=()):
    """Translate `movers` along vec (unit, mm) by each step (in) from the seated position. A pair may touch on the way
    only if it touches when seated, and must not share more volume than it does seated."""
    fbb = [s.BoundingBox() for _, s in fixed]
    def touching(shift):
        out = {}
        for mi, (name, sol) in enumerate(movers):
            m = sol.translate(vec * (shift * IN)) if shift else sol
            bb = m.BoundingBox()
            for fi, ((fname, fs), fb) in enumerate(zip(fixed, fbb)):
                if near(bb, fb, 0.0):
                    d = BRepExtrema_DistShapeShape(m.wrapped, fs.wrapped)
                    if d.IsDone() and d.Value() < 1e-4:
                        out[(mi, fi)] = m
        return out
    def common(a, b):
        try:
            return a.intersect(b).Volume() / IN ** 3
        except Exception:
            return 0.0
    seated = touching(0.0)
    v0, found = {}, {}
    for st in steps:
        for (mi, fi), m in touching(st).items():
            name, fname = movers[mi][0], fixed[fi][0]
            if any((name.startswith(a) and fname.startswith(b)) or (name.startswith(b) and fname.startswith(a)) for a, b in allow):
                continue
            if (mi, fi) in seated:
                if (mi, fi) not in v0:
                    v0[(mi, fi)] = common(movers[mi][1], fixed[fi][1])
                grow = common(m, fixed[fi][1]) - v0[(mi, fi)]
                if grow < 2e-4:
                    continue
                kind = f"bites {grow:.4f} in3 deeper"
            else:
                kind = "new contact"
            rec = found.setdefault((name, fname), dict(moving=name, fixed=fname, min_gap_in=0.0, at=st, from_to=[st, st], sweep=label,
                                                       why=None, kind="COLLISION", detail=kind))
            rec["from_to"][1] = st
    return list(found.values())


SETUP_NAMES = ["setup: rocker onto the pivot post", "setup: mirror box onto the rollers", "setup: pole pair into its cups",
               "setup: cage onto the pair blocks", "setup: cell up out of the box"]


def setup_moves(tube, base, ground, rocker, z_alt):
    import re
    A0, A1 = cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt)
    up = lambda lst: [(n, s.rotate(A0, A1, 45)) for n, s in lst]          # the tube parked at the zenith
    Z = cq.Vector(0, 0, 1)
    far = SETUP_STEPS + [4.0, 5.0, 6.0]
    out = []
    # a. rocker (no tube on it) straight up off the pivot post
    out += slide(rocker, ground, Z, SETUP_STEPS, SETUP_NAMES[0])
    # b. mirror box with cell, mirror, D bearings and sockets, lowered onto the rollers at the zenith
    is_box = re.compile(r"primary_mirror|cell_|mirror_cage|alt_bearing|d_strut|track_|alt_belt|corner_|trunk_post_axis")
    is_truss = re.compile(r"truss_poles|pole_plugs|pair_")
    box = up([(n, s) for n, s in tube if is_box.match(n)])
    out += slide(box, base, Z, far + [8.0, 10.0, 12.0, 14.0], SETUP_NAMES[1])
    # c. each pole pair along the bisector of its two poles, out of the cups. The plug-nose screws go with their plugs.
    tz = up(tube)
    poles = [(n, s) for n, s in tz if n == "truss_poles"]
    plugs = [(n, s) for n, s in tz if n == "pole_plugs"]
    pairb = [(n, s) for n, s in tz if n in ("pair_blocks", "pair_knobs", "pair_dowels")]
    nose = []
    seat = [(n, s) for n, s in tz if is_box.match(n) and n not in ("corner_forks", "corner_levers")]     # drawn clamped: replaced by the released ones
    import truss_joints as tj
    for b_ in (90, 210, 330):
        c_ = tj.corner(b_, released=True)
        for k_ in ("fork", "lever"):
            seat += [("corner_" + k_ + "s_released", q.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, 0, z_alt))) for q in c_[k_].solids().vals()]
    for _, blk in [x for x in pairb if x[0] == "pair_blocks"]:
        c = blk.Center()
        grp = _pair_group(blk, poles, plugs, pairb, nose)
        mine = [s for n, s in grp if n == "truss_poles"]
        d = cq.Vector(0, 0, 0)                                    # bisector of the two pole AXES (12.1-12.4 deg off each;
        for s in mine:                                            # block centre minus the pole feet, used first, is 2 deg out)
            ends = sorted([f for f in s.Faces() if f.geomType() == "PLANE"], key=lambda f: f.Center().z)
            d = d + (ends[-1].Center() - ends[0].Center()).normalized()
        d = d.normalized()
        rest = [(n, s) for n, s in poles + plugs + pairb + nose if all(s is not g for _, g in grp)]
        out += slide(grp, seat + rest, d, SETUP_STEPS, SETUP_NAMES[2])
    # d. cage with spider, secondary, focuser, finder, baffle and hub down onto the three pair blocks (knob studs backed off: left out)
    is_cage = re.compile(r"cage_|quad_|secondary_|feather_touch|eyepiece")
    cage = [(n, s) for n, s in tz if is_cage.match(n)]
    under = [(n, s) for n, s in tz if (is_truss.match(n) and n != "pair_knobs") or is_box.match(n) or n == "cable_trunk"]
    out += slide(cage, under, Z, far, SETUP_NAMES[3], allow=[("cage_ring_lower", "cable_trunk")])
    # e. cell with the mirror straight up through the box's top ring, truss off; bolts out, push screws stay in the board
    stay = re.compile(r"cell_(collimation_bolts|disc_springs|push_screws|bushings|push_plates|plate_screws)")
    cell = [(n, s) for n, s in tz if (n.startswith("cell_") and not stay.match(n)) or n == "primary_mirror"]
    boxo = [(n, s) for n, s in tz if (is_box.match(n) and not n.startswith("cell_") and n != "primary_mirror") or stay.match(n)]
    out += slide(cell, boxo, Z, far + [8.0, 10.0, 12.0, 14.0, 16.0], SETUP_NAMES[4])
    return out


def _near(a, b, d):
    return BRepExtrema_DistShapeShape(a.wrapped, b.wrapped).Value() < d * IN


def _pair_group(blk, poles, plugs, pairb, nose):
    """The rigid pole pair of pair block blk: block, knob, dowel, its two poles, their plugs and the plug-nose screws."""
    my_poles = [(n, p) for n, p in poles if _near(p, blk, 0.05)]
    my_plugs = [(n, g) for n, g in plugs if any(_near(g, p, 0.05) for _, p in my_poles)]
    my_nose = [(n, h) for n, h in nose if any(_near(h, g, 0.05) for _, g in my_plugs)]
    c = blk.Center()
    my_blk = [(n, s) for n, s in pairb if (s.Center() - c).Length < 4.5 * IN]
    return my_blk + my_poles + my_plugs + my_nose


def main():
    t0 = time.time()
    P = json.load(open(os.path.join(HERE, "out", "params.json")))
    z_alt = P["rocker"]["z_alt"] * IN
    alt_min = int(P["rocker"]["alt_min"])
    items = load(STEP)
    tube = [(n, s) for n, t, s in items if t]
    base = [(n, s) for n, t, s in items if not t]
    ground = [(n, s) for n, s in base if n in GROUND]
    rocker = [(n, s) for n, s in base if n not in GROUND]
    # 1. altitude: the STEP holds the tube at 45 deg
    res = sweep(tube, base, cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt), [a - 45 for a in range(alt_min, 91, ALT_STEP)], "altitude")
    for r in res:
        r["at"], r["from_to"] = r["at"] + 45, [x + 45 for x in r["from_to"]]
    # 2. azimuth: only rocker solids that reach down to the ground board's level can meet it
    zg = max(s.BoundingBox().zmax for _, s in ground)
    low = [(n, s) for n, s in rocker if s.BoundingBox().zmin < zg + NEAR]
    res += sweep(low, ground, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), list(range(0, 360, AZ_STEP)), "azimuth")
    # 3. the same with the clutch levers thrown (drive.module(engaged=False)): these solids replace the STEP's drive modules
    import drive
    hand = []
    for ax in ("alt", "az"):
        for k, (wp, _) in drive.module(P["rocker"], ax, engaged=False).items():
            hand += [(k, sol) for sol in wp.solids().vals()]
    r3 = sweep(tube, hand, cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt), [a - 45 for a in range(alt_min, 91, ALT_STEP)], "altitude, levers thrown")
    for r in r3:
        r["at"], r["from_to"] = r["at"] + 45, [x + 45 for x in r["from_to"]]
    r3 += sweep([(n, s_) for n, s_ in hand if s_.BoundingBox().zmin < zg + NEAR], ground, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1),
                list(range(0, 360, AZ_STEP)), "azimuth, levers thrown")
    static = [(n, s_) for n, s_ in rocker if not (n.startswith("alt_") or n.startswith("az_")) or n in ("alt_rollers", "az_rollers", "alt_lateral_tabs")]
    r3 += sweep([(n, s_) for n, s_ in hand if "lever" in n or "cam" in n], static, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), [0], "levers thrown vs rocker")
    res += r3
    # 4. undrawn heads (from reach_check.py) and the free cable span's slack envelope
    import cables
    rj = os.path.join(HERE, "out", "audit", "reach.json")
    heads = json.load(open(rj)).get("heads", []) if os.path.exists(rj) else []
    stale = os.path.exists(rj) and os.path.getmtime(rj) < os.path.getmtime(STEP)
    hs = [(h["name"], h["tube"], cq.Solid.makeCylinder(h["r"], h["h"], cq.Vector(*h["at"]), cq.Vector(*h["dir"]))) for h in heads]
    t_heads = [(n, s_) for n, t, s_ in hs if t]
    b_heads = [(n, s_) for n, t, s_ in hs if not t]
    env, env_numbers = cables.envelopes(P)
    alts = [a - 45 for a in range(alt_min, 91, ALT_STEP)]
    r4 = sweep(t_heads, base + b_heads, cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt), alts, "altitude, undrawn heads")
    r4 += sweep(tube, b_heads + env, cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt), alts, "altitude, undrawn heads and cable slack")
    for r in r4:
        r["at"], r["from_to"] = r["at"] + 45, [x + 45 for x in r["from_to"]]
    g_heads = [(n, s_) for n, s_ in b_heads if n[5:] in GROUND]
    r_heads = [(n, s_) for n, s_ in b_heads if n[5:] not in GROUND]
    r4 += sweep([(n, s_) for n, s_ in r_heads if s_.BoundingBox().zmin < zg + 0.5 * IN], ground + g_heads, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1),
                list(range(0, 360, AZ_STEP)), "azimuth, undrawn heads")
    r4 += sweep(low, g_heads, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), list(range(0, 360, AZ_STEP)), "azimuth, undrawn heads")
    res += r4
    # 5. setup moves
    moves = setup_moves(tube, base, ground, rocker, z_alt)
    res += moves
    for r in res:
        for (pa, pb, sw), why in OPEN.items():
            if r["kind"] != "expected" and r["moving"].startswith(pa) and r["fixed"].startswith(pb) and r["sweep"].startswith(sw):
                r["kind"], r["why"] = "open", why
    opened = [r for r in res if r["kind"] == "open"]
    bad = [r for r in res if r["kind"] not in ("expected", "open")]
    out = dict(step=os.path.basename(STEP), near_in=NEAR / IN, alt_range_deg=[alt_min, 90], alt_step_deg=ALT_STEP, az_step_deg=AZ_STEP,
               tube_solids=len(tube), base_solids=len(base), seconds=round(time.time() - t0), undrawn_heads=len(heads),
               heads_older_than_step=bool(stale), cable_free_span=env_numbers,
               setup_moves=sorted({r["sweep"] for r in moves} | set(SETUP_NAMES)),
               findings=sorted(bad, key=lambda r: r["min_gap_in"]), open=opened,
               expected=sorted([r for r in res if r["kind"] == "expected"], key=lambda r: r["moving"]),
               ok=not bad)
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "motion_sweep.json"), "w"), indent=1)
    print(f"{len(tube)} tube solids x {len(base)} base solids, alt {alt_min}-90 every {ALT_STEP} deg; {len(low)} low rocker solids x "
          f"{len(ground)} ground solids, az every {AZ_STEP} deg; {out['seconds']} s")
    print(f"{len(res) - len(bad) - len(opened)} expected close pairs, {len(bad)} finding(s), {len(opened)} open")
    for r in opened:
        print(f"  OPEN      {r['sweep']:38s} {r['moving']} / {r['fixed']}  {r.get('detail', '')} from {r['from_to'][0]} to {r['from_to'][1]} in of travel")
    if opened:
        print("            " + opened[0]["why"])
    for r in out["findings"]:
        print(f"  {r['kind']:9s} {r['sweep']:38s} gap {r['min_gap_in']:6.3f} in at {r['at']:>5}  {r['moving']} / {r['fixed']}  {r.get('detail', '')}")
    if stale or not heads:
        print("  NOTE: out/audit/reach.json is missing or older than the STEP: run reach_check.py first for the undrawn heads")
    print(("OK" if not opened else f"OK except {len(opened)} OPEN") if not bad else "FAIL")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
