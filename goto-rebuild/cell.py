"""
New primary mirror cell (2026-10-30): 9-point flotation, rigid edge support, zero-play push-pull.

Replaces the DobStuff cell (mirror glued to a 3/4" ply triangle that rides on spring studs and is only held
sideways by knob friction). The mirror is debonded and floats on nine pads.

  * 9-point flotation: three 1/4" 6061 triangles, each on a 3/8" steel ball in 90-degree seats at its
    centroid; pads at r1 (one per triangle, on its axis) and r2 at +/-BETA. Radii from cell_support_fe.py
    (Kirchhoff plate, equal pad loads, power removed): r1 = 0.431 R, r2 = 0.670 R, BETA = 33.1 deg gives
    ~1 nm RMS surface for a plate of the sandwich's stiffness (D ~ 4e5 N m ASSUMED).
    For a sandwich, put each pad under a puck: map the pucks through the back plate before drilling.
  * frame: 1/2" 6061 (MIC-6 preferred: it stays flat after pocketing), triangular, corners on the three
    collimation bolts at r_bolt next to the truss stubs (90/210/330 deg, mcage_fe.py), lugs out to the
    edge posts.
  * edge support: two posts at 225 and 315 deg (+/-45 deg from straight down at the horizon, -Z) whose
    Delrin faces span BOTH glass plates of the sandwich, centred on the mirror's mid-thickness; set touching
    (radial slots), then clamped. Guard posts at 0, 90, 180 deg sit 0.5 mm off the edge and carry safety
    tabs 1 mm above the face (they never touch the glass in use).
  * collimation (2026-12-12, cell_joint_study.py): three 5/16-24 bolts through close-fit flanged bronze
    bushings in the mirror board, threaded into steel inserts in the frame corners, each on TWO DIN 2093
    18 x 8.2 x 0.8 disc springs in series under its head: snugged once and left. Three ball-tipped 1/4-20
    push screws in flanged brass inserts in the board (flange on the frame side) bear on hardened rest
    buttons let flush into the frame underside at r_push: they carry the weight, are always loaded one way,
    and are the adjusters (1.5" knobs under the board). No coil springs. The bolts hold the cell sideways;
    friction under the push screws takes the first load, the bushing clearance (0.001-0.002") is the worst case.
  * an 80 mm fan under the frame's centre hole blows on the back plate.

Frame: tube axis +Y toward the sky, mirror face at y = 0 here (dob_model translates by y_mirror);
angles in the x-z plane from +X toward +Z, as everywhere else (stubs at 90/210/330, down at the horizon = 270).
"""
import math

import cadquery as cq
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
from shapely import affinity

