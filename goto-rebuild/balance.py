"""Balance of the tube about the altitude axis, from the SOLIDS in out/dob16_alt45.step  (2026-12-13)

dob_model.py solves the mirror-to-axis distance with seven lumped weights; that list had fallen behind the design
(no focuser, no socket blocks, gib clamps, collars, baffle, hub, cable; cell 4.9 lb instead of ~7). This weighs every
tube solid (volume x a density by name, or a stated weight for bought items) and reports
  - total weight and the moment about the altitude axis along the tube (+ = top heavy) and across it,
  - how far the axis must move along the tube to balance (= the change to P["mirror_face_below_axis"]),
  - the moment per pound at the eyepiece, for choosing the bias (Backlash decision: any bias > ~11 in-lb, one sign).
ASSUMED: every density, the box (not weighed), the shroud (not a solid: 0.8 lb at mid-truss), the eyepiece load.
Writes out/audit/balance.json. Run after dob_model.py.
"""
import json, re, sys, collections
import cadquery as cq
import motion_sweep as ms

IN = 25.4
AL, STEEL, PLY, CF, GLASS = 0.0975, 0.284, 0.0243, 0.056, 0.081
P = json.load(open("out/params.json"))
PP = P["params"]
# first match wins: (pattern, density lb/in3 or None, fixed total lb or None, note)
RULES = [
    (r"primary_mirror", None, PP["mirror_lb"], "MEASURED 2026-12-13"),
    (r"cell_pads", 0.051, None, "Delrin"),
    (r"cell_fan", None, 0.20, "80 mm fan"),
    (r"cell_(collimation_bolts|disc_springs|push_pads)", STEEL, None, ""),
    (r"cell_push_screws", 0.12, None, "steel screw + phenolic knob, mixed"),
    (r"cell_(bushings|push_inserts)", 0.31, None, "bronze / brass"),
    (r"cell_", AL, None, ""),
    (r"mirror_cage_liner", None, 0.0, "plastic baffle sheet: inside the measured cage weight"),
    (r"mirror_cage_tubes", None, 3.9, "3 stubs 45 x 2.5 mm + 7 spacers, drawn solid: weight from the tube sections"),
    (r"mirror_cage", None, 13.0, "MEASURED 2026-12-13: cage with baffle, feet, bolts and 7 spacers 13.2 lb by subtraction (38.4 - mirror 23.0 - triangle 2.2); here minus the spacers (1.9, in mirror_cage_tubes) and hooks (0.2), plus the two new back wings (1.9, ASSUMED density)"),
    (r"alt_bearing", PLY, None, ""),
    (r"d_strut_tubes", None, 0.15, "two 5/8 x 0.058 tubes, drawn solid"),
    (r"alt_belt", 0.045, None, ""),
    (r"(cage_waypoint_finder|boxfinder_waypoint)", None, 1.14, "515 g measured"),
    (r"cage_baffle$", 0.049, None, "Kydex"),
    (r"(cage|box)_usb_hub", None, 0.30, "ASSUMED"),
    (r"cage_.*screws|boxfinder_screws|quad_studs|quad_vanes|secondary_(vee_plate|balls|push_screws|plate_screws|centre_bolt|bolt_stack)|head_screws_and_board_pins|pair_dowels", STEEL, None, ""),
    (r"feather_touch", None, 2.15, "Feather Touch + BA20FL base + screws, 974 g MEASURED 2026-12-13"),
    (r"eyepiece", None, PP["eyepiece_lb"], "eyepiece + ES coma corrector (P['eyepiece_lb'])"),
    (r"secondary_mirror", GLASS, None, ""),
    (r"cable_trunk", 0.04, None, "ASSUMED"),
    (r"truss_poles", CF, None, ""),
    (r"pair_knobs", 0.10, None, "stud + plastic knob, mixed"),
    (r"gib_clamps", 0.16, None, "steel gib and plate, Al spacer, plastic knob: mixed, ASSUMED"),
    (r".*", AL, None, ""),
]
EXTRA = [("shroud (not a solid)", 0.8, None, "ASSUMED, at mid-truss")]


