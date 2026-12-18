"""
Machining review (2026-12-17, Nick: "have you simulated the entire process of cutting and assembling"). Step 1 of 3: every made part as a
machinist would see it: what it is cut from, on which machine, how it is held, how many times it is turned over, what to watch.

Run after the export scripts:  .venv/bin/python machining_review.py   -> ../docs/machining.md, out/audit/machining.json; exit 1 on a fault.
It stops if a part in the STEP has neither a route here nor an entry in BOUGHT, if a DXF belongs to no route, if a roller block cannot seat
in the opening a 1/4 in bit really leaves, or if the bar stock is cut up for more than its length.
Setups are counted per part: once clamped = 1. They are a judgement, not a simulation; nothing here proves a feed, a clamp or a tool length.
"""
import glob
import json
import math
import os
import re
import sys

from shapely import affinity
from shapely.geometry import Polygon, box as sbox

from cut_plan import dxf_poly

MILL, SAW, DRILL, TURN, HAND, PRINT = "AltMill", "saw", "drill press", "rotary axis", "hand", "3D printer"
TAPE = "tape + CA on the spoilboard"
TABS = "screws in the waste + tabs"
VISE = "vise"
# group, part, STEP names, files, qty, stock, machines, setups each, held, watch
R = []


def r(group, part, rx, files, qty, stock, mach, setups, held, watch=""):
    R.append(dict(group=group, part=part, rx=rx, files=files.split(), qty=qty, stock=stock, mach=mach, setups=setups, held=held, watch=watch))


g = "Birch"
r(g, "Altitude D, inner layer", "alt_bearing_(drive|plain)", "rocker/bearing_layer", 2, "18 mm", [MILL], 1, TABS, "Cut the rim 0.03 oversize")
r(g, "Altitude D, outer layers + final rim pass", "alt_bearing_(drive|plain)", "rocker/bearing_outer_drive rocker/bearing_outer_plain", 2, "18 mm", [MILL], 2, TABS + "; then the two 3/8 dowels",
  "Glue the layers on the dowels, then one rim pass 1.42 deep with a 1/2 x 1-1/2 bit: the roller strip straddles the glue line. Engrave the scale in that setup")
