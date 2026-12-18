"""
Bending of the mirror cell's Y frame (2026-12-12): plate FE of cell.frame_poly().

cell_joint_study.py's cantilever estimate said the frame's own bending tilts the mirror ~0.15 mm at focus between
horizon and zenith, more than every other cell term, and no model covered it. This is that model.

Kirchhoff plate (scikit-fem Morley triangles, `triangle` mesher) of the real frame outline, 6061, pinned in w at
the three push-screw rest buttons (their own compliance is in cell_joint_study.py). Drilled holes other than the fan
hole are ignored. Loads, 1 g:

  zenith   mirror 23 lb as three equal loads at the triangle pivots; the frame's own weight distributed; posts,
           triangles and pads at their feet.
  horizon  gravity toward 270 deg. The mirror's weight goes into the two edge posts at its CG plane, 3.4" ABOVE the
           frame mid-plane, so each post puts a moment into its foot; the pads carry nothing (pad friction ignored).
           The sideways reaction comes from the board, BELOW the frame: either at the bolts in their bushings
           ("bushing": bolts as cantilevers from the frame thread, equal thirds ASSUMED) or by friction at the push
           tips ("friction"). Moments are applied as couples of vertical forces.

Outputs (-> out/cell/frame_fe.json):
  tilt   the plane through the three pivots; focal-plane shift = f x change of tilt, horizon -> zenith
  decentre  the posts lean with the frame under them, so the mirror moves sideways at the horizon (1:1 at focus)

Variants: plate thickness, and ribs (a 6061 bar on edge on TOP of each arm, and from the 210/330 arms out to the
load posts; the strip under a rib is given the bending stiffness of the T section, which overstates its torsion and
assumes the bar is bonded AND screwed so it cannot slip: treat rib results as a little optimistic).
TOTAL = tilt and decentre added as vectors at the focal plane.

Run from goto-rebuild/:  .venv/bin/python cell_frame_fe.py      (needs scikit-fem and triangle in the venv)
"""
import json
import math
import os

import numpy as np
import scipy.sparse.linalg as spl
import shapely
import triangle as tr
from shapely.geometry import LineString, Polygon
from skfem import Basis, BilinearForm, LinearForm, ElementTriMorley, MeshTri, asm
from skfem.helpers import dd, ddot, eye, trace

import cell

HERE = os.path.dirname(os.path.abspath(__file__))
C = cell.C
REP = cell.report()
LV = cell.levels()
IN = 25.4
F_IN = 63.2          # focal length, in: f/3.95 (Nick 2026-12-17, "or so"; confirm)
E, NU, RHO = 10e6, 0.33, 0.0975
MIRROR_LB = 23.0
R = C["mirror_dia"] / 2
Y_MID = LV["frame_top"] - C["frame_t"] / 2
H_CG = LV["cg"] - Y_MID                       # mirror CG above the frame mid-plane
H_BOARD = LV["board_top"] - Y_MID             # sideways reaction at the bushings (negative: below)
H_TIP = LV["frame_bot"] - Y_MID               # ... or at the push tips
WT = REP["weights_lb"]
PIVOTS = [cell.pivot_xy(t) for t in cell.pads()]
PUSH = [cell.pol(C["push_r"], a) for a in C["tri_angles"]]
BOLTS = [cell.pol(C["r_bolt"], a) for a in C["tri_angles"]]
POST_R = R + C["edge_pad_t"] + C["gusset_base"] / 2
POSTS = [cell.pol(POST_R, a) for a in C["load_posts"]]
GUARDS = [cell.pol(R + C["guard_gap"] + C["post_guard"][0] / 2, a) for a in C["guard_posts"]]
DOWN = np.array([0.0, -1.0])                  # gravity at the horizon, in the (x, z) plane


def mesh(poly, max_area):
    verts, segs, holes = [], [], []

    def add(coords):
        coords = list(coords)[:-1]
        i0, n = len(verts), len(coords)
        verts.extend(coords)
        segs.extend([(i0 + k, i0 + (k + 1) % n) for k in range(n)])
    add(poly.exterior.coords)
    for ring in poly.interiors:
        add(ring.coords)
        holes.append(Polygon(ring).representative_point().coords[0])
    A = dict(vertices=np.array(verts), segments=np.array(segs))
    if holes:
        A["holes"] = np.array(holes)
    B = tr.triangulate(A, f"pq30a{max_area}")
    return MeshTri(B["vertices"].T.copy(), B["triangles"].T.copy())


