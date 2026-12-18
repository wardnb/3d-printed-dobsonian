"""Dimensioned drawing sheets (PDF) for the parts with 3D features, straight from the CadQuery solids (2026-11-08).

Hidden-line projections come from OCC's HLR through the same solids the DXFs and fit checks use, so the drawings
cannot disagree with the model. Dimensions are the ones you need at the machine, taken from the module constants.
Run from goto-rebuild/: python3 drawings.py -> out/drawings/*.pdf (+ a combined all_sheets.pdf).

Sheets: corner block, clamp plate, pole plug, alt and az roller blocks.
"""
import math
import os

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir

import truss_joints as T
import rocker
import json

IN = 25.4
OUT = os.path.join("out", "drawings")
os.makedirs(OUT, exist_ok=True)
INK, HID, DIM = "#1a2430", "#8a96a3", "#b8520a"


# ------------------------------------------------------------------ projection
def project(shape, view_dir, up):
    """Visible and hidden edge polylines (inches) of `shape` seen along view_dir (looking from +view_dir toward the
    origin), with `up` pointing up the page. Returns (visible, hidden) lists of [(x, y), ...]."""
    d = cq.Vector(*view_dir).normalized()
    u = cq.Vector(*up).normalized()
    x = u.cross(d).normalized()          # page x = up × view
    algo = HLRBRep_Algo()
    algo.Add(shape.val().wrapped if hasattr(shape, "val") else shape.wrapped)
    proj = HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(d.x, d.y, d.z), gp_Dir(x.x, x.y, x.z)))
    algo.Projector(proj)
    algo.Update()
    algo.Hide()
    hs = HLRBRep_HLRToShape(algo)
    out = []
    for comp in (hs.VCompound(), hs.OutLineVCompound(), hs.Rg1LineVCompound()), (hs.HCompound(), hs.OutLineHCompound()):
        polys = []
        for c in comp:
            if c.IsNull():
                continue
            for e in cq.Shape.cast(c).Edges():
                n = 1 if e.geomType() == "LINE" else 32
                pts = e.positions([i / n for i in range(n + 1)], mode="length")
                polys.append([(p.x / IN, p.y / IN) for p in pts])
        out.append(polys)
    return out


def draw_view(ax, shape, view_dir, up, title, hidden=True, scale_note=True):
    vis, hid = project(shape, view_dir, up)
    if hidden:
        for pl in hid:
            xs, ys = zip(*pl)
            ax.plot(xs, ys, color=HID, lw=0.5, ls=(0, (3, 2)))
    for pl in vis:
        xs, ys = zip(*pl)
        ax.plot(xs, ys, color=INK, lw=0.9)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=9, loc="left", fontweight="bold")
    ax.axis("off")
    return vis, hid


def dim(ax, p0, p1, off, text, vertical=False, fs=7):
    """Linear dimension between p0 and p1, offset `off` from the measured line (perpendicular)."""
    (x0, y0), (x1, y1) = p0, p1
    if vertical:
        xa = x0 + off
        ax.plot([x0, xa + 0.05 * (1 if off > 0 else -1)], [y0, y0], color=DIM, lw=0.5)
        ax.plot([x1, xa + 0.05 * (1 if off > 0 else -1)], [y1, y1], color=DIM, lw=0.5)
        ax.annotate("", xy=(xa, y0), xytext=(xa, y1), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.7))
        ax.text(xa + 0.06, (y0 + y1) / 2, text, color=DIM, fontsize=fs, va="center", ha="left", rotation=90)
    else:
        ya = y0 + off
        ax.plot([x0, x0], [y0, ya + 0.05 * (1 if off > 0 else -1)], color=DIM, lw=0.5)
        ax.plot([x1, x1], [y1, ya + 0.05 * (1 if off > 0 else -1)], color=DIM, lw=0.5)
        ax.annotate("", xy=(x0, ya), xytext=(x1, ya), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.7))
        ax.text((x0 + x1) / 2, ya + 0.06, text, color=DIM, fontsize=fs, ha="center", va="bottom")


