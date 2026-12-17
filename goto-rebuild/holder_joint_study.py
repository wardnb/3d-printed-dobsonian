"""
Secondary holder joint: three ball-tipped push screws in radial vees + one sprung centre bolt.
(2026-12-11 as a local study; moved here and tied to the solids 2026-12-12.)

The centre bolt is the only pull, on a disc-spring stack; the three push screws carry balls in three radial vees
(Kelvin clamp: locates the holder sideways and in rotation with no friction); clocking is a set-once vee plate.
This script sizes the preload window, the spring stack, the ball contacts and the tilt the joint costs.
Geometry, weights and CG come from secondary_holder.report(). Run from goto-rebuild/:  python holder_joint_study.py
-> out/secondary_holder/joint_study.json.  ASSUMED values are flagged.
"""
import json
import math
import os

import secondary_holder as sh

IN, LB = 25.4, 4.4482
L_FOCUS = 12.5                       # secondary centre to focus, in
REP = sh.report()
W, CX = REP["hanging_lb"], REP["hanging_cg_x"]
D = REP["ball_plane_y"] - REP["hanging_cg_y"]      # CG below the ball plane
R_PUSH, ANG = REP["r_push"], REP["push_ang"]
PITCH = 1 / 28                       # 1/4-28 push screws
PITCH_BOLT = 1 / 20                  # 1/4-20 centre bolt
K_SCREW = 5.0e4                      # push screw in the 6061 hub (0.5" of thread), lb/in, ASSUMED (conservative)
E_STAR = 30e6 / (2 * (1 - 0.3 ** 2))  # steel on steel
HERTZ_LIMIT = 350e3                  # psi, working limit for 58-62 HRC without brinelling (static limit ~580e3)
E, NU = 206000.0, 0.3
# DIN 2093 disc spring that passes a 1/4" bolt (bore 7.2 mm). De, Di, t, l0 mm, confirmed in a catalogue table 2026-12-17: Schnorr 002 800 / D147205.
WASHER = (14.0, 7.2, 0.5, 0.90)
XS = [R_PUSH * math.cos(math.radians(t)) for t in ANG]
ZS = [R_PUSH * math.sin(math.radians(t)) for t in ANG]


def spring_N(s, w=WASHER):
    De, Di, t, l0 = w
    h0, d, x = l0 - t, De / Di, s / t
    k1 = (1 / math.pi) * ((d - 1) / d) ** 2 / ((d + 1) / (d - 1) - 2 / math.log(d))
    return 4 * E / (1 - NU ** 2) * t ** 4 / (k1 * De ** 2) * x * ((h0 / t - x) * (h0 / t - x / 2) + 1)


def spring_s(f_N, w=WASHER):
    lo, hi = 0.0, w[3] - w[2]
    if spring_N(hi, w) < f_N:
        return None
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if spring_N(m, w) < f_N else (lo, m)
    return (lo + hi) / 2


def contact(preload, alt_deg, g=1.0):
    """Ball force at each push screw (lb). Gravity is along -Y at the zenith and along -Z at the horizon (altitude
    axis = X). The holder hangs on the centre bolt (tension = preload); the balls push it down. With the CG at
    (CX, -D, 0) from the joint centre:  sum N = preload + fy,  sum N z = D fz,  sum N x = CX fy."""
    a = math.radians(alt_deg)
    fy, fz = -g * W * math.sin(a), -g * W * math.cos(a)
    n0 = (preload + fy) / 3
    sxx, szz = sum(x * x for x in XS), sum(z * z for z in ZS)
    return [n0 + (CX * fy / sxx) * x + (D * fz / szz) * z for x, z in zip(XS, ZS)]


def hertz(f_lb, r_ball):
    """Peak pressure (psi) and stiffness (lb/in) of a ball on a flat flank."""
    p0 = (6 * f_lb * E_STAR ** 2 / (math.pi ** 3 * r_ball ** 2)) ** (1 / 3)
    delta = (9 * f_lb ** 2 / (16 * r_ball * E_STAR ** 2)) ** (1 / 3)
    return p0, 1.5 * f_lb / delta


def flank_max(preload, g=1.0):
    """Largest flank force: ball normal force plus the sideways share (<= 2/3 W on one vee), on a 45-degree flank."""
    n = max(max(contact(preload, alt, g)) for alt in range(0, 91, 5))
    return (n + 2 / 3 * g * W) * math.sqrt(0.5)