IN = 25.4
C = dict(
    mirror_dia=16.0, mirror_thick=1.65,
    r1=0.431, r2=0.670, beta=33.1,         # pad layout as a fraction of R (cell_support_fe.py)
    tri_angles=(90, 210, 330),             # triangles and bolts clocked to the truss stubs
    pad_dia=1.0, pad_t=0.25, cork=0.0625,  # Delrin pads with a cork face
    tri_t=0.25, ball=0.375,
    frame_t=0.5, r_bolt=6.5,
    fan_hole=3.2,
    load_posts=(225, 315), guard_posts=(90, 210, 330),
    post_guard=(0.5, 0.5),                 # (radial, tangential)
    # load posts (2026-11-07, lift-out cell): untapered 0.6" deep x 2.5" wide 6061 blocks so the whole cell + mirror
    # stays inside r 8.75 and lifts straight out through the box's 18" top ring. Was a 1/2" x 1.8" tapered gusset
    # (74,000 lb/in, 0.008 mm shift; r_max 10.82, trapped by the spacer tubes)
    gusset_t=2.0, gusset_base=0.6, gusset_top=0.6,
    handle_lugs=(60, 240), handle_r=8.3,   # lugs on a diameter (clear of the arms/gussets; 0/180 would overrun the 17 x 18 plate) with 3/8-16 holes for screw-in lifting handles
    lift_out=True, ring_id=18.0, liner_t=0.04,   # liner_t: the cage's plastic light baffle, tacked inside the top ring's 18 in hole (2026-12-13; thickness ASSUMED)
          lift_clear=0.25,   # the unit must pass the box's 18" top ring with 0.25" radial clearance;
                                                    # frame and posts are clipped to r = ring_id/2 - lift_clear
    arm_w=1.5, hub_r=2.45, branch_w=1.4, fan_holes=2.815,
    edge_pad_t=0.125, edge_pad_h=1.4,     # Delrin face on the load posts, spans both plates
    guard_gap=0.02, tab_over=0.2, tab_gap=0.04, tab_t=0.125,
    stack=0.75,                            # frame top to the ball seat. = rib_h since 2026-12-17: the pivot ball sits in a 90 deg seat in the arm bar
                                           # itself (was 1.65: a 0.90 post on the bar, kept only so the mirror face matched the OLD box)
    board_gap=0.6075,                      # frame underside to mirror-board top (push-pull range +/-0.25); puts the board top where mirror_box.M has it (-4.19)
    board_t=0.709,                         # mirror board (18 mm ply)
    # collimation joint (2026-12-12): push screws outboard of the bolts on the same arms, so a 1.5" knob clears
    # the bolt head and its disc springs (inner edge r 6.95 vs spring r 6.85; a 1/2" socket fits) and the pad clears the case's support blocks (r 5.7-7.3)
    push_r=7.7, push_knob_d=1.5, push_knob_h=0.5,
    # push plates (2026-12-17, Nick: "do it"): a 1/4 x 2 steel flat bar under the board at each point. The push screw threads into it
    # and the bolt's springs bear on it, so the preload closes in metal: bolt - springs - plate - push screw - frame. The board's
    # thickness is out of that loop; the board only sees the cell's weight and the couple (preload x 1.2 in) over the bonded plate.
    # Epoxy-bedded on the board's underside and pulled up by four #10-32 x 1 flat heads from the board's top into tapped holes.
    plate_t=0.25, plate_w=2.0, plate_r=(5.65, 8.40), plate_screw_r=(5.95, 7.7), plate_screw_t=0.70, plate_bolt_hole=0.344,
    pad_d=0.5, pad_h=0.25, pad_shank_d=0.25,        # hardened rest button (Carr Lane type): sizes ASSUMED, check the catalogue
    pad_cbore_d=0.56,
    spring_od=0.709, spring_stack=0.102, spring_washer=0.06,   # 2 x DIN 2093 18 x 8.2 x 0.8 (l0 1.30 mm) on a hardened washer
    # stiffening bars (2026-12-12, cell_frame_fe.py: the bare 1/2" plate drifts 0.31 mm at focus, with these 0.09):
    # a 1/2 x 3/4" 6061 bar on edge on TOP of each arm, and a brace from the 210/330 arms to the foot of each load post.
    # Bonded (epoxy) AND screwed from below with #10-32 FHCS so they cannot slip; the pivot posts stand on the arm bars.
    ribs=True, rib_w=0.5, rib_h=0.75, rib_r=(1.7, 7.9),
    brace_r0=6.2, brace_gap=0.08,          # brace: from the arm centreline at r 6.2 to 0.08" short of the post's inner face (the post slides in its slots)
    rib_screw_r=(2.2, 3.2, 5.3, 7.1), brace_screw_t=(0.42, 0.82),   # screws along each arm bar (+ the pivot screw); along each brace as a fraction of A-B
)


