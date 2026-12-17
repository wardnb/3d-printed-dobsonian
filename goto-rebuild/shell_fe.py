"""Flat-shell FE for boxes made of rectangular panels (2026-12-17): every panel is a grid of 4-node elements = plane-stress Q4 with
incompatible modes + the 12-term (ACM) Kirchhoff plate. Beams from cage_fe.Frame join in at shared nodes. Inches, lb. Sparse solve.
`python shell_fe.py` runs the checks against closed-form answers. Panels are glued edge to edge (shared nodes: RIGID glue lines)."""
import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

from cage_fe import Frame

GP = [(-math.sqrt(.6), 5 / 9), (0.0, 8 / 9), (math.sqrt(.6), 5 / 9)]
PX = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3), (3, 1), (1, 3)]


def _d(x, y, dx, dy):
    r = []
    for p, q in PX:
        c = 1.0
        for k in range(dx):
            c *= p - k
        for k in range(dy):
            c *= q - k
        r.append(c * x ** max(p - dx, 0) * y ** max(q - dy, 0) if c else 0.0)
    return r


def element(la, lb, t, E, G, nu):
    """24x24 stiffness, nodes (0,0)(la,0)(la,lb)(0,lb), dofs u v w rx ry rz in the local frame."""
    D = np.array([[E / (1 - nu * nu), nu * E / (1 - nu * nu), 0], [nu * E / (1 - nu * nu), E / (1 - nu * nu), 0], [0, 0, G]])
    sg = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    Km = np.zeros((12, 12))
    C = np.array([r for s, q in sg for r in (_d(s * la / 2, q * lb / 2, 0, 0), _d(s * la / 2, q * lb / 2, 0, 1), [-v for v in _d(s * la / 2, q * lb / 2, 1, 0)])])
    Ci, Kb = np.linalg.inv(C), np.zeros((12, 12))
    for a, wa in GP:
        for b, wb in GP:
            w = wa * wb * la * lb / 4
            B = np.zeros((3, 12))
            for i, (s, q) in enumerate(sg):
                nx, ny = s * (1 + q * b) / 4 * 2 / la, q * (1 + s * a) / 4 * 2 / lb
                B[0, 2 * i] = nx; B[1, 2 * i + 1] = ny; B[2, 2 * i] = ny; B[2, 2 * i + 1] = nx
            mx, my = -2 * a * 2 / la, -2 * b * 2 / lb
            B[0, 8] = mx; B[1, 9] = mx * 0; B[2, 9] = mx; B[2, 10] = my; B[1, 11] = my
            Km += t * w * B.T @ D @ B
            x, y = a * la / 2, b * lb / 2
            H = np.array([_d(x, y, 2, 0), _d(x, y, 0, 2), [2 * v for v in _d(x, y, 1, 1)]]) @ Ci
            Kb += t ** 3 / 12 * w * H.T @ D @ H
    Km = Km[:8, :8] - Km[:8, 8:] @ np.linalg.solve(Km[8:, 8:], Km[8:, :8])
    K = np.zeros((24, 24))
    im = [6 * i + k for i in range(4) for k in (0, 1)]
    ib = [6 * i + k for i in range(4) for k in (2, 3, 4)]
    K[np.ix_(im, im)] += Km
    K[np.ix_(ib, ib)] += Kb
    for i in range(4):
        K[6 * i + 5, 6 * i + 5] += 1e-3 * G * t * la * lb              # drilling: token stiffness
    return K


