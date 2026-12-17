"""Waypoint finder on the mirror box: mount stiffness and line of sight  (2026-12-13)

The finder cradle now spans the box's two boards on the belly side (upper_cage.FCB, 270 deg). Two checks:
  1. STIFFNESS: the cradle bar as an Euler beam pinned at the two angle blocks; the tilt plate + shoe + finder is a rigid
     body standing on the bar at the hinge and at the push/pull screws. Tube horizontal: the weight pulls square to the bar.
     Tube at the zenith: the weight acts along the bar, 2.4 in off it (a couple on the two points). Reported: finder tilt
     15 -> 90 deg, for the drawn bar and two thicker ones.
     RIGID: the boards and angle blocks (radial loads go into the boards in their own plane), tilt plate, shoe, set screws,
     the finder itself. Pinned ends are the soft assumption for the bar.
  2. LINE OF SIGHT: a cone from the objective (50 mm aperture, +/-1 deg field) 48 in forward must miss every tube solid, and
     every rocker / ground solid at 15-90 deg altitude; margin to the shroud from its hem sizes.
Writes out/audit/finder_box.json. Run after dob_model.py.
"""
import json, math, sys
import numpy as np
import cadquery as cq
import upper_cage as uc
import motion_sweep as ms

IN = 25.4
P = json.load(open("out/params.json"))
F, G = P["frame"], P["rocker"]
C = uc.FCB
W_FINDER, W_PLATE = 1.14, 0.35                     # lb: Waypoint (515 g measured); tilt plate + yoke + shoe (from the solids)
E_AL = 1.0e7