def pol(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def levels(c=C):
    """y of each layer, mirror face = 0."""
    L = {}
    L["face"] = 0.0
    L["back"] = -c["mirror_thick"]
    L["tri_top"] = L["back"] - c["pad_t"] - c["cork"]
    L["tri_bot"] = L["tri_top"] - c["tri_t"]
    L["post_top"] = L["tri_bot"] - 0.12            # ball sits in 90-deg seats in both
    L["frame_top"] = L["post_top"] - c["stack"]
    L["frame_bot"] = L["frame_top"] - c["frame_t"]
    L["board_top"] = L["frame_bot"] - c["board_gap"]
    L["cg"] = -c["mirror_thick"] / 2
    return L


def pads(c=C):
    R = c["mirror_dia"] / 2
    out = []
    for a in c["tri_angles"]:
        tri = [pol(c["r1"] * R, a)] + [pol(c["r2"] * R, a + s * c["beta"]) for s in (-1, 1)]
        out.append(tri)
    return out


def pivot_xy(tri):
    return sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3


def _poly_to_wp(poly, t):
    """shapely polygon (with holes) -> extruded cq solid, sketch XY, thickness +Z."""
    def ring(coords):
        pts = [(x * IN, y * IN) for x, y in list(coords)[:-1]]
        return cq.Workplane("XY").polyline(pts).close().extrude(t * IN)
    s = ring(poly.exterior.coords)
    for h in poly.interiors:
        s = s.cut(ring(h.coords))
    return s


def ribs_flat(c=C):
    """The five bars as one flat (sketch XY, height +Z = rib_h) with their screw holes."""
    arms, braces = rib_polys(c)
    out = None
    for p in arms + braces:
        b = _poly_to_wp(p, c["rib_h"])
        out = b if out is None else out.union(b)
    for x, z in rib_screws(c):
        out = out.cut(cq.Workplane("XY").center(x * IN, z * IN).circle(0.159 / 2 * IN).extrude(0.5 * IN)
                      .translate((0, 0, (c["rib_h"] - 0.5) * IN)))              # tapped from the frame side (sketch Z = h is the bottom)
    if has_posts(c):
        for tri in pads(c):
            px, pz = pivot_xy(tri)
            out = out.cut(cq.Workplane("XY").center(px * IN, pz * IN).circle(0.257 / 2 * IN).extrude(c["rib_h"] * IN))
    return out


def has_posts(c=C):
    """True if a separate pivot post stands under each ball (False: the ball sits in the arm bar)."""
    return c["stack"] - (c["rib_h"] if c.get("ribs") else 0) > 0.01


def frame_poly(c=C):
    """Y frame: hub around the fan hole, an arm to each collimation bolt (and guard post), and a branch
    from the 210/330 arms out to the load gussets at 225/315."""
    R = c["mirror_dia"] / 2
    parts = [Point(0, 0).buffer(c["hub_r"], 64)]
    r_end = R + c["guard_gap"] + c["post_guard"][0] + 0.2
    for a in c["tri_angles"]:
        arm = sbox(0, -c["arm_w"] / 2, r_end, c["arm_w"] / 2)
        parts.append(affinity.rotate(arm, a, origin=(0, 0)))
    for a in c["load_posts"]:
        arm = min(c["tri_angles"], key=lambda t: abs((t - a + 180) % 360 - 180))
        p0 = Point(*pol(c["r_bolt"] - 0.3, arm))
        if c.get("lift_out"):
            # square-ended foot: from r 7.3 to the post's outer face + 0.05, as wide as the post (+0.2)
            r_out = R + c["edge_pad_t"] + c["gusset_base"] + 0.05
            foot = affinity.rotate(sbox(7.3, -(c["gusset_t"] + 0.2) / 2, r_out, (c["gusset_t"] + 0.2) / 2), a, origin=(0, 0))
            p1 = Point(*pol(7.6, a))
            link = unary_union([p0, p1]).buffer(c["branch_w"] / 2, 16)
            parts += [foot, link.convex_hull]
        else:
            r_out = R + c["edge_pad_t"] + c["gusset_base"] + 0.2
            p1 = Point(*pol(R + c["edge_pad_t"] - 0.2, a)); p2 = Point(*pol(r_out, a))
            foot = unary_union([p1, p2]).buffer(c["branch_w"] / 2, 16)
            link = unary_union([p0, p1]).buffer(c["branch_w"] / 2, 16)
            parts += [foot.convex_hull, link.convex_hull]
    if c.get("lift_out"):
        for a in c["handle_lugs"]:
            parts.append(affinity.rotate(sbox(c["hub_r"] - 0.5, -0.7, c["handle_r"] + 0.45, 0.7), a, origin=(0, 0)))
    poly = unary_union(parts).buffer(0.25).buffer(-0.25)
    if c.get("lift_out"):
        poly = poly.intersection(Point(0, 0).buffer(c["ring_id"] / 2 - c["lift_clear"], 128))
    return poly.difference(Point(0, 0).buffer(c["fan_hole"] / 2, 64))


def nearest_arm(a, c=C):
    return min(c["tri_angles"], key=lambda t: abs((t - a + 180) % 360 - 180))


def rib_polys(c=C):
    """Footprints (x, z) of the stiffening bars on the frame top -> (arm bars [3], braces [2])."""
    if not c.get("ribs"):
        return [], []
    w = c["rib_w"]
    r0, r1 = c["rib_r"]
    arms = {a: affinity.rotate(sbox(r0, -w / 2, r1, w / 2), a, origin=(0, 0)) for a in c["tri_angles"]}
    braces = []
    for a in c["load_posts"]:
        (ax, az), (bx, bz), r_end = brace_line(a, c)
        L = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / L, (bz - az) / L
        b = LineString([(ax, az), (bx + ux, bz + uz)]).buffer(w / 2, cap_style=2)
        b = b.intersection(affinity.rotate(sbox(0, -20, r_end, 20), a, origin=(0, 0)))     # square to the post face
        b = b.difference(arms[nearest_arm(a, c)].buffer(0.005))                             # mitred against the arm bar
        if b.geom_type == "MultiPolygon":
            b = max(b.geoms, key=lambda g: g.area)
        braces.append(b)
    return list(arms.values()), braces


def brace_line(a, c=C):
    """Centreline of the brace to the load post at angle a: A on the arm centreline, B at the post's inner face - gap."""
    r_end = c["mirror_dia"] / 2 + c["edge_pad_t"] - c["brace_gap"]
    return pol(c["brace_r0"], nearest_arm(a, c)), pol(r_end, a), r_end


def rib_screws(c=C):
    """(x, z) of the #10-32 screws that hold the bars (the pivot screws are separate)."""
    if not c.get("ribs"):
        return []
    out = [pol(r, a) for a in c["tri_angles"] for r in c["rib_screw_r"]]
    for a in c["load_posts"]:
        (ax, az), (bx, bz), _ = brace_line(a, c)
        out += [(ax + t * (bx - ax), az + t * (bz - az)) for t in c["brace_screw_t"]]
    return out


def frame_holes(c=C):
    """(x, z, dia, note) drilled in the frame."""
    h = []
    for tri in pads(c):
        px, pz = pivot_xy(tri)
        if not has_posts(c):
            continue
        if c.get("ribs"):
            h.append((px, pz, 0.257, "1/4 clearance, 82 deg countersink on the UNDERSIDE: 1/4-20 x 1-3/4 FHCS up through the frame "
                                     "and the arm bar into the pivot post"))
        else:
            h.append((px, pz, 0.201, "1/4-20 tap: pivot post"))
    for x, z in rib_screws(c):
        h.append((x, z, 0.201, "#10 clearance, 82 deg countersink on the UNDERSIDE: #10-32 x 3/4 FHCS into the bar (bar tapped #10-32, 1/2 deep)"))
    for a in c["tri_angles"]:
        x, z = pol(c["r_bolt"], a)
        h.append((x, z, 0.272, "5/16-24 tap: collimation bolt (steel thread insert in cast plate)"))
        x, z = pol(c["push_r"], a)
        h.append((x, z, c["pad_shank_d"], "ream for the rest-button shank; counterbore %.2f x %.2f deep from the UNDERSIDE (button face flush)"
                  % (c["pad_cbore_d"], c["pad_h"])))
    for k in range(4):
        x, z = pol(c["fan_holes"] / math.sqrt(2), 45 + 90 * k)
        h.append((x, z, 0.144, "#6 clearance: 80 mm fan"))
    if c.get("lift_out"):
        for a in c["handle_lugs"]:
            x, z = pol(c["handle_r"], a)
            h.append((x, z, 0.3125, "3/8-16 tap: screw-in lifting handle (removed for observing)"))
    return h


def post_slots(c=C):
    """Radial slots (centre r, angle, tangential offset, length, width) for the post screws: posts slide
    radially until they touch the edge, then clamp."""
    R = c["mirror_dia"] / 2
    s = []
    for a in c["load_posts"]:
        r0 = R + c["edge_pad_t"]
        if c.get("lift_out"):                       # two slots side by side across the wide post
            for t_off in (-0.6, 0.6):
                s.append((r0 + c["gusset_base"] / 2, a, t_off, 0.4, 0.27))
        else:
            for u in (0.4, c["gusset_base"] - 0.4):
                s.append((r0 + u, a, 0.0, 0.4, 0.27))
    for a in c["guard_posts"]:
        s.append((R + c["guard_gap"] + c["post_guard"][0] / 2, a, 0.0, 0.3, 0.205))
    return s


def frame_flat(c=C):
    f = _poly_to_wp(frame_poly(c), c["frame_t"])
    for x, z, d, _ in frame_holes(c):
        f = f.cut(cq.Workplane("XY").center(x * IN, z * IN).circle(d / 2 * IN).extrude(c["frame_t"] * IN))
    for a in c["tri_angles"]:                 # rest-button counterbores in the underside (sketch Z = t is the underside)
        x, z = pol(c["push_r"], a)
        f = f.cut(cq.Workplane("XY").center(x * IN, z * IN).circle(c["pad_cbore_d"] / 2 * IN)
                  .extrude(c["pad_h"] * IN).translate((0, 0, (c["frame_t"] - c["pad_h"]) * IN)))
    for r0, a, d, L, w in post_slots(c):
        tx, tz = pol(1, a + 90)
        x, z = pol(r0, a)
        f = f.cut(cq.Workplane("XY").center((x + d * tx) * IN, (z + d * tz) * IN)
                  .slot2D(L * IN, w * IN, a).extrude(c["frame_t"] * IN))
    return f


def tri_flat(tri, c=C):
    px, pz = pivot_xy(tri)
    hull = unary_union([Point(*p).buffer(c["pad_dia"] / 2 + 0.15, 32) for p in tri]).convex_hull
    t = _poly_to_wp(hull, c["tri_t"])
    for x, z in tri:     # #10 clearance, countersunk on the underside: #10-32 x 3/8 flat head up into the tapped Delrin pad, head FLUSH
        t = t.cut(cq.Workplane("XY").center(x * IN, z * IN).circle(0.201 / 2 * IN).extrude(c["tri_t"] * IN))     # (the arm bar is 0.12 under the triangle)
    t = t.cut(cq.Workplane("XY").center(px * IN, pz * IN).circle(0.25 / 2 * IN).extrude(c["tri_t"] * IN))
    return t


def gusset_profile(c=C, L=None):
    """Side profile (u = radius, v = height above the frame top) of a load gusset, Delrin face included."""
    L = L or levels(c)
    R = c["mirror_dia"] / 2
    r0 = R + c["edge_pad_t"]
    h = L["cg"] + c["edge_pad_h"] / 2 - L["frame_top"]
    return [(r0, 0), (r0 + c["gusset_base"], 0), (r0 + c["gusset_top"], h), (r0, h)], h


def gusset_flat(c=C, L=None):
    pts, h = gusset_profile(c, L)
    return cq.Workplane("XY").polyline([(u * IN, v * IN) for u, v in pts]).close().extrude(c["gusset_t"] * IN)


def gusset_solid(c, L, a):
    pts, h = gusset_profile(c, L)
    R = c["mirror_dia"] / 2
    # build in the x-y plane of the tube (x = radius, y = height), thickness along z, then turn to angle a
    g = (cq.Workplane("XY").polyline([(u * IN, (L["frame_top"] + v) * IN) for u, v in pts]).close()
         .extrude(c["gusset_t"] * IN).translate((0, 0, -c["gusset_t"] / 2 * IN)))
    pad = (cq.Workplane("XY").box(c["edge_pad_t"] * IN, c["edge_pad_h"] * IN, c["gusset_t"] * IN)
           .translate(((R + c["edge_pad_t"] / 2) * IN, L["cg"] * IN, 0)))
    ccx = lambda x0, l, y, z, r: cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, l * IN, cq.Vector(x0 * IN, y * IN, z * IN), cq.Vector(1, 0, 0)))
    uy = lambda x, z, l, r: cq.Workplane("XY").add(cq.Solid.makeCylinder(r * IN, l * IN, cq.Vector(x * IN, L["frame_top"] * IN, z * IN), cq.Vector(0, 1, 0)))
    for t in (-0.6, 0.6):                       # 1/4-20 from the frame's slots; #8-32 x 1/2 FHCS holding the Delrin face, heads 0.02 under it
        g = g.cut(uy(R + c["edge_pad_t"] + c["gusset_base"] / 2, t, 0.60, 0.1005)).cut(ccx(R + c["edge_pad_t"], 0.45, L["cg"], t, 0.068))
        pad = pad.cut(ccx(R, c["edge_pad_t"], L["cg"], t, 0.0885)).cut(cq.Workplane("XY").add(cq.Solid.makeCone(
            0.197 * IN, 0.0885 * IN, 0.124 * IN, cq.Vector((R + 0.0) * IN, L["cg"] * IN, t * IN), cq.Vector(1, 0, 0))))
    g = g.union(pad)
    if c.get("lift_out"):                      # clip the outer corners to the lift-out radius
        r_clip = c["ring_id"] / 2 - c["lift_clear"]
        g = g.intersect(cq.Workplane("XZ").circle(r_clip * IN).extrude(-20 * IN).translate((0, -10 * IN, 0)))
    return g.rotate((0, 0, 0), (0, 1, 0), -a)


