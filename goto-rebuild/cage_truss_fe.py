"""
Cage and truss in ONE frame model (2026-12-12 audit).

cage_fe.py pins the cage at the three pair-block points; truss_fe.py carries the cage as a rigid body. Their two
numbers were simply added in the error budget. Here the cage_fe frame (rings as slotted Vierendeels, posts,
diagonals, rails, spider, finder) stands on the six truss_fe poles, pinned at the stub sockets (box rigid: its
term is in mcage_fe.py). Same metric as both: the primary's focus reflected by the deflected secondary, minus the
eyepiece's motion, horizon -> zenith.

The pair blocks are taken as clamped rigidly to the lower ring (one knob + a dowel on a flat face); a moment-free
joint there is a mechanism in this model, so that joint's seating matters. The drift is larger than the two separate
numbers added (0.019 + 0.032) mainly because truss_fe.py lumps 15.5 lb on the axis, while the real cage, focuser,
finder and blocks are 17.3 lb with the focuser 12" off the axis.

Run from goto-rebuild/:  .venv/bin/python cage_truss_fe.py  -> out/upper_cage/cage_truss_fe.json
"""
import json
import math

import numpy as np

import cage_fe as cf
import truss_fe as tf
import upper_cage as uc

OD, WALL, E_CF, G_CF = 1.24, 0.058, 13.3e6, 0.6e6      # Rock West 45562, UD; shear modulus ASSUMED (0 deg plies)


def spring(k, kr, L):
    """a stub of length L as a joint: k lb/in along and across, kr in-lb/rad in every direction"""
    return dict(E=k * L, G=kr * L / 2, A=1.0, Iy=kr / k, Iz=kr / k, J=2.0)


def build(poles="carbon", apex="rigid", pair_k=None, base_k=None, **kw):
    """pair_k = (lb/in, in-lb/rad) of each pair block on the ring, base_k = lb/in of each corner joint on the box; None = rigid."""
    fr, masses, ids = cf.build(**kw)
    bases, fr.pair = {}, []                               # per call: a module-level cache keyed by id(fr) handed a later model the nodes of a dead one (NaN, 2026-12-17)
    props, A = tf.tube_props(OD, WALL, E_CF, G_CF) if poles == "carbon" else tf.tube_props(1.25, 0.062)
    dens = 0.058 if poles == "carbon" else 0.0975
    for a in uc.APEX:
        ring_nd = [n for n, d in fr.fixed.items() if np.allclose(fr.nodes[n][::2], cf.uc.pol(cf.R_C, a), atol=0.05)][0]
        del fr.fixed[ring_nd]
        tx, tz = tf.pol(tf.R_TOP, a)
        ap = fr.node(tx, tf.Y_APEX - tf.Y_SEC, tz)
        if pair_k:
            y0 = fr.nodes[ring_nd]
            j = fr.node(y0[0], y0[1] - 0.1, y0[2])
            fr.pair.append(len(fr.elems))
            fr.beam(ring_nd, j, spring(*pair_k, 0.1)); fr.beam(j, ap, cf.RIGID)
        elif apex == "rigid":
            fr.beam(ring_nd, ap, cf.RIGID)              # pair block: one knob + a dowel under the ring
        else:                                           # pinned: the block carries no moment into the ring
            fr.beam(ring_nd, ap, dict(E=1e9, G=1e9, A=1.0, Iy=1e-9, Iz=1e-9, J=1e-9))
        masses.append((ap, 0.45))                       # pair block
        for b in (a - 60, a + 60):
            bx, bz = tf.base_xz(b % 360, "zigzag")
            p0, p1 = np.array([bx, tf.Y_BASE - tf.Y_SEC, bz]), np.array(fr.nodes[ap])
            key = tuple(np.round(p0, 4))
            bn = bases.get(key)
            if bn is None:
                bn = fr.node(*p0)
                if base_k:
                    an = fr.node(p0[0], p0[1] - 0.5, p0[2]); fr.fix(an, range(6))
                    fr.beam(an, bn, dict(E=base_k * 0.5, G=base_k * 0.5, A=1.0, Iy=base_k * 0.5 ** 3 / 12 / (base_k * 0.5), Iz=base_k * 0.5 ** 3 / 12 / (base_k * 0.5), J=1e-3))
                else:
                    fr.fix(bn, (0, 1, 2))
                bases[key] = bn
            prev = bn
            for s in np.linspace(0, 1, 5)[1:]:
                nd = ap if s == 1 else fr.node(*(p0 + (p1 - p0) * s))
                fr.beam(prev, nd, props)
                masses.append((nd, dens * A * np.linalg.norm(p1 - p0) / 4))
                prev = nd
    return fr, masses, ids


def sweep(label, **kw):
    fr, masses, ids = build(**kw)
    res = [cf.collimation_error(fr, masses, ids, a) for a in (0, 30, 45, 60, 90)]
    errs = np.array([r["err_in"] for r in res])
    swing = float(np.linalg.norm(errs[0] - errs[-1]) * 25.4)
    resid = float(max(np.linalg.norm(e - errs[2]) * 25.4 for e in errs))
    fr.loads = {}
    fr.load(ids["hub"], [0, 0, 1.0, 0, 0, 0])
    d = fr.solve()[ids["hub"], 2]
    w = sum(m for _, m in masses)
    f_lat = math.sqrt(386.1 / (d * w)) / (2 * math.pi)
    print(f"{label:46s} drift 0->90 {swing:6.3f} mm | after collimating at 45 {resid:6.3f} | sideways mode ~{f_lat:4.1f} Hz | {w:.1f} lb up top")
    return dict(name=label, drift_mm=round(swing, 4), after_45_mm=round(resid, 4), lateral_hz=round(f_lat, 1), mass_lb=round(w, 1))


if __name__ == "__main__":
    out = [sweep("cage on carbon truss, pair blocks rigid"),
           sweep("the same with 1 in solid rings (cage ~rigid, heavier)", ring_t=1.0, slotted=False),
           sweep("cage on 1.25 Al truss, pair blocks rigid", poles="al")]
    print("\nseparate models for comparison: cage alone 0.019 (0.012 after 45), truss alone 0.032 mm")
    json.dump(dict(pole=dict(od=OD, wall=WALL, E=E_CF, G=G_CF), cases=out), open("out/upper_cage/cage_truss_fe.json", "w"), indent=1)
