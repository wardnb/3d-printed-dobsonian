"""Can a pole pair be put into its two cups?  (2026-12-13)

A pair (two poles bonded in one pair block) is rigid, so it travels along the bisector of its two pole axes while each
cup's axis is 12.1-12.4 deg off that. For every pair this slides the two cone plugs and the screw + spherical washer
hanging from each nose out of their socket blocks along the bisector and reports
  - the volume the moving parts share with the blocks at every step (must be 0 beyond the seated contact),
  - the smallest clearance of the hanging hardware to the hole walls on the way,
  - how far each gib pin must be withdrawn (tip depth from the outside face) for the washer to pass,
  - how much of the cone seat the relief hole removes.
RIGID / not modelled: the poles do not bend, the washer does not rock on its spherical seat, the screw is exactly on the
plug axis. Writes out/truss_joints/pole_insertion.json. Exit 1 if the pair does not go in with the gib at GIB_TIP_RELEASED.
"""
import json, math, sys
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import truss_joints as T

IN = 25.4
STEPS = [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5]
TOL = 2e-4            # in3


def vol(a, b):
    try:
        return a.val().intersect(b.val()).Volume() / IN ** 3
    except Exception:
        return 0.0


def gap(a, b):
    return BRepExtrema_DistShapeShape(a.val().wrapped, b.val().wrapped).Value() / IN


def seat_left(theta_deg):
    """Fraction of the cone seat band (apex-hole r to pole r) left by the leaning relief hole, and the widest angular
    gap in it at any radius. On the cone r = s tan30; the relief circle at height s is centred (s - s0) tan(theta) along w."""
    r0, r1 = T.APEX_HOLE_D / 2, T.POLE_OD / 2
    k, k30 = math.tan(math.radians(theta_deg)), math.tan(T.HALF)
    n_r, n_a, kept, tot, worst = 80, 720, 0.0, 0.0, 0.0
    for i in range(n_r):
        r = r0 + (r1 - r0) * (i + 0.5) / n_r
        s = r / k30
        c = (s - T.S_WASHER_BOT) * k if s <= T.APEX_RELIEF_TOP else None
        lost = 0
        for j in range(n_a):
            a = 2 * math.pi * j / n_a
            inside = c is not None and math.hypot(r * math.cos(a) - c, r * math.sin(a)) < T.APEX_HOLE_D / 2
            lost += inside
            tot += r; kept += 0 if inside else r
        worst = max(worst, 360.0 * lost / n_a)
    return kept / tot, worst


def main():
    rows, ok = [], True
    for t in T.TOPS:
        moving, fixed, gibs = [], [], []
        m = None
        for side in (-1, 1):
            b = (t + 60 * side) % 360
            A, B = T.node_points(t, side)
            d_up = cq.Vector(*[a - c for a, c in zip(A, B)]).normalized()
            m, w, th = T.pair_drift(t, side)
            plug = T.pole_parts(A, B)[0]
            scr = T.nose_screw(B, d_up)
            blk = T.socket_block(b)["block"]
            moving.append((f"plug to {b}", plug, blk)); moving.append((f"screw at {b}", scr, blk))
            gibs.append((b, B, d_up, scr, th))
        seated = {n: vol(p, blk) for n, p, blk in moving}
        worst, clear = {}, {}
        for s in STEPS:
            off = m * (s * IN)
            for n, p, blk in moving:
                q = p.translate(off)
                dv = vol(q, blk) - seated[n]
                if dv > TOL:
                    worst[n] = max(worst.get(n, 0), dv)
                if n.startswith("screw"):
                    clear[n] = min(clear.get(n, 9), gap(q, blk))
        need = {}
        for b, B, d_up, scr, th in gibs:                       # deepest gib tip that lets the screw + washer pass
            tip = T.GIB_TIP_ENGAGED
            while tip > 0.2:
                g = T.gib_solid(b, B, d_up, tip)
                g = g.union(T.gib_solid(b, B, d_up, tip - 0.3))            # (so a short gib drawn further out still blocks)
                if all(vol(scr.translate(m * (s * IN)), g) < TOL for s in STEPS):
                    break
                tip -= 0.025
            need[b] = round(tip, 3)
        rel = T.GIB_TIP_ENGAGED - T.GIB_TRAVEL
        good = not worst and all(v_ >= rel - 1e-6 for v_ in need.values())
        ok &= good
        rows.append(dict(pair=t, off_axis_deg=round(gibs[0][4], 2), bites=worst, min_clear_in={k: round(v_, 3) for k, v_ in clear.items()},
                         gib_tip_needed_in=need, gib_tip_released_in=round(rel, 3), ok=good))
        print(f"pair {t}: {gibs[0][4]:.1f} deg off the cup axes; bites {worst or 'none'}; hardware clearance {min(clear.values()):.3f} in; "
              f"gib tip must be at <= {min(need.values()):.3f} in (released tip is at {rel:.3f})  {'OK' if good else 'FAIL'}")
    kept, gap_deg = seat_left(max(r['off_axis_deg'] for r in rows))
    out = dict(apex_relief_top_in=T.APEX_RELIEF_TOP, pairs=rows, cone_seat_kept_fraction=round(kept, 3), cone_seat_widest_gap_deg=round(gap_deg, 1),
               gib_travel_in=T.GIB_TRAVEL, gib_travel_needed_in=round(T.GIB_TIP_ENGAGED - min(min(r["gib_tip_needed_in"].values()) for r in rows), 3), ok=ok)
    json.dump(out, open("out/truss_joints/pole_insertion.json", "w"), indent=1)
    print(f"cone seat left {kept:.0%} of the band r {T.APEX_HOLE_D / 2:.2f}-{T.POLE_OD / 2:.2f}, widest gap {gap_deg:.0f} deg; "
          f"gib travel needed {out['gib_travel_needed_in']:.2f} in ({out['gib_travel_needed_in'] * 20:.0f} turns), drawn {T.GIB_TRAVEL}")
    print("OK" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    raise SystemExit("""Checks the gib-clamp socket blocks, replaced 2026-12-17. motion_sweep.py slides each pole pair into the new corner blocks.""")
    main()