def to_tube(flat, y_top):
    """sketch (X, Y) -> tube (x, z); thickness grows downward from y_top."""
    return flat.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, y_top * IN, 0))


def plate_holes(c=C):
    """one push plate in its own frame (x along the radius from the inner end, y across): [(x, y, d, note)]"""
    r0 = c["plate_r"][0]
    return ([(c["r_bolt"] - r0, 0.0, c["plate_bolt_hole"], "11/32 clearance: collimation bolt (the bushing in the board locates it)"),
             (c["push_r"] - r0, 0.0, 0.201, "#7, tap 1/4-20 through: push screw")] +
            [(r - r0, t, 0.159, "#21, tap #10-32 through: screws from the board's top") for r in c["plate_screw_r"]
             for t in (-c["plate_screw_t"], c["plate_screw_t"])])


def plate_flat(c=C):
    r0, r1 = c["plate_r"]
    w = cq.Workplane("XY").center((r1 - r0) / 2 * IN, 0).rect((r1 - r0) * IN, c["plate_w"] * IN).extrude(c["plate_t"] * IN)
    for x, y, d, _ in plate_holes(c):
        w = w.cut(cq.Workplane("XY").center(x * IN, y * IN).circle(d / 2 * IN).extrude(c["plate_t"] * IN))
    return w


