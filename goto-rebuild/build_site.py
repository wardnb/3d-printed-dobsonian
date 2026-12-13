import json, shutil, pathlib
root = pathlib.Path(__file__).parent
src = (root / "site" / "index.html").read_text()
params = (root / "out" / "params.json").read_text()
dist = root / "dist"; dist.mkdir(exist_ok=True)
(dist / "index.html").write_text(src.replace("__PARAMS__", json.dumps(json.loads(params))))
import base64, os, sys
# the chosen (wide-pair) truss with its real joints replaces dob_model's simplified one in the viewer
sys.path.insert(0, str(root)); os.chdir(root)
import truss_joints
_a = truss_joints.build_viewer()
import cables, cadquery as cq                      # the tube's trunk cable, its post on the D and the cage USB hub ride with the wide truss
for _k, _s in cables.build(json.loads(params), truss_joints)[1].items():
    _a.add(_s, name=_k, color=cq.Color(0.85, 0.45, 0.10) if _k.startswith("cable_") else cq.Color(0.3, 0.3, 0.32))
_a.save(str(root / "out" / "truss_zigzag.glb"))
for f in ("base.glb", "tube.glb", "truss_pairs.glb", "truss_zigzag.glb", "spider_curved.glb", "spider_wire.glb", "spider_quad.glb"):
    (dist / (f + ".txt")).write_text(base64.b64encode((root / "out" / f).read_bytes()).decode())
print("built", list(p.name for p in dist.iterdir()))
