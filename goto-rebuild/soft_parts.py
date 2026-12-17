"""
Cables and shroud (2026-12-13): the two things in the scope that are not rigid, so they are not solids in the model.
This script fixes their routes and sizes from the model's numbers -> out/audit/soft_parts.json.

CABLES. Since 2026-12-13 the cables are solids in the model (cables.py: routes, the two trunk posts, the free span across
the altitude axis); this script only turns those routes into a schedule of lengths (+10 %). Nothing crosses the azimuth
axis: all electronics ride on the rocker.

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
ALLOW = 1.10


def main():
    D = json.load(open(os.path.join(HERE, "out", "params.json")))
    G, F, P = D["rocker"], D["frame"], D["params"] if "params" in D else D
    import cables
    import truss_joints as tj
    za = G["z_alt"]
    L = cables.schedule(D, tj, ALLOW)
    _env, span = cables.envelopes(D)
    vane = 8.5
    cables_ = [
        dict(name="Rocker lead: USB3 + 12 V pair, Powerbox and PC (inside, front) to the connectors on the altitude axis", part="cable_rocker_lead",
             route="along the floor to the plain wall - up its inner face - out through a hole under the front horn tip - tied to the post under the front horn tip - free span to the tip of the post on the D at the altitude axis",
             length_in=L["cable_rocker_lead"], free_span_in=span["span_in"], twist_deg=90 - G["alt_min"],
             note=f"cut the free span {span['slack_in']} in over ({int(cables.SLACK * 100)} %): it twists, it does not stretch. Stays on the rocker"),
        dict(name="Tube trunk: secondary heater pair + camera USB3, altitude axis to the cage", part="cable_trunk",
             route="axis post - over the D's straight edge - down its inner face to the box top ring - up the 210->150 pole (three hook-and-loop wraps "
                   "each night) - cage lower ring, ends under the focuser (the hub is on the mirror box now)",
             length_in=L["cable_trunk"], note="travels coiled on the cage; with the rocker lead the USB3 run is about 2.5 m with a connector pair in the middle, near the 3 m passive limit: the hub must be powered"),
        dict(name="Secondary heater + NTC lead", part=None, route="from the cage hub along the lower ring, up a post, down the 135 deg vane's trailing edge to the hub bore",
             length_in=round((10.0 + 8.0 + vane + 4.0) * ALLOW), note="flat ribbon or 28 AWG pair taped to the vane edge-on; NOT drawn"),
        dict(name="Alt motor + encoder (SiTech standard cable)", part="cable_alt_motor", route="Servo II (inside, rear) - across the floor - floor/drive-wall corner - out through the wall hole at y 5.2 - up the wall - loop to the back of the motor",
             length_in=L["cable_alt_motor"], note="the motor rides on the arm: the last 9 in is a free loop"),
        dict(name="Az motor + encoder (SiTech standard cable)", part="cable_az_motor", route="with the alt cable along the inside corner, out through its own hole at y 4.1, to the top of the az motor",
             length_in=L["cable_az_motor"], note="free loop from the wall to the motor"),
        dict(name="Az scope encoder reader", part="cable_az_encoder", route="reader under the floor - along the floor's underside - up through a 1/2 in hole in the floor - to the Servo II",
             length_in=L["cable_az_encoder"], note="the reader turns with the rocker: no slack loop needed; tie mounts under the floor"),
        dict(name="Finder cable: USB3 + 12 V pair, altitude axis to the hub on the finder cradle", part="cable_finder",
             route="axis post - down the outer face of the D's web - through the lightening window below the back wing - under the box's top ring - down the cradle bar",
             length_in=L["cable_finder"], note="stays on the mirror box; unplug at the axis post"),
        dict(name="Finder camera lead (USB3, hub to the G3M662C)", part="cable_finder_camera", route="hub - out past the bar - to the camera", length_in=L["cable_finder_camera"], note="short patch lead"),
        dict(name="Home switch", part="cable_home_switch", route="with the alt motor cable through the wall hole - up the drive wall beside the lock block", length_in=L["cable_home_switch"], note=""),
        dict(name="Tray link: 12 V pair + USB, Servo II end to the PC end", part="cable_tray_link", route="inside, along the floor/drive-wall corner under the motor cables",
             length_in=L["cable_tray_link"], note="lies in the corner; tie mounts on the wall"),
        dict(name="Battery lead (fused at the battery)", part="cable_battery", route="battery - through the plain wall behind it - down to the floor - to the boost converter", length_in=L["cable_battery"], note="14 AWG, 15 A fuse"),
    ]
    cables = cables_
    y_top, y_ring = F["y_mcage_top"], F["y_ring_lo"]
    span_axis = span["span_in"]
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
    bot = MultiPoint(pts({"mirror_cage_ring", "corner_blocks"}, y_top - 0.8, y_top + 2.5)).convex_hull
    top_c = math.pi * D["params"]["ring_od"] if "params" in D and "ring_od" in D["params"] else math.pi * 20.5
    length = y_ring - y_top
    shroud = dict(top_circumference_in=round(top_c, 1), bottom_perimeter_in=round(bot.length, 1), length_in=round(length, 1),
                  cut_top_in=round(top_c * 0.9, 1), cut_bottom_in=round(bot.length * 0.9, 1), cut_length_in=round(length + 3.0, 1),
                  note="four-way stretch Lycra cut 10 % under size, elastic hem top and bottom; the bottom hem goes over the corner blocks and "
                       "inside the D bearings; the hem passes over the top end of the finder cradle bar on the box at 255 deg (finder moved off the cage 2026-12-13: no slit in the shroud); the hull between the "
                       "two hems stays outside the poles and the 8 in beam",
                  bottom_outline_extent_in=[round(v, 1) for v in bot.bounds])
    out = dict(cables=cables, shroud=shroud, allowance=ALLOW,
               altitude_crossing=dict(tube_end="tip of a 2 in standoff post on the plain-side D's outer face, on the altitude axis",
                                      rocker_end="2 in standoff post on the plain wall under the front horn tip", length_change_in=0.0, **span))
    os.makedirs(os.path.join(HERE, "out", "audit"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "audit", "soft_parts.json"), "w"), indent=1)
    for c in cables:
        print(f"  {c['length_in']:4d} in  {c['name']}")
    print("  shroud:", {k: v for k, v in shroud.items() if k != "note"})


if __name__ == "__main__":
    main()
