"""Pictures of the new-box concept -> out/box_concept/*.png (vtk, offscreen)"""
import json, math
import cadquery as cq, vtk
from vtk.util.numpy_support import vtk_to_numpy
import box_concept as C, motion_sweep as ms
IN = 25.4
P = json.load(open("out/params.json")); za = P["rocker"]["z_alt"]
bk = lambda s: s.translate(cq.Vector(0, 0, -za * IN)).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -45)
tube = {}
for n, t, s in ms.load(ms.STEP):
    if t: tube.setdefault(n, []).append(bk(s))
parts, cov = C.build(), C.lids()
WAL, ALU, BLK, BRS, GLS, STL = (.45, .24, .13), (.80, .81, .83), (.08, .08, .09), (.78, .58, .22), (.62, .80, .90), (.6, .62, .66)
def actor(s, col, op=1.0):
    vs, ts = s.tessellate(0.15, 0.25)
    pd, pt, ca = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
    for q in vs: pt.InsertNextPoint(q.x, q.y, q.z)
    for t in ts:
        ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in t]
    pd.SetPoints(pt); pd.SetPolys(ca)
    nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(25); nf.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(m); p = a.GetProperty(); p.SetColor(*col); p.SetOpacity(op); p.SetSpecular(.25); p.SetSpecularPower(20); p.SetAmbient(.25)
    return a
def shot(fn, items, eye, look, zoom, size=(1300, 1000)):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1)
    for s, c, o in items:
        for x in (s.vals() if hasattr(s, "vals") else s if isinstance(s, list) else [s]): r.AddActor(actor(x, c, o))
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(r)
    cam = r.GetActiveCamera(); cam.SetFocalPoint(*[q * IN for q in look]); cam.SetPosition(*[q * IN for q in eye]); cam.SetViewUp(0, 1, 0); cam.SetViewAngle(zoom)
    r.ResetCameraClippingRange(); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    o = vtk.vtkPNGWriter(); o.SetFileName("out/box_concept/" + fn); o.SetInputConnection(f.GetOutputPort()); o.Write()
def col(k): return STL if k.endswith("stud") else BLK if k.endswith("lever") else BRS if k.endswith("fork") else ALU if "corner" in k else WAL
new = [(s, col(k), 1) for k, s in parts.items()]
cell = [(q, GLS if n == "primary_mirror" else ALU, 1) for n, q in tube.items() if n.startswith(("cell_", "primary"))]
Ds = [(tube[n], WAL, 1) for n in tube if n.startswith("alt_bearing") or n.startswith("d_strut")] + [(tube[n], ALU, 1) for n in ("track_drive", "track_plain") if n in tube]
import truss_joints as T
poles = []                                                            # tubes from the new plugs' shoulders up
for t in T.TOPS:
    for sd in (-1, 1):
        A, B = T.node_points(t, sd); d = cq.Vector(*[a - b for a, b in zip(A, B)]).normalized()
        poles.append((C.cyl(T.POLE_OD / 2 + .004, 33.5, T.along(B, d, C.SH_END), d), BLK, 1))
if __name__ == "__main__":
    shot("in_use.png", new + cell + Ds + poles, (38, 26, 52), (0, -6, 0), 30)
    nop = [(s, c, o) for (k, s), (_, c, o) in zip(parts.items(), new) if not any(q in k for q in ("plug", "fork", "lever"))]
    shot("transport.png", nop + Ds + [(cov["lid"], (.55, .31, .18), 1), (cov["bottom_cover"], WAL, 1)], (40, 24, 50), (0, -8, 0), 30)
    keep = cq.Workplane("XY").box(60 * IN, 60 * IN, 60 * IN).translate(C.v(-30.0 + 0.01, 0, 0))
    cut = [(s.intersect(keep), c, o) for s, c, o in new if not isinstance(s, list)]
    cc = [([x for y in q for x in cq.Workplane("XY").newObject([y]).intersect(keep).vals()], c, o) for q, c, o in cell]
    lid = [(cov[k].intersect(keep), dict(lid=(.55, .31, .18), lid_foam_ring=(.35, .35, .38), bottom_cover=WAL)[k], 1) for k in cov]
    shot("section_closed.png", [x for x in cut] + cc + lid, (60, -2, 6), (0, -9, 0), 24)
    c90 = [(s, col(k), 1) for k, s in parts.items() if k.startswith("corner_90") or k in ("top_ring", "wall_front")]
    shot("corner_clamp.png", c90 + poles, (7, 7, 24), (0, -1.0, 10), 24)
    rel = [(s, col("corner_" + k), 1) for k, s in C.corner(90, released=True).items() if "plug" not in k] + [(parts["top_ring"], WAL, 1), (parts["wall_front"], WAL, 1)]
    shot("corner_released.png", rel, (7, 7, 24), (0, -1.0, 10), 24)
