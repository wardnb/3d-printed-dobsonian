"""
Primary collimation joint with a disc-spring preload (2026-12-11 as a local study; moved here and tied to
cell.py 2026-12-12).

The push-pull cell of cell.py with a disc-spring (Belleville) stack under the head of each 5/16-24 collimation
bolt, so the bolt stays snug while the 1/4-20 push screw (which carries the weight) is the adjuster. This script
answers: which washer stack, what preload window, how much fine range, and what it costs in tilt and sideways
hold compared with a rigid lock. It also estimates the frame's own bending between the hub and the push points,
which no other model covers.

Reads cell.report() (weights, levels, radii). Run from goto-rebuild/:  python cell_joint_study.py
-> out/cell/joint_study.json.  Everything marked ASSUMED is a guess to be replaced by a catalogue value or a
bench measurement.
"""
import json
import math
import os

import cell

HERE = os.path.dirname(os.path.abspath(__file__))
REP = cell.report()

LB = 4.4482          # N per lbf
IN = 25.4
F_IN = 63.2          # focal length, in: f/3.95 (Nick 2026-12-17, "or so"; confirm)
R_BOLT, R_PUSH = REP["r_bolt"], REP["push_r"]
LEVER = 1.5 * R_PUSH                 # one push point to the line through the other two
MIRROR_LB = 23.0
CELL_LB = REP["cell_lb"]
W = MIRROR_LB + CELL_LB
LV = REP["levels"]
# overturning arm at the horizon: mirror CG above the plane where the sideways load is reacted
ARM_FRICTION = LV["cg"] - LV["frame_bot"]     # reacted by friction at the push-screw tips (frame underside)
ARM_BUSHING = LV["cg"] - LV["board_top"]      # reacted by the bolts in the board bushings
CELL_ARM = 0.9                                # cell metal CG above the board top, ASSUMED
MU_TIP = 0.15                                 # steel ball on a hardened steel pad, dry, ASSUMED
K_PUSH = 1.0e5                                # 1/4-20 push screw + insert in the ply board, lb/in, ASSUMED
K_BOLT = 1.0e5                                # bolt + head seat on the bushing flange (rigid lock), lb/in, ASSUMED
PLY_T = 0.71
CHOSEN = "2 x 18x8.2x0.8"

# DIN 2093 disc springs with an 8.2 mm bore (fits 5/16" = 7.94 mm). De, Di, t, l0 in mm.
# Size and loads confirmed in a catalogue table 2026-12-17: Schnorr 005 400 / Belleville D188208, carbon steel (stainless is ~18 % softer).
WASHERS = {
    "16x8.2x0.6": (16.0, 8.2, 0.6, 1.05),
    "16x8.2x0.9": (16.0, 8.2, 0.9, 1.25),
    "18x8.2x0.8": (18.0, 8.2, 0.8, 1.30),
}
E, NU = 206000.0, 0.3


def load_N(w, s):
    """Almen-Laszlo load of one disc spring at deflection s (mm)."""
    De, Di, t, l0 = w
    h0 = l0 - t
    d = De / Di
    k1 = (1 / math.pi) * ((d - 1) / d) ** 2 / ((d + 1) / (d - 1) - 2 / math.log(d))
    x = s / t
    return 4 * E / (1 - NU ** 2) * t ** 4 / (k1 * De ** 2) * x * ((h0 / t - x) * (h0 / t - x / 2) + 1)


def defl_at(w, f_N):
    h0 = w[3] - w[2]
    lo, hi = 0.0, h0
    if load_N(w, hi) < f_N:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if load_N(w, mid) < f_N:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def loads():
    """Change in push-screw contact force at each point (lb): zenith and horizon, 1 g."""
    out = {}
    for name, arm in (("friction", ARM_FRICTION), ("bushing", ARM_BUSHING)):
        m = MIRROR_LB * arm + CELL_LB * (CELL_ARM - (0.0 if name == "bushing" else 0.6))
        a = m / LEVER                       # the 90 deg point unloads by a, the 210/330 points gain a/2
        out[name] = dict(moment_inlb=round(m, 1), unload_90_lb=round(a, 1), gain_210_330_lb=round(a / 2, 1))
    out["zenith_each_lb"] = round(W / 3, 1)
    return out