r(g, "Mirror box sides", "mirror_cage_sides", "rocker/box_side_drive rocker/box_side_plain", 2, "18 mm", [MILL], 2, TABS, "Two faces: dado inside, bushing seats and countersinks outside. Register the flip on two of the through holes")
r(g, "Mirror board", "mirror_cage_board", "rocker/box_mirror_board", 1, "18 mm", [MILL], 1, TABS, "Cut AFTER measuring the dado fit on scrap")
r(g, "Box top ring", "mirror_cage_ring", "rocker/box_top_ring", 1, "18 mm", [MILL], 1, TABS)
r(g, "Box walls, lid, bottom cover", "mirror_cage_walls", "rocker/box_wall_front rocker/box_wall_back rocker/case_bottom_cover rocker/case_lid", 4, "6 and 12 mm", [MILL], 1, TABS, "Thin ply lifts: screws every 8 in")
r(g, "Box cleats and pads", "mirror_cage_cleats", "", 9, "18 mm offcuts", [SAW], 1, HAND, "Saw list below: until this review they were on no cut list")
r(g, "Rocker walls", "rocker_wall_(drive|plain)", "rocker/rocker_wall_drive rocker/rocker_wall_plain", 2, "18 mm", [MILL], 2, TABS, "Countersinks on both faces of the plain wall. Roller notches now have corner reliefs")
r(g, "Rocker floor", "rocker_floor", "rocker/rocker_floor", 1, "18 mm", [SAW, MILL], 1, TABS, "24.06 wide from a 24-3/8 strip: rip it, do not profile it")
r(g, "Rocker ends, gussets", "rocker_(ends|gussets)", "rocker/rocker_end rocker/rocker_gusset", 6, "18 mm", [MILL], 1, TABS)
r(g, "Ground board: hub, arms, ring, lower ring", "ground_", "rocker/ground_hub rocker/ground_arm rocker/ground_ring_third rocker/ground_ring_lower", 10, "18 mm", [MILL], 1, TABS)
r(g, "Battery shelf, cheeks, electronics lids", "battery_shelf|electronics_lids", "rocker/battery_shelf rocker/battery_shelf_cheek rocker/electronics_lid_front rocker/electronics_lid_rear", 5, "12 and 6 mm", [MILL], 1, TABS, "Cheeks: pilots in the back edge by hand")
g = "Aluminium plate"
r(g, "Cage rings", "cage_ring", "upper_cage/ring_lower upper_cage/ring_upper", 2, '1/4 x 21" disc (bought)', [MILL], 1, TAPE, "Only 0.25 in of disc outside the ring: cut the ring LAST, after the small parts and the arc slots, never screw the rim")
r(g, "Focuser board", "cage_focuser_board", "upper_cage/focuser_board", 1, "ring centre", [MILL], 1, TAPE)
r(g, "Cell triangles", "cell_triangles", "cell/cell_triangle", 3, "ring centre", [MILL, DRILL], 2, TAPE, "Ball seat countersunk from the other face")
r(g, "Finder cradle plates, spacers, yoke", "boxfinder_(cradle|adjuster)", "upper_cage/finder_", 5, "ring centre, 1/2 plate", [MILL, DRILL], 2, TAPE, "Yoke and spacers: tapped holes in the edges")
r(g, "Drive arm plates", "a(lt|z)_arm_plate_", "drive/drive_arm_plate_", 4, "ring centre", [MILL], 1, TAPE, "Motor slots 0.15 wide: 1/8 bit. Four different plates: engrave the name")
r(g, "Drive base plate, strip, brake rockers, cam disc, handle", "alt_base_plate|az_base_bracket|a(lt|z)_brake_rocker|az_cam$|az_cam_lever", "drive/alt_base_plate drive/az_base_bracket drive/brake_rocker_ drive/az_cam_disc drive/az_cam_handle", 6, "ring centre", [MILL], 1, TAPE, "Base plate only: countersinks on both faces")
r(g, "Cam cheeks, track, flange plates, tabs", "alt_cam_lever|az_track|az_flange_plates|alt_lateral_tabs", "drive/alt_cam_cheek rocker/az_track_quarter rocker/az_flange_plate rocker/alt_lateral_tab", 14, "1/8 x 12 x 48 plate", [MILL], 1, TAPE, "Track screws now sit beside the roller path, not under it")
r(g, "Cell frame", "cell_frame", "cell/cell_frame", 1, "1/2 x 17 x 18 (bought)", [MILL], 2, TABS, "Holes, slots, countersinks and counterbores all from the underside; second setup only to face the insert holes")
r(g, "Secondary carrier, gluing jig", "secondary_carrier$", "secondary_holder/carrier secondary_holder/jig_", 3, "ring centre, 1/2 plate", [MILL], 1, TAPE)
r(g, "Corner clamp plates", "corner_forks", "corner_clamp/corner_clamp_plate", 3, "3/8 x 2-1/2 bar", [MILL], 1, TAPE, "Chamfer the plug slots on the same face")
g = "Blocks"
r(g, "Corner blocks", "corner_blocks", "", 3, "2-1/4 square (bought)", [MILL], 3, VISE, "Top up: stud hole, then both leaning cups in one 3D program with the block flat (no fixture since 2026-12-18). Underside taps. Corner trim last. Waits for L")
r(g, "Pair blocks", "pair_blocks", "", 3, "1-3/4 square (bought)", [MILL], 4, "vise, then two printed fixtures", "Waits for L")
r(g, "Altitude roller blocks", "alt_roller_blocks", "", 4, "1-1/2 x 2 bar", [MILL, DRILL], 4, VISE, "Slot 1.19 deep: 1/4 x 1-1/2 bit. Near cheek 0.625, far cheek 27/64 tapped 1/2-13. The arched top is looks only")
r(g, "Azimuth roller blocks", "az_roller_blocks", "", 4, "1-1/2 x 2 bar", [MILL, DRILL], 3, VISE, "As above, no saddle")
r(g, "Cage posts", "cage_struts", "", 4, "3/4 square (bought)", [SAW, DRILL], 3, "printed end caps and side trough, in the drill press vise", "All six posts and rails the same length within 0.003: gang them and face the ends together. End taps: printed drill guide")
r(g, "Focuser rails", "cage_board_rails", "", 2, "3/4 x 1-1/4 (bought)", [SAW, MILL, DRILL], 4, "vise for the mill; printed end cap and side trough to drill", "Rip to 1/2")
r(g, "Cell load posts", "cell_edge_posts", "", 2, "5/8 x 2 bar: NOT BOUGHT", [SAW, MILL, DRILL], 3, VISE, "Were nested as 1/2 plate parts by mistake")
r(g, "Cell guard posts", "cell_guard_posts", "", 3, "3/4 square (bought)", [MILL, DRILL], 2, VISE)
r(g, "Cell stiffening bars", "cell_ribs", "cell/cell_stiffening_bars", 5, "1/2 x 3/4 bar", [SAW, DRILL], 2, VISE, "Drill through the frame as a template. 90 deg ball seat in the top of each arm bar at r 4.14")
r(g, "Spring, tail, park, striker, follower blocks, cam bracket, brake shoes and bracket", "alt_(spring_block|tail_block|park_block|brake_shoe)$|az_(tail_block|brake_striker|cam_bracket|brake_shoe|brake_bracket)$", "drive/az_cam_bracket drive/brake_shoe_ drive/az_brake_bracket", 9, "offcuts on hand", [MILL, DRILL], 2, VISE)
r(g, "Wall angle, spring anchor", "az_bracket_leg|az_spring_post", "", 2, "bought angle", [SAW, DRILL], 2, VISE)
r(g, "Vee plate", "secondary_vee_plate", "secondary_holder/vee_plate", 1, "3/16 O1", [MILL], 2, VISE, "Steel: light cuts. Harden after milling")
r(g, "Secondary body", "secondary_body", "", 1, "3 round (bought)", [SAW, MILL, DRILL], 3, "vise with V jaws for the top, then the printed wedge, bolted through the body's own threads", "Drill and tap the top first: those threads hold it on the wedge for the 45 deg face")
g = "Blocks"
r(g, "Corner clamp test block", "", "", 1, "1-3/4 square (bought), the last 3.4 in", [MILL, DRILL], 2, VISE, "Straight cups: no tilted fixture and no final pole length. First run of the cup G-code")
r(g, "Push plates", "cell_(push_plates)", "cell/push_plate", 3, "1/4 x 2 steel flat bar, 9 in (to buy)", [SAW, DRILL], 1, VISE, "Steel: sawn and drilled, not routed. Tapped 1/4-20 and 4 x #10-32. The DXF is a 1:1 drilling pattern")
g = "Round parts"
r(g, "Pole plugs", "pole_plugs", "", 6, "1-3/8 round (bought)", [TURN], 1, "chuck + centre", "The clamp lip and 60 deg cone in one setup")
r(g, "Cage diagonals", "cage_diagonal_rods", "", 6, "1/2 round: NOT BOUGHT", [SAW, DRILL], 3, "printed saw sleeve, then the printed drill block", "Saw both ends without turning the rod: the flats must be parallel. Holes 0.38 deep at most")
r(g, "Side struts", "d_strut_rods", "", 2, "3/4 round: NOT BOUGHT", [SAW, DRILL], 4, "printed saw sleeve (left and right), then two printed drill blocks", "Cut the ring end to fit on the scope: its flat is turned 49 deg from the other")
r(g, "Spider hub", "quad_hub", "", 1, "3 round (bought)", [MILL, DRILL, HAND], 3, "vise with V-jaws", "Bore and outline can be milled, no lathe. Vane slots: hacksaw up to 0.035 wide is fine, epoxy fills it and the pins locate")
r(g, "Pivot plate, bearing housing", "pivot_plate$|pivot_housing", "", 2, "slices of stock on hand", [MILL], 1, VISE, "Bores can be milled")
r(g, "Pivot balls of the cell", "cell_pivots", "", 3, "3/8 steel balls (to buy)", [HAND], 1, "bonded into the arm bars", "No post since 2026-12-17: the seat is cut in the bar")
r(g, "Spacers, studs, shafts (sheet 9)", "a(lt|z)_pivot_spacer|a(lt|z)_standoff|alt_pivot_bolt|alt_guide_rod|alt_brake_pivot_spacer|az_tail_spacer|az_cam_shaft|pivot_stud", "", 16, "rod", [SAW, DRILL], 2, "printed rod block on the drill press", "No turning: leave the rod at its bought diameter (3/4 for 0.70, 5/8 for 0.60), drill the bore on centre, face the ends square and gang parts that must match in length. Threads on the pivot stud: 3/8-16 die")
r(g, "Ballast, trunk posts, pointer", "cage_ballast_weight|trunk_post|alt_scale_pointer", "", 4, "brass, 3/8 rod", [SAW, DRILL], 2, VISE)
r(g, "Carbon poles", "truss_poles", "", 6, "Rock West 45562 (bought)", [SAW], 1, "printed saw sleeve", "Abrasive or diamond blade, wet, mask. Waits for L")
g = "Other"
r(g, "Spider vanes", "quad_vanes", "", 4, "0.020 stainless strip", [HAND], 1, "between two bars", "Shear and file")
r(g, "Roller strips", "track_(plain|drive)", "", 2, "1/16 x 5/8 bar", [HAND], 1, "strap clamp on the rim", "Bond after the final rim pass")
r(g, "Cell pads, brake pads", "cell_pads|a(lt|z)_brake_pad", "", 11, "Delrin, cork", [SAW, DRILL], 1, HAND)
r(g, "Alignment bar (a tool)", "", "", 1, "1/2 square (to buy)", [SAW, DRILL], 3, VISE, "Never left on the scope")
r(g, "Baffle and clips", "cage_baffle(_clips)?$", "", 9, "Kydex, ASA", [HAND, PRINT], 1, HAND)

