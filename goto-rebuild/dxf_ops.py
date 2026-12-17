"""
Operations that a flat DXF outline cannot show (2026-12-16): countersinks, counterbores, pockets and blind holes.

write() exports the flat's outline as before (layer "0", what cut_plan.py nests) and adds, in the same file:
  - one circle (or rectangle) per operation at its finished size, on a layer that names the cut, e.g.
        TOP_CSK82_D0.507        82 deg countersink, 0.507 in across at the face, cut from the face that is up on the machine
        TOP_CBORE_D0.625_Z0.30  flat-bottomed, 0.30 in deep
        BOTTOM_...              cut from the OTHER face: turn the part over (the circle is where it lies seen through the part)
  - one text line per operation and per drilled/tapped hole on layer "NOTES" under the part.
In Aspire the layers are what to select by; whether it imports DXF text was not checked, so nothing is ONLY in the notes.
Where a part has operations on one face only, its DXF is drawn with that face UP (mirrored if need be).
"""
import math

import cadquery as cq
import ezdxf

IN = 25.4
CSK = {"#6": 0.279, "#8": 0.332, "#10": 0.385, "1/4": 0.507}        # 82 deg flat-head socket cap screw, head dia at the face (nominal max)


def csk(x, y, size, side="TOP", why=""):
    return dict(kind="CSK82", x=x, y=y, d=CSK[size], side=side, why=f"{size} flat head" + (f": {why}" if why else ""))


def cbore(x, y, d, depth, side="TOP", why=""):
    return dict(kind="CBORE", x=x, y=y, d=d, z=depth, side=side, why=why)


def blind(x, y, d, depth, side="TOP", why=""):
    return dict(kind="BLIND", x=x, y=y, d=d, z=depth, side=side, why=why)


def pocket(x, y, w, h, depth, side="TOP", why=""):
    return dict(kind="POCKET", x=x, y=y, w=w, h=h, z=depth, side=side, why=why)


def layer(o):
    s = f"{o['side']}_{o['kind']}"
    if "d" in o:
        s += f"_D{o['d']:.3f}"
    if "z" in o:
        s += f"_Z{o['z']:.2f}"
    return s


def write(solid, z_in, path, ops=(), notes=(), mirror=False, engrave=()):
    """Section `solid` at z_in and write the DXF. mirror=True turns the part over (x -> -x); ops are given in the UNMIRRORED
    frame with the side as it is AFTER turning (what is up on the machine).
    engrave: polylines [(x, y), ...] for a V-bit, on layer TOP_ENGRAVE (part not mirrored)."""
    assert not (engrave and mirror)
    if ops or notes or mirror or engrave:                                 # CadQuery writes a DXF relative to the workplane's own origin: put it back on the sketch's
        solid = cq.Workplane("XY").add(solid.val())
    if mirror:
        solid = solid.mirror("YZ")
        ops = [dict(o, x=-o["x"]) for o in ops]
    sec = solid.section(z_in * IN)
    cq.exporters.export(sec, path)
    if not ops and not notes and not engrave:
        return sec
    doc = ezdxf.readfile(path)
    m = doc.modelspace()
    for e in list(m.query("ARC")):                             # a mirrored hole can come out as a 360 deg arc: make it a circle again
        if abs((e.dxf.end_angle - e.dxf.start_angle) % 360) < 1e-6:
            m.add_circle(e.dxf.center, e.dxf.radius, dxfattribs=dict(layer=e.dxf.layer))
            m.delete_entity(e)
    groups = {}
    for o in ops:
        ly = layer(o)
        if ly not in doc.layers:
            doc.layers.add(ly, color=1 if o["side"] == "TOP" else 5)
        if o["kind"] == "POCKET":
            x, y, w, h = (o[k] * IN for k in ("x", "y", "w", "h"))
            m.add_lwpolyline([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], close=True, dxfattribs=dict(layer=ly))
        else:
            m.add_circle((o["x"] * IN, o["y"] * IN), o["d"] / 2 * IN, dxfattribs=dict(layer=ly))
        groups.setdefault((ly, o["why"]), []).append(o)
    if engrave:
        doc.layers.add("TOP_ENGRAVE", color=3)
        for pl in engrave:
            m.add_lwpolyline([(x * IN, y * IN) for x, y in pl], dxfattribs=dict(layer="TOP_ENGRAVE"))
    lines = [f"{len(v)} x {ly}  {why}" for (ly, why), v in groups.items()] + list(notes)
    if any(o["side"] == "BOTTOM" for o in ops):
        lines.append("BOTTOM layers: turn the part over, circles are drawn as seen through it from this side")
    doc.layers.add("NOTES", color=8)
    bb = sec.val().BoundingBox()
    h = max(2.5, min(5.0, bb.xlen / 60))
    for i, t in enumerate(lines):
        m.add_text(t, height=h, dxfattribs=dict(layer="NOTES", insert=(bb.xmin, bb.ymin - (i + 2) * 1.6 * h)))
    doc.saveas(path)
    check(path, solid, z_in, ops)
    return sec


def check(path, solid, z_in, ops):
    """Every round operation must be concentric with a hole in the outline, or lie in solid material (blind holes and pockets)."""
    doc = ezdxf.readfile(path)
    holes = [(e.dxf.center.x / IN, e.dxf.center.y / IN, 2 * e.dxf.radius / IN) for e in doc.modelspace().query("CIRCLE") if e.dxf.layer == "0"]
    for o in ops:
        if o["kind"] in ("CSK82", "CBORE"):
            hit = [d for x, y, d in holes if math.hypot(x - o["x"], y - o["y"]) < 0.003 and d < o["d"]]
            assert hit, f"{path}: {layer(o)} at ({o['x']:.3f}, {o['y']:.3f}) has no hole under it"


def hole_notes(holes):
    """(x, y, dia, note) lists from the part modules -> one line per kind."""
    g = {}
    for _x, _y, d, n in holes:
        g[(round(d, 3), n)] = g.get((round(d, 3), n), 0) + 1
    return [f"{c} x D{d:.3f}  {n}" for (d, n), c in sorted(g.items())]