def tilt_mm(k_joint, unload):
    """Focal-plane shift horizon -> zenith from the joint compliance (the uniform zenith load is pure piston)."""
    slope = 1.5 * unload / k_joint / LEVER
    return slope * F_IN * IN


def frame_flex(r_support):
    """Rough estimate, NOT an FE: each frame arm as a cantilever (arm_w x frame_t 6061) from the hub rim, loaded at
    its support by the horizon's differential reaction (-a at 90 deg, +a/2 at 210/330); the mirror follows the
    triangle pivots at pivot_r. The branches to the edge posts and the hub's own flex are ignored."""
    ei = 10e6 * REP["arm_w"] * REP["frame_t"] ** 3 / 12
    m = MIRROR_LB * ARM_BUSHING + CELL_LB * CELL_ARM
    a = m / (1.5 * r_support)
    Lc, x = r_support - REP["hub_r"], REP["pivot_r"] - REP["hub_r"]
    d = a * x ** 2 * (3 * Lc - x) / (6 * ei)          # pivot deflection on the 90 deg arm
    slope = 1.5 * d / (1.5 * REP["pivot_r"])          # +d on one arm, -d/2 on the other two
    return dict(support_r_in=r_support, tip_load_lb=round(a, 1), pivot_defl_in=round(d, 5), focus_mm=round(slope * F_IN * IN, 3))


