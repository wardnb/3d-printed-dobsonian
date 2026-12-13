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

Limits: cables are not modelled; bolt heads that
are not drawn (D bearing bolts, roller-block cross bolts) cannot collide here. Run after dob_model.py (~3 min):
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
    ("az_brake_pad", "az_belt_on_rim"): "brake pad just under the belt",
    ("az_brake_shoe", "az_belt_on_rim"): "brake shoe body passes outside the belt",
    ("az_cam_bracket", "rocker_wall_drive"): "cam bracket foot bolted to the wall",
    ("az_cam_shaft", "rocker_wall_drive"): "cam shaft in its bracket beside the wall",
    ("alt_bearing", "alt_arm_plate"): "arm plates 0.16 in off the D's outer face (nearer by the arm's swing with the lever thrown)",
    ("alt_bearing", "alt_jack_bearing"): "jackshaft bearing flange beside the D",
}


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
    bad = [r for r in res if r["kind"] != "expected"]
    out = dict(step=os.path.basename(STEP), near_in=NEAR / IN, alt_range_deg=[alt_min, 90], alt_step_deg=ALT_STEP, az_step_deg=AZ_STEP,
               tube_solids=len(tube), base_solids=len(base), seconds=round(time.time() - t0),
               findings=sorted(bad, key=lambda r: r["min_gap_in"]), expected=sorted([r for r in res if r["kind"] == "expected"], key=lambda r: r["moving"]),
               ok=not bad)
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "motion_sweep.json"), "w"), indent=1)
    print(f"{len(tube)} tube solids x {len(base)} base solids, alt {alt_min}-90 every {ALT_STEP} deg; {len(low)} low rocker solids x "
          f"{len(ground)} ground solids, az every {AZ_STEP} deg; {out['seconds']} s")
    print(f"{len(res) - len(bad)} expected close pairs, {len(bad)} finding(s)")
    for r in out["findings"]:
        print(f"  {r['kind']:9s} {r['sweep']:24s} gap {r['min_gap_in']:6.3f} in at {r['at']:4d} deg  {r['moving']} / {r['fixed']}")
    print("OK" if not bad else "FAIL")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