class Shell(Frame):
    def __init__(self):
        super().__init__()
        self.q, self.key, self.masses = [], {}, []

    def at(self, p):
        k = tuple(round(c, 4) for c in p)
        if k not in self.key:
            self.key[k] = self.node(*k)
        return self.key[k]

    def panel(self, origin, e1, e2, as_, bs, t, E, G, nu=0.05, dens=0.0243, keep=lambda a, b: True):
        """Grid of elements at origin + a e1 + b e2 over the lines as_, bs; keep(a, b) at the element centre. Returns weight."""
        o, e1, e2 = (np.array(v, float) for v in (origin, e1, e2))
        R, cache, tot = np.vstack([e1, e2, np.cross(e1, e2)]), {}, 0.0
        for a0, a1 in zip(as_, as_[1:]):
            for b0, b1 in zip(bs, bs[1:]):
                if not keep((a0 + a1) / 2, (b0 + b1) / 2):
                    continue
                n = [self.at(o + a * e1 + b * e2) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
                kk = (round(a1 - a0, 5), round(b1 - b0, 5))
                if kk not in cache:
                    T = np.kron(np.eye(8), R)
                    cache[kk] = T.T @ element(*kk, t, E, G, nu) @ T
                self.q.append((n, cache[kk]))
                w = kk[0] * kk[1] * t * dens
                tot += w
                self.masses += [(i, w / 4) for i in n]
        return tot

    def factor(self):
        n = len(self.nodes)
        I, J, V = [], [], []

        def add(dofs, k):
            I.append(np.repeat(dofs, len(dofs))); J.append(np.tile(dofs, len(dofs))); V.append(k.ravel())
        for nn, k in self.q:
            add(np.concatenate([np.arange(6 * i, 6 * i + 6) for i in nn]), k)
        for i, j, pr, ref in self.elems:
            xi, xj = np.array(self.nodes[i]), np.array(self.nodes[j])
            d = xj - xi; L = np.linalg.norm(d); ex = d / L
            if ref is None:
                ref = np.array([0, 1, 0.0]) if abs(ex[1]) < 0.9 else np.array([1, 0, 0.0])
            ez = np.cross(ex, ref); ez /= np.linalg.norm(ez)
            T = np.kron(np.eye(4), np.vstack([ex, np.cross(ez, ex), ez]))
            add(np.r_[6 * i:6 * i + 6, 6 * j:6 * j + 6], T.T @ self.k_local(L, *(pr[k] for k in ("E", "G", "A", "Iy", "Iz", "J"))) @ T)
        K = sp.coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(6 * n, 6 * n)).tocsc() + 1e-6 * sp.eye(6 * n)
        self.free = np.ones(6 * n, bool)
        for nd, dofs in self.fixed.items():
            self.free[[6 * nd + d for d in dofs]] = False
        self.lu = spl.splu(K[self.free][:, self.free].tocsc())

    def solve(self):
        if not hasattr(self, "lu"):
            self.factor()
        n = len(self.nodes)
        F = np.zeros(6 * n)
        for nd, f in self.loads.items():
            F[6 * nd:6 * nd + 6] += f
        u = np.zeros(6 * n)
        u[self.free] = self.lu.solve(F[self.free])
        return u.reshape(n, 6)


def lines(lo, hi, h, *feat):
    """grid lines from lo to hi, about h apart, passing through feat"""
    pts = sorted({round(v, 4) for v in (lo, hi, *feat) if lo - 1e-6 <= v <= hi + 1e-6})
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        k = max(1, round((b - a) / h))
        out += [a + (b - a) * i / k for i in range(1, k + 1)]
    return out


def selftest():
    E, nu = 1.3e6, 0.3
    G = E / 2 / (1 + nu)
    a, t = 20.0, 0.5                                                     # simply supported square plate, centre load: w = 0.0116 P a^2 / D
    s = Shell(); g = lines(0, a, 1)
    s.panel((0, 0, 0), (1, 0, 0), (0, 0, 1), g, g, t, E, G, nu)
    for (x, y, z), i in s.key.items():
        if x in (0, a) or z in (0, a):
            s.fix(i, (0, 1, 2))
    s.load(s.at((10, 0, 10)), (0, 1, 0, 0, 0, 0))
    w, ex = s.solve()[s.at((10, 0, 10)), 1], 0.0116 * a * a / (E * t ** 3 / 12 / (1 - nu ** 2))
    L, h = 20.0, 4.0                                                     # cantilever in its own plane, end load: PL^3/3EI + PL/kGA
    s2 = Shell(); s2.panel((0, 0, 0), (1, 0, 0), (0, 1, 0), lines(0, L, 1), lines(0, h, 1), t, E, G, nu)
    for (x, y, z), i in s2.key.items():
        if x == 0:
            s2.fix(i, range(6))
        if x == L:
            s2.load(i, (0, (0.125 if y in (0, h) else 0.25), 0, 0, 0, 0))
    v, ev = s2.solve()[s2.at((L, 2, 0)), 1], L ** 3 / 3 / E / (t * h ** 3 / 12) + L / (5 / 6 * G * t * h)
    s3 = Shell(); b = 4.0; m = [-b / 2 + i for i in range(5)]             # square box tube in torsion (walls must work together): Bredt
    for o, e in (((0, -b / 2, 0), (1, 0, 0)), ((0, b / 2, 0), (1, 0, 0)), ((-b / 2, 0, 0), (0, 1, 0)), ((b / 2, 0, 0), (0, 1, 0))):
        s3.panel(o, e, (0, 0, 1), m, lines(0, 24, 1), 0.1, E, G, nu)
    r = {}
    for (x, y, z), i in s3.key.items():
        if z == 0:
            s3.fix(i, range(6))
        if z == 24:
            r[i] = (x, y)
    J2 = sum(x * x + y * y for x, y in r.values())
    for i, (x, y) in r.items():
        s3.load(i, (-y / J2, x / J2, 0, 0, 0, 0))
    u = s3.solve()
    def twist(zz):
        return sum(-u[i, 0] * y + u[i, 1] * x for (x, y, z), i in s3.key.items() if z == zz) / J2
    th, et = twist(18) - twist(6), 12 / (G * 4 * (b * b) ** 2 * 0.1 / (4 * b))      # between stations away from the ends
    for nme, q, e in (("plate, centre load", w, ex), ("cantilever in plane", v, ev), ("box tube twist", th, et)):
        print(f"{nme:22s} FE {q:.4e}  theory {e:.4e}  ratio {q / e:.3f}")
        assert abs(q / e - 1) < 0.06, nme


if __name__ == "__main__":
    selftest()