def plate_screws(c, a):
    """(x, z) of the four #10-32 screws that hold one push plate to the board: two beside the push screw, two at the inner end"""
    out = []
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    for r in c["plate_screw_r"]:
        for t in (-c["plate_screw_t"], c["plate_screw_t"]):
            out.append((r * ca - t * sa, r * sa + t * ca))
    return out


def cyl(x, z, y0, h, r):
    """Cylinder along +Y from y0 (the XZ workplane's normal is -Y, so extrude(-h) goes up)."""
    return cq.Workplane("XZ").center(x * IN, z * IN).circle(r * IN).extrude(-h * IN).translate((0, y0 * IN, 0))


def blk(cx, cy, cz, sx, sy, sz, a):
    return (cq.Workplane("XY").box(sx * IN, sy * IN, sz * IN)
            .rotate((0, 0, 0), (0, 1, 0), -a).translate((cx * IN, cy * IN, cz * IN)))


def build(c=C):
    """Parts in the tube frame with the mirror face at y = 0."""
    L = levels(c)
    R = c["mirror_dia"] / 2
    P = {}
    P["frame"] = to_tube(frame_flat(c), L["frame_top"])
    tris, pd, posts = None, None, None
    for tri in pads(c):
        t = to_tube(tri_flat(tri, c), L["tri_top"])
        tris = t if tris is None else tris.union(t)
        for x, z in tri:
            p = cyl(x, z, L["tri_top"], c["pad_t"] + c["cork"], c["pad_dia"] / 2)
            pd = p if pd is None else pd.union(p)
        px, pz = pivot_xy(tri)
        foot = L["frame_top"] + (c["rib_h"] if c.get("ribs") else 0)        # the post stands on the arm bar
        p = cq.Workplane("XY").sphere(c["ball"] / 2 * IN).translate((px * IN, (L["post_top"] + 0.06) * IN, pz * IN))
        if L["post_top"] - foot > 0.01:                                     # a post under the ball (none since 2026-12-17: the ball sits in the bar)
            p = p.union(cyl(px, pz, foot, L["post_top"] - foot, 0.25).cut(cyl(px, pz, foot, 0.60, 0.1005)))      # 1/4-20 tap from below
        posts = p if posts is None else posts.union(p)
    P["triangles"], P["pads"], P["pivots"] = tris, pd, posts
    if c.get("ribs"):
        P["ribs"] = to_tube(ribs_flat(c), L["frame_top"] + c["rib_h"])
        if not has_posts(c):
            P["ribs"] = P["ribs"].cut(posts)                # the balls' seats in the bars
    ep = None
    for a in c["load_posts"]:
        g = gusset_solid(c, L, a)
        ep = g if ep is None else ep.union(g)
    P["edge_posts"] = ep
    gp = None
    for a in c["guard_posts"]:
        rad, tan_ = c["post_guard"]
        r0 = R + c["guard_gap"]
        top = L["face"] + c["tab_gap"] + c["tab_t"]
        h = top - L["frame_top"]
        x, z = pol(r0 + rad / 2, a)
        b = blk(x, L["frame_top"] + h / 2, z, rad, h, tan_, a).cut(cyl(x, z, L["frame_top"], 0.60, 0.0795))      # #10-32 tap from below
        r_in, r_out = R - c["tab_over"], r0 + rad
        x, z = pol((r_in + r_out) / 2, a)
        tab = blk(x, top - c["tab_t"] / 2, z, r_out - r_in, c["tab_t"], tan_, a)
        b = b.union(tab)
        gp = b if gp is None else gp.union(b)
    P["guard_posts"] = gp
    bolts = springs = pads_ = push = None
    board_bot = L["board_top"] - c["board_t"]
    for a in c["tri_angles"]:
        x, z = pol(c["r_bolt"], a)
        plate_bot = board_bot - c["plate_t"]
        y0 = plate_bot - c["spring_stack"] - c["spring_washer"] - 0.01      # head under the springs, which bear on the push plate
        b = cyl(x, z, y0, L["frame_top"] - 0.05 - y0, 0.156).union(cyl(x, z, y0 - 0.2, 0.2, 0.28))
        bolts = b if bolts is None else bolts.union(b)
        # push plate, then the hardened washer and the two disc springs, then the head
        sp = (cq.Workplane("XZ").center(x * IN, z * IN).circle(c["spring_od"] / 2 * IN).circle(0.161 * IN)
              .extrude(-(c["spring_stack"] + c["spring_washer"]) * IN)
              .translate((0, (plate_bot - c["spring_stack"] - c["spring_washer"]) * IN, 0)))
        springs = sp if springs is None else springs.union(sp)
        x, z = pol(c["push_r"], a)
        pd_ = cyl(x, z, L["frame_bot"], c["pad_h"], c["pad_d"] / 2).union(
            cyl(x, z, L["frame_bot"] + c["pad_h"], c["frame_t"] - c["pad_h"], c["pad_shank_d"] / 2))   # shank flush with the frame top (an arm bar sits over it)
        pads_ = pd_ if pads_ is None else pads_.union(pd_)
        y_knob = plate_bot - 0.15 - c["push_knob_h"]
        ps = cyl(x, z, y_knob, L["frame_bot"] - y_knob, 0.125).union(
            cyl(x, z, y_knob, c["push_knob_h"], c["push_knob_d"] / 2))
        push = ps if push is None else push.union(ps)
    P["collimation_bolts"], P["disc_springs"], P["push_pads"], P["push_screws"] = bolts, springs, pads_, push
    # what joins the cell to the mirror board (stays on the board when the cell lifts out): a flanged SAE 841 bronze bushing
    # per bolt (5/16 bore x 1/2 OD, flange 3/4 x 0.06 on the board TOP since the push plate took the underside), and the push plate
    # with its four screws. Bushing size ASSUMED: check the catalogue.
    bush = plates = pscr = None
    for a in c["tri_angles"]:
        x, z = pol(c["r_bolt"], a)
        b = (cq.Workplane("XZ").center(x * IN, z * IN).circle(0.25 * IN).circle(0.158 * IN).extrude(-c["board_t"] * IN)
             .translate((0, board_bot * IN, 0)))
        b = b.union(cq.Workplane("XZ").center(x * IN, z * IN).circle(0.375 * IN).circle(0.158 * IN).extrude(-0.06 * IN)
                    .translate((0, L["board_top"] * IN, 0)))
        bush = b if bush is None else bush.union(b)
        r0, r1 = c["plate_r"]
        xm, zm = pol((r0 + r1) / 2, a)
        pl = blk(xm, board_bot - c["plate_t"] / 2, zm, r1 - r0, c["plate_t"], c["plate_w"], a)
        pl = pl.cut(cyl(x, z, board_bot - 1, 2, c["plate_bolt_hole"] / 2))
        x, z = pol(c["push_r"], a)
        pl = pl.cut(cyl(x, z, board_bot - 1, 2, 0.1005))                     # 1/4-20 tap (#7)
        for xs, zs in plate_screws(c, a):
            pl = pl.cut(cyl(xs, zs, board_bot - 1, 2, 0.0795))               # #10-32 tap (#21)
            sc = cyl(xs, zs, L["board_top"] - 1.0, 1.0, 0.095).union(
                cq.Workplane("XZ").center(xs * IN, zs * IN).circle(0.1925 * IN).workplane(offset=0.105 * IN).circle(0.095 * IN).loft()
                .translate((0, L["board_top"] * IN, 0)))                     # 82 deg flat head, flush with the board top
            pscr = sc if pscr is None else pscr.union(sc)
        plates = pl if plates is None else plates.union(pl)
    P["bushings"], P["push_plates"], P["plate_screws"] = bush, plates, pscr
    P["fan"] = cq.Workplane("XZ").rect(3.15 * IN, 3.15 * IN).extrude(1.0 * IN).translate((0, (L["frame_bot"]) * IN, 0))
    P["mirror"] = cyl(0, 0, L["back"], c["mirror_thick"], R)
    return P, L