def leader(ax, p, q, text, fs=7, ha="left"):
    ax.annotate(text, xy=p, xytext=q, fontsize=fs, color=DIM, ha=ha, va="center",
                arrowprops=dict(arrowstyle="-", color=DIM, lw=0.5))


def diam(ax, c, r, text, ang=45, L=0.6, fs=7):
    a = math.radians(ang)
    p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
    q = (p[0] + L * math.cos(a), p[1] + L * math.sin(a))
    leader(ax, p, q, text, fs=fs)


def notes(fig, lines, x=0.04, y=0.17, fs=7.5):
    fig.text(x, y, "\n".join(lines), fontsize=fs, va="top", family="monospace", color=INK)


def title_block(fig, name, material, qty, sheet, date="2026-12-16"):
    fig.text(0.04, 0.955, f"16\" GoTo Dob rebuild  —  {name}", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.04, 0.925, f"{material}  ·  qty {qty}  ·  inches  ·  from the CadQuery model, {date}  ·  {sheet}", fontsize=8.5, color="#3b4654")


# ------------------------------------------------------------------ corner clamp parts (truss_joints.corner, 2026-12-17)
def corner_local(b):
    """Corner block and plate at base b turned so x = tangential, +z = outward, y = up from the top ring."""
    c = T.corner(b)
    bx, bz = T.base_xz(b)
    rd, _ = T.rad_tan(b)
    a = math.degrees(math.atan2(rd[0], rd[2]))
    mv = lambda s: s.translate(cq.Vector(-bx * IN, -T.Y_STUB_TOP * IN, -bz * IN)).rotate((0, 0, 0), (0, 1, 0), -a)
    import mirror_box as mb
    scr = []
    for x, z in mb.block_screw_xz(b, (bx, bz)):
        p = cq.Vector(x - bx, 0, z - bz)
        q = cq.Workplane("XY").sphere(0.1).translate(p).rotate((0, 0, 0), (0, 1, 0), -a).val().Center()
        scr.append((q.x, q.z))
    return mv(c["block"]), mv(c["fork"]), scr


def cup_points(b):
    """(x, z) of each cup apex, its height above the ring, and the axis direction, in corner_local's frame."""
    bx, bz = T.base_xz(b)
    rd, _ = T.rad_tan(b)
    a = math.atan2(rd[0], rd[2])
    turn = lambda x, z: (x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a))
    out = []
    for s in (-1, 1):
        A, B = T.node_points((b - 60 * s) % 360, s)
        d = cq.Vector(*[p - q for p, q in zip(A, B)]).normalized()
        out.append((turn(B[0] - bx, B[2] - bz), B[1] - T.Y_STUB_TOP, (*turn(d.x, d.z), d.y)))
    return out


