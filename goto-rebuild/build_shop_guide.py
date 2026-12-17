"""Phone shop guide: build_plan jobs + machining_review routes + shop_steps + DXFs, drawing sheets and printed guides -> dist_shop/ (an artifact).
.venv/bin/python build_shop_guide.py   Exit 1 if a part has no steps, a name is wrong, or a picture is missing."""
import base64
import glob
import html
import json
import os
import re
import shutil
import sys

import ezdxf
from ezdxf import path as ezpath

import build_plan as bp
import machining_review as mr
from shop_steps import S

IN, D = 25.4, "dist_shop"
DRILL = [(0.107, "#36"), (0.110, "7/64"), (0.125, "1/8"), (0.1285, "#30"), (0.136, "#29"), (0.144, "#27"), (0.1495, "#25"), (0.159, "#21"), (0.170, "#18"), (0.177, "#16"), (0.190, "3/16 or #11"), (0.201, "#7"),
         (0.221, "#2"), (0.250, "1/4"), (0.257, "F"), (0.260, "F"), (0.266, "17/64"), (0.272, "I"), (0.281, "9/32"), (0.3125, "5/16"), (0.375, "3/8")]
COL = ["#c2410c", "#1d4ed8", "#15803d", "#a21caf", "#b45309", "#0f766e", "#be123c", "#4338ca", "#4d7c0f", "#0369a1"]


def tool(d):
    n = min(DRILL, key=lambda t: abs(t[0] - d))
    return f"{n[1]} drill" if abs(n[0] - d) < 0.0016 else "bore with the mill"


def svg(f, out):
    doc = ezdxf.readfile(f); m = doc.modelspace()
    body, holes, notes, pts = [], {}, [], []
    for e in m:
        ly, t = e.dxf.layer, e.dxftype()
        if t in ("TEXT", "MTEXT"):
            notes.append(e.dxf.text if t == "TEXT" else e.text); continue
        if t == "CIRCLE" and e.dxf.radius < 25:
            holes.setdefault((ly, round(2 * e.dxf.radius / IN, 3)), []).append((e.dxf.center.x, e.dxf.center.y, e.dxf.radius)); continue
        v = [(q.x, q.y) for q in ezpath.make_path(e).flattening(0.1)]
        pts += v
        body.append((ly, v))
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0, y1 - y0
    turn = h > w * 1.15                                                       # lie it down for a phone
    T = (lambda x, y: (y - y0, x - x0)) if turn else (lambda x, y: (x - x0, y1 - y))
    W, H = (h, w) if turn else (w, h)
    if turn:
        T = lambda x, y: (y - y0, x - x0)
    pad, sw = max(W, H) * 0.03, max(W, H) / 420
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad:.1f} {-pad:.1f} {W + 2 * pad:.1f} {H + 2 * pad:.1f}" width="900" height="{900 * (H + 2 * pad) / (W + 2 * pad):.0f}">',
         f'<rect x="{-pad:.1f}" y="{-pad:.1f}" width="100%" height="100%" fill="#fff"/><g fill="none" stroke="#1b2328" stroke-width="{sw:.2f}" stroke-linejoin="round">']
    for ly, v in body:
        s = " ".join(f"{a:.1f},{b:.1f}" for a, b in (T(*q) for q in v))
        o.append(f'<polyline points="{s}"' + ("" if ly == "0" else ' stroke="#1d4ed8" stroke-dasharray="4 3"') + "/>")
    leg = []
    for i, ((ly, d), cs) in enumerate(sorted(holes.items(), key=lambda k: (k[0][0] != "0", k[0][1]))):
        c = COL[i % len(COL)]
        for x, y, r in cs:
            a, b = T(x, y)
            o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{max(r, sw * 1.5):.2f}" stroke="{c}"' + (f' fill="{c}" fill-opacity=".25"' if ly == "0" else ' stroke-dasharray="3 2"') + "/>")
        k = re.match(r"(TOP|BOTTOM)_(CSK82|CBORE|BLIND)_D[\d.]+(?:_Z([\d.]+))?", ly)
        if k:
            t = {"CSK82": "countersink 82 deg", "CBORE": f"counterbore {k[3]} deep", "BLIND": f"blind hole {k[3]} deep"}[k[2]] + ("" if k[1] == "TOP" else ", from the OTHER face")
        else:
            t = tool(d)
        leg.append([c, len(cs), f"{d:.3f}", t])
    o.append("</g></svg>")
    open(out, "w").write("".join(o))
    keep = [n for n in notes if not re.match(r"\d+ x (TOP|BOTTOM)_\w*CSK82\S*\s*$", n)]
    keep = [re.sub(r"(TOP|BOTTOM)_[A-Z0-9]+_D([\d.]+)(_Z[\d.]+)?", r"\2 in", n) for n in keep]
    qty = re.search(r"_x(\d+)", f)
    return dict(title=re.sub(r"_(x\d+_)?(quarter|eighth|half|three|18mm|12mm|6mm|3-16|6061).*", "", os.path.basename(f)[:-4]).replace("_", " "), file=os.path.relpath(f, "out"), svg=os.path.basename(out),
                size=f"{w / IN:.2f} x {h / IN:.2f} in", holes=leg, notes=keep, qty=int(qty[1]) if qty else 0)


