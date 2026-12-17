"""
Stacked shop errors (2026-12-17; step 2 of "simulate the whole build"). Every part is given a plausible error, the scope is put together
20,000 times, and each fit that must work is checked.   .venv/bin/python tolerance_study.py  -> out/audit/tolerance.json

T holds the errors, as +/- limits taken as 2 sigma of a normal spread. ALL ASSUMED (nobody has measured this shop). RIGID: every part, except the
poles in bending. NOT in here: glue-up warp, birch moving with the weather, tool deflection, mistakes.
"""
import json
import math

import numpy as np

import truss_joints as tj

P = json.load(open("out/params.json"))
G, PR = P["rocker"], P["params"]
N = 20000
rng = np.random.default_rng(16)
T = dict(cnc=0.008,           # a CNC edge or hole in birch or plate, from its datum
         hole=0.003,          # holes of one pattern drilled in one CNC setup, against each other, in metal
         hole_ply=0.006,      # the same in birch
         guide=0.008,         # hole drilled through a printed guide or a mating part
         ply_raw=0.020,       # 18 mm birch against 0.709, not measured
         ply=0.005,           # sheet to sheet, after measuring and re-running with the real thickness
         glue=0.004,          # one glue line
         panel=0.020,         # a glued panel's position (walls on the floor, sides on the mirror board)
         hand=0.015,          # hole drilled by hand or on the drill press to a mark
         saw=0.015,           # sawn length
         block=0.005,         # milled block
         bond=0.010,          # pole length after bonding the plugs (cut + glue)
         fixture_deg=0.30,    # printed wedge fixture's angle
         flat=0.020,          # birch ring or floor out of flat, at a roller
         fl_pct=1.0)          # mirror focal length: f/3.95 from Nick's memory, 0.01 of f-ratio = 0.25 %
n = lambda k, size=N: rng.normal(0, T[k] / 2, size)
q = lambda a: dict(p50=round(float(np.percentile(np.abs(a), 50)), 4), p95=round(float(np.percentile(np.abs(a), 95)), 4), worst=round(float(np.abs(a).max()), 4))
out = dict(tolerances=T)


def lateral(ply):
    """Tube dropped between the four side tabs; roller on its strip."""
    t = lambda: rng.normal(0, T[ply] / 2, N)
    s, d, w = t(), t(), t()                                                        # sides, D layers, walls: one sheet each
    half = {}
    for side in "ab":
        box_half = n("cnc") + n("block") + s + n("glue") + n("panel") / 2           # board half width, dado depth, side thickness, seating
        d_out = box_half + 2 * d + n("glue") * 1.4                                 # the D's outer face
        blk = n("panel") + w / 2 + n("cnc") + rng.uniform(-0.0105, 0.0105, N)      # wall's place, block on the wall (0.021 loose in its saddle)
        tab = blk + n("block") * 1.4
        strip = box_half + d + n("hand")                                           # strip bonded to a line
        half[side] = (tab - d_out, strip - blk)
    total = 2 * G["tab_clear"] + half["a"][0] + half["b"][0]
    rol = np.maximum(np.abs(half["a"][1]), np.abs(half["b"][1])) + np.maximum(total, 0) / 2
    margin = ((G["bands"]["track"][1] - G["bands"]["track"][0]) - G["roller_w"]) / 2
    off = abs(G["bearing_x_in"] + sum(G["bands"]["track"]) / 2 - G["pad_x"])
    return dict(side_play_total_in=dict(nominal=2 * G["tab_clear"], p5=round(float(np.percentile(total, 5)), 3), p95=round(float(np.percentile(total, 95)), 3)),
                tube_will_not_drop_in_pct=round(float((total < 0.01).mean() * 100), 1), roller_edge_to_strip_edge_in=dict(nominal=round(margin - off, 3), p5=round(float(np.percentile(margin - off - rol, 5)), 3)),
                yaw_play_arcmin_p95=round(math.degrees(np.percentile(total, 95) / (2 * 14 * math.sin(math.radians(30)))) * 60, 1))


out["tube between the side tabs"] = {"ply not measured": lateral("ply_raw"), "ply measured, files re-run": lateral("ply")}


