"""Bundle the truss-joints viewer: site_joints/index.html + out/truss_joints (truss_joints.py) -> dist_joints/ (GLBs as base64 text)."""
import base64
import json
import pathlib

root = pathlib.Path(__file__).parent
src, out, dist = root / "site_joints/index.html", root / "out/truss_joints", root / "dist_joints"
dist.mkdir(exist_ok=True)
for f in dist.glob("*.glb.txt"):
    f.unlink()
L = json.load(open(out / "lengths.json"))
cut, node = sorted(set(L["carbon_cut_in"].values())), sorted(set(L["pole_node_to_node_in"].values()))
html = src.read_text()
for k, v in dict(__SECTION__=(out / "section.svg").read_text(), __CUT__=" and ".join(f"{c:.2f}" for c in cut), __NODE__=" and ".join(f"{c:.2f}" for c in node),
                 __LF__=f"{L['L_secondary_to_focus']:.1f}", __SHANK__=f"{L['plug_shank_in']:.3f}").items():
    assert k in html, k
    html = html.replace(k, v)
(dist / "index.html").write_text(html)
for f in ("joints_full", "corner", "corner_section", "corner_open", "pair_detail"):
    (dist / f"{f}.glb.txt").write_text(base64.b64encode((out / f"{f}.glb").read_bytes()).decode())
print(sorted(p.name for p in dist.iterdir()))
