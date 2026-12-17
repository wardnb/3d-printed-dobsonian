"""Export the secondary holder, carrier, vee plate and gluing jig; fit-check the hub joint.
Run from goto-rebuild/:  python export_holder.py  (then holder_joint_study.py)"""
import itertools
import json
import os

import cadquery as cq

import secondary_holder as sh

IN = sh.IN
OUT = os.path.join(os.path.dirname(__file__), "out", "secondary_holder")
os.makedirs(OUT, exist_ok=True)

parts = sh.build()
carrier = sh.carrier_flat()
base, bridge = sh.jig_flat()

# flat cut files (DXF at mid-thickness so every through feature shows)
def dxf(solid, z_in, name):
    sec = solid.section(z_in * IN)
    cq.exporters.export(sec, os.path.join(OUT, name + ".dxf"))
    return sec

s_car = dxf(carrier, sh.P["pad_h"] + 0.02, "carrier_quarter-inch-6061")
s_base = dxf(base, 0.45, "jig_base_half-inch")
s_bridge = dxf(bridge, 0.12, "jig_bridge_quarter-inch")
s_vee = dxf(sh.vee_plate_flat(), 0.03, "vee_plate_3-16-O1")      # below the vees: outline, centre hole, arc slots

# fit check of the joint against the spider hub (overlaps that are threads, seats or by design are skipped)
import upper_cage as uc
chk = dict(parts)
chk["hub"] = uc.quad_spider()[0]["hub"]
by_design = [{"balls", "vee_plate"}, {"body", "centre_bolt"}, {"hub", "push_screws"}, {"balls", "push_screws"},
             {"body", "plate_screws"}, {"secondary_mirror", "carrier"}, {"carrier", "carrier_screws"}]
rep = sh.report(parts)
rep["clashes_in3"] = [(a, b, round(pa.intersect(pb).val().Volume() / IN ** 3, 5))
                      for (a, pa), (b, pb) in itertools.combinations(chk.items(), 2)
                      if {a, b} not in by_design and pa.intersect(pb).val().Volume() / IN ** 3 > 1e-5]
rep["knob_r_max_in"] = round(sh.J["r_push"] + sh.J["knob_d"] / 2, 3)
rep["shadow_r_min_in"] = round(sh.P["minor"] / 2 - sh.OFFSET, 3)      # the 3.5" shadow circle is offset by OFFSET
rep["knobs_in_shadow"] = rep["knob_r_max_in"] <= rep["shadow_r_min_in"]
rep["height_range"] = sh.height_range()                               # all three push screws turned equally
if min(rep["height_range"]["up_in"], rep["height_range"]["down_in"]) < 0.08:
    raise SystemExit(f"secondary height range under 0.08 in: {rep['height_range']}")
json.dump(rep, open(os.path.join(OUT, "holder_report.json"), "w"), indent=1)

# holder on the scope
asm = cq.Assembly(name="secondary_holder")
asm.add(parts["secondary_mirror"], name="mirror", color=cq.Color(0.7, 0.85, 0.95))
asm.add(parts["carrier"], name="carrier", color=cq.Color(0.74, 0.76, 0.79))
asm.add(parts["body"], name="body", color=cq.Color(0.15, 0.15, 0.16))
for k in ("vee_plate", "balls", "push_screws", "plate_screws", "carrier_screws", "carrier_dowels", "centre_bolt", "bolt_stack"):
    asm.add(parts[k], name=k, color=cq.Color(0.55, 0.57, 0.6))
asm.add(chk["hub"], name="spider_hub", color=cq.Color(0.3, 0.3, 0.32))
asm.save(os.path.join(OUT, "secondary_holder_v2.step"))

# gluing stack in the jig: mirror face down, carrier on its back, bridge on 1/2" standoffs
t = sh.P["thick"]
floor = 0.5 - sh.P["jig_pocket"]
mirror_flat = cq.Workplane("XY").ellipse(sh.MAJOR / 2 * IN, sh.P["minor"] / 2 * IN).extrude(t * IN)
jig = cq.Assembly(name="gluing_jig")
jig.add(base, name="jig_base", color=cq.Color(0.86, 0.72, 0.5))
jig.add(mirror_flat.translate((0, 0, floor * IN)), name="mirror_face_down", color=cq.Color(0.7, 0.85, 0.95))
jig.add(carrier.translate((0, 0, (floor + t) * IN)), name="carrier", color=cq.Color(0.74, 0.76, 0.79))
standoff = 0.625   # 5/8" for the 0.70" thick 3.5" secondary (standoff = mirror thickness - 0.11")
_ax, _sy = sh.holder_axis_local()[0], (sh.P["minor"] + 1.8) / 2 - 0.45
for x in (-_sy, _sy):
    jig.add(cq.Workplane("XY").center(_ax * IN, x * IN).polygon(6, 0.25 * IN).extrude(standoff * IN)
            .translate((0, 0, 0.5 * IN)), name=f"standoff_{x:+.1f}", color=cq.Color(0.6, 0.6, 0.6))
jig.add(bridge.translate((0, 0, (0.5 + standoff) * IN)), name="jig_bridge", color=cq.Color(0.86, 0.72, 0.5))
jig.save(os.path.join(OUT, "gluing_jig.step"))
gap = 0.5 + standoff - (floor + t + sh.P["pad_h"] + sh.P["carrier_t"])