BOUGHT = r"feet$|foot_studs|.*_screws?(_\d)?$|.*_bolts?$|.*_nut$|.*_head$|.*_belt_on_rim|.*_rollers$|.*_axles$|.*pinion.*|.*pulley.*|.*jack.*|.*_motor.*|.*spring.*|.*_pin$|.*_pins$|.*knobs?$|.*switch$|az_enc_.*|elec_.*|battery$|cable_.*|primary_mirror|secondary_mirror|secondary_balls|secondary_bolt_stack|.*dowels$|cell_(fan|push_pads|bushings)|mirror_cage_feet|cage_ballast_stud|boxfinder_waypoint|feather_touch|eyepiece|box_usb_hub|corner_(studs|levers)|quad_studs"

# bars: stock length, [(cut, n)], kerf 0.12 in
BARS = {"1-3/4 square": (20, [(3.70, 3), (2.4, 1), (0.95, 1), (0.85, 1), (0.4, 1), (3.25, 1)]), "3/4 x 1-1/4": (36, [(7.6, 2), (1.5, 1), (0.7, 2), (0.5, 1), (1.6, 1)]),
        "3 round": (6, [(2.5, 1), (1.15, 1), (0.6, 1)]), "2-1/4 square": (12, [(3.70, 3)]), "3/4 square": (48, [(7.6, 4), (4.15, 3)]), "1-1/2 x 2": (18, [(2.3, 4), (1.6, 4)]),
        "1-3/8 round": (48, [(4.1, 6)]), "1/2 round, 12 in": (12, [(1.0, 3)]), "1/2 round, 72 in": (72, [(10.0, 6)]), "3/4 round": (24, [(9.6, 2)]), "5/8 x 2": (12, [(3.95, 2)])}


