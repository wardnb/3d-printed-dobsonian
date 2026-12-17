"""How the tube is balanced in practice  (2026-12-13)

balance.py gives the moment about the altitude axis with the tube HORIZONTAL. This script asks the questions that decide
how the real scope gets balanced:
  1. the moment at every altitude: M(alt) = A cos(alt) + B sin(alt), A = along-tube moment, B = across-tube moment
     (both + = nose falls); an eyepiece only changes A, so near the zenith only B is left;
  2. the window M must stay in: above the roller friction (alt train loaded one way, Backlash decision), below what the
     brake holds with the pinion lifted, and what the hand feels at the eyepiece either way;
  3. how well the model can know the balance point before anything is weighed (every weight here is ASSUMED);
  4. how well a two-scale test of the assembled tube finds it, and what trim is left to provide;
  5. trim options, by weight and place;
  6. side checks that ride on the imbalance: belt ratcheting, back-driving with the power off.
RIGID / not modelled: the tube (CG does not move with flexure), friction constant with altitude, brake mu.
Reads out/audit/balance.json, out/roller_study/report.json, out/params.json. Writes out/audit/balance_study.json.
Run after balance.py and roller_study.py.
"""
import json, math

B = json.load(open("out/audit/balance.json"))
R = json.load(open("out/roller_study/report.json"))
P = json.load(open("out/params.json"))
PP = P["params"]

W = B["tube_lb"]
ARM_EP = B["in_lb_per_lb_at_eyepiece"]                     # along-tube arm of the eyepiece, in
A_HEAVY, B_ACROSS = B["moment_along_in_lb"], B["moment_across_in_lb"]
EP_HEAVY, EP_LIGHT = PP["eyepiece_lb"], PP["eyepiece_light_lb"]
FRICTION = R["alt"]["friction_in_lb"]
HOLD = R["brake"]["alt"]["hold_in_lb"]
R_RIM = P["rocker"]["r_track"]
ALTS = [15, 30, 45, 60, 75, 90]

# Loads at the focuser, lb, corrector (1.0 lb) included. ALL ASSUMED until weighed.
LOADS = [("1.25in eyepiece WITHOUT its ballast", EP_LIGHT - 1.0),
         ("1.25in eyepiece + 1 lb ballast", EP_LIGHT),
         ("2in E-Lux class", 2.0),
         ("camera: ASI533 + OAG", 2.4),
         ("heaviest 2in (Panorama 28)", EP_HEAVY),
         ("heaviest 2in + 2x extender", EP_HEAVY + 0.9)]

# What the model does not know before weighing: (item, +/- lb, along-tube arm in). ASSUMED bounds.
UNKNOWN = [("birch box (10.7 lb drawn, density and outline assumed)", 2.1, -14.25),
           ("mirror (Hubble's figure)", 1.0, -13.95),
           ("cell with hardware", 0.5, -16.7),
           ("two Ds (ply density)", 1.3, -4.8),
           ("corner blocks, clamp plates, levers", 0.7, -4.9),
           ("poles, plugs, pair blocks, shroud, cable", 0.7, 16.0),
           ("cage, spider, secondary, finder, hub", 1.0, 37.0),
           ("focuser", 0.2, 36.8),
           ("lightest eyepiece load", 0.3, 36.8)]

# Two-scale test: tube horizontal, mirror box on a block at z1, cage hung from a luggage scale at z2 (arms from the axis).
Z1, Z2 = -18.0, 33.0                                       # under the mirror board / at the cage's lower ring
SIG_HANG, SIG_TOTAL, SIG_TAPE = 0.1, 0.5, 0.06             # luggage scale lb, bathroom scale lb, tape in

# Trim places: (name, along arm in, across arm in, note).  + across = the side the tube tips toward.
TRIM = [("under the mirror board, on the tube axis", -19.5, 0.0, "bolt-on plates on the cell-bolt circle side of the board"),
        ("mirror box, low on the belly side", -17.0, 10.0, "also adds zenith bias"),
        ("cage lower ring", 32.9, 0.0, "costs truss/cage drift: avoid"),
        ("sliding on a truss pole (2 lb, 30 in of travel)", None, 0.0, "full eyepiece range, bends the pole")]


def M(a, b, alt):
    t = math.radians(alt)
    return a * math.cos(t) + b * math.sin(t)