def truss():
    legs = []
    for t in tj.TOPS:
        for side in (-1, 1):
            A, B = (np.array(p, float) for p in tj.node_points(t, side))
            legs.append((A, B))
    A = np.array([a for a, _ in legs]); B = np.array([b for _, b in legs])
    c = A.mean(0)
    u = (A - B) / np.linalg.norm(A - B, axis=1)[:, None]
    J = np.hstack([u, np.cross(A - c, u)])                                          # leg stretch per (shift, rotation) of the cage
    print("truss condition number", round(np.linalg.cond(J), 1))
    e = rng.normal(0, T["bond"] / 2, (N, 6)) + rng.normal(0, T["block"] / 2, (N, 6)) + np.einsum("ij,nij->ni", u, rng.normal(0, T["cnc"] / 2, (N, 6, 3)))
    x = np.linalg.solve(J, e.T).T
    L = float(np.linalg.norm(A - B, axis=1).mean())
    ang = math.radians(T["fixture_deg"])
    I = math.pi / 64 * (PR["truss_pole_od"] ** 4 - PR["truss_pole_id"] ** 4)
    k = 3 * 13.3e6 * I / L ** 3
    miss = L * ang
    return dict(cage_height_in=q(x[:, 1]), cage_off_centre_in=q(np.hypot(x[:, 0], x[:, 2])), cage_tilt_mrad=q(1e3 * np.hypot(x[:, 3], x[:, 5])), cage_turn_mrad=q(1e3 * x[:, 4]),
                pole_end_misses_its_cup_by_in=round(miss, 3), side_push_to_seat_it_lb=round(k * miss, 1), mirror_re_aim_mrad=q(1e3 * np.hypot(x[:, 0], x[:, 2]) / abs(P["frame"]["y_sec"] - P["frame"]["y_mirror"]))), x[:, 1]


out["truss"], dy = truss()


def focus():
    """Focal plane against the focuser, mm. Minus = the corrector cannot reach it. The in-travel spare is set by H, unknown until the corrector is measured."""
    fl = P["checks"]["focal_length_in"]
    cage = n("saw") * 0.3 + n("cnc") + dy                                           # secondary height, board
    mir = n("panel") + 0.02 * rng.uniform(-1, 1, N)                                 # mirror height on its push screws
    known = (cage - mir) * 25.4
    unk = known + rng.normal(0, fl * T["fl_pct"] / 200, N) * 25.4
    return dict(shop_errors_mm=q(known), with_unmeasured_focal_length_mm=q(unk), mm_per_pct_of_focal_length=round(fl * 0.01 * 25.4, 1),
                es_spare_in_travel_mm={k: v["spare_in_travel_mm"] for k, v in P["checks"]["coma_corrector_fit"].items() if k.startswith("es_")})


out["focus"] = focus()


def pattern(pts, clear, *errs):
    """Share of builds in which every screw goes in: two hole patterns, best fit by shift and turn, radial clearance `clear`."""
    p = np.array(pts, float); p -= p.mean(0)
    e = sum(rng.normal(0, T[k] / 2, (N, len(p), 2)) for k in errs)
    e -= e.mean(1, keepdims=True)
    r2 = (p ** 2).sum()
    if r2 > 0:
        th = (e[:, :, 1] * p[:, 0] - e[:, :, 0] * p[:, 1]).sum(1) / r2
        e -= np.stack([-th[:, None] * p[:, 1], th[:, None] * p[:, 0]], 2)
    return round(float((np.linalg.norm(e, axis=2).max(1) <= clear).mean() * 100), 1)