def sheet_corner(pdf):
    fig = plt.figure(figsize=(17, 11))
    title_block(fig, "Corner block (two pole cups and the clamp stud)", "6061-T6 from 2-1/4 sq bar", "1 of 90 deg + 1 each of 210 / 330 deg (mirror images: outer corner trimmed)", "sheet 1")
    for k, b in enumerate((90, 330)):
        blk, _, scr = corner_local(b)
        bb = blk.val().BoundingBox()
        y0 = 0.50 - 0.45 * k
        ax = fig.add_axes([0.03, y0, 0.31, 0.40])
        draw_view(ax, blk, (0, 1, 0), (0, 0, -1), f"{b} deg: TOP (outward side at the bottom)")
        ax.set_xlim(-2.6, 2.9); ax.set_ylim(-2.1, 2.2)
        dim(ax, (bb.xmin / IN, -bb.zmax / IN), (bb.xmax / IN, -bb.zmax / IN), -0.3, f"{(bb.xmax - bb.xmin) / IN:.2f}")
        dim(ax, (bb.xmax / IN, -bb.zmax / IN), (bb.xmax / IN, -bb.zmin / IN), 0.3, f"{(bb.zmax - bb.zmin) / IN:.2f}", vertical=True)
        cp = cup_points(b)
        for (x, z), _, _ in cp:
            ax.plot(x, -z, "+", color=DIM, ms=9)
        dim(ax, (cp[0][0][0], -cp[0][0][1] + 0.9), (cp[1][0][0], -cp[1][0][1] + 0.9), 0.55, f"{abs(cp[0][0][0] - cp[1][0][0]):.3f} between cup apexes")
        ax = fig.add_axes([0.35, y0, 0.31, 0.40])
        draw_view(ax, blk, (0, 0, 1), (0, 1, 0), f"{b} deg: from outside")
        ax.set_xlim(-2.6, 2.9); ax.set_ylim(-0.9, 2.5)
        dim(ax, (bb.xmax / IN, 0), (bb.xmax / IN, bb.ymax / IN), 0.3, f"{bb.ymax / IN:.2f}", vertical=True)
        dim(ax, (bb.xmin / IN, 0), (bb.xmin / IN, cp[0][1]), -0.4, f"{cp[0][1]:.3f} apex", vertical=True)
        ax = fig.add_axes([0.67, y0, 0.31, 0.40])
        draw_view(ax, blk, (0, -1, 0), (0, 0, 1), f"{b} deg: UNDERSIDE (outward at the top), ring screw holes")
        ax.set_xlim(-2.6, 2.9); ax.set_ylim(-2.1, 2.2)
        for n, (x, z) in enumerate(scr):
            ax.text(x + 0.17, z, f"{n + 1}: x {x:+.2f}, z {z:+.2f}", color=DIM, fontsize=6.5, va="center")
    d = cup_points(90)[0][2]
    notes(fig, [
        "Frame: origin on the ring under the middle of the two cups; x = tangential (as seen in the top view), z = outward, y = up.",
        f"Cups: 60 deg included, flat floor {T.CUP_FLOOR:.2f} above the apex; axes lean {math.degrees(math.acos(abs(d[2]))):.1f} deg (compound): cut with the block flat, 3D tool path (corner_point.nc / corner_back.nc). Stud: 1/4-20 in the middle of the top face, tap through {T.CORNER['stud_in'] + T.CORNER['top']:.2f} deep, steel insert.",
        "Ring screws: #7 drill, 1/4-20, from below. G-code (out/joint_machining) are PROVISIONAL until L (secondary to focus) is measured. Do not cut.",
    ], y=0.045)
    pdf.savefig(fig); fig.savefig(os.path.join(OUT, "sheet1_corner_block.png"), dpi=110); plt.close(fig)


def sheet_plate(pdf):
    _, f, _ = corner_local(90)
    bb = f.val().BoundingBox()
    fig = plt.figure(figsize=(17, 11))
    title_block(fig, "Corner clamp plate (one lever pulls both poles down)", "6061-T6 from 3/8 x 2-1/2 flat bar", "3", "sheet 2")
    ax = fig.add_axes([0.05, 0.25, 0.60, 0.62])
    draw_view(ax, f, (0, -1, 0), (0, 0, 1), "UNDERSIDE (chamfer side), outward at the top")
    ax.set_xlim(-2.9, 2.9); ax.set_ylim(-2.4, 2.4)
    x0, x1, z0, z1 = bb.xmin / IN, bb.xmax / IN, bb.zmin / IN, bb.zmax / IN
    dim(ax, (-x1, z0), (-x0, z0), -0.35, f"{x1 - x0:.2f}")
    dim(ax, (-x0, z0), (-x0, z1), 0.35, f"{z1 - z0:.2f}", vertical=True)
    ax = fig.add_axes([0.68, 0.45, 0.29, 0.30])
    draw_view(ax, f, (0, 0, 1), (0, 1, 0), "EDGE, from outside")
    notes(fig, [
        f"Plug slots {2 * T.FORK_SLOT_R:.2f} wide, full-radius ends, 45 deg x {T.FORK_CHAMFER:.2f} chamfer on the UNDERSIDE: it seats on the rounded lip of the plugs, which lean 13.5 deg.",
        f"Centre slot 0.28 wide, {T.CORNER['fork_slide']:.2f} of travel: slack the lever about two turns and slide the plate inward to free both poles.",
        "Profile and slots: out/corner_clamp/corner_clamp_plate_x3_three-eighths-6061.dxf",
    ], y=0.16)
    pdf.savefig(fig); fig.savefig(os.path.join(OUT, "sheet2_clamp_plate.png"), dpi=110); plt.close(fig)