def main():
    z_alt = P["rocker"]["z_alt"] * IN
    A0, A1 = cq.Vector(0, 0, z_alt), cq.Vector(1, 0, z_alt)
    agg = collections.OrderedDict()
    for n, t, s in ms.load(ms.STEP):
        if not t:
            continue
        s = s.rotate(A0, A1, 45)                                  # tube at the zenith: z = along the tube from the axis
        v, c = s.Volume() / IN ** 3, s.Center()
        a = agg.setdefault(n, [0.0, 0.0, 0.0])
        a[0] += v; a[1] += v * c.y / IN; a[2] += v * (c.z - z_alt) / IN
    rows, W, Mz, My = [], 0.0, 0.0, 0.0
    for n, (v, vy, vz) in agg.items():
        for pat, rho, fixed, note in RULES:
            if re.match(pat, n):
                break
        lb = fixed if fixed is not None else v * rho
        rows.append(dict(part=n, lb=round(lb, 2), along_in=round(vz / v, 2), across_in=round(vy / v, 2), note=note))
        W += lb; Mz += lb * vz / v; My += lb * vy / v
    zs = [r["along_in"] for r in rows if r["part"] == "truss_poles"][0]
    for n, lb, _, note in EXTRA:
        rows.append(dict(part=n, lb=lb, along_in=zs, across_in=0.0, note=note)); W += lb; Mz += lb * zs
    ep = [r for r in rows if r["part"] == "eyepiece"][0]
    light = PP.get("eyepiece_light_lb", ep["lb"])
    M_light = Mz - (ep["lb"] - light) * ep["along_in"]
    W_move = W - sum(r["lb"] for r in rows if re.match(r"alt_|track_|trunk_post", r["part"]))   # the bearings stay on the axis
    s_now = P["checks"]["mirror_face_below_axis_in"]
    groups = collections.OrderedDict()
    for r in rows:
        g = ("mirror" if r["part"] == "primary_mirror" else "cell" if r["part"].startswith("cell_") else
             "box" if r["part"].startswith("mirror_cage") else "finder + hub on the box" if re.match(r"boxfinder|box_usb", r["part"]) else "bearings + track" if re.match(r"alt_|track_", r["part"]) else
             "sockets, clamps, collars" if re.match(r"socket|gib|stub|head_screws", r["part"]) else
             "poles, plugs, pair blocks, shroud, cable" if re.match(r"truss|pole|pair|shroud|cable|trunk", r["part"]) else
             "focuser + eyepiece + corrector" if re.match(r"feather|eyepiece", r["part"]) else "cage, spider, secondary, finder, hub")
        a = groups.setdefault(g, [0.0, 0.0]); a[0] += r["lb"]; a[1] += r["lb"] * r["along_in"]
    out = dict(tube_lb=round(W, 1), moment_along_in_lb=round(Mz, 1), moment_across_in_lb=round(My, 1),
               moment_light_eyepiece_in_lb=round(M_light, 1), bias_wanted_in_lb=PP.get("balance_bias_in_lb", 0.0),
               mirror_face_below_axis_now_in=s_now,
               axis_shift_still_needed_in=round((M_light - PP.get("balance_bias_in_lb", 0.0)) / W_move, 2),
               in_lb_per_lb_at_eyepiece=ep["along_in"],
               groups={g: dict(lb=round(a[0], 1), cg_along_in=round(a[1] / a[0], 1), moment_in_lb=round(a[1])) for g, a in groups.items()},
               parts=rows)
    json.dump(out, open("out/audit/balance.json", "w"), indent=1)
    for g, d in out["groups"].items():
        print(f"  {g:42s} {d['lb']:6.1f} lb  at {d['cg_along_in']:6.1f} in  {d['moment_in_lb']:+7d} in-lb")
    print(f"tube {W:.1f} lb; moment about the altitude axis {Mz:+.0f} in-lb along the tube (+ = top heavy), {My:+.0f} across it")
    print(f"with the lightest eyepiece load ({light} lb) {M_light:+.0f} in-lb; wanted {out['bias_wanted_in_lb']:+.0f}; "
          f"mirror face {s_now} in below the axis, axis still to move {out['axis_shift_still_needed_in']:+.2f} in toward the sky")
    print(f"1 lb at the eyepiece = {ep['along_in']:.0f} in-lb")
    return out


if __name__ == "__main__":
    main()
