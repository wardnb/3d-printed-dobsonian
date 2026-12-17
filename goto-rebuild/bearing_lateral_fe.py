"""
Sideways (out-of-plane) stiffness of the D bearing and its joint to the box side (2026-12-15). bearing_fe.py covers the
D in its own plane only; this is the model that was still missing before the Ds may be cut.

Two Kirchhoff plates (scikit-fem Morley), both real outlines: the spoked D (2 x 18 mm, outer) and the box side = 3" strip
+ back wing (18 mm, inner, held along its glued top and bottom edges). They touch face to face. w is + toward the OUTSIDE
(away from the mirror). Coupling:
  * preloaded: each bolt's clamped patch (r 0.6) ties both plates both ways (friction cone under a tight bolt);
  * loose: the bolt only pulls, along its axis, through a spring K_BOLT; the plates can open anywhere.
  * everywhere else the faces can press but not pull (one-way contact, solved by iteration).
The dowels carry nothing in this direction.

Loads: (1) unit side force at each roller contact; (2) the steady gravity couple: the roller's track runs 0.13" outboard of
the D's mid-plane and the D's mid-plane is 1.06" outboard of the box side's; (3) abuse: a side blow on one D.

Side struts (since 2026-12-15): a spring K_STRUT at the D's tip to a rigid top ring.

RIGID here: the box's boards (their own flex is in mcage_fe.py), roller blocks, rollers, glue lines, inserts (except K_BOLT).
The frequencies are conservative: equal force (not equal movement) at the two rollers, and the 60 in bar lying level at every
altitude. Rollers hold sideways by friction only (about 4 lb each at mu 0.15); past that the rim slides to its tab.
ASSUMED: birch E 1.3e6 psi both ways, nu 0.1, no transverse shear (stiff by roughly 10 % at these spans), K_BOLT 5e4
lb/in, tube yaw inertia as rocker_wall_fe.py. Run from goto-rebuild/ after dob_model.py and rocker_base_fe.py:
  .venv/bin/python bearing_lateral_fe.py   -> out/bearing_fe/lateral.json
"""
import json
import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from shapely.affinity import translate
from shapely.geometry import Point, box

import bearing_fe as B
import rocker
from plate_fe import E, NU, Plate

G, P = B.G, B.P
T_D, T_P = G["bearing_t"], B.T_PANEL
K_BOLT, K_TIE, K_FACE = 5.0e4, 1.0e6, 2.0e5      # bolt pull spring; tight patch; contact per point (lb/in)
TUBE = P["checks"]["tube_weight_lb"]
W_ROLLER = TUBE / 4 / math.cos(math.radians(G["pad_angle"]))
E_TRACK = G["pad_x"] - G["bearing_x"]            # track centre outboard of the D's mid-plane
BOLTS = [(y, z) for y, z, _d, k in G["bearing_holes"] if k == "bolt"]
PHI = (G["pad_angle"], -G["pad_angle"])
STRUT, K_STRUT = rocker.STRUT, 2.6e4 # solid 3/4 rod (2026-12-17): the rod itself ~1.2e5 in series with the same end joints as before (3.3e4, ASSUMED). The tube was 1.55e4
#            # sideways stiffness of the strut with its end joints (ASSUMED; the bare tube is ~2.9e4; was 2.0e4 of 4e4 with the foot at its old, wrong place)