def main():
    ld = loads()
    unload = ld["bushing"]["unload_90_lb"]           # the larger of the two arms
    p_liftoff = 3 * unload * 1.25                    # 3 g jolt with 25 % margin
    p_friction = W / (3 * MU_TIP)                    # friction alone holds the cell sideways at the horizon
    p_min = max(p_liftoff, p_friction)
    res = dict(inputs=dict(W_lb=round(W, 1), lever_in=LEVER, r_push_in=R_PUSH, r_bolt_in=R_BOLT, arm_friction_in=round(ARM_FRICTION, 2),
                           arm_bushing_in=round(ARM_BUSHING, 2), mu_tip=MU_TIP, k_push=K_PUSH, k_bolt=K_BOLT),
               loads=ld, preload_min_lb=dict(no_liftoff_3g=round(p_liftoff, 1), friction_hold=round(p_friction, 1),
                                             governing=round(p_min, 1)),
               sensitivity_mm_per_16th_turn=dict(push_1_4_20=round(0.05 / 16 / LEVER * F_IN * IN, 2),
                                                 push_1_4_28=round(1 / 28 / 16 / LEVER * F_IN * IN, 2),
                                                 bolt_5_16_24=round(1 / 24 / 16 / LEVER * F_IN * IN, 2)),
               stacks=[])
    rigid = tilt_mm(K_PUSH + K_BOLT, unload)
    res["tilt_rigid_lock_mm"] = round(rigid, 3)
    print(f"cell + mirror {W:.1f} lb; unload at the 90 deg point at the horizon {unload:.1f} lb (1 g)")
    print(f"preload floor: {p_liftoff:.0f} lb (3 g no lift-off), {p_friction:.0f} lb (friction holds sideways) -> {p_min:.0f} lb")
    print(f"rigid lock as drawn: tilt term {rigid:.3f} mm at focus (k_push = k_bolt = 1e5 ASSUMED)\n")
    hdr = f"{'stack':<16}{'P window lb':>14}{'travel in':>11}{'range mm':>10}{'k lb/in':>9}{'tilt mm':>9}{'mu hold':>9}{'knob in-lb':>11}{'ply 1% lb':>10}"
    print(hdr)
    for name, w in WASHERS.items():
        h0 = w[3] - w[2]
        s_hi = 0.9 * h0                               # stay off flat
        p_hi = load_N(w, s_hi) / LB
        s_lo = defl_at(w, p_min * LB)
        if s_lo is None or s_lo >= s_hi:
            print(f"{name:<16} cannot reach the preload floor below 90 % of flat")
            continue
        for n in (1, 2, 3):
            travel = n * (s_hi - s_lo) / IN           # push-screw travel inside the window, in
            rng = travel / 2 / LEVER * F_IN * IN      # +/- at the focal plane, mm
            s_mid = (s_lo + s_hi) / 2
            p_mid = load_N(w, s_mid) / LB
            k = (load_N(w, s_mid + 0.01) - load_N(w, s_mid - 0.01)) / 0.02 / LB * IN / n   # tangent, lb/in
            k_tens = 1 / (1 / k + 1 / K_BOLT)
            t = tilt_mm(K_PUSH + k_tens, unload)
            hold = MU_TIP * 3 * p_mid / W             # friction capacity / sideways load at the horizon
            knob = 0.2 * 0.25 * p_mid                 # T = K d F on the 1/4-20 push screw, K 0.2
            ply = k * PLY_T * 0.003                   # preload change for 1 % moisture (0.3 % thickness) in the board
            row = dict(stack=f"{n} x {name}", preload_lb=[round(p_min, 0), round(p_mid, 0), round(p_hi, 0)],
                       screw_travel_in=round(travel, 4), fine_range_pm_mm=round(rng, 2), k_lbin=round(k),
                       tilt_mm=round(t, 3), friction_hold_x=round(hold, 2), knob_inlb=round(knob, 1),
                       ply_1pct_lb=round(ply, 1), flat_lb=round(load_N(w, h0) / LB), snug_back_off_turns=round(
                           n * (h0 - s_mid) / IN * 24, 2))
            res["stacks"].append(row)
            print(f"{row['stack']:<16}{p_min:>6.0f}-{p_hi:<7.0f}{travel:>11.4f}{rng:>9.2f} {k:>9.0f}{t:>9.3f}{hold:>9.2f}{knob:>11.1f}{ply:>10.1f}")
    res["chosen"] = next(r for r in res["stacks"] if r["stack"] == CHOSEN)
    res["frame_flex_estimate"] = dict(push_at_r_push=frame_flex(R_PUSH), push_at_bolt_circle=frame_flex(R_BOLT))
    ff = res["frame_flex_estimate"]
    print(f"\nframe bending estimate (cantilever arms, not an FE): {ff['push_at_r_push']['focus_mm']} mm at focus horizon -> zenith"
          f" with the supports at r {R_PUSH}; {ff['push_at_bolt_circle']['focus_mm']} mm if they were at r {R_BOLT}")
    print("\nsweep of the ASSUMED push-path stiffness (tilt mm, rigid lock vs the chosen stack):")
    w = WASHERS["18x8.2x0.8"]
    sw = []
    for kp in (3e4, 1e5, 3e5):
        s_lo = defl_at(w, p_min * LB)
        s_mid = (s_lo + 0.9 * (w[3] - w[2])) / 2
        k = (load_N(w, s_mid + 0.01) - load_N(w, s_mid - 0.01)) / 0.02 / LB * IN / 2
        a, b = tilt_mm(kp + K_BOLT, unload), tilt_mm(kp + 1 / (1 / k + 1 / K_BOLT), unload)
        sw.append(dict(k_push=kp, rigid_mm=round(a, 3), spring_mm=round(b, 3)))
        print(f"  k_push {kp:>8.0f}: rigid {a:.3f}  spring {b:.3f}")
    res["k_push_sweep"] = sw
    out = os.path.join(HERE, "out", "cell", "joint_study.json")
    json.dump(res, open(out, "w"), indent=1)
    print("\nwrote", out)


if __name__ == "__main__":
    main()
