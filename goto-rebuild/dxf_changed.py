"""Which modified DXFs really changed? Compares geometry (rounded to 0.01 mm) with HEAD; CadQuery output is not byte-stable.
Run after any export script; `git checkout` only the files it calls "same"."""
import ezdxf,subprocess,io,sys
root=subprocess.check_output(["git","rev-parse","--show-toplevel"],text=True).strip()
fs=[l for l in subprocess.check_output(["git","-C",root,"diff","--name-only"],text=True).split("\n") if l.endswith(".dxf")]
def sig(t):
    d=ezdxf.read(io.StringIO(t)); s=[]
    r=lambda v:round(v,2)+0.0
    for e in d.modelspace():
        k=e.dxftype()
        if k=="TEXT": s.append((k,e.dxf.text))
        elif k=="LWPOLYLINE": s.append((k,e.dxf.layer,tuple((r(p[0]),r(p[1])) for p in e.get_points())))
        elif k=="CIRCLE" and e.dxf.layer!="0": s.append((k,e.dxf.layer,r(e.dxf.center.x),r(e.dxf.center.y),r(e.dxf.radius)))
        elif k=="CIRCLE": s.append((k,r(e.dxf.center.x),r(e.dxf.center.y),r(e.dxf.radius)))
        elif k=="LINE": s.append((k,)+tuple(sorted([(r(e.dxf.start.x),r(e.dxf.start.y)),(r(e.dxf.end.x),r(e.dxf.end.y))])))
        elif k=="ARC": s.append((k,r(e.dxf.center.x),r(e.dxf.center.y),r(e.dxf.radius),r(e.dxf.start_angle),r(e.dxf.end_angle)))
        elif k=="SPLINE": s.append((k,tuple((r(p[0]),r(p[1])) for p in e.control_points)))
        else: s.append((k,str(sorted(e.dxfattribs().items(),key=str))))
    return sorted(s,key=str)
for f in fs:
    a=sig(subprocess.check_output(["git","-C",root,"show","HEAD:"+f],text=True)); b=sig(open(root+"/"+f).read())
    if a==b: print("same   ",f)
    else:
        print("CHANGED",f); 
        print("   old only",[x for x in a if x not in b][:6]); print("   new only",[x for x in b if x not in a][:6])
