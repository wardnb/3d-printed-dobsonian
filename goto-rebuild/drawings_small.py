"""Dimensioned sheets for the small shop-made parts (2026-12-16): sheets 5-9, appended to all_sheets.pdf by drawings.py.

Views are hidden-line projections of the very solids in the model (drive.module, rocker.build), seen along the part's own axes.
Dimensions are ordinates: the numbers under a view are distances from its LEFT edge, those beside it from its BOTTOM edge, read off the
solid. Every round hole that shows as a circle in a view is found in the solid and gets its ordinates; its thread or fit is named in
the view's callouts, and drawing stops if a hole has no callout.
"""
import json
import math
import os

import cadquery as cq
import matplotlib.pyplot as plt

import drive
import rocker
from drawings import DIM, HID, INK, IN, OUT, project, title_block

DATE = "2026-12-16"


def V(t):
    return cq.Vector(*t)


def circles(shape, view):
    """Axis points and radii (mm) of the cylindrical holes running along `view`."""
    out = []
    for f in shape.val().Faces():
        if f.geomType() != "CYLINDER":
            continue
        c = f._geomAdaptor().Cylinder()
        ax, loc, r = c.Axis().Direction(), c.Axis().Location(), c.Radius()
        if abs(ax.X() * view.x + ax.Y() * view.y + ax.Z() * view.z) < 0.9999:
            continue
        p = cq.Vector(loc.X(), loc.Y(), loc.Z())
        n, q = f.normalAt(), f.Center()                          # a hole's face normal points at its axis
        smp = f.positionAt(0.3, 0.5) if hasattr(f, "positionAt") else q
        n = f.normalAt(smp)
        rad = smp - p
        rad = rad - view * rad.dot(view)
        if n.dot(rad) < 0:
            out.append((p, r))
    return out


def view(fig, rect, wp, view_dir, up, title, calls=None, steps=False, coords=True, ignore=()):
    """calls: {diameter (in): text}. Returns the axes."""
    d, u = V(view_dir).normalized(), V(up).normalized()
    x = u.cross(d).normalized()
    vis, hid = project(wp, view_dir, up)
    ax = fig.add_axes(rect)
    for pl in hid:
        ax.plot(*zip(*pl), color=HID, lw=0.5, ls=(0, (3, 2)))
    for pl in vis:
        ax.plot(*zip(*pl), color=INK, lw=1.0)
    xs = [p[0] for pl in vis for p in pl]
    ys = [p[1] for pl in vis for p in pl]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    size = max(x1 - x0, y1 - y0)
    g = 0.10 * size
    ox, oy, seen = {0.0, round(x1 - x0, 3)}, {0.0, round(y1 - y0, 3)}, {}
    for p, r in circles(wp, d):
        a, b, dia = p.dot(x) / IN, p.dot(u) / IN, round(2 * r / IN, 3)
        if dia in ignore:
            continue
        ox.add(round(a - x0, 3)); oy.add(round(b - y0, 3))
        seen.setdefault(dia, []).append((a, b))
        ax.plot([a], [b], "+", color=DIM, ms=8, mew=0.7)
    if steps:                                                    # also every step in the outline
        for pl in vis:
            if len(pl) > 2:                                      # arcs and circles: no corner there
                continue
            for p in (pl[0], pl[-1]):
                for s_, q in ((ox, p[0] - x0), (oy, p[1] - y0)):
                    if min(abs(q - e) for e in s_) > 0.012:
                        s_.add(round(q, 3))
    def spread(vals, step):
        """label places, pushed apart to `step`"""
        v, out = sorted(vals), []
        for q in v:
            out.append(max(q, out[-1] + step) if out else q)
        over = out[-1] - v[-1]
        return v, [o - over / 2 for o in out]
    if coords:
        st = 0.075 * size
        for q, l in zip(*spread({round(v, 2) for v in ox}, st)):
            ax.plot([x0 + q, x0 + q, x0 + l], [y0 - 0.2 * g, y0 - 0.7 * g, y0 - 1.1 * g], color=DIM, lw=0.5)
            ax.text(x0 + l, y0 - 1.2 * g, f"{q:.2f}", rotation=90, ha="center", va="top", fontsize=7.5, color=DIM)
        for q, l in zip(*spread({round(v, 2) for v in oy}, st)):
            ax.plot([x0 - 0.2 * g, x0 - 0.7 * g, x0 - 1.1 * g], [y0 + q, y0 + q, y0 + l], color=DIM, lw=0.5)
            ax.text(x0 - 1.2 * g, y0 + l, f"{q:.2f}", ha="right", va="center", fontsize=7.5, color=DIM)
    calls = calls or {}
    miss = [k for k in seen if not any(abs(k - c) < 0.002 for c in calls)]
    assert not miss, f"{title}: holes without a callout: {miss}"
    for i, (c, text) in enumerate(calls.items()):
        hit = [(k, v) for k, v in seen.items() if abs(k - c) < 0.002]
        assert hit, f"{title}: no hole of D{c} in this view (has {list(seen)})"
        k, pts = hit[0]
        pts = sorted(set((round(a, 3), round(b, 3)) for a, b in pts))
        a, b = max(pts)
        ax.annotate(f"{len(pts)} x D{k:.3f}  {text}", xy=(a + 0.7 * k / 2, b + 0.7 * k / 2), xytext=(x0, y1 + (0.6 + 0.65 * i) * g), fontsize=7.5, color=DIM,
                    ha="left", va="bottom", zorder=5, bbox=dict(fc="white", ec="none", pad=0.6), arrowprops=dict(arrowstyle="-", color=DIM, lw=0.5, relpos=(0.0, 0.0)))
    ax.set_xlim(x0 - 3.0 * g, x1 + 1.2 * g)
    ax.set_ylim(y0 - 3.0 * g, y1 + (1.0 + 0.65 * len(calls)) * g)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=9, loc="left", fontweight="bold")
    return ax


