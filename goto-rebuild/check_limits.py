"""Judge every result in out/ against a stated limit (2026-12-17). Called by check_all.py; writes ../docs/check_report.md. Two layers:
1. sweep: any report with a false "ok", a non-empty fault/clash/overlap list, a NaN, or older than this run's model fails, whatever its script's exit code said
2. LIMITS: the numbers that decide whether the scope works, each with the limit it must meet."""
import json
import math
import os
import re

R = lambda f: json.load(open(f"out/{f}.json"))
OLD = ("box_concept", "bearing_fe/", "glb", "cut_plan/plan")                                # history, or not a check
EMPTY = re.compile(r"(clashes|faults|overlaps|findings|floating|lone_screws|beam_hits|hits)(_in3)?$")
KNOWN = {  # reports that list something on purpose
    "out/upper_cage/fit_report.json:wire_spider_internal_clashes": "the wire spider was dropped",
    "out/upper_cage/fit_report.json:alignment_bar_clashes": "a bench tool; the guide fits the baffle last because of it",
}


def sweep_reports():
    bad, n = [], 0
    ref = os.path.getmtime("out/params.json")
    for d, _, fs in os.walk("out"):
        for f in sorted(fs):
            p = os.path.join(d, f)
            if not f.endswith(".json") or any(o in p for o in OLD) or p.startswith("out/check") or p == "out/params.json":
                continue
            n += 1
            if os.path.getmtime(p) < ref - 1:
                bad.append(f"{p}: older than the model (stale)")

            def walk(v, path):
                if isinstance(v, dict):
                    for k, x in v.items():
                        key = f"{p}:{k}"
                        if key in KNOWN:
                            continue
                        if isinstance(x, bool) and not x and (k == "ok" or k.endswith("_ok")):
                            bad.append(f"{p}: {path}{k} is false")
                        if EMPTY.search(k) and isinstance(x, (list, dict)) and x:
                            bad.append(f"{p}: {path}{k} = {json.dumps(x)[:120]}")
                        walk(x, f"{path}{k}.")
                elif isinstance(v, list):
                    for i, x in enumerate(v):
                        walk(x, f"{path}{i}.")
                elif isinstance(v, float) and not math.isfinite(v):
                    bad.append(f"{p}: {path[:-1]} is not a number")
            walk(json.load(open(p)), "")
    return bad, n