def beam_tilt(t, w=None):
    """-> (tilt per g radial, tilt per g axial, swing 15-90 deg), arcmin."""
    w = w or C["bar_w"]
    a = sum(C["bar_screw_y"]) / 2                   # pinned at the middle of each block's two bar screws
    y1, y2 = C["pivot_y"], (C["pull_y"] + C["push_y"]) / 2
    info = uc.finder_cradle("box")["info"]
    h = info["finder_axis_r"] - (C["blk_x1"] + t / 2)
    Wt = W_FINDER + W_PLATE
    ycg = (W_FINDER * C["finder_y"]) / Wt
    hcg = (W_FINDER * h + W_PLATE * 0.6) / Wt
    I = w * t ** 3 / 12
    n = 121
    ys = np.linspace(-a, a, n); L = ys[1] - ys[0]
    K = np.zeros((2 * n, 2 * n))
    ke = E_AL * I / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                       [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    for e in range(n - 1):
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += ke
    i1, i2 = int(np.argmin(abs(ys - y1))), int(np.argmin(abs(ys - y2)))
    free = [i for i in range(2 * n) if i not in (0, 2 * n - 2)]
    d = ys[i2] - ys[i1]

    def solve(F1, F2):
        f = np.zeros(2 * n); f[2 * i1] = F1; f[2 * i2] = F2
        u = np.zeros(2 * n); u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
        return (u[2 * i2] - u[2 * i1]) / d
    F2 = Wt * (ycg - ys[i1]) / d
    tr, ta = solve(Wt - F2, F2), solve(-Wt * hcg / d, Wt * hcg / d)
    al = np.radians(np.arange(15, 91))
    sw = max(np.ptp(tr * np.cos(al) + ta * np.sin(al)), np.ptp(tr * np.cos(al) - ta * np.sin(al)))
    am = lambda x: round(abs(math.degrees(x)) * 60, 2)
    return am(tr), am(ta), am(sw)


def sight():
    za = G["z_alt"] * IN
    A0, A1 = cq.Vector(0, 0, za), cq.Vector(1, 0, za)
    info = uc.finder_cradle("box")["info"]
    rf = info["finder_axis_r"]
    import mirror_box as mb
    ymid = mb.levels(F["y_mirror"])["mid"]
    y_obj = ymid + C["finder_y"] + C["finder_len"] / 2
    Lc = 48.0
    # zenith pose: tube y -> world z, the belly side (tube -z) -> world +y
    cone = cq.Solid.makeCone(1.0 * IN, (1.0 + Lc * math.tan(math.radians(1.0))) * IN, Lc * IN,
                             cq.Vector((mb.M["finder_x"] + rf * math.cos(math.radians(C["angle"]))) * IN, -rf * math.sin(math.radians(C["angle"])) * IN, za + y_obj * IN), cq.Vector(0, 0, 1))
    parts = list(ms.load(ms.STEP))
    hits = {}
    cz = cone.rotate(A0, A1, -45)                                   # the STEP holds the tube at 45 deg
    fnd = [s for n, t, s in parts if n == "boxfinder_waypoint"][0]
    back = cq.Solid.makeCylinder(0.9 * IN, 1.0 * IN, cq.Vector((mb.M["finder_x"] + rf * math.cos(math.radians(C["angle"]))) * IN, -rf * math.sin(math.radians(C["angle"])) * IN, za + (y_obj - 1.0) * IN), cq.Vector(0, 0, 1)).rotate(A0, A1, -45)
    seen = 3.0 - back.intersect(fnd).Volume() / IN ** 3            # sanity: the inch behind the cone's start is inside the finder (2.5 in3)
    for n, t, s in parts:
        if t and n != "boxfinder_waypoint":
            v = cz.intersect(s).Volume() / IN ** 3
            if v > 1e-4:
                hits[f"tube:{n}"] = round(v, 3)
    for alt in (15, 30, 45, 60, 75, 90):
        ca = cone.rotate(A0, A1, -(90 - alt))
        bb = ca.BoundingBox()
        for n, t, s in parts:
            if t:
                continue
            b2 = s.BoundingBox()
            if b2.xmin > bb.xmax or b2.xmax < bb.xmin or b2.ymin > bb.ymax or b2.ymax < bb.ymin or b2.zmin > bb.zmax or b2.zmax < bb.zmin:
                continue
            v = ca.intersect(s).Volume() / IN ** 3
            if v > 1e-4:
                hits[f"alt{alt}:{n}"] = round(v, 3)
    hem = json.load(open("out/audit/soft_parts.json"))["shroud"]["bottom_outline_extent_in"]
    shroud_r = max(abs(hem[1]), 10.25)                              # the hull at 270 deg: box hem (z min) or the cage ring
    return dict(finder_axis_r_in=rf, objective_y_in=round(y_obj, 2), cone_len_in=Lc, hits=hits,
                shroud_margin_in=round(rf - 1.0 - Lc * math.tan(math.radians(1.0)) - shroud_r, 2),
                cone_touches_finder_front=bool(seen < 0.6))


def main():
    out = dict(where=uc.FINDER_ON, angle=C["angle"], bars={})
    for t in (0.25, 0.375, 0.5):
        tr, ta, sw = beam_tilt(t)
        out["bars"][f"{t}"] = dict(tilt_horizontal_arcmin=tr, tilt_zenith_arcmin=ta, swing_15_90_arcmin=sw)
        print(f"bar {t:5.3f} x {C['bar_w']} in: finder tilt {tr:.2f}' tube horizontal, {ta:.2f}' at the zenith, swing 15-90 deg {sw:.2f}'"
              + ("   <- drawn" if abs(t - C["bar_t"]) < 1e-6 else ""))
    out["drawn_swing_arcmin"] = out["bars"][f"{C['bar_t']}"]["swing_15_90_arcmin"]
    s = sight(); out["sight"] = s
    print(f"line of sight: finder axis {s['finder_axis_r_in']} in from the tube axis, objective {s['objective_y_in']} in along the tube from the altitude axis; "
          f"shroud margin {s['shroud_margin_in']} in; hits: {s['hits'] or 'none'}")
    ok = s["cone_touches_finder_front"] and not s["hits"] and s["shroud_margin_in"] > 0.25 and out["drawn_swing_arcmin"] < 1.0
    out["ok"] = ok
    json.dump(out, open("out/audit/finder_box.json", "w"), indent=1)
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