def t_section_equiv(arm_w, t, rib_w, rib_h):
    """Uniform thickness over the arm width with the same EI as the arm plus a rib on it."""
    a1, a2 = arm_w * t, rib_w * rib_h
    y1, y2 = t / 2, t + rib_h / 2
    yb = (a1 * y1 + a2 * y2) / (a1 + a2)
    i = arm_w * t ** 3 / 12 + a1 * (y1 - yb) ** 2 + rib_w * rib_h ** 3 / 12 + a2 * (y2 - yb) ** 2
    return (12 * i / arm_w) ** (1 / 3)


DRAWN = "drawn"                                   # sentinel: take the bars from cell.C (what cell.py draws)
PIVOT_R = float(np.hypot(*PIVOTS[0]))


def branch_zones(rib_w, rib_h, t):
    """Strip under each brace (cell.brace_line), given the bending stiffness of the T section."""
    out = []
    for a in C["load_posts"]:
        pa, pb, _ = cell.brace_line(a)
        out.append((LineString([pa, pb]).buffer(C["branch_w"] / 2, cap_style=2), t_section_equiv(C["branch_w"], t, rib_w, rib_h)))
    return out


class Frame:
    def __init__(self, t=None, rib=DRAWN, branch=DRAWN, max_area=0.03, poly=None, pivot_hole=None):
        """rib = (rib_w, rib_h, r0, r1): a rib along each of the three arms between radii r0 and r1.
        branch = (rib_w, rib_h): a rib from each 210/330 arm (at r 6.2) out to the inner face of its load post.
        Defaults = the bars drawn in cell.py; pass None for the bare plate. pivot_hole: the 1/4" pivot-screw hole
        through each arm bar (the bar's width is reduced by the hole over 0.3" of its length)."""
        if rib == DRAWN:
            rib = (C["rib_w"], C["rib_h"], *C["rib_r"]) if C.get("ribs") else None
        if branch == DRAWN:
            branch = (C["rib_w"], C["rib_h"]) if C.get("ribs") else None
        self.pivot_hole = cell.has_posts() if pivot_hole is None else pivot_hole
        self.t0 = t or C["frame_t"]
        self.rib = rib
        self.branch = branch
        self.zones = branch_zones(*branch, self.t0) if branch else []
        self.poly = poly or cell.frame_poly()
        self.m = mesh(self.poly, max_area)
        self.ib = Basis(self.m, ElementTriMorley())
        tfun = self.thickness

        @BilinearForm
        def bilin(u, v, w):
            d = E * tfun(w.x[0], w.x[1]) ** 3 / (12 * (1 - NU ** 2))
            cc = lambda T: (1 - NU) * T + NU * eye(trace(T), 2)
            return d * ddot(cc(dd(u)), dd(v))

        @LinearForm
        def selfw(v, w):
            return -RHO * tfun(w.x[0], w.x[1]) * v

        self.K = asm(bilin, self.ib).tocsc()
        self.f_self = asm(selfw, self.ib)
        S = self.P(PUSH)
        self.Kp = (self.K + 1e9 * (S.T @ S)).tocsc()
        self.lu = spl.splu(self.Kp)

    def thickness(self, x, z):
        t = np.full_like(x, self.t0)
        if self.rib:
            rw, rh, r0, r1 = self.rib
            teq = t_section_equiv(C["arm_w"], self.t0, rw, rh)
            for a in C["tri_angles"]:
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                u, v = x * ca + z * sa, -x * sa + z * ca
                t = np.where((u > r0) & (u < r1) & (np.abs(v) < C["arm_w"] / 2), teq, t)
                if self.pivot_hole:
                    thole = t_section_equiv(C["arm_w"], self.t0, rw - 0.257, rh)
                    t = np.where((np.abs(u - PIVOT_R) < 0.15) & (np.abs(v) < C["arm_w"] / 2), thole, t)
        for poly, teq in self.zones:
            inside = shapely.contains_xy(poly, x.ravel(), z.ravel()).reshape(x.shape)
            t = np.where(inside, np.maximum(t, teq), t)
        return t

    def P(self, pts):
        return self.ib.probes(np.array(pts, float).T).tocsr()

    def vec(self, forces):
        """forces = [((x, z), lb)], + = toward the sky."""
        pts = [p for p, _ in forces]
        return self.P(pts).T @ np.array([f for _, f in forces])

    def side(self, p, hvec, h, s=0.2):
        """A sideways force hvec (lb, in-plane) applied at height h above the mid-plane at p, as a couple."""
        hv = np.array(hvec, float)
        mag = np.linalg.norm(hv)
        if mag < 1e-12 or abs(h) < 1e-12:
            return []
        d = hv / mag
        p = np.array(p, float)
        f = mag * h / (2 * s)
        return [(tuple(p + s * d), -f), (tuple(p - s * d), +f)]

    def solve(self, F):
        return self.lu.solve(F)

    def results(self, u):
        w = self.P(PIVOTS) @ u
        A = np.c_[np.ones(3), np.array(PIVOTS)]
        c = np.linalg.solve(A, w)                      # w = c0 + c1 x + c2 z
        # post lean: radial slope at each post foot
        lean = []
        for (x, z), a in zip(POSTS, C["load_posts"]):
            rh = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
            pa, pb = np.array([x, z]) + 0.15 * rh, np.array([x, z]) - 0.15 * rh
            wa, wb = self.P([pa, pb]) @ u
            lean.append(-(wa - wb) / 0.30)             # outward lean angle (top moves outward when the outer edge drops)
        return dict(pivot_w=w, tilt=c[1:], piston=c[0], lean=np.array(lean), reactions=1e9 * (self.P(PUSH) @ u) * -1)

    def zenith(self):
        F = self.f_self.copy()
        f = [(p, -MIRROR_LB / 3 - (WT["triangles"] + WT["pivots"] + WT["pads"]) / 3) for p in PIVOTS]
        f += [(p, -WT["edge_posts"] / 2) for p in POSTS] + [(p, -WT["guard_posts"] / 3) for p in GUARDS]
        return self.solve(F + self.vec(f))

    def horizon(self, reaction="bushing"):
        f = []
        fp = MIRROR_LB / (2 * math.cos(math.radians(45)))
        for (x, z), a in zip(POSTS, C["load_posts"]):
            rh = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            f += self.side((x, z), (fp * rh[0], fp * rh[1]), H_CG)             # mirror pushes the post outward
            f += self.side((x, z), WT["edge_posts"] / 2 * DOWN, H_CG / 2 + 0.3)  # the post's own weight (CG ASSUMED)
        h_tri = (LV["tri_bot"] + LV["frame_top"]) / 2 - Y_MID + 0.6
        for p in PIVOTS:
            f += self.side(p, (WT["triangles"] + WT["pivots"] + WT["pads"]) / 3 * DOWN, h_tri)
        for p in GUARDS:
            f += self.side(p, WT["guard_posts"] / 3 * DOWN, 1.6)
        wtot = MIRROR_LB + REP["cell_lb"]
        pts, h = (BOLTS, H_BOARD) if reaction == "bushing" else (PUSH, H_TIP)
        for p in pts:
            f += self.side(p, -wtot / 3 * DOWN, h)
        return self.solve(self.vec(f))

    def summary(self, reaction="bushing"):
        z, h = self.results(self.zenith()), self.results(self.horizon(reaction))
        dt = h["tilt"] - z["tilt"]
        # mirror decentre at the horizon: it rests on the two posts, each moving radially by lean x H_CG
        A = np.array([[math.cos(math.radians(a)), math.sin(math.radians(a))] for a in C["load_posts"]])
        dec = np.linalg.solve(A, h["lean"] * H_CG)
        tv = -dt * F_IN * IN                           # the focus moves against the slope of the pivot plane
        return dict(
            focus_mm=round(float(np.linalg.norm(dt)) * F_IN * IN, 4),
            total_mm=round(float(np.linalg.norm(tv + dec * IN)), 4),      # tilt and decentre added as vectors
            tilt_vec_mm=[round(float(v), 3) for v in tv], decentre_vec_mm=[round(float(v) * IN, 3) for v in dec],
            tilt_horizon_urad=[round(float(v) * 1e6, 2) for v in h["tilt"]],
            tilt_zenith_urad=[round(float(v) * 1e6, 2) for v in z["tilt"]],
            pivot_w_zenith_in=[round(float(v), 6) for v in z["pivot_w"]],
            pivot_w_horizon_in=[round(float(v), 6) for v in h["pivot_w"]],
            push_reactions_horizon_lb=[round(float(v), 2) for v in h["reactions"]],
            push_reactions_zenith_lb=[round(float(v), 2) for v in z["reactions"]],
            post_lean_urad=[round(float(v) * 1e6, 1) for v in h["lean"]],
            decentre_mm=round(float(np.linalg.norm(dec)) * IN, 4),
            sag_zenith_mm=round(float(-z["piston"]) * IN, 4))