def opening(poly, rad):
    return poly.buffer(-rad, 32).buffer(rad, 32)


def seats():
    """Can each roller block sit in the wall notch / floor cutout that a 1/4 in bit really cuts?"""
    G = json.load(open("out/params.json"))["rocker"]
    out = {}
    for side in ("drive", "plain"):
        w = dxf_poly(f"out/rocker/rocker_wall_{side}_18mm-birch.dxf")
        b = w.bounds
        free = opening(w.envelope.buffer(2).difference(w), 0.1249)
        for a in (G["pad_angle"], -G["pad_angle"]):
            blk = affinity.rotate(sbox(-G["blk_l"] / 2, -G["r_notch"] + 0.002, G["blk_l"] / 2, -G["r_notch"] + 0.45), a, origin=(0, 0))
            blk = affinity.translate(blk, (b[0] + b[2]) / 2, b[1] + G["h_alt"] if "h_alt" in G else 0)
            out[f"{side} wall {a:+.0f}"] = round(blk.difference(free).area, 5)
    return out


def saw_list():
    import assembly_audit as A
    n = {}
    for x in A.load(A.STEP):
        if x[0] == "mirror_cage_cleats":
            s = x[2]
            # the tube leans in the STEP: measure in the tube frame (45 deg about X)
            q = s.rotate(s.Center(), s.Center() + __import__("cadquery").Vector(1, 0, 0), 45).BoundingBox()
            k = tuple(sorted(round(v / 25.4, 2) for v in (q.xlen, q.ylen, q.zlen)))
            n[k] = n.get(k, 0) + 1
    return n