def text(fig, x, y, lines, fs=8):
    fig.text(x, y, "\n".join(lines), fontsize=fs, va="top", family="monospace", color=INK)


def page(pdf, no, name, sub, qty, png):
    fig = plt.figure(figsize=(17, 11))
    title_block(fig, name, sub, qty, f"sheet {no}", date=DATE)
    def done():
        pdf.savefig(fig); fig.savefig(os.path.join(OUT, png), dpi=110); plt.close(fig)
    return fig, done


def load():
    P = json.load(open("out/params.json"))
    return P, P["rocker"]


def sheets(pdf):
    P, G = load()
    S = {k: s for k, (s, _c) in rocker.build(G)[0].items()}
    F = drive.frames(G)
    A, Z = F["alt"], F["az"]
    neg = lambda t: tuple(-c for c in t)
    up, back = (0, 0, 1), neg(A["e_s"])

    # ---------------------------------------------------------------- 5 alt blocks
    fig, done = page(pdf, "5", "Altitude drive: spring block, tail block, parking-lock block, brake shoe", "6061-T6 · break all edges 0.02-0.06", "1 each", "sheet5_alt_blocks.png")
    view(fig, [0.03, 0.55, 0.22, 0.32], S["alt_spring_block"], back, up, "SPRING BLOCK, face against the base plate", {0.159: "#10-32 tap x 0.60 deep", 0.136: "#8-32 tap from the far face into the rod hole"})
    view(fig, [0.26, 0.55, 0.22, 0.32], S["alt_spring_block"], up, A["e_s"], "SPRING BLOCK, top (plate face at the bottom)", {0.250: "ream through, 1/4 guide rod"})
    view(fig, [0.52, 0.55, 0.20, 0.32], S["alt_tail_block"], back, up, "TAIL BLOCK, plate A face (B the same)", {0.201: "#7 drill x 0.24, tap 1/4-20 both ends"})
    view(fig, [0.75, 0.55, 0.20, 0.32], S["alt_tail_block"], up, A["e_s"], "TAIL BLOCK, top", {0.281: "through, guide rod slides"})
    view(fig, [0.03, 0.14, 0.24, 0.36], S["alt_park_block"], A["e_s"], up, "PARKING-LOCK BLOCK, outboard face", {0.3125: "3/8-16 tap through: spring plunger, 1/4 nose", 0.063: "M2 tap: home switch (9.5 mm pitch)"}, ignore=(0.201,), steps=True)
    view(fig, [0.28, 0.14, 0.22, 0.36], S["alt_park_block"], back, up, "PARKING-LOCK BLOCK, wall side", {0.201: "#7 drill x 0.60, tap 1/4-20"}, ignore=(0.3125, 0.312, 0.313, 0.063))
    view(fig, [0.50, 0.14, 0.18, 0.36], S["alt_park_block"], A["e_u"], up, "PARKING-LOCK BLOCK, side (wall at the left)", steps=True)
    view(fig, [0.72, 0.14, 0.24, 0.36], S["alt_brake_shoe"], A["e_s"], up, "ALT BRAKE SHOE, outboard face", {0.136: "#8-32 tap through"})
    tk = S["alt_brake_shoe"].val().BoundingBox().xlen / IN
    text(fig, 0.04, 0.105, [
        f"Spring block: screwed from BEHIND the base plate with two #10-32 x 3/4 flat heads, before the plate goes on the wall. #8-32 x 1/2 cup set screw locks the rod.",
        "Tail block: one 1/4-20 x 1/2 flat head through each arm plate; the block must turn freely on them so that it lies flat under the cam.",
        f"Brake shoe: {tk:.2f} thick; the long curved edges are arcs about the D's centre (R {G['R'] + drive.BRAKE_GAP + 0.125:.2f} pad side, R {G['R'] + drive.BRAKE_SHOE_BACK:.2f} back). Bond 1/8 cork-rubber, {S['alt_brake_pad'].val().BoundingBox().xlen / IN:.2f} wide, flush with the inboard face.",
        "Parking lock: two 1/4-20 x 1 from inside the rocker; switch = SS-5 size microswitch (19.8 x 10.2 x 6.4 mm ASSUMED), M2 x 8."])
    done()

    # ---------------------------------------------------------------- 6 az blocks
    wall = (1, 0, 0)
    ew, eu = Z["e_w"], Z["e_u"]
    fig, done = page(pdf, "6", "Azimuth drive: striker, cam follower block, brake shoe, spring anchor, wall angle", "6061-T6 · break all edges 0.02-0.06", "1 each", "sheet6_az_blocks.png")
    view(fig, [0.03, 0.55, 0.20, 0.32], S["az_brake_striker"], (0, 0, -1), ew, "STRIKER, underside (ring side up the page)", {0.266: "through", 0.410: "counterbore 0.35 deep (1/4 SHCS head)"})
    view(fig, [0.26, 0.55, 0.20, 0.32], S["az_tail_block"], up, ew, "CAM FOLLOWER BLOCK, top; 0.35 thick", {0.201: "#7 drill, tap 1/4-20 through"})
    view(fig, [0.50, 0.55, 0.22, 0.32], S["az_brake_shoe"], (0, 0, -1), ew, "AZ BRAKE SHOE, underside (pad end)", {0.136: "#8-32 tap x 0.7 from the top"})
    view(fig, [0.76, 0.55, 0.20, 0.32], S["az_brake_shoe"], eu, up, "AZ BRAKE SHOE, side", coords=True)
    view(fig, [0.03, 0.14, 0.24, 0.36], S["az_spring_post"], wall, up, "SPRING ANCHOR, outboard face", {0.201: "countersink 82 deg for #10 flat head wood screws"}, steps=True)
    view(fig, [0.28, 0.14, 0.20, 0.36], S["az_spring_post"], up, (0, 1, 0), "SPRING ANCHOR, from above (wall at the left)", {0.125: "spring hook; round the edges well"}, steps=True)
    view(fig, [0.50, 0.14, 0.22, 0.36], S["az_bracket_leg"], up, (0, 1, 0), "WALL ANGLE, from above (wall at the left)", {0.201: "#10 clearance: two #10-32 x 1/2 into the strip"}, steps=True)
    view(fig, [0.71, 0.14, 0.22, 0.36], S["az_bracket_leg"], wall, up, "WALL ANGLE, outboard face", {0.201: "#7 drill, tap 1/4-20: bolts from inside the rocker"})
    text(fig, 0.04, 0.105, [
        "Striker, arm plates, spacer (3/8 OD x 1/4 bore x 0.80) and follower block hang on ONE 1/4-20 x 1-3/4 SHCS up through the tail. The extension spring's hook goes round the spacer.",
        f"Brake shoe: curved edges are arcs about the pivot post (R {G['ring_od'] / 2 + drive.BRAKE_GAP + 0.125:.2f} pad side, R {G['ring_od'] / 2 + drive.BRAKE_SHOE_BACK:.2f} back). Pad: 1/8 cork-rubber, 0.16 tall, at the LOWER end of the shoe.",
        "Spring anchor: 3/4 x 3/4 x 1/8 6061 angle, one leg trimmed to 0.50, the other to 0.69. Two #10 x 3/4 flat-head wood screws. Goes on the wall BEFORE the arm.",
        "Wall angle: 2 x 2 x 1/4 6061 angle, 1.00 long. Strip: az_base_bracket DXF. Drill the strip through the angle."])
    done()

    # ---------------------------------------------------------------- 7 cam bracket + strut ends
    fig, done = page(pdf, "7", "Azimuth cam bracket; side-strut end plugs", "bracket 3/4 plate 6061 (profile: az_cam_bracket DXF) · plugs 7/8 rod 6061", "1 bracket, 2 + 2 plugs", "sheet7_cam_bracket_strut_ends.png")
    view(fig, [0.03, 0.50, 0.28, 0.38], S["az_cam_bracket"], up, (0, 1, 0), "CAM BRACKET, from above (wall at the left)", {0.377: "ream for the 3/8 shaft"}, steps=True)
    view(fig, [0.35, 0.50, 0.24, 0.38], S["az_cam_bracket"], (-1, 0, 0), up, "CAM BRACKET, wall face", {0.201: "#7 drill x 0.50, tap 1/4-20"})
    Y = P["frame"]["y_mcage_top"]
    ends, L = rocker.strut_parts(G, Y, G["ply"])
    a, b, d = rocker.strut_axis(G, Y, 1)
    T = rocker.STRUT
    sols = [s for s in ends["d_strut_ends"].val().Solids() if s.Center().x > 0]
    sols.sort(key=lambda s: -s.Center().y)                        # D end first (higher y)
    info = []
    for s, p, n, u, rect, nm in ((sols[0], a, V((-1, 0, 0)), d, [0.64, 0.50, 0.32, 0.38], "D END"), (sols[1], b, V((0, 1, 0)), d * -1, [0.64, 0.10, 0.32, 0.34], "RING END")):
        ang = math.degrees(math.acos(n.dot(u)))
        sh = cq.Solid.makeCylinder((T["od"] / 2 - T["wall"] - 0.002) * IN, T["shank_l"] * IN, p + u * (T["head_l"] * IN), u)
        part = cq.Workplane("XY").add(s).union(cq.Workplane("XY").add(sh))
        side = u.cross(n).normalized()
        view(fig, rect, part, side.toTuple(), u.toTuple(), f"STRUT PLUG, {nm} (shank up the page)")
        q = V((G["bearing_x_in"], T["y"], T["z"])) * IN if nm == "D END" else V((T["ring_x"], Y, T["ring_z"])) * IN
        off = (q - p)
        info.append(f"{nm}: cut the end {90 - ang:.1f} deg off the rod's axis ({ang:.1f} deg from square). Tap 1/4-20 x {rocker.STRUT_TAP:.2f} deep SQUARE TO THE CUT FACE, centred {off.Length / IN:.2f} from where the rod's axis meets it, "
                    + ("toward the long tip" if off.dot(u) < 0 else "toward the short side") + ".")
    text(fig, 0.04, 0.42, ["CAM BRACKET", "Plate 0.75 thick lying flat; the two 1/4-20 go into its edge (wall face).", "Bolts 1/4-20 x 1-1/4 from inside the rocker.", "",
                           "STRUT PLUGS (make 2 of each; left and right are the same part)",
                           f"Head D{T['head_d']:.3f}; {T['head_l']:.2f} along the axis from the mitre to the shank.",
                           f"Shank D{T['od'] - 2 * T['wall'] - 0.004:.3f} x {T['shank_l']:.2f}: fit to the tube's MEASURED bore, 0.002-0.005 loose, epoxy.",
                           f"Tube 5/8 x 0.058: cut {L - 2 * T['head_l']:.2f} (2 off). Axis length face to face {L:.2f}."])
    import textwrap
    text(fig, 0.04, 0.27, sum((textwrap.wrap(s, 92) + [""] for s in info), []) + textwrap.wrap(
        "Bond the second plug with both ends screwed down on the scope, so the two mitres clock themselves. D end: 1/4-20 x 1-1/2 SHCS from the D's counterbore; ring end: 1/4-20 x 1-1/4 up through the box's top ring.", 92))
    done()

    # ---------------------------------------------------------------- 8 base parts
    fig, done = page(pdf, "8", "Base: pivot plate, bearing housing, lateral tab, battery shelf", "6061 · shelf 1/2 birch", "1 · 1 · 4 · 1", "sheet8_base_parts.png")
    pp = S["pivot_plate"].cut(S["pivot_stud"]).cut(S["pivot_plate_screws"])
    view(fig, [0.03, 0.50, 0.28, 0.38], pp, up, (0, 1, 0), "PIVOT PLATE, 3.00 dia x 1/2", {0.375: "ream for the 3/8 shaft, square to the face", 0.190: "drill 0.201, #10 x 1 wood screws up into the hub"}, ignore=(3.0,))
    view(fig, [0.36, 0.50, 0.26, 0.38], S["pivot_housing"], up, (0, 1, 0), "BEARING HOUSING, 1.50 dia x 0.30", {0.875: "bore to fit the FR6 (7/8), flange on top", 0.144: "countersink for #6 flat-head wood screws, flush"}, ignore=(1.5,))
    one = cq.Workplane("XY").add(rocker.tab_flat(G, G["tab_t"]).val())
    view(fig, [0.67, 0.50, 0.28, 0.38], one, (0, 0, 1), (0, 1, 0), "LATERAL TAB, 1/8 plate (DXF)", {1.0: "clears the 5/8 shoulder bolt's head", 0.177: "#8-32 x 3/8 into the roller block"}, steps=True)
    view(fig, [0.04, 0.12, 0.42, 0.34], S["battery_shelf"], (-1, 0, 0), up, "BATTERY SHELF, from outside (DXF: shelf, cheek)", {0.1: "pilots 1 deep in the back edges, for #8 screws from inside the rocker"}, steps=True)
    view(fig, [0.52, 0.12, 0.18, 0.34], S["battery_shelf"], (0, 1, 0), up, "BATTERY SHELF, end (wall at the left)", steps=True)
    text(fig, 0.73, 0.42, [
        "PIVOT PLATE: #10-32 cross set screw from",
        "the rim onto a flat on the shaft, plus",
        "retaining compound.",
        "HOUSING: tops of screws flush or below; the",
        "mirror box passes 0.2 over it.",
        "TAB: bond 1/16 PTFE, 1.0 wide, on the part",
        "that stands up beside the rim, D side.",
        "Set 0.05 off the D's outer face.",
        "SHELF: glue + two #6 x 1-1/4 up into each",
        "cheek; four #8 x 1-1/2 from inside the rocker",
        "through the plain wall into the cheeks' edges."])
    done()

    # ---------------------------------------------------------------- 9 turned parts table
    fig, done = page(pdf, "9", "Turned and cut-to-length parts", "see table", "see table", "sheet9_turned_parts.png")
    ln = lambda k, i: (lambda bb: (bb.xlen, bb.ylen, bb.zlen)[i] / IN)(S[k].val().BoundingBox())
    rod = S["alt_guide_rod"].val().BoundingBox().zlen / IN
    rows = [("part", "qty", "stock", "length", "features"),
            ("Alt arm pivot stud", "1", "3/8 ground shaft", f"{ln('alt_pivot_bolt', 0):.2f}", "3/8-16 x 0.25 one end (into the base plate, threadlocker), 3/8-16 x 0.45 other end (nyloc)"),
            ("Alt pivot spacer", "1", "3/4 rod 6061", f"{ln('alt_pivot_spacer', 0):.3f}", "OD 0.70, bore 0.377: base plate to arm plate A"),
            ("Pivot spacer A-B", "2", "5/8 rod 6061", f"{drive.PLATE_GAP:.2f}", "OD 0.60, bore 0.377: between the arm plates, both axes"),
            ("Az pivot spacer", "1", "3/4 rod 6061", f"{ln('az_pivot_spacer', 2):.2f}", "OD 0.70, bore 0.377: arm plate B to the strip"),
            ("Arm standoffs", "6", "3/8 hex or round", f"{drive.PLATE_GAP:.2f}", "#10-32 tapped 0.35 both ends; all six (and the spacers) the same length within 0.003"),
            ("Alt guide rod", "1", "1/4 ground rod", f"{rod:.2f}", "1/8 cross hole 0.20 from the top end (lever pin); flat 0.25 from the bottom for the set screw"),
            ("Alt cam pin", "1", "1/8 dowel", "0.625", "hardened; press in the rod, the cheeks turn on it"),
            ("Alt brake pivot spacer", "1", "1/2 rod 6061", f"{ln('alt_brake_pivot_spacer', 0):.3f}", "bore 0.252: base plate to the brake rocker"),
            ("Alt grip", "1", "1/2 rod, brass", f"{drive.ALT_GRIP_OUT:.2f}", "#10-32 tapped 0.6 in one end; one #10-32 x 1-1/4 through both cheeks and the spacer below"),
            ("Alt grip spacer", "1", "1/2 rod, brass", "0.25", "bore 0.20: between the two cam cheeks"),
            ("Az tail spacer", "1", "3/8 rod 6061", f"{drive.PLATE_GAP:.2f}", "bore 0.26"),
            ("Az cam shaft", "1", "3/8 ground shaft", f"{ln('az_cam_shaft', 2):.2f}", "flats or cross pins for the cam disc (bottom) and the handle (top)"),
            ("Pivot post", "1", "3/8 precision shaft", f"{ln('pivot_stud', 2):.2f}", "0.02 lead-in chamfer on top; flat for the cross set screw at the bottom")]
    ax = fig.add_axes([0.04, 0.10, 0.92, 0.78]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(len(rows), 0)
    for i, r in enumerate(rows):
        for x, c in zip((0.0, 0.17, 0.21, 0.35, 0.42), r):
            ax.text(x, i + 0.5, c, fontsize=10, va="center", color=INK, fontweight="bold" if i == 0 else None)
        ax.plot([0, 1], [i + 1, i + 1], color="#c9d0d8", lw=0.6)
    done()