# cut sheet
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(ax, sec, title, note):
    for e in sec.val().Edges():
        n = max(32, int(e.Length() / IN * 24))
        pts = [e.positionAt(k / n) for k in range(n + 1)]
        ax.plot([p.x / IN for p in pts], [p.y / IN for p in pts], color="#1a2430", lw=0.9)
    ax.set_aspect("equal")
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.text(0, -0.12, note, transform=ax.transAxes, fontsize=8.5, va="top", color="#3b4654")
    ax.grid(True, color="#dde3e8", lw=0.5)
    ax.tick_params(labelsize=7)
    ax.axvline(sh.holder_axis_local()[0], color="#9a6d1f", lw=0.8, ls="--")


fig, axs = plt.subplots(1, 4, figsize=(21, 5.8))
draw(axs[0], s_car, "Carrier (1/4\" 6061)",
     f"Ellipse {2*(sh.MAJOR/2-sh.P['inset_major']):.2f}\" x {2*(sh.P['minor']/2-sh.P['inset']):.2f}\", stays inside the mirror's shadow\n"
     f"3 pads 0.35\" dia, {sh.P['pad_h']:.3f}\" proud · 3 RTV wells 0.50\" x 0.04\"\n"
     f"3x #8-32 tap (screws from the body) · 1/8\" dowel hole + slot · dashed = holder axis ({sh.OFF_MAJOR:.3f}\" off centre)")
draw(axs[1], s_base, "Jig base (1/2\" birch or 6061)",
     f"Mirror pocket {sh.MAJOR+2*sh.P['jig_clear']:.3f}\" x {sh.P['minor']+2*sh.P['jig_clear']:.3f}\", {sh.P['jig_pocket']}\" deep\n"
     "finger notches at the major-axis ends · 2x #8-32 tapped for standoffs")
draw(axs[2], s_bridge, "Jig bridge (1/4\")",
     "2x 1/8\" press-fit pins on the holder-axis pattern\n"
     f"2x #8 clr · on 5/8\" standoffs: {gap:.3f}\" above the carrier")
draw(axs[3], s_vee, "Vee plate (3/16\" O1, harden 58-60 HRC)",
     f"D outline r {sh.J['plate_r']}\", flat at x = {sh.J['plate_flat_x']}\" · centre Ø0.281 · 3 arc slots #8 clr at r {sh.J['clamp_r']}\", ±{sh.J['clock_deg']}°\n"
     f"NOT in the DXF: three radial 90° vees {sh.J['vee_depth']}\" deep, r {sh.J['vee_r'][0]}–{sh.J['vee_r'][1]}\", at {sh.J['push_ang']}°\n"
     "(90° V-bit along each radius before hardening; flanks must be flat)")
axs[3].lines[-1].remove()
fig.suptitle("Self-aligning secondary holder v2 — flat parts", fontsize=13, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0.08, 1, 0.95))
fig.savefig(os.path.join(OUT, "holder_cut_sheet.png"), dpi=150)

# section through the joint (plane z = 0: the vee at 0 deg, the centre bolt and the clamp screw at 180 deg)
SEC = dict(secondary_mirror=("#7fb6d6", "mirror"), carrier=("#8a8f96", "carrier"), body=("#30343a", "body (6061)"),
           vee_plate=("#b5342c", "vee plate (O1)"), balls=("#e08a00", "1/4\" ball"), push_screws=("#2a6fc0", "push screw + knob"),
           plate_screws=("#111111", "plate clamp screw"), centre_bolt=("#2a6fc0", "1/4-20 centre bolt"),
           bolt_stack=("#9a55c0", "spherical washers + 3 disc springs"), hub=("#2f9d62", "spider hub"))
fig2, ax = plt.subplots(figsize=(9, 9.5))
for k, (col, lab) in SEC.items():
    sec = cq.Workplane("XY").add(chk[k].val()).section(0.0)
    first = True
    for e in sec.val().Edges():
        pts = [e.positionAt(i / 24) for i in range(25)]
        ax.plot([q.x / IN for q in pts], [q.y / IN for q in pts], color=col, lw=1.3, label=lab if first else None)
        first = False
yb = sh.ball_y()
ax.annotate(f"gap {sh.J['gap']}\"", (-1.15, sh.J["hub_y0"] - sh.J["gap"] / 2), fontsize=8, ha="right", va="center")
ax.annotate(f"ball plane y {yb:.3f}", (1.45, yb), fontsize=8, va="center")
ax.annotate(f"body top y {sh.P['body_top']}", (1.55, sh.P["body_top"] - 0.08), fontsize=8, va="top")
ax.set_aspect("equal"); ax.grid(True, color="#dde3e8", lw=0.5); ax.set_xlim(-2.0, 2.3); ax.set_ylim(-0.4, 4.2)
ax.set_xlabel("x (in), focuser on −x"); ax.set_ylabel("y above the secondary centre (in)")
ax.legend(fontsize=8, loc="lower left")
ax.set_title("Secondary holder joint — section on the tube axis (vee at 0°)", loc="left", fontsize=11, fontweight="bold")
fig2.tight_layout()
fig2.savefig(os.path.join(OUT, "joint_section.png"), dpi=140)
print("clashes:", rep["clashes_in3"], "| knobs in shadow:", rep["knobs_in_shadow"], rep["knob_r_max_in"], "<=", rep["shadow_r_min_in"])
print("bridge gap over carrier (in):", round(gap, 3))
print(sorted(os.listdir(OUT)))
