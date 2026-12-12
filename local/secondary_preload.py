"""
Secondary holder joint: three ball-tipped push screws in radial vees + one sprung centre bolt (local study, 2026-12-11).

As drawn (secondary_holder.py / upper_cage.py): three #10-32 push screws in the hub bear on the body's plain top
face, three #10-32 pull screws through +/-4 deg arc slots, 1/4-20 centre retainer. Every tweak = loosen, adjust,
lock. Proposal: the centre bolt becomes the only pull, on a disc-spring stack; the three push screws carry ball
tips in three radial vees (Kelvin clamp: locates the holder sideways and in rotation with no friction); clocking
moves to a set-once vee plate on the body. This script sizes the preload, the spring stack, the ball contacts,
and the tilt it costs.

Masses and CG come from the existing solids (secondary_holder.build(), read 2026-12-11; no model code is run here).
Pure python. Run:  python3 local/secondary_preload.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
IN, LB = 25.4, 4.4482
L_FOCUS = 12.5                       # secondary centre to focus, in
# parts (lb, CG x toward +X = away from the focuser, CG y above the secondary centre), from the solids
PARTS = dict(mirror=(0.768, 0.472, 0.023), carrier=(0.267, 0.818, 0.367), body=(0.851, 0.451, 1.753))
EXTRA = (0.10, 0.45, 1.0)            # heater, NTC, screws, vee plate: ASSUMED
Y_JOINT = 2.6                        # body top = ball-tip plane
R_PUSH = 1.1                         # CLAUDE.md (the wire-hub code says 1.0): confirm in upper_cage
ANG = (90, 210, 330)                 # push screws, deg in the x-z plane
PITCH = 1 / 32                       # #10-32
K_SCREW = 5.0e4                      # #10-32 screw in the 6061 hub plate, lb/in, ASSUMED
E_STAR = 30e6 / (2 * (1 - 0.3 ** 2))  # steel on steel
HERTZ_LIMIT = 350e3                  # psi, working limit for 58-62 HRC without brinelling (static limit ~580e3)
E, NU = 206000.0, 0.3
# DIN 2093 disc springs that pass a 1/4" bolt (bore 7.2 mm). From memory of the DIN table: CHECK the sheet.
WASHERS = {"14x7.2x0.35": (14.0, 7.2, 0.35, 0.80), "14x7.2x0.5": (14.0, 7.2, 0.5, 0.90)}


def totals(body_scale=1.0):
    items = [PARTS["mirror"], PARTS["carrier"], (PARTS["body"][0] * body_scale,) + PARTS["body"][1:], EXTRA]
    w = sum(i[0] for i in items)
    return w, sum(i[0] * i[1] for i in items) / w, sum(i[0] * i[2] for i in items) / w


def spring_N(w, s):
    De, Di, t, l0 = w
    h0, d, x = l0 - t, De / Di, s / t
    k1 = (1 / math.pi) * ((d - 1) / d) ** 2 / ((d + 1) / (d - 1) - 2 / math.log(d))
    return 4 * E / (1 - NU ** 2) * t ** 4 / (k1 * De ** 2) * x * ((h0 / t - x) * (h0 / t - x / 2) + 1)


def spring_s(w, f_N):
    lo, hi = 0.0, w[3] - w[2]
    if spring_N(w, hi) < f_N:
        return None
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if spring_N(w, m) < f_N else (lo, m)
    return (lo + hi) / 2


def contact(preload, w, cx, d, alt_deg, g=1.0):
    """Ball contact force at each push screw (lb). Gravity: along -Y at the zenith; at the horizon it is sideways,
    in the plane square to the altitude axis (X), i.e. along -Z. The weight hangs from the joint, so it unloads
    the balls; its offsets give moments about the joint centre."""
    a = math.radians(alt_deg)
    fy = -g * w * math.sin(a)                 # axial (pulls the holder off the balls)
    fz = -g * w * math.cos(a)                 # sideways
    mx = fy * 0.0 - fz * (-d)                 # moment about X from the sideways load acting d below the joint
    mz = -fy * cx                             # moment about Z from the axial load acting cx off the axis
    # N_i = n0 + ax*x_i + az*z_i ; sum N = preload + fy ; sum N z = -mx ; sum N x = mz   (signs folded into a fit)
    xs = [R_PUSH * math.cos(math.radians(t)) for t in ANG]
    zs = [R_PUSH * math.sin(math.radians(t)) for t in ANG]
    n0 = (preload + fy) / 3
    sxx, szz = sum(x * x for x in xs), sum(z * z for z in zs)
    return [n0 + (mz / sxx) * x + (mx / szz) * z for x, z in zip(xs, zs)]


def hertz(f_lb, r_ball, r_pin=None):
    """Peak pressure (psi) and stiffness (lb/in) of one flank contact: ball on a flat, or on a dowel pin."""
    re = r_ball if r_pin is None else math.sqrt(r_ball * (1 / (1 / r_ball + 1 / r_pin)))
    p0 = (6 * f_lb * E_STAR ** 2 / (math.pi ** 3 * re ** 2)) ** (1 / 3)
    delta = (9 * f_lb ** 2 / (16 * re * E_STAR ** 2)) ** (1 / 3)
    return p0, 1.5 * f_lb / delta


def tilt_mm(preload, w, cx, d, k_flank):
    """Focal-plane shift horizon -> zenith from the change in ball loads (2 x tilt x L)."""
    k_n = 1 / (1 / k_flank + 1 / K_SCREW)     # two 45 deg flanks give k_flank along the screw; screw in series
    n_h, n_z = contact(preload, w, cx, d, 0), contact(preload, w, cx, d, 90)
    dn = [a - b for a, b in zip(n_h, n_z)]
    mean = sum(dn) / 3
    defl = [(x - mean) / k_n for x in dn]     # the mean is piston
    xs = [R_PUSH * math.cos(math.radians(t)) for t in ANG]
    zs = [R_PUSH * math.sin(math.radians(t)) for t in ANG]
    tx = sum(dd * z for dd, z in zip(defl, zs)) / sum(z * z for z in zs)
    tz = sum(dd * x for dd, x in zip(defl, xs)) / sum(x * x for x in xs)
    return 2 * math.hypot(tx, tz) * L_FOCUS * IN


def main():
    res = dict(cases=[])
    lever = 1.5 * R_PUSH
    sens = PITCH / 16 / lever * 2 * L_FOCUS * IN
    res["sensitivity_mm_per_16th_turn"] = dict(n10_32=round(sens, 2), m5x0p5=round(0.5 / IN / 16 / lever * 2 * L_FOCUS * IN, 2))
    print(f"sensitivity: 1/16 turn of #10-32 = {sens:.2f} mm at focus (M5 x 0.5: {res['sensitivity_mm_per_16th_turn']['m5x0p5']})")
    for label, scale in (("body solid as drawn", 1.0), ("body pocketed to half", 0.5)):
        w, cx, cy = totals(scale)
        d = Y_JOINT - cy
        # preload floor: no ball unloads below 25 % of its share at 3 g, any altitude; and the sideways load must
        # stay well inside the vee (lateral / normal < 0.5 against the 45 deg flank limit of 1.0)
        p = 5.0
        while True:
            worst = min(min(contact(p, w, cx, d, alt, 3.0)) for alt in range(0, 91, 5))
            if worst >= 0.25 * p / 3 and w * 3.0 / 3 / max(worst, 1e-9) < 0.5:
                break
            p += 1
        row = dict(case=label, hanging_lb=round(w, 2), cg_below_joint_in=round(d, 2), cg_off_axis_in=round(cx, 2),
                   contact_1g_horizon=[round(x, 1) for x in contact(p, w, cx, d, 0)],
                   contact_1g_zenith=[round(x, 1) for x in contact(p, w, cx, d, 90)], preload_floor_lb=p, stacks=[], balls=[])
        print(f"\n{label}: {w:.2f} lb hanging, CG {d:.2f} in below the joint, {cx:.2f} in off the axis; preload floor {p:.0f} lb")
        for name, wsh in WASHERS.items():
            h0 = wsh[3] - wsh[2]
            s_lo, s_hi = spring_s(wsh, p * LB), 0.9 * h0
            if s_lo is None or s_lo >= s_hi:
                print(f"  {name}: cannot reach the floor below 90 % of flat")
                continue
            for n in (2, 3, 4):
                p_hi = spring_N(wsh, s_hi) / LB
                p_mid = spring_N(wsh, (s_lo + s_hi) / 2) / LB
                centre = n * (s_hi - s_lo) / IN                 # centre-bolt travel inside the window
                turns = 3 * centre / 2 / PITCH                  # one screw moves the centre by a third
                rng = turns * 16 * sens
                st = dict(stack=f"{n} x {name}", preload_lb=[p, round(p_mid), round(p_hi)], one_screw_pm_turns=round(turns, 2),
                          range_pm_mm=round(rng, 1), knob_inlb=round(0.2 * 0.19 * p_mid / 3, 2),
                          back_off_turns_20tpi=round(n * (h0 - (s_lo + s_hi) / 2) / IN * 20, 2))
                row["stacks"].append(st)
                print(f"  {st['stack']:<16} preload {p}-{p_hi:.0f} lb (mid {p_mid:.0f}); one screw +/-{turns:.2f} turn = +/-{rng:.0f} mm at focus;"
                      f" knob {st['knob_inlb']} in-lb; snug = flat then back off {st['back_off_turns_20tpi']} turn")
        w0 = WASHERS["14x7.2x0.5"]
        s_lo = spring_s(w0, p * LB)
        if s_lo is None:
            w0 = WASHERS["14x7.2x0.35"]
            s_lo = spring_s(w0, p * LB)
        p_hi = spring_N(w0, 0.9 * (w0[3] - w0[2])) / LB
        for bl, rb, rp in (("3/16 ball on 1/8 dowel pins", 0.09375, 0.0625), ("3/16 ball on flat hardened flanks", 0.09375, None),
                           ("1/4 ball on flat hardened flanks", 0.125, None), ("1/4 ball on 3/16 dowel pins", 0.125, 0.09375)):
            n_max = max(max(contact(p_hi, w, cx, d, alt)) for alt in (0, 45, 90))
            f = n_max * math.sqrt(0.5)                          # per flank of a 90 deg vee
            p0, k = hertz(f, rb, rp)
            _, k_mid = hertz((p + p_hi) / 2 / 3 * math.sqrt(0.5), rb, rp)
            t = tilt_mm((p + p_hi) / 2, w, cx, d, k_mid)
            b = dict(contact=bl, flank_lb_max=round(f, 1), hertz_ksi=round(p0 / 1e3), ok=p0 <= HERTZ_LIMIT,
                     k_flank_lbin=round(k_mid), tilt_mm=round(t, 4))
            row["balls"].append(b)
            print(f"  {bl:<34} {p0 / 1e3:>4.0f} ksi at the window top ({'ok' if b['ok'] else 'OVER ' + str(int(HERTZ_LIMIT / 1e3))});"
                  f" tilt term {t:.4f} mm at focus")
        # Hertz-capped window: the highest preload each contact allows, and the fine range left with 3 or 4 x 14x7.2x0.5
        w5 = WASHERS["14x7.2x0.5"]
        row["capped"] = []
        for bl, rb, rp in (("3/16 ball on flat hardened flanks", 0.09375, None), ("1/4 ball on flat hardened flanks", 0.125, None),
                           ("5/16 ball on flat hardened flanks", 0.15625, None)):
            cap = float(p)
            while cap < 71:
                n_max = max(max(contact(cap + 1, w, cx, d, alt)) for alt in (0, 45, 90))
                if hertz(n_max * math.sqrt(0.5), rb, rp)[0] > HERTZ_LIMIT:
                    break
                cap += 1
            if cap <= p + 2:
                print(f"  capped: {bl}: no usable window above the {p} lb floor")
                row["capped"].append(dict(contact=bl, usable=False))
                continue
            s_lo, s_hi = spring_s(w5, p * LB), spring_s(w5, cap * LB)
            for n in (3, 4):
                turns = 3 * n * (s_hi - s_lo) / IN / 2 / PITCH
                back = n * ((w5[3] - w5[2]) - (s_lo + s_hi) / 2) / IN * 20
                row["capped"].append(dict(contact=bl, stack=f"{n} x 14x7.2x0.5", preload_lb=[p, round(cap)],
                                          one_screw_pm_turns=round(turns, 2), range_pm_mm=round(turns * 16 * sens, 1),
                                          back_off_turns_20tpi=round(back, 2)))
                print(f"  capped: {bl}, {n} x 14x7.2x0.5: preload {p}-{cap:.0f} lb; one screw +/-{turns:.2f} turn = +/-{turns * 16 * sens:.0f} mm;"
                      f" snug = flat then back off {back:.2f} turn of the 1/4-20")
        res["cases"].append(row)
    out = os.path.join(HERE, "secondary_preload.json")
    json.dump(res, open(out, "w"), indent=1)
    print("\nwrote", out)


if __name__ == "__main__":
    main()
