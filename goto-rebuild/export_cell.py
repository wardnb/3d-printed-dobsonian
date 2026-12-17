"""Fit-check the new mirror cell and export its cut files (DXF per part), a STEP and a cut sheet.
Run from goto-rebuild/:  python export_cell.py"""
import itertools
import json
import math
import os

import cadquery as cq

import cell

IN = cell.IN
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "cell")
os.makedirs(OUT, exist_ok=True)
c = cell.C
P, L = cell.build()
rep = cell.report()

# --- fit checks (inside the cell; the ball-in-seat and bolt-in-thread overlaps are by design)
skip = [{"triangles", "pivots"}, {"frame", "collimation_bolts"}, {"frame", "push_pads"}, {"collimation_bolts", "disc_springs"},
        {"push_pads", "push_screws"}, {"collimation_bolts", "bushings"}, {"push_screws", "push_inserts"},
        {"disc_springs", "bushings"}]
# stiffening bars: every bar must lie on the plate, and every screw inside its bar with >= 0.12" of metal each side
arms_, braces_ = cell.rib_polys()
fp = cell.frame_poly()
rep["bars_on_plate"] = all(fp.buffer(0.005).contains(b) for b in arms_ + braces_)
from shapely.geometry import Point as _Pt
from shapely.ops import unary_union as _uu
bars_u = _uu(arms_ + braces_) if arms_ else None
rep["bar_screw_edge_min_in"] = round(min(bars_u.exterior.distance(_Pt(x, z)) if bars_u.geom_type == "Polygon" else
                                         min(g.exterior.distance(_Pt(x, z)) for g in bars_u.geoms if g.contains(_Pt(x, z)))
                                         for x, z in cell.rib_screws()) - 0.095, 3) if arms_ else None
rep["bar_top_to_triangle_in"] = round(L["tri_bot"] - (L["frame_top"] + c["rib_h"]), 3) if arms_ else None
# knob vs bolt head: a socket must reach the bolt head past the push-screw knob
rep["push_knob_to_bolt_head_in"] = round(c["push_r"] - c["push_knob_d"] / 2 - (c["r_bolt"] + 0.28), 3)
rep["clashes_in3"] = [(a, b, round(pa.intersect(pb).val().Volume() / IN ** 3, 4))
                      for (a, pa), (b, pb) in itertools.combinations(P.items(), 2)
                      if "fan" not in (a, b) and {a, b} not in skip
                      and pa.intersect(pb).val().Volume() / IN ** 3 > 1e-4]
# --- against the box: stubs (45 mm) and spacer tubes at the model's positions, mirror board opening ASSUMED
params = json.load(open("out/params.json"))["params"]
stubs = list(zip(params["mcage_tube_angles"], params["mcage_tube_radii"]))
R = c["mirror_dia"] / 2
frame = cell.frame_poly()
from shapely.geometry import Point
hits = []
for a, r in stubs:
    if frame.intersects(Point(*cell.pol(r, a)).buffer(params["mcage_tube_od"] / 2 + 0.1)):
        hits.append(f"stub {a}")
for a in params["mcage_spacer_angles"]:
    if frame.intersects(Point(*cell.pol(9.9, a)).buffer(params["mcage_spacer_od"] / 2 + 0.1)):
        hits.append(f"spacer {a}")
rep["box_clashes"] = hits
rep["frame_r_max_in"] = round(max(math.hypot(x, z) for x, z in frame.exterior.coords), 2)
# lift-out: the whole unit (frame, posts, mirror) must pass the top ring's ID with margin, and clear the socket blocks'
# inner faces above the ring (block 2.0 wide centred on the stub: inner face at stub r - 1.0)
r_unit = max([rep["frame_r_max_in"], R + c["guard_gap"] + c["post_guard"][0]] +
             [math.hypot(v.X, v.Z) / IN for v in P["edge_posts"].vertices().vals()])
rep["lift_out_unit_r_max_in"] = round(r_unit, 2)
rep["lift_out_clearance_to_top_ring_in"] = round(c["ring_id"] / 2 - c["liner_t"] - r_unit, 2)      # to the baffle sheet lining the hole
rep["lift_out_clearance_to_socket_blocks_in"] = round(min(r for _, r in stubs) - 1.0 - r_unit, 2)
import truss_joints as _tj
rep["lift_out_clearance_to_stub_collars_in"] = round(min(max(r - _tj.COLLAR_OD / 2, _tj.COLLAR_FLAT_R) for _, r in stubs) - r_unit, 2)
rep["lift_out_ok"] = (rep["lift_out_clearance_to_top_ring_in"] >= 0.2 and rep["lift_out_clearance_to_socket_blocks_in"] >= 0.2
                      and rep["lift_out_clearance_to_stub_collars_in"] >= 0.2)
rep["bolt_circle_r_in"] = c["r_bolt"]

# --- cut files
import dxf_ops as X


def dxf(flat, t, name, ops=(), notes=()):
    return X.write(flat, t / 2, os.path.join(OUT, name + ".dxf"), ops=ops, notes=notes)


fr_ops = []                                                   # the frame's outline is drawn looking at its UNDERSIDE
for x_, z_, d_, n_ in cell.frame_holes():
    if "countersink on the UNDERSIDE" in n_:
        fr_ops.append(X.csk(x_, z_, "#10" if n_.startswith("#10") else "1/4", why="stiffening bars" if n_.startswith("#10") else "pivot posts"))
    elif "counterbore" in n_:
        fr_ops.append(X.cbore(x_, z_, c["pad_cbore_d"], c["pad_h"], why="rest buttons, face flush"))