def tilt_mm(preload, r_ball, k_screw=K_SCREW):
    """Focal-plane shift horizon -> zenith from the change in ball loads (2 x tilt x L)."""
    _, k_flank = hertz(preload / 3 * math.sqrt(0.5), r_ball)
    k_n = 1 / (1 / k_flank + 1 / k_screw)     # two 45-degree flanks give k_flank along the screw; screw in series
    dn = [a - b for a, b in zip(contact(preload, 0), contact(preload, 90))]
    mean = sum(dn) / 3
    defl = [(x - mean) / k_n for x in dn]     # the mean is piston
    tx = sum(dd * z for dd, z in zip(defl, ZS)) / sum(z * z for z in ZS)
    tz = sum(dd * x for dd, x in zip(defl, XS)) / sum(x * x for x in XS)
    return 2 * math.hypot(tx, tz) * L_FOCUS * IN


def main():
    lever = 1.5 * R_PUSH
    sens = PITCH / 16 / lever * 2 * L_FOCUS * IN
    res = dict(hanging_lb=W, cg_below_ball_plane_in=round(D, 2), cg_off_axis_in=CX, r_push_in=R_PUSH,
               sensitivity_mm_per_16th_turn=round(sens, 2), k_screw_lbin_assumed=K_SCREW, options=[])
    print(f"{W:.2f} lb hanging, CG {D:.2f} in below the ball plane, {CX:.2f} in off the axis; push screws at r {R_PUSH}")
    print(f"sensitivity: 1/16 turn of a 1/4-28 push screw = {sens:.2f} mm at focus")
    # preload floor: no ball below 25 % of its share at 3 g at any altitude, and sideways/normal < 0.5 in the vee
    p = 5.0
    while True:
        worst = min(min(contact(p, alt, 3.0)) for alt in range(0, 91, 5))
        if worst >= 0.25 * p / 3 and W * 3.0 / 3 / max(worst, 1e-9) < 0.5:
            break
        p += 1
    res["preload_floor_lb"] = p
    res["contact_1g_horizon_lb"] = [round(x, 1) for x in contact(p, 0)]
    res["contact_1g_zenith_lb"] = [round(x, 1) for x in contact(p, 90)]
    h0 = WASHER[3] - WASHER[2]
    p_flat = spring_N(h0) / LB
    print(f"preload floor {p:.0f} lb; one 14 x 7.2 x 0.5 disc spring is flat at {p_flat:.0f} lb")
    for bl, rb in (("1/4 ball on flat flanks", 0.125), ("5/16 ball on flat flanks", 0.15625)):
        cap = p
        while cap < 0.9 * p_flat and hertz(flank_max(cap + 1), rb)[0] <= HERTZ_LIMIT:
            cap += 1
        s_lo, s_hi = spring_s(p * LB), spring_s(cap * LB)
        mid = (p + cap) / 2
        for n in (3, 4):
            centre = n * (s_hi - s_lo) / IN                 # centre-bolt travel inside the window
            turns = 3 * centre / 2 / PITCH                  # one screw moves the centre by a third
            back = n * (h0 - (s_lo + s_hi) / 2) / IN / PITCH_BOLT
            row = dict(contact=bl, stack=f"{n} x 14x7.2x0.5", preload_lb=[p, round(cap)],
                       hertz_ksi_at_cap=round(hertz(flank_max(cap), rb)[0] / 1e3),
                       one_screw_pm_turns=round(turns, 2), range_pm_mm=round(turns * 16 * sens, 1),
                       snug_back_off_turns=round(back, 2), knob_inlb=round(0.2 * 0.25 * mid / 3, 2),
                       tilt_mm=round(tilt_mm(mid, rb), 4), tilt_mm_k_screw_2e5=round(tilt_mm(mid, rb, 2e5), 4))
            res["options"].append(row)
            print(f"  {bl}, {row['stack']}: preload {p:.0f}-{cap:.0f} lb ({row['hertz_ksi_at_cap']} ksi at the top);"
                  f" one screw +/-{turns:.2f} turn = +/-{row['range_pm_mm']} mm; snug = flat, back off {back:.2f} turn;"
                  f" knob {row['knob_inlb']} in-lb; tilt {row['tilt_mm']} mm ({row['tilt_mm_k_screw_2e5']} at k_screw 2e5)")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "secondary_holder", "joint_study.json")
    json.dump(res, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