def sheet_plug(pdf):
    plug = T.pole_parts((0, 50, 0), (0, 0, 0))[0]
    bb = plug.val().BoundingBox()
    y0, y1 = bb.ymin / IN, bb.ymax / IN
    fig = plt.figure(figsize=(17, 11))
    title_block(fig, "Pole plug (bonded into each carbon pole's base end)", "6061 from 1-3/8 or 1-1/2 round bar (turned)", "6", "sheet 3")
    ax = fig.add_axes([0.04, 0.12, 0.62, 0.78])
    draw_view(ax, plug, (0, 0, 1), (0, 1, 0), "SIDE VIEW; geometric cone apex at y = 0")
    ax.set_xlim(-3.0, 3.0); ax.set_ylim(-0.6, y1 + 0.6)
    for a, b, t in ((y0, T.S_SHOULDER, "60 deg cone"), (T.S_SHOULDER, T.LIP[0], "shoulder"), (T.LIP[0], T.LIP[1], "lip"), (T.GROOVE[0], T.GROOVE[1], "groove"), (T.GROOVE[1], T.SH_END, "collar"), (T.SH_END, y1, "shank")):
        dim(ax, (0.9, a), (0.9, b), 0.0 if t not in ("lip", "collar") else 0.75, f"{b - a:.3f} {t}", vertical=True)
    dim(ax, (-0.9, 0), (-0.9, y0), 0.0, f"{y0:.3f}", vertical=True)
    for y, d, t in ((T.S_SHOULDER + 0.1, T.POLE_OD, "shoulder"), (sum(T.LIP) / 2, T.LIP_D, "lip"), (sum(T.GROOVE) / 2, T.GRV_D, "groove"), ((T.GROOVE[1] + T.SH_END) / 2, T.POLE_OD, "collar (tube end stops here)"), ((T.SH_END + y1) / 2, T.SHANK_D, "shank: the SMALLEST bore measured, measure all six ends")):
        leader(ax, (-d / 2, y), (-1.4, y), f"D{d:.3f} {t}", ha="right")
    leader(ax, (-0.6, T.LIP[1] - 0.03), (-1.4, T.LIP[1] + 0.22), f"lip top: spherical, R{T.LIP_SPHERE[1]:.2f} centred {T.LIP_SPHERE[0]:.3f} above the apex", ha="right")
    notes(fig, [
        "The clamp plate pulls on the lip, the cone bears in the cup: the clamp force stays inside the plug and never loads the glue.",
        "Pole cut length follows from L (secondary to focus), still PROVISIONAL: do not cut poles from this sheet.",
    ], y=0.08)
    pdf.savefig(fig); fig.savefig(os.path.join(OUT, "sheet3_pole_plug.png"), dpi=110); plt.close(fig)