secs = dict(
    frame=dxf(cell.frame_flat(), c["frame_t"], "cell_frame_half-inch-6061-or-MIC6", ops=fr_ops, notes=["UNDERSIDE (away from the mirror) UP"] + X.hole_notes(cell.frame_holes())),
    triangle=dxf(cell.tri_flat(cell.pads()[0]), c["tri_t"], "cell_triangle_x3_quarter-inch-6061"),
    gusset=dxf(cell.gusset_flat(), c["gusset_t"], "cell_edge_gusset_x2_half-inch-6061"),
)
if c.get("ribs"):      # plan view of the five bars with their screw holes (drilling template; the bars are sawn from 1/2 x 3/4 bar)
    secs["ribs"] = dxf(cell.ribs_flat(), c["rib_h"] * 1.7, "cell_stiffening_bars_plan_half-by-three-quarter-6061")
asm = cq.Assembly(name="mirror_cell")
cols = dict(frame=(0.74, 0.76, 0.79), triangles=(0.6, 0.62, 0.65), pads=(0.95, 0.95, 0.9), pivots=(0.3, 0.3, 0.3),
            edge_posts=(0.74, 0.76, 0.79), guard_posts=(0.6, 0.62, 0.65), collimation_bolts=(0.2, 0.2, 0.2),
            fan=(0.1, 0.1, 0.1), bushings=(0.75, 0.55, 0.3), push_inserts=(0.8, 0.7, 0.3), ribs=(0.85, 0.6, 0.25), mirror=(0.75, 0.85, 0.95), disc_springs=(0.8, 0.5, 0.1), push_pads=(0.2, 0.2, 0.2),
            push_screws=(0.2, 0.2, 0.2))
for k, p in P.items():
    asm.add(p, name=k, color=cq.Color(*cols[k]))
asm.save(os.path.join(OUT, "mirror_cell.step"))

# --- cut sheet
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(ax, sec, title, notes):
    for e in sec.val().Edges():
        n = max(8, int(e.Length() / IN * 12))
        pts = [e.positionAt(t / n) for t in range(n + 1)]
        ax.plot([p.x / IN for p in pts], [p.y / IN for p in pts], color="#1a2430", lw=0.8)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11, loc="left", fontweight="bold")
    ax.text(0.0, -0.16, notes, transform=ax.transAxes, fontsize=8.5, va="top", color="#3b4654")
    ax.grid(True, color="#dde3e8", lw=0.5)
    ax.tick_params(labelsize=7)


fig, axs = plt.subplots(1, 3, figsize=(17, 8.5), gridspec_kw=dict(width_ratios=[1.5, 0.8, 0.6]))
draw(axs[0], secs["frame"], "Cell frame (1 off)",
     "1/2\" 6061, or MIC-6 cast plate (stays flat after pocketing)\n"
     f"3× 5/16-24 (steel insert) at r {c['r_bolt']}\" (90/210/330°, next to the truss stubs): collimation bolts\n"
     f"3× Ø{c['pad_shank_d']} ream at r {c['push_r']}\" + Ø{c['pad_cbore_d']} × {c['pad_h']} c'bore from the UNDERSIDE: hardened rest buttons, flush\n"
     f"3× 1/4 clearance, csk underside, at r {rep['pivot_r']}\": pivot-post screws · 4× #6 for the 80 mm fan\n"
     "radial slots: 2 per load gusset (225/315°), 1 per guard post (90/210/330°)\n"
     f"stiffening bars on TOP (orange in the STEP): 3 × 1/2 × 3/4 × {rep['stiffening_bars']['arm_bar_len_in']}\" on the arms, 2 braces ~{rep['stiffening_bars']['brace_len_in'][0]}\" to the load posts;\n"
     f"epoxy + {rep['stiffening_bars']['screws_10_32']} × #10-32 FHCS from below; pivot posts stand on the arm bars (1/4-20 FHCS from below)" if c.get("ribs") else "")
draw(axs[1], secs["triangle"], "Flotation triangle (3 off)",
     "1/4\" 6061 · 3× #10-32 tap: pad screws from below\n"
     "centre: 1/4\" hole, 90° countersink on the underside\nfor the 3/8\" steel ball (pivot)\n"
     f"pads: r1 {c['r1'] * R:.2f}\", r2 {c['r2'] * R:.2f}\" at ±{c['beta']}°\nmove pads under the pucks before drilling")
draw(axs[2], secs["gusset"], "Edge gusset (2 off)",
     "1/2\" 6061, stands on edge\n2× 1/4-20 tap 0.6\" deep in the bottom edge\n"
     "1/8\" Delrin face on the inner edge,\n1.4\" tall, centred on the mirror's mid-thickness")
fig.suptitle("16\" mirror cell — 9-point flotation, edge gussets at ±45° from down, push screws on rest buttons, sprung bolts in bushings", fontsize=13, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0.08, 1, 0.95), w_pad=3)
fig.savefig(os.path.join(OUT, "cut_sheet_cell.png"), dpi=150)

json.dump(rep, open(os.path.join(OUT, "fit_report.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in rep.items() if k != "pads_in"}, indent=1))