class Joint:
    def __init__(self, preload=True, edges="clamped", wing_glue=True, t_d=T_D, t_p=T_P, bolts=BOLTS, area=0.06, dkw=None, zr=B.WING, strut=0.0):
        d_poly, p_poly = B.outline([], **(dkw or {})), translate(B.panel_poly(zr), xoff=-B.OFF)
        if not wing_glue:                                  # the strip-to-wing edge glue line carries nothing
            p_poly = p_poly.difference(box(-30, -1.52, -5.2, -1.48))
        self.D, self.P = Plate(d_poly, t_d, area), Plate(p_poly, t_p, area)
        self.nD, self.nP = self.D.K.shape[0], self.P.K.shape[0]
        K = sp.block_diag([self.D.K, self.P.K]).tolil()
        x = self.P.m.p[0]
        for yy in (B.Y_PANEL_TOP, B.Y_PANEL_BOT):
            vs = np.where(np.abs(x - yy) < 1e-6)[0]
            assert len(vs) > 5
            for q in self.P.ib.nodal_dofs[0][vs]:
                K[self.nD + q, self.nD + q] += 1e9
            if edges == "clamped":
                mid = self.P.m.p[:, self.P.m.facets].mean(axis=1)[0]
                for q in self.P.ib.facet_dofs[0][np.abs(mid - yy) < 1e-6]:
                    K[self.nD + q, self.nD + q] += 1e9
        self.K0 = K.tocsr()
        both = d_poly.intersection(p_poly)
        inner = both.buffer(-0.12)
        g = [(y, z) for y in np.arange(-16.5, -4.5, 0.4) for z in np.arange(-6.4, 1.6, 0.4) if inner.contains(Point(y, z))]
        ring = [[(y + r * math.cos(a), z + r * math.sin(a)) for r in (0.3, 0.6) for a in np.arange(0, 2 * math.pi, math.pi / 3)]
                for y, z in bolts]
        ring = [[q for q in r if inner.contains(Point(q))] for r in ring]
        self.preload, self.bolts = preload, bolts
        if preload:
            ties = [(q, K_TIE / len(r)) for r in ring for q in r]
            g = [q for q in g if min(math.hypot(q[0] - b[0], q[1] - b[1]) for b in bolts) > 0.6]
        else:
            ties = [(b, K_BOLT) for b in bolts]
        self.Bt, self.kt = self.gap([q for q, _ in ties]), np.array([k for _, k in ties])
        self.Bc = self.gap(g)
        self.Kt = (self.K0 + self.Bt.T @ sp.diags(self.kt) @ self.Bt).tocsr()
        if strut:                                            # side strut from the D's tip to the box's top ring
            W_ = self.w_d([(STRUT["y"], STRUT["z"])])
            self.Kt = (self.Kt + strut * W_.T @ W_).tocsr()

    def gap(self, pts):
        """rows: w_D - w_P at each point (+ = faces open)"""
        return sp.hstack([self.D.probe(pts), -self.P.probe(pts)]).tocsr()

    def solve(self, f):
        on = np.ones(self.Bc.shape[0], bool)
        for i in range(60):
            S = self.Bc[on]
            u = spl.spsolve((self.Kt + K_FACE * S.T @ S).tocsc(), f)
            new = (self.Bc @ u) < 0
            if (new == on).all():
                break
            on = new
        else:
            raise RuntimeError("contact did not settle")
        return u

    def w_d(self, pts):
        return sp.hstack([self.D.probe(pts), sp.csr_matrix((len(pts), self.nP))]).tocsr()

    def w_p(self, pts):
        return sp.hstack([sp.csr_matrix((len(pts), self.nD)), self.P.probe(pts)]).tocsr()

    def bolt_pull(self, u):
        """loose model only: pull in each bolt, prying included"""
        return self.kt * (self.Bt @ u)


def rollers(alt, r=None):
    return [tuple(B.rim_point(p, alt, r or G["R"] - 0.25)[0]) for p in PHI]


def couple(W, pt, vec, lever, h=0.4):
    """moment of an in-plane force vec acting `lever` outboard of the plate's mid-plane, as two opposite side forces.
    force F along n at x = +lever does work F * u_n = F * (-lever * dw/dn)."""
    F = math.hypot(*vec)
    if F < 1e-9:
        return 0
    n = np.array(vec) / F
    a, b = np.array(pt) + h / 2 * n, np.array(pt) - h / 2 * n
    S = W([a, b])
    return np.asarray((S[1] - S[0]).todense()).ravel() * F * lever / h


def gravity(j, alt, g=1.0):
    """roller reactions (in plane) carried through the eccentric planes; in-plane bolt shares from a rigid bolt group"""
    f = np.zeros(j.nD + j.nP)
    tot, mom = np.zeros(2), 0.0
    c = np.mean(j.bolts, axis=0)
    for pt in rollers(alt):
        n = -np.array(pt) / math.hypot(*pt)                         # push toward the altitude axis
        F = g * W_ROLLER * n
        h = 0.2                                                      # the point sits 0.25 in from the rim
        f += couple(lambda q: j.w_d(q), np.array(pt) + h * n, F, E_TRACK, h=0.4)
        tot += F
        r = np.array(pt) - c
        mom += r[0] * F[1] - r[1] * F[0]
    J = sum((b[0] - c[0]) ** 2 + (b[1] - c[1]) ** 2 for b in j.bolts)
    for b in j.bolts:
        r = np.array(b) - c
        q = tot / len(j.bolts) + mom / J * np.array([-r[1], r[0]])  # force this bolt passes from the D to the panel
        f += couple(lambda s: j.w_d(s), b, -q, -T_D / 2)             # on the D at its inner face
        f += couple(lambda s: j.w_p(s), b, q, T_P / 2)               # on the panel at its outer face
    return f


def stiffness(j, alt):
    pts = rollers(alt)
    W = j.w_d(pts)
    C = np.zeros((2, 2))
    for s in (1, -1):                                                # average of push and pull (one-way contact)
        for k in range(2):
            u = j.solve(s * np.asarray(W[k].todense()).ravel())
            C[:, k] += s * (W @ u) / 2
    return C


def tube_modes(k_sway, k_yaw):
    z = G["R"] * math.sin(math.radians(G["pad_angle"]))
    inertia = TUBE / 386.1 * 60.0 ** 2 / 12
    return (math.sqrt(4 * k_sway * 386.1 / TUBE) / (2 * math.pi), math.sqrt(4 * k_yaw * z * z / inertia) / (2 * math.pi), 4 * k_yaw * z * z)


_W = {c["name"].split(",")[0]: dict(k_sway_lbin=c["k_sway"], k_yaw_lbin=c["k_yaw"]) for c in json.load(open("out/rocker/base_fe.json"))["cases"]}
WH = _W["2 gussets/wall at y 6.2"]                  # rocker_base_fe.py: walls with the corner gussets, as drawn
WH0 = _W["no stiffeners (until 2026-12-15)"]
ALTS = (15, 30, 45, 60, 75, 90)