def limits():
    """(group, what, value, '<' or '>', limit, unit)"""
    P, eb, js, bx, bb = R("params"), R("audit/error_budget"), R("audit/joint_stiffness"), R("mirror_box/fe"), R("mirror_box/bearing")
    ro, bs, bal, cc, tol = R("roller_study/report"), R("audit/balance_study"), R("audit/balance"), R("corner_clamp/report"), R("audit/tolerance")
    cj, hj, gr, dr, rf, cf, ft = R("cell/joint_study"), R("secondary_holder/joint_study"), R("rocker/ground_ring_fe"), R("drive/drive_report"), R("rocker/fit_report"), R("cell/fit_report"), R("audit/finder_box")
    hr, ex, mo, jm, at = R("secondary_holder/holder_report"), R("audit/reach"), R("audit/motion_sweep"), R("joint_machining/report"), R("audit/attachment")
    heavy = {q["load"]: q for q in bs["loads"]}
    L = []
    a = lambda *x: L.append(x)
    g = "Holds collimation"
    a(g, "Drift horizon to zenith, all terms one way, every assumption at its bad end, collimated at 45 deg", eb["all_bad_after_45_mm"], "<", 0.5, "mm")
    a(g, "The same, 95 % of 20,000 random scopes, not re-collimated", eb["straight_mm"]["p95"], "<", 0.5, "mm")
    a(g, "Mirror box: difference between the three mesh sizes", max(bx[k]["drift_mm"] for k in ("as drawn", "mesh 0.35", "mesh 0.22")) - min(bx[k]["drift_mm"] for k in ("as drawn", "mesh 0.35", "mesh 0.22")), "<", 0.012, "mm")
    a(g, "Corner joint stiffness by hand, against the 100,000 it must reach", js["by_hand"]["corner_lb_in"], ">", 1.5e5, "lb/in")
    a(g, "Pair block: the load stays this far inside the block's edge", js["pair_resultant_off_centre_in"]["radial_edge"] - js["pair_resultant_off_centre_in"]["radial"], ">", 0.2, "in")
    g = "Strength"
    a(g, "Corner clamp pull per pole over the 46 lb lift on a whole corner", cc["strength"]["per_pole_lb"] / 46, ">", 3, "x")
    a(g, "Corner clamp plate, peak stress (6061 yields at 40)", cc["plate_fe"][1]["peak_ksi"], "<", 26.7, "ksi")
    a(g, "Clamp stud stress (grade 8 proof 120)", cc["strength"]["stud_stress_ksi"], "<", 60, "ksi")
    a(g, "Altitude roller on its strip, 3 g jolt (yields at 276)", ro["alt"]["hertz_3g_MPa"], "<", 276, "MPa")
    a(g, "D bolts and dowels, 3 g jolt, worst one", bb["as drawn, clamped"]["shock3g_lb"], "<", 200, "lb")
    a(g, "Secondary: ball on vee", min(o["hertz_ksi_at_cap"] for o in hj["options"][:1]), "<", 360, "ksi")
    a(g, "Primary joint: spring window, top over bottom", cj["chosen"]["preload_lb"][2] / cj["chosen"]["preload_lb"][0], ">", 2, "x")
    g = "Stiffness and shake"
    side = [q for k, v in bb.items() if k.startswith("as drawn, sideways, strut") and not k.endswith(" 0") for q in v]
    a(g, "Tube yaw on the rocker, slowest at any altitude", min(q["yaw_hz"] for q in side), ">", 12, "Hz")
    a(g, "Tube sway, slowest", min(q["sway_hz"] for q in side), ">", 25, "Hz")
    a(g, "Windup against the altitude drive at 15 deg", bb["as drawn, clamped"]["windup15"], "<", 0.06, "arcsec per in-lb")
    a(g, "Azimuth axis swing from the ground ring", gr["cases"][0]["lean_swing_arcmin"], "<", 3, "arcmin")
    a(g, "Finder tilt against the tube, 15 to 90 deg", ft["drawn_swing_arcmin"], "<", 1, "arcmin")
    g = "Drives and balance"
    a(g, "Altitude gearbox torque margin, heaviest eyepiece", ro["drive"]["alt"]["margin"], ">", 3, "x")
    a(g, "Azimuth gearbox torque margin", ro["drive"]["az"]["margin"], ">", 3, "x")
    a(g, "Altitude brake margin, heaviest eyepiece", heavy["heaviest 2in (Panorama 28)"]["brake_margin"], ">", 2, "x")
    a(g, "Altitude brake margin, heaviest eyepiece and 2x extender", heavy["heaviest 2in + 2x extender"]["brake_margin"], ">", 1.4, "x")
    a(g, "Belt will not skip on its pinion", bs["side"]["ratchet_margin"], ">", 1.3, "x")
    a(g, "Balance study uses the same tube weight as the model", abs(bs["tube_lb"] - bal["tube_lb"]), "<", 0.2, "lb")
    a(g, "Axis position still to correct", abs(bal["axis_shift_still_needed_in"]), "<", 0.1, "in")
    a(g, "Tube stays nose heavy with the lightest normal load", min(heavy["1.25in eyepiece + 1 lb ballast"]["moment"]), ">", ro["preload"]["alt_friction_in_lb"], "in-lb")
    a(g, "Clutch lifts the pinion, in belt tooth depths (0.030 in each)", (dr["cam"]["stroke_in"] - 0.03) / ((dr["cam"]["needed_in"] - 0.03) / 0.12) / 0.030, ">", 2, "x")
    g = "Goes together"
    for k, v in tol["holes that must line up, % of builds where every screw goes in"].items():
        if "REJECTED" not in k:
            a(g, f"Screws go in: {k}", v, ">", 99, "% of 20,000 builds")
    a(g, "Tube drops between its side tabs (birch measured first): failures", tol["tube between the side tabs"]["ply measured, files re-run"]["tube_will_not_drop_in_pct"], "<", 0.5, "%")
    a(g, "Screws that bottom out or barely catch", sum(not v["ok"] for v in tol["screws through birch into metal"].values()), "<", 1, "")
    a(g, "Focus moved by shop errors, 95 %", tol["focus"]["shop_errors_mm"]["p95"], "<", 2, "mm")
    a(g, "Mirror and cell lift out with room to spare", cf["lift_out_clearance_to_top_ring_in"], ">", 0.2, "in")
    a(g, "G-code: deepest cut into a finished block", max(s["check"]["gouge_in"] for s in jm["stations"]), "<", 0.003, "in")
    a(g, "Knobs stay in the secondary's shadow", hr["shadow_r_min_in"] - hr["knob_r_max_in"], ">", 0.05, "in")
    g = "Moves and can be reached"
    a(g, "Collisions over the full travel", len(mo["findings"]) + len(mo["open"]), "<", 1, "")
    a(g, "Screws or knobs no tool or hand can reach", len(ex["findings"]), "<", 1, "")
    a(g, "Parts held by nothing", len(at["floating"]) + len(at["lone_screws"]), "<", 1, "")
    a(g, "Parts drawn through each other", len(at["clashes"]) + len(at["open"]), "<", 1, "")
    a(g, "Solids in the model with broken geometry", at.get("invalid_solids", -1) if at.get("invalid_solids", -1) >= 0 else 99, "<", 1, "")
    return L