def frame_lb(fr):
    area = fr.poly.area
    extra = 0.0
    if fr.rib:
        rw, rh, r0, r1 = fr.rib
        extra = 3 * rw * rh * (r1 - r0) * RHO
    if fr.branch:
        pa, pb, _ = cell.brace_line(C["load_posts"][0])
        ln = LineString([pa, pb]).length
        extra += 2 * fr.branch[0] * fr.branch[1] * ln * RHO
    return round(area * fr.t0 * RHO + extra, 2)


def main():
    out = dict(inputs=dict(E=E, nu=NU, h_cg_in=round(H_CG, 3), h_board_in=round(H_BOARD, 3), frame_t=C["frame_t"],
                           arm_w=C["arm_w"], push_r=C["push_r"], mirror_lb=MIRROR_LB, cell_lb=REP["cell_lb"]), cases=[])
    base = Frame()
    # mesh check
    fine = Frame(max_area=0.01).summary()["focus_mm"]
    b = base.summary()
    out["mesh_check"] = dict(elements=int(base.m.t.shape[1]), focus_mm=b["focus_mm"], focus_mm_fine_mesh=fine)
    print(f"as drawn (with bars), {base.m.t.shape[1]} elements: {b['focus_mm']} mm at focus (fine mesh {fine})")
    print("  horizon reactions at the push points (lb, 90/210/330):", b["push_reactions_horizon_lb"])
    print("  zenith  reactions:", b["push_reactions_zenith_lb"], " sum", round(sum(b["push_reactions_zenith_lb"]), 1))
    print("  post lean urad:", b["post_lean_urad"], " mirror decentre", b["decentre_mm"], "mm;  zenith sag", b["sag_zenith_mm"], "mm")
    NO = dict(rib=None, branch=None)
    variants = [
        ("AS DRAWN: 1/2 in + arm bars and braces 1/2 x 3/4", dict()),
        ("  the same without the pivot-screw holes in the bars", dict(pivot_hole=False)),
        ("bare 1/2 in plate (before 2026-12-12)", dict(**NO)),
        ("5/8 in plate, no bars", dict(t=0.625, **NO)),
        ("3/4 in plate, no bars", dict(t=0.75, **NO)),
        ("1 in plate, no bars", dict(t=1.0, **NO)),
        ("1/2 in + arm bars 1/2 x 1/2 only", dict(rib=(0.5, 0.5, 1.7, 7.9), branch=None)),
        ("1/2 in + arm bars 1/2 x 3/4 only", dict(rib=(0.5, 0.75, 1.7, 7.9), branch=None)),
        ("1/2 in + arm bars and braces 1/2 x 1", dict(rib=(0.5, 1.0, 1.7, 7.9), branch=(0.5, 1.0))),
    ]
    print(f"\n{'variant':<44}{'frame lb':>9}{'tilt mm':>9}{'decentre':>9}{'TOTAL mm':>9}{'(friction)':>11}{'sag mm':>8}")
    for name, kw in variants:
        fr = base if not kw else Frame(**kw)
        sb, sf = fr.summary("bushing"), fr.summary("friction")
        lb = frame_lb(fr)
        out["cases"].append(dict(name=name, frame_lb=lb, bushing=sb, friction=sf))
        print(f"{name:<44}{lb:>9}{sb['focus_mm']:>9}{sb['decentre_mm']:>9}{sb['total_mm']:>9}{sf['total_mm']:>11}{sb['sag_zenith_mm']:>8}")
    p = os.path.join(HERE, "out", "cell", "frame_fe.json")
    json.dump(out, open(p, "w"), indent=1)
    print("\nwrote", p)


if __name__ == "__main__":
    main()