def report(label, wall=None, **kw):
    wall = wall or WH
    j, rows = Joint(**kw), []
    print(f"\n{label}")
    for alt in ALTS:
        C = stiffness(j, alt)
        ks, ky = 1 / (C.sum() / 2), 1 / ((C[0, 0] + C[1, 1] - C[0, 1] - C[1, 0]) / 2)
        kst, kyt = 1 / (1 / ks + 1 / wall["k_sway_lbin"]), 1 / (1 / ky + 1 / wall["k_yaw_lbin"])
        fs, fy, kth = tube_modes(kst, kyt)
        ug = j.solve(gravity(j, alt))
        wg = (j.w_d(rollers(alt)) @ ug) * 1000
        r = dict(alt=alt, k_front=round(1 / C[0, 0]), k_back=round(1 / C[1, 1]), k_sway=round(ks), k_yaw=round(ky), sway_hz=round(fs, 1),
                 yaw_hz=round(fy, 1), yaw_arcsec_per_inlb=round(206265 / kth, 3), gravity_rim_mil=[round(float(v), 2) for v in wg])
        rows.append(r)
        print(f"  alt {alt:2d}: one roller {r['k_front']:>6}/{r['k_back']:>6} lb/in  both same way {r['k_sway']:>6}, opposite {r['k_yaw']:>6} per roller"
              f" | with wall: sway {fs:.1f} Hz, yaw {fy:.1f} Hz, {r['yaw_arcsec_per_inlb']:.2f} arcsec/in-lb | gravity moves the rim {wg[0]:+.2f}/{wg[1]:+.2f} mil")
    return j, rows


def abuse(label, **kw):
    """no preload: pull in the worst bolt per lb of side force at the rim, and for 1 g of tube sideways on one D"""
    j, out = Joint(preload=False, **kw), []
    print(f"\n{label}: bolt pull with NO preload (prying included)")
    for alt in (15, 45, 90):
        for who, pt in zip(("front", "back"), rollers(alt)):
            for s in (1, -1):
                u = j.solve(s * np.asarray(j.w_d([pt]).todense()).ravel())
                t = float(j.bolt_pull(u).max())
                out.append(dict(alt=alt, roller=who, push="out" if s > 0 else "in", bolt_lb_per_lb=round(t, 2)))
    g3 = {a: round(float(j.bolt_pull(j.solve(gravity(j, a, 3.0))).max())) for a in ALTS}
    w = max(out, key=lambda r: r["bolt_lb_per_lb"])
    print(f"  worst {w['bolt_lb_per_lb']} lb per lb of side force ({w}); whole tube ({TUBE:.0f} lb) sideways on one rim point: "
          f"{w['bolt_lb_per_lb'] * TUBE:.0f} lb; 3 g straight down: {g3} lb")
    return dict(rows=out, worst=w, one_g_sideways_lb=round(w["bolt_lb_per_lb"] * TUBE), shock_3g_down_lb=g3)


def main():
    res = dict(inputs=dict(E=E, tube_lb=TUBE, roller_lb=round(W_ROLLER, 1), K_BOLT=K_BOLT, wall=WH, bolts=BOLTS), cases={})
    for key, label, kw in (("drawn", "AS DRAWN (struts, gussets), bolts tight, panel edges clamped", dict(strut=K_STRUT)),
                           ("drawn_hinged", "AS DRAWN, panel edges hinged (soft glue lines)", dict(edges="hinged", strut=K_STRUT)),
                           ("drawn_soft", "AS DRAWN, hinged, strut joints 4x softer", dict(edges="hinged", strut=K_STRUT / 4)),
                           ("before", "BEFORE 2026-12-15 (no struts, no gussets), hinged", dict(edges="hinged", wall=WH0)),
                           ("gussets_only", "Gussets, no struts, hinged", dict(edges="hinged")),
                           ("worst", "Hinged edges AND strip-to-wing glue line carries nothing", dict(edges="hinged", wing_glue=False)),
                           ("loose", "Bolts with no preload, hinged edges", dict(edges="hinged", preload=False)),
                           ("mesh", "Mesh check: as drawn, elements half the area", dict(area=0.03, strut=K_STRUT)),
                           ("old_like", "STAND-IN for the old kit joint: one 18 mm layer, plain 3 in strip, two bolts without preload (new outline; real bolt places unknown)",
                            dict(edges="hinged", preload=False, t_d=T_D / 2, zr=B.STRIP, bolts=[(-10.8, 0.9), (-10.8, -0.9)], dkw=dict(spokes={})))):
        res["cases"][key] = dict(label=label, rows=report(label, **kw)[1])
    res["abuse"] = abuse("As drawn, hinged edges", edges="hinged", strut=K_STRUT)
    json.dump(res, open("out/bearing_fe/lateral.json", "w"), indent=1)


if __name__ == "__main__":
    main()