def sheet_rollers(pdf):
    G = json.load(open("out/params.json"))["rocker"]
    fig = plt.figure(figsize=(17, 11))
    title_block(fig, "Roller blocks (alt: saddle on the wall; az: hung through the floor)", "6061 from 1-1/2 × 2 bar, faced 1.40 wide", "4 alt + 4 az", "sheet 4")
    for col, (h, saddle, name) in enumerate(((G["blk_h_alt"], True, "ALT block"), (G["blk_h_az"], False, "AZ block"))):
        b, r, a = rocker.roller_block(G, h, saddle)
        x0 = 0.04 + col * 0.48
        ax = fig.add_axes([x0, 0.52, 0.22, 0.38])
        draw_view(ax, b, (0, 1, 0), (0, 0, 1), f"{name}: end view (X = roller axis)")
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(-h - 0.9, 0.9)
        dim(ax, (-G["blk_w"] / 2, -h), (G["blk_w"] / 2, -h), -0.3, f"{G['blk_w']:.2f}")
        dim(ax, (-G["slot_w"] / 2, 0), (G["slot_w"] / 2, 0), 0.3, f"{G['slot_w']:.2f} slot × {G['slot_d']:.2f} deep")
        dim(ax, (G["blk_w"] / 2, 0), (G["blk_w"] / 2, -G["axle_from_top"]), 0.3, f"{G['axle_from_top']:.2f}", vertical=True)
        dim(ax, (G["blk_w"] / 2, -h), (G["blk_w"] / 2, 0), 0.75, f"{h:.2f}", vertical=True)
        if saddle:
            dim(ax, (-(G["ply"] + 0.02) / 2, -h), ((G["ply"] + 0.02) / 2, -h), -0.65, f"{G['ply'] + 0.02:.2f} saddle × {G['saddle_d']:.2f} deep (wall)")
        ax = fig.add_axes([x0 + 0.24, 0.52, 0.22, 0.38])
        draw_view(ax, b, (1, 0, 0), (0, 0, 1), f"{name}: side view (Y = along the track)")
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(-h - 0.9, 0.9)
        dim(ax, (-G["blk_l"] / 2, -h), (G["blk_l"] / 2, -h), -0.3, f"{G['blk_l']:.2f}")
        diam(ax, (0, -G["axle_from_top"]), G["axle_d"] / 2, "axle hole:\nsee notes", ang=-35, L=0.4)
        if saddle:
            dim(ax, (-0.6, -h + G["saddle_d"] - G["blk_bolt_in"]), (0.6, -h + G["saddle_d"] - G["blk_bolt_in"]), -0.9, "1.20: Ø0.26 ×2 cross holes (1/4-20 × 2 through the wall)")
        else:
            dim(ax, (-0.6, -h), (0.6, -h), -0.75, "1.20 × 0.92: 4× #10-32 tapped 0.6 into the cheeks' upper face (flange plate)")
        ax = fig.add_axes([x0, 0.105, 0.46, 0.375])
        draw_view(ax, b, (0, 0, 1), (0, 1, 0), f"{name}: top (slot and roller)")
        ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.0, 1.0)
    notes(fig, [
        "Frame: X = roller axis (block width 1.40), Y = tangential along the track (2.00), Z = toward the track. Roller R10 5/8 × 1-3/8 × 11/32 on a 5/8 × 1 shoulder bolt,",
        "bolt head outboard (alt) / radially outboard (az, the floor cutout is 0.5 wider on that side). Roller protrudes 0.24 past the block top.",
        "Alt: block saddles the wall top in its notch (wall top at R + 2.0), two 1/4-20 × 2 cross bolts; 1/8 Al + 1/16 PTFE tab on the outer face as the lateral stop.",
        "Alt, outboard cheek: two #8-32 x 0.35 taps at ±0.72, 1.10 below the block top, for the lateral tab (sheet 8). Cross bolts: tap 1/4-20 in the INBOARD cheek, clearance outboard.",
        "AXLE HOLE (both): Ø0.625 through the cheek under the bolt head, across the slot and 0.08 into the far cheek; then 27/64 drill and tap 1/2-13 through the far cheek.",
        "Az: roller side DOWN; block hangs through a 1.94 × 2.04 floor cutout, 0.79 below the floor, under a 1/8 flange plate (2.4 × 3.0) on 4× #10-32.",
    ], y=0.085)
    pdf.savefig(fig); fig.savefig(os.path.join(OUT, "sheet4_roller_blocks.png"), dpi=110); plt.close(fig)


if __name__ == "__main__":
    with PdfPages(os.path.join(OUT, "all_sheets.pdf")) as pdf:
        sheet_corner(pdf)
        sheet_plate(pdf)
        sheet_plug(pdf)
        sheet_rollers(pdf)
        import drawings_small
        drawings_small.sheets(pdf)
    print("wrote", OUT)
