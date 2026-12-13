"""
Cables and shroud (2026-12-13): the two things in the scope that are not rigid, so they are not solids in the model.
This script fixes their routes and sizes from the model's numbers -> out/audit/soft_parts.json.

CABLES. One rule makes the altitude crossing safe: the trunk is clipped to the plain-side D's outer face ON the altitude
axis (the D's web passes through the axis), and to the tip of the plain wall's horn. The span between the two clips then
keeps its length at every altitude and only twists (75 deg over its length). Nothing crosses the azimuth axis: all
electronics ride on the rocker. Lengths are the route along surfaces + 15 %.

SHROUD. A sock from the cage's lower ring to the box's top ring. It must go round the OUTSIDE of the ring at the top:
wrapped round the three pair blocks alone it would be a triangle with a 4.8 in inradius, far inside the 8 in beam.
Hemmed top and bottom, it is the straight-line hull between the two outlines, which clears the beam and the poles.
"""
import json
import math
import os

from shapely.geometry import MultiPoint

import motion_sweep as ms
import cadquery as cq

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
ALLOW = 1.15


def main():
    D = json.load(open(os.path.join(HERE, "out", "params.json")))
    G, F, P = D["rocker"], D["frame"], D["params"] if "params" in D else D
    ft, za, xo = G["floor_top"], G["z_alt"], G["wall_out"]
    y_horn, z_horn = G["y_horn"], ft + G["h_horn"]
    panel = (-(xo + 0.75), 7.0, ft + 3.9)
    horn = (-(xo + 0.1), y_horn, z_horn)
    axis = (-(G["bearing_x_out"] + 0.05), 0.0, za)
    dist = lambda a, b: math.sqrt(sum((p - q) ** 2 for p, q in zip(a, b)))
    manh = lambda a, b: sum(abs(p - q) for p, q in zip(a, b))
    # tube frame distances (inches): axis -> top ring -> 210 deg stub -> pole -> cage ring -> hub at the focuser (180 deg)
    y_top, y_ring = F["y_mcage_top"], F["y_ring_lo"]
    stub = F["stub_xz"]
    stub = list(stub.values()) if isinstance(stub, dict) else stub
    sx, sz = min(stub, key=lambda s: s[0])[:2]                   # the stub on the plain (-x) side
    pole = max(D.get("truss_joints", {}).get("pole_node_to_node_in", [37.35]) if isinstance(D.get("truss_joints"), dict) else [37.35])
    span_axis = dist(horn, axis)
    tube_run = abs(y_top) + math.hypot(abs(axis[0]) - abs(sx), sz) + pole + math.radians(30) * 10.25 + 3.0
    trunk = manh(panel, horn) * 0.7 + span_axis + tube_run + 6.0
    vane = 8.5
    drive_wall_route = lambda y_dev, z_dev: (G["floor_l"] / 2 - 4.9) + 2 * xo + (G["floor_l"] / 2 - y_dev) + abs(z_dev - (ft + 5.5)) + 6.0
    cables = [
        dict(name="Trunk: USB3 + 12 V pair, panel to the cage hub", route="panel - up the plain wall to the horn tip - free span to the clip on the D at the "
             "altitude axis - D web to the box top ring - up the 210/150 pole - cage lower ring to the focuser side",
             length_in=round(trunk * ALLOW), free_span_in=round(span_axis, 1), twist_deg=90 - G["alt_min"],
             note="USB3 passive limit 3 m: a powered hub at the cage end. The free span twists, it does not stretch; leave it 10 % slack"),
        dict(name="Secondary heater + NTC lead (in the trunk to the cage, then along a vane)", route="as the trunk, then down the 135 deg vane's "
             "trailing edge to the hub and through the hub bore", length_in=round((trunk + vane + 4.0) * ALLOW),
             note="flat ribbon or 28 AWG pair taped to the vane edge-on so it adds no diffraction"),
        dict(name="Alt motor + encoder (SiTech standard cable)", route="panel - along the plain wall - round the front end board - along the drive wall to the motor",
             length_in=round(drive_wall_route(2.05, G["cap_z"]) * ALLOW), note="the motor rides on the arm: leave a 3 in loop at the arm pivot"),
        dict(name="Az motor + encoder (SiTech standard cable)", route="as the alt cable, to the az motor at the front of the drive wall",
             length_in=round(drive_wall_route(G["az_pinion_xy"][1] - 1.9, ft + 1.5) * ALLOW), note="3 in loop at the arm pivot"),
        dict(name="Az scope encoder reader", route="reader under the floor - through a 1/2 in hole in the floor by the plain wall - up to the panel",
             length_in=round((xo + 5.0 + 4.0 + 6.0) * ALLOW), note="the reader turns with the rocker: no slack loop needed"),
        dict(name="Home switch", route="lock block on the drive wall - with the alt motor cable to the panel", length_in=round(drive_wall_route(5.6, G["cap_z"] + 2) * ALLOW), note=""),
        dict(name="Battery lead (fused at the battery)", route="battery shelf (plain wall, rear) - along the wall to the panel", length_in=round((14.0 + 4.0) * ALLOW), note="14 AWG, 15 A fuse"),
    ]
    # ---- shroud: perimeters from the solids (tube is at 45 deg in the STEP; turn it back to the tube frame)
    items = ms.load(ms.STEP)
    zal = za * IN
    def pts(names, y0, y1):
        out = []
        for n, t, s in items:
            if t and n in names:
                s2 = s.rotate(cq.Vector(0, 0, zal), cq.Vector(1, 0, zal), -45).translate(cq.Vector(0, 0, -zal))
                for vtx in s2.tessellate(0.3)[0]:                  # tube frame: axis along world y after the turn-back
                    x, y, z = vtx.x, vtx.y, vtx.z
                    if y0 * IN <= y <= y1 * IN:
                        out.append((x / IN, z / IN))
        return out
    bot = MultiPoint(pts({"mirror_cage", "socket_blocks"}, y_top - 0.8, y_top + 2.5)).convex_hull
    top_c = math.pi * D["params"]["ring_od"] if "params" in D and "ring_od" in D["params"] else math.pi * 20.5
    length = y_ring - y_top
    shroud = dict(top_circumference_in=round(top_c, 1), bottom_perimeter_in=round(bot.length, 1), length_in=round(length, 1),
                  cut_top_in=round(top_c * 0.9, 1), cut_bottom_in=round(bot.length * 0.9, 1), cut_length_in=round(length + 3.0, 1),
                  note="four-way stretch Lycra cut 10 % under size, elastic hem top and bottom; the bottom hem goes over the socket blocks and "
                       "inside the D bearings; slit and Velcro at the finder cradle's lower block (150 deg) if it rides up; the hull between the "
                       "two hems stays outside the poles and the 8 in beam",
                  bottom_outline_extent_in=[round(v, 1) for v in bot.bounds])
    out = dict(cables=cables, shroud=shroud, allowance=ALLOW,
               altitude_crossing=dict(tube_clip="plain-side D outer face, on the altitude axis", rocker_clip="plain wall horn tip, outer face",
                                      free_span_in=round(span_axis, 1), length_change_in=0.0))
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "soft_parts.json"), "w"), indent=1)
    for c in cables:
        print(f"  {c['length_in']:4d} in  {c['name']}")
    print("  shroud:", {k: v for k, v in shroud.items() if k != "note"})


if __name__ == "__main__":
    main()