def main():
    import assembly_audit as A
    faults = []
    names = sorted({x[0] for x in A.load(A.STEP)})
    for n in names:
        if not any(re.match(q["rx"], n) for q in R) and not re.match(BOUGHT, n):
            faults.append(f"no route and not bought: {n}")
    for q in R:
        if not any(re.match(q["rx"], n) for n in names):
            faults.append(f"route matches no part in the model: {q['part']}")
    used = set()
    allf = [os.path.relpath(f, "out") for f in glob.glob("out/*/*.dxf") if "joint_machining" not in f]
    for q in R:
        for p in q["files"]:
            m = [f for f in allf if f.startswith(p)]
            if not m:
                faults.append(f"{q['part']}: no DXF {p}")
            used |= set(m)
    faults += [f"DXF in no route: {f}" for f in sorted(set(allf) - used)]
    st = seats()
    faults += [f"roller block does not seat: {k} ({v} in2)" for k, v in st.items() if v > 0.0005]
    bars = {}
    for k, (L, cuts) in BARS.items():
        need = sum((c + 0.12) * n for c, n in cuts)
        bars[k] = (L, round(need, 1))
        if need > L:
            faults.append(f"bar {k}: {need:.1f} in needed of {L}")
    cl = saw_list()
    parts, ops = sum(q["qty"] for q in R), sum(q["qty"] * q["setups"] for q in R)
    tp, ts = [sum(q["qty"] * (q["setups"] if i else 1) for q in R if TURN in q["mach"]) for i in (0, 1)]
    js = dict(parts=parts, setups=ops, turned_parts=tp, turned_setups=ts, seats=st, bars=bars, cleats={"x".join(map(str, k)): v for k, v in cl.items()}, faults=faults)
    json.dump(js, open("out/audit/machining.json", "w"), indent=1)
    md = ["# Machining review, part by part", "",
          "Written by `goto-rebuild/machining_review.py` (2026-12-17); edit the routes there, not here. It is step 1 of three: machining, then build order and",
          "tolerances, then a shop guide. **A setup is one clamping.** The counts are a judgement, not a simulation: no feed, clamp or tool length was tested,",
          "and only the corner and pair blocks have G-code.", "",
          f"**{parts} made parts, about {ops} setups.** {tp} of the parts ({ts} setups) need the rotary axis (Nick, 2026-12-17: no lathe; drill press and rotary on hand).", ""]
    for grp in dict.fromkeys(q["group"] for q in R):
        md += [f"## {grp}", "", "| Part | Qty | From | Machine | Setups each | Held by | Watch |", "| --- | --- | --- | --- | --- | --- | --- |"]
        md += [f"| {q['part']} | {q['qty']} | {q['stock']} | {', '.join(q['mach'])} | {q['setups']} | {q['held']} | {q['watch']} |" for q in R if q["group"] == grp] + [""]
    md += ["## Saw list: box cleats and pads (18 mm offcuts)", "", "| Size, in | Qty |", "| --- | --- |"] + [f"| {' x '.join(f'{v:.2f}' for v in k)} | {v} |" for k, v in sorted(cl.items())]
    md += ["", "## Bar stock", "", "| Bar | Length bought | Needed, with saw cuts |", "| --- | --- | --- |"] + [f"| {k} | {a} in | {b} in |" for k, (a, b) in bars.items()]
    md += ["", NOTES]
    open("../docs/machining.md", "w").write("\n".join(md).rstrip() + "\n")
    print(json.dumps(js, indent=1))
    print("FAULTS" if faults else "OK")
    sys.exit(bool(faults))


NOTES = open("machining_notes.md").read() if os.path.exists("machining_notes.md") else ""
if __name__ == "__main__":
    main()
