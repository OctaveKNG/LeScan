"""Extraction des arêtes vues des STEP, dans le repère mécanique."""
from cadquery.occ_impl.exporters.svg import HLRBRep_Algo,gp_Ax2,gp_Pnt,gp_Dir,HLRAlgo_Projector,HLRBRep_HLRToShape,BRepLib
import cadquery as cq
import json
from pathlib import Path
import numpy as np
def project(s,n,x):
    alg=HLRBRep_Algo()
    alg.Add(s.wrapped)
    alg.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*n),gp_Dir(*x))))
    alg.Update();alg.Hide()
    out=HLRBRep_HLRToShape(alg)
    lines=[]
    for group in [out.VCompound(),out.Rg1LineVCompound(),out.OutLineVCompound()]:
        if group.IsNull():continue
        BRepLib.BuildCurves3d_s(group,1e-6)
        for e in cq.Shape.cast(group).Edges():
            if e.Length()<.0001:continue
            cnt=2 if e.geomType()=='LINE' else min(151,max(7,int(6*e.Length())))
            p=np.array([p.toTuple()[:2] for p in e.positions(np.linspace(0,1,cnt).tolist())])
            lines.append(p.round(4).tolist())
    return lines
if __name__=='__main__':
    data={}
    for k,name in zip('AB',['Wrist_Adapter','Camera_Holder']):
        s=cq.importers.importStep(name+'.step').solids().vals()[0]
        for tag,n,x in [('front',(0,-1,0),(1,0,0)),('passif',(0,0,1),(1,0,0)),('cote',(1,0,0),(0,1,0)),('arriere',(0,1,0),(-1,0,0))]:
            data[k+tag]=project(s,n,x)
            print(k+tag,len(data[k+tag]))
    Path('tmp/projections.json').write_text(json.dumps(data))