def report(c=C):
    P, L = build(c)
    dens = dict(frame=0.0975, triangles=0.0975, pivots=0.0975, edge_posts=0.0975, guard_posts=0.0975,
                pads=0.051, collimation_bolts=0.283, fan=0.0, push_pads=0.283)   # push screws and springs stay on the board
    if "ribs" in P:
        dens["ribs"] = 0.0975
    wt = {k: round(P[k].val().Volume() / IN ** 3 * d, 2) for k, d in dens.items()}
    R = c["mirror_dia"] / 2
    E = 10e6
    # gusset: a tapered cantilever (depth gusset_base at the root, gusset_top at the pad), load at the CG plane
    pts, hg = gusset_profile(c, L)
    h_load = L["cg"] - L["frame_top"]
    n = 200
    flex = 0.0
    for i in range(n):
        v = (i + 0.5) / n * h_load
        d = c["gusset_base"] + (c["gusset_top"] - c["gusset_base"]) * v / hg
        I = c["gusset_t"] * d ** 3 / 12
        flex += (h_load - v) ** 2 / (E * I) * h_load / n
    k_post = 1 / (flex + 1 / 150000)      # + the bolted root (two 1/4-20 at 1.7", ASSUMED 150,000 lb/in)
    k_lat = 2 * k_post * math.cos(math.radians(45)) ** 2
    arms, braces = rib_polys(c)
    bars = dict(section_in=(c["rib_w"], c["rib_h"]), arm_bar_len_in=round(c["rib_r"][1] - c["rib_r"][0], 2) if arms else 0,
                brace_len_in=[round(max(math.hypot(x1 - x0, z1 - z0) for x0, z0 in b.exterior.coords for x1, z1 in b.exterior.coords), 2)
                              for b in braces],
                screws_10_32=len(rib_screws(c)))
    return dict(levels={k: round(v, 3) for k, v in L.items()}, weights_lb=wt, stiffening_bars=bars, cell_lb=round(sum(wt.values()) + 0.4, 2),
                pivot_r=round(math.hypot(*pivot_xy(pads(c)[0])), 3), push_r=c["push_r"], r_bolt=c["r_bolt"],
                hub_r=c["hub_r"], arm_w=c["arm_w"], frame_t=c["frame_t"],
                pads_in=[[(round(x, 3), round(z, 3)) for x, z in t] for t in pads(c)],
                edge_post_k_lbin=round(k_post), edge_support_k_lbin=round(k_lat),
                mirror_shift_horizon_mm=round(23.1 / k_lat * 25.4, 4))


if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=1))