def main():
    out = dict(tube_lb=W, A_heavy=A_HEAVY, B_across=B_ACROSS, friction_in_lb=FRICTION, brake_hold_in_lb=HOLD)
    print(f"tube {W} lb; along-tube moment {A_HEAVY:+.0f} in-lb with {EP_HEAVY} lb at the focuser, across {B_ACROSS:+.0f}; "
          f"1 lb at the eyepiece = {ARM_EP:.0f} in-lb, 1 in of axis = {W:.0f} in-lb")
    print(f"\n1. Moment about the altitude axis, in-lb (+ = nose falls). Friction {FRICTION}, brake holds {HOLD:.0f} + friction")
    print(f"   {'load at the focuser':40s}" + "".join(f"{a:>6d}°" for a in ALTS) + "   hand push at the eyepiece, lb (down / up), brake on, worst alt")
    rows = []
    for name, lb in LOADS:
        a = A_HEAVY - (EP_HEAVY - lb) * ARM_EP
        ms = [M(a, B_ACROSS, t) for t in ALTS]
        worst = max(ms, key=abs)
        down, up = (HOLD + FRICTION - worst) / ARM_EP, (HOLD + FRICTION + worst) / ARM_EP
        loaded = min(ms) > FRICTION
        holds = max(ms) < HOLD + FRICTION
        rows.append(dict(load=name, lb=lb, moment=[round(m, 1) for m in ms], train_loaded_everywhere=loaded,
                         brake_holds=holds, brake_margin=round((HOLD + FRICTION) / max(ms), 2),
                         push_down_lb=round(down, 1), push_up_lb=round(up, 1)))
        print(f"   {name:40s}" + "".join(f"{m:7.0f}" for m in ms) + f"   {down:4.1f} / {up:4.1f}"
              + ("" if loaded else "   moment below roller friction at some altitude: train not held one way") + ("" if holds else "   BRAKE SLIPS"))
    out["loads"] = rows
    span = (LOADS[-2][1] - LOADS[1][1]) * ARM_EP
    window = HOLD + FRICTION - FRICTION
    out["eyepiece_span_in_lb"] = round(span, 1)
    print(f"   eyepiece range {LOADS[1][1]}-{LOADS[-2][1]} lb = {span:.0f} in-lb of swing; window between friction and brake = {window:.0f} in-lb"
          f" -> the axis has to be right within +/-{(window - span) / 2:.0f} in-lb = +/-{(window - span) / 2 / W:.2f} in for no trim at all")

    print("\n2. What the model cannot know before weighing (bounds ASSUMED)")
    ss = 0.0
    for n, dlb, arm in UNKNOWN:
        ss += (dlb * arm) ** 2
        print(f"   {n:55s} +/-{dlb:3.1f} lb at {arm:+6.1f} in = +/-{abs(dlb * arm):4.0f} in-lb")
    rss, worst = math.sqrt(ss), sum(abs(d * a) for _, d, a in UNKNOWN)
    out["model_uncertainty"] = dict(rss_in_lb=round(rss), worst_in_lb=round(worst), rss_axis_in=round(rss / W, 2), worst_axis_in=round(worst / W, 2))
    print(f"   root-sum-square +/-{rss:.0f} in-lb = +/-{rss / W:.2f} in of axis; all one way +/-{worst:.0f} in-lb = +/-{worst / W:.2f} in")

    print("\n3. Two-scale test of the assembled tube (horizontal; box on a block, cage hung from a luggage scale)")
    span_s = Z2 - Z1
    w2 = W * (0 - Z1) / span_s                              # hanging reading when the CG is on the axis
    sig_cg = math.hypot(span_s * SIG_HANG / W, w2 * span_s * SIG_TOTAL / W ** 2)
    sig_cg = math.hypot(sig_cg, SIG_TAPE)
    out["two_scale"] = dict(span_in=span_s, hang_lb=round(w2, 1), sigma_cg_in=round(sig_cg, 2), sigma_in_lb=round(sig_cg * W))
    print(f"   supports {span_s:.0f} in apart, the hanging scale reads ~{w2:.0f} lb; scale +/-{SIG_HANG} lb, total +/-{SIG_TOTAL} lb, tape +/-{SIG_TAPE} in"
          f" -> CG to +/-{sig_cg:.2f} in = +/-{sig_cg * W:.0f} in-lb")
    resid = 2 * sig_cg * W
    out["trim_to_provide_in_lb"] = round(resid)
    print(f"   provide trim for twice that plus drilling error: ~+/-{resid:.0f} in-lb")

    print("\n4. Trim options")
    tr = []
    for n, arm, across, note in TRIM:
        if arm is None:
            d = dict(place=n, range_in_lb=60, note=note)
            print(f"   {n:50s} 60 in-lb of range  ({note})")
        else:
            lb = resid / abs(arm)
            d = dict(place=n, in_lb_per_lb=arm, zenith_in_lb_per_lb=across, lb_for_trim=round(lb, 1), note=note)
            print(f"   {n:50s} {arm:+6.1f} in-lb per lb along, {across:+5.1f} at the zenith; {lb:.1f} lb covers {resid:.0f} in-lb  ({note})")
        tr.append(d)
    out["trim"] = tr

    print("\n5. Side checks with the heaviest eyepiece")
    m = max(rows[-2]["moment"])
    rim = (m + FRICTION) / R_RIM
    spring = 19.0
    ratchet = spring / (2 * rim)                            # separating force ~2 x rim force (Drives decision: 3 lb -> 6 lb)
    ratio = P["checks"]["alt_external_ratio"] * 19.658
    at_motor = m * 16 / ratio
    out["side"] = dict(rim_force_lb=round(rim, 1), ratchet_margin=round(ratchet, 2), backdrive_at_motor_oz_in=round(at_motor, 2),
                       motor_friction_oz_in_assumed=0.6)
    print(f"   rim force {rim:.1f} lb; pinion spring {spring:.0f} lb vs ~{2 * rim:.0f} lb needed against ratcheting -> {ratchet:.1f}x")
    print(f"   power off, pinion engaged: {at_motor:.2f} oz-in at the motor shaft (before gearbox losses) vs ~0.6 oz-in motor friction ASSUMED"
          f" -> {'may creep down unpowered: bench test' if at_motor > 0.3 else 'stays put'}")
    json.dump(out, open("out/audit/balance_study.json", "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