def main():
    bad = []
    names = {q["part"]: q for q in mr.R}
    bad += [f"no steps: {n}" for n in names if n not in S] + [f"steps for an unknown part: {n}" for n in S if n not in names]
    G = json.load(open("out/shop_guides/report.json"))
    if G["faults"]:
        bad.append("shop_guides.py has faults")
    bad += [f"{n}: no guide {g}" for n, v in S.items() for g in v["g"] if g not in G["guides"]]
    used = {g for v in S.values() for g in v["g"]}
    bad += [f"guide on no part: {g}" for g in G["guides"] if g not in used]
    hrs = json.load(open("shop_print_times.json"))
    shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
    sheets = {re.match(r".*sheet(\d+)_", f)[1]: f for f in glob.glob("out/drawings/sheet*.png")}
    for n, f in sheets.items():
        from PIL import Image
        im = Image.open(f).convert("L"); bb = im.point(lambda v: 255 * (v < 250)).getbbox()     # trim the empty page
        Image.open(f).convert("RGB").crop((max(bb[0] - 20, 0), max(bb[1] - 20, 0), bb[2] + 20, bb[3] + 20)).quantize(32).save(f"{D}/sheet{n}.png", optimize=True)
    for g in G["guides"]:
        for x in (g, g + "_print"):
            if os.path.exists(f"out/shop_guides/{x}.png"):
                shutil.copy(f"out/shop_guides/{x}.png", D)
    allf = [f for f in glob.glob("out/*/*.dxf") if "joint_machining" not in f]
    jobs = []
    job_of = {}
    for x in bp.J:
        ps = []
        for n in x["parts"]:
            q, v = names[n], S.get(n, dict(s=[], g=[], d=[], hold=""))
            fs = sorted({f for pre in q["files"] for f in allf if os.path.relpath(f, "out").startswith(pre)})
            dx = [svg(f, f"{D}/{os.path.basename(f)[:-4]}.svg") for f in fs]
            bad += [f"{n}: no sheet {s}" for s in v["d"] if s not in sheets]
            sid = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")[:60]
            for g in v["g"]:
                job_of.setdefault(g, []).append(n)
            ps.append(dict(id=sid, name=n, qty=q["qty"], stock=q["stock"].replace(": NOT BOUGHT", " (still to buy)"), mach=q["mach"], held=q["held"], watch=q["watch"], steps=[s.replace("{wedge_h}", f'{G["guides"]["wedge_secondary_body"]["face_height"]:.2f}') for s in v["s"]],
                           guides=v["g"], sheets=v["d"], hold=v["hold"], dxf=dx))
        jobs.append(dict(id=x["id"], title=re.sub(r"^(MEASURE|CONFIRM)", lambda m: m[0].capitalize(), x["title"]), needs=x["needs"], cure=x["cure"], how=x["how"], check=x["check"], parts=ps, sheets={"X1": ["15"], "X2": ["16"]}.get(x["id"], [])))
    ids = [q["id"] for j in jobs for q in j["parts"]]
    bad += ["two parts share an id"] if len(set(ids)) != len(ids) else []
    if bad:
        print("\n".join(bad)); print("FAULTS"); sys.exit(1)
    gd = [dict(id=k, use=v["use"], wait=v["wait"], size=v["size_mm"], hours=hrs[k][0], grams=hrs[k][1], bolts=v.get("bolts", ""), stop=v.get("stop_collar", ""), vise=v.get("vise_width", ""), flip=os.path.exists(f"{D}/{k}_print.png")) for k, v in G["guides"].items()]
    data = json.dumps(dict(jobs=jobs, guides=gd), separators=(",", ":")).replace("<", "\\u003c")
    open(f"{D}/data.json", "w").write(data)
    open(f"{D}/index.html", "w").write(open("site_shop/template.html").read())
    pics = {}                                                              # one file for all pictures, so an update is three files
    for x in sorted(os.listdir(D)):
        if x.endswith((".svg", ".png")):
            b = open(f"{D}/{x}", "rb").read()
            pics[x] = f"data:image/{'svg+xml' if x.endswith('svg') else 'png'};base64," + base64.b64encode(b).decode()
            os.remove(f"{D}/{x}")
    json.dump(pics, open(f"{D}/pics.json", "w"))
    n = len(os.listdir(D)); kb = sum(os.path.getsize(f"{D}/{f}") for f in os.listdir(D)) // 1024
    print(f"{len(jobs)} jobs, {len(ids)} part cards, {sum(len(q['steps']) for j in jobs for q in j['parts'])} steps, {n} files, {kb} kB"); print("OK")


if __name__ == "__main__":
    main()
