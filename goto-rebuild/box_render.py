"""Pictures of the mirror box from the scope STEP and case.step -> out/mirror_box/*.png (vtk, offscreen). Run after dob_model.py, mirror_box.py"""
import json, re
import cadquery as cq, vtk
import motion_sweep as ms
IN = 25.4
P = json.load(open("out/params.json")); za = P["rocker"]["z_alt"]
bk = lambda s: s.translate(cq.Vector(0, 0, -za * IN)).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -45)
items = ms.load(ms.STEP)
tube = [(n, bk(s)) for n, t, s in items if t]
case = [(n, s) for n, _, s in ms.load("out/mirror_box/case.step")]
COL = [(r"lid", (.55, .31, .18)), (r"foam|feet", (.2, .2, .22)), (r"mirror_cage|case|alt_bearing|rocker_|ground", (.45, .24, .13)), (r"fork|finder_adjuster", (.78, .58, .22)), (r"primary|secondary_mirror", (.62, .8, .9)),
       (r"lever|poles|finder_way|knob|belt", (.08, .08, .09)), (r"cable", (.85, .45, .1)), (r".", (.8, .81, .83))]
def actor(s, n):
    vs, ts = s.tessellate(0.15, 0.25)
    pd, pt, ca = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
    for q in vs: pt.InsertNextPoint(q.x, q.y, q.z)
    for t in ts:
        ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in t]
    pd.SetPoints(pt); pd.SetPolys(ca)
    nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(25); nf.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(m); p = a.GetProperty(); p.SetColor(*next(c for r, c in COL if re.search(r, n))); p.SetSpecular(.25); p.SetSpecularPower(20); p.SetAmbient(.25)
    return a
def shot(fn, its, eye, look, ang, up=(0, 1, 0), size=(1300, 1000)):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1)
    for n, s in its: r.AddActor(actor(s, n))
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(r)
    c = r.GetActiveCamera(); c.SetFocalPoint(*[q * IN for q in look]); c.SetPosition(*[q * IN for q in eye]); c.SetViewUp(*up); c.SetViewAngle(ang)
    r.ResetCameraClippingRange(); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    o = vtk.vtkPNGWriter(); o.SetFileName("out/mirror_box/" + fn); o.SetInputConnection(f.GetOutputPort()); o.Write()
pick = lambda rx, src=tube: [(n, s) for n, s in src if re.match(rx, n)]
BOX, DS = r"mirror_cage|corner_|cell_|primary", r"|alt_bearing|d_strut|track_"
if __name__ == "__main__":
    shot("sky_side.png", pick(BOX + DS + "|truss_poles|pole_plugs"), (38, 26, 52), (0, -6, 0), 30)
    shot("belly_side.png", pick(BOX + "|d_strut|boxfinder|box_usb|cable_f|truss_poles|pole_plugs"), (-34, 14, -48), (0, -9, 0), 32)
    shot("underneath.png", pick(BOX + "|boxfinder|box_usb"), (-18, -55, -30), (0, -12, 0), 28)
    half = cq.Workplane("XY").box(60 * IN, 60 * IN, 60 * IN).translate((-30.02 * IN, 0, 0)).val()
    cut = [(n, q) for n, s in pick(BOX + "|boxfinder") + case for q in s.intersect(half).Solids()]
    shot("section.png", cut, (60, -4, 4), (0, -9, 0), 25)
    shot("whole.png", [(n, s) for n, _, s in items if not n.startswith("cable")], (95, 85, 62), (0, 5, 34), 36, up=(0, 0, 1), size=(1100, 1200))