ring = lambda r, *a: [(r * math.cos(math.radians(x)), r * math.sin(math.radians(x))) for x in a]
bh = [(z, y) for y, z, _d, k in G["bearing_holes"] if k == "bolt"]
dw = [(z, y) for y, z, _d, k in G["bearing_holes"] if k == "dowel"]
import mirror_box as mb
cb = mb.BLOCK_SCREWS[90]
cage = ring(9.5, 45, 135, 225, 315) + [(-9.15, 2.5), (-9.15, -2.5)]
out["holes that must line up, % of builds where every screw goes in"] = {
    "  REJECTED: cage rings to posts and rails, ring 0.257, end taps to a mark": pattern(cage, 0.0035, "hole", "hand"),
    "cage rings to posts and rails, ring 0.281, end taps through a printed guide": pattern(cage, 0.0155, "hole", "guide"),
    "  REJECTED: cage diagonals, ring 0.201, taps to a mark": pattern([(0, 0), (6, 0)], 0.0055, "hole", "hand"),
    "cage diagonals, ring 0.221, taps through a printed guide": pattern([(0, 0), (6, 0)], 0.0155, "hole", "guide"),
    "  REJECTED: cell's three bolts in bushings pressed into CNC holes (they are epoxied round the bolts instead)": pattern(ring(6.5, 90, 210, 330), 0.00075, "hole", "hole_ply"),
    "  REJECTED: D on its two dowels, bushings pressed into CNC holes (they are epoxied on the dowels instead)": pattern(dw, 0.001, "hole_ply", "hole_ply"),
    "D bolts 0.281, inserts drilled through the D": pattern(bh, 0.0155, "guide"),
    "corner block to the box ring (0.281)": pattern(cb, 0.0155, "hole_ply", "hole"),
    "az flange plate to its block (0.213)": pattern([(-.6, -.46), (.6, -.46), (.6, .46), (-.6, .46)], 0.0115, "hole", "hole"),
    "drive arm standoffs (0.201)": pattern([(0, 0), (3, 0), (3, 1)], 0.0055, "hole", "hole"),
}


def az_four():
    """Four az rollers on one ring: how far one is off the plane of the other three, against the rocker's twist."""
    h = rng.normal(0, T["flat"] / 2, (N, 4)) + rng.normal(0, T["flat"] / 2, (N, 4)) + rng.normal(0, T["block"] / 2, (N, 4))
    warp = h @ np.array([1, -1, 1, -1])
    a = 2 * G["az_pad_r"] / math.sqrt(2)
    floor = 3 * a * a / (1.0e5 * G["ply"] ** 3)                                     # in/lb: the bare floor in pure twist, shear modulus 1e5 psi ASSUMED
    load = (P["checks"]["tube_weight_lb"] + 30 + 25) / 4                            # rocker 30, electronics and battery 25 ASSUMED
    return dict(one_corner_off_by_in=q(warp), mean_roller_load_lb=round(load), bare_floor_twist_in_per_lb=round(floor, 4),
                corner_force_p95_lb_if_rocker_10x_the_floor=round(float(np.percentile(np.abs(warp), 95)) / (floor / 10), 1))


out["four azimuth rollers"] = az_four()
h = rng.normal(0, T["block"] / 2, (N, 2)) + rng.normal(0, T["cnc"] / 2, (N, 2)) + rng.normal(0, T["flat"] / 2, (N, 2))
out["altitude axis not level across the rocker, arcmin"] = q(np.degrees((h[:, 0] - h[:, 1]) / (2 * G["pad_x"])) * 60)


def screws():
    """Screws that go through birch into a blind metal hole: room left at the bottom, thread engaged, for thin and thick birch."""
    import rocker
    r = {}
    for nm, ln, seat, depth in (("side strut, D end", rocker.STRUT_END[0]["screw"], lambda t: 2 * t - rocker.D_CBORE[1] + rocker.STRUT_END[0]["washer"], rocker.STRUT_END[0]),
                                ("side strut, box end", rocker.STRUT_END[1]["screw"], lambda t: t + rocker.STRUT_END[1]["washer"], rocker.STRUT_END[1]),
                                ("corner blocks", tj.CORNER["screw_l"], lambda t: t, dict(tap=tj.CORNER["screw_tap"], drill=tj.CORNER["screw_tap"] + 0.10))):
        for lab, t in (("17.5 mm", 17.5 / 25.4), ("18.0 mm", 0.709), ("18.5 mm", 18.5 / 25.4)):
            e = ln - seat(t)
            r[f"{nm}, birch {lab}"] = dict(engaged_in=round(e, 3), room_in_the_thread_in=round(depth["tap"] - e, 3), ok=bool(depth["tap"] - e >= 0.0 and e >= 0.2))
    return r


out["screws through birch into metal"] = screws()
if __name__ == "__main__":
    json.dump(out, open("out/audit/tolerance.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
