"""Intersections volumiques au neutre, dans le STEP rouvert."""
import cadquery as cq
import json
from pathlib import Path
import numpy as np
from itertools import combinations
from tests import write,info,readmesh,box
def check():
    # L'export non fusionné conserve ici l'ordre d'ajout. Vérifier les boîtes.
    shapes=cq.importers.importStep('Assembly.step').solids().vals()
    assert len(shapes)==len(info)
    bb=[]
    for n,s in zip(info,shapes):
        b=s.BoundingBox()
        p=np.array([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]])
        assert np.max(abs(p-box(readmesh('tmp/'+n+'.stl'))))<.07,n
        bb.append(p)
    results=[];names=list(info)
    for i,j in combinations(range(len(shapes)),2):
        vs=0.
        if (np.minimum(bb[i][1],bb[j][1])-np.maximum(bb[i][0],bb[j][0])>1.e-5).all():
            common=shapes[i].intersect(shapes[j])
            vs=sum(abs(z.Volume()) for z in common.Solids())
            if vs>.0001:print(names[i],names[j],vs,flush=True)
        results.append([names[i],names[j],round(vs,7)])
    write('interferences','element_1 element_2 volume_commun_mm3',results)
if __name__=='__main__':check()