OPEN = [
    ("Focus with the coma corrector", "Spare in-travel is +10, 0 or -9 mm depending on a height its maker does not publish", "Measure it on arrival, then fix L"),
    ("Focal length", "63.2 in is from memory; 1 % wrong moves the focus 16 mm", "Torch test to 0.1 in before any pole is cut"),
    ("Corner clamp stiffness", "Needs 100,000 lb/in; hand figure {corner:,.0f}", "Bench test A"),
    ("Push screw thread and tip", "Both stiffnesses are assumed; even with the plate's glue line gone the term is {push_bad} mm", "Look for a dent on the rest button after first collimation"),
    ("Balance point", "Model is good to about +/-0.6 in", "Weigh the finished tube before the D holes and rocker walls"),
    ("Birch thickness", "3.8 % of builds jam if it is not measured first", "Calipers, every sheet"),
    ("Not in any model", "Focuser drawtube play, heat, wind, glue-up warp, the feeds", "First light and scrap cuts"),
]


def judge():
    bad, n = sweep_reports()
    runs = json.load(open("out/check/runs.json")) if os.path.exists("out/check/runs.json") else {}
    bad += [f"{k}.py exited {v['exit']}: see out/check/logs/{k}.log" for k, v in runs.items() if v["exit"]]
    try:
        L = limits()
    except Exception as e:                                                                 # a missing number is a failure, not a pass
        bad.append(f"limits could not be read: {type(e).__name__} {e}")
        L = []
    fails = [x for x in L if not (x[2] < x[4] if x[3] == "<" else x[2] > x[4])]
    f = lambda v: f"{v:,.0f}" if abs(v) >= 1000 else f"{v:.3g}"
    md = ["# Check report", "", "Written by `goto-rebuild/check_all.py` (limits in `check_limits.py`). A pass means the model meets the limit, not that the part has been built.", "",
          f"**{len(runs)} scripts, {n} reports swept, {len(L)} limits: {'ALL PASS' if not bad and not fails else str(len(bad) + len(fails)) + ' FAILED'}.**", ""]
    for b in bad:
        md.append(f"- FAILED: {b}")
    grp = None
    for x in L:
        if x[0] != grp:
            grp = x[0]
            md += ["", f"## {grp}", "", "| Check | Result | Limit | |", "| --- | --- | --- | --- |"]
        md.append(f"| {x[1]} | {f(x[2])} {x[5]} | {'under' if x[3] == '<' else 'over'} {f(x[4])} | {'**FAIL**' if x in fails else 'pass'} |")
    js = R("audit/joint_stiffness")["by_hand"]["corner_lb_in"] if os.path.exists("out/audit/joint_stiffness.json") else 0
    pb = max(s["spring_mm"] for s in R("cell/joint_study")["k_push_sweep"])
    md += ["", "## What no calculation can settle", "", "| Unknown | Why it matters | What settles it |", "| --- | --- | --- |"] + [f"| {a} | {b.format(corner=js, push_bad=pb)} | {c} |" for a, b, c in OPEN]
    open("../docs/check_report.md", "w").write("\n".join(md) + "\n")
    print("\n".join(["FAILED " + b for b in bad] + [f"FAILED {x[1]}: {f(x[2])} {x[5]}, limit {x[3]} {f(x[4])}" for x in fails]))
    print(f"{len(runs)} scripts, {n} reports, {len(L)} limits:", "ALL PASS" if not bad and not fails else "FAULTS")
    return 1 if bad or fails else 0
