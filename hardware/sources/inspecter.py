import cadquery as cq
from pathlib import Path
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
def ref(name):
    parts=cq.importers.importStep(str(next(Path('references').rglob(name+'*.step')))).solids().vals()
    assert len(parts)==1 and parts[0].isValid()
    return parts[0]
def vec(v):return np.array([v.X(),v.Y(),v.Z()]).round(4)
def bbox(s):
    b=s.BoundingBox()
    return np.array([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]]).round(4)
def details(s,area=10):
    print(bbox(s),s.Volume())
    for f in sorted(s.Faces(),key=lambda f:-f.Area()):
        if f.Area()<area:continue
        if f.geomType()=='CYLINDER':
            g=BRepAdaptor_Surface(f.wrapped).Cylinder()
            print('%6.1f C %6.3f'%(f.Area(),g.Radius()),vec(g.Axis().Direction()),vec(g.Location()),bbox(f).flatten())
        elif f.geomType()=='PLANE':print('%6.1f P'%f.Area(),np.round(f.normalAt().toTuple(),3),bbox(f).flatten())
if __name__=='__main__':
    for name in ['Wrist_Roll_F','Moving','SO-ARM','Wrist_Roll_P']:
        print(name)
        details(ref(name),14)
