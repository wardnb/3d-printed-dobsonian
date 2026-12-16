"""Kirchhoff bending plate (scikit-fem Morley) shared by bearing_lateral_fe.py and rocker_base_fe.py. Inches, lb, psi."""
import numpy as np
from skfem import Basis, BilinearForm, ElementTriMorley, asm
from skfem.helpers import dd, ddot, eye, trace

from cell_frame_fe import mesh

E, NU = 1.3e6, 0.1                        # Baltic birch, ASSUMED the same both ways


class Plate:
    def __init__(self, poly, t, area):
        self.m = mesh(poly, area)
        self.ib = Basis(self.m, ElementTriMorley())

        @BilinearForm
        def a(u, v, w):
            return E * t ** 3 / (12 * (1 - NU ** 2)) * ddot((1 - NU) * dd(u) + NU * eye(trace(dd(u)), 2), dd(v))
        self.K = asm(a, self.ib).tocsr()

    def probe(self, pts):
        return self.ib.probes(np.array(pts, float).T).tocsr()
