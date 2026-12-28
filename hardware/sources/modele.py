"""Poignet SO-101. Repère mécanique M, mm. +Z passif, -Y vers la scène."""
from inspecter import ref, bbox, cq, np
from pathlib import Path
import math,json,itertools
P=json.loads(Path('parametres.json').read_text())
d=7/2**.5
S=(-1,1)
grid=list(itertools.product(S,S))
C=P['distance_dos']; F=C-P['entretoise']; H=F-P['cadre_ep']
u,v=np.array(P['entraxe'])/2
X,Z,T=P['carte'];sg=P['sens_sortie_X'];gt=P['guide_X'];cz=P['prise_z']
assert sg in S
J5=(-20.2,23.4,-.1)
def block(x1,x2,y1,y2,z1,z2,r=0,axis='Y'):
    w=cq.Workplane().box(x2-x1,y2-y1,z2-z1).translate(((x1+x2)/2,(y1+y2)/2,(z1+z2)/2))
    if r:w=w.edges('|'+axis).fillet(r)
    return w.val()
def cyl(r,a,b):
    v=cq.Vector(*b).sub(cq.Vector(*a))
    return cq.Solid.makeCylinder(float(r),v.Length,cq.Vector(*a),v.normalized())
def zc(x,y,z1,z2,r):return cyl(r,(x,y,z1),(x,y,z2))
def yc(x,z,y1,y2,r):return cyl(r,(x,y1,z),(x,y2,z))
def poly(points,z1,z2,r=0):
    w=cq.Workplane('XY').polyline(points).close().extrude(z2-z1).translate((0,0,z1))
    if r:w=w.edges('|Z').fillet(r)
    return w.val()
def solid(s):
    s=s.clean()
    assert len(s.Solids())==1 and s.isValid(), ('solides',len(s.Solids()),s.isValid())
    return s.Solids()[0]
def adapter():
    # Portée, détrompeur, rainures et lamages J5 réellement découpés dans le STEP
    s=ref('Wrist_Roll_F').rotate((0,0,0),(1,0,0),90).translate((-20.2,24.349706,.118214))
    s=s.intersect(block(-33.2,-7.2,15.2,26,-13.1,12.9,2))
    b=12.4+P['jeu_fond']
    a=block(-36.5,-7.2,b,17.9,-21.4,21.4,3.8)
    # retrancher dans l'embase uniquement les évidements d'origine J5
    a=a.cut(block(-33.2,-7.2,15.2,26,-13.1,12.9,2))
    a=a.fuse(s)
    a=a.cut(block(-40,0,17.92,27,-30,30).cut(yc(-20.2,-.1,16,28,12.35)))
    for i in S:
        x,seat=(-29,16.1) if i<0 else (-32.8,15.7)
        seat+=P['jeu_flanc']
        rail=block(-36.5,-24.6,-13.65,17.1,seat,21.4,2.4,'Z')
        rail=rail.cut(block(-30.25,-23,-9.45,9.45,14,18.25) if i>0 else block(-38,-23,-7.45,7.45,14,18.25))
        if i<0:rail=rail.mirror('XY')
        a=a.fuse(rail)
        for j in S:
            a=a.cut(zc(x,j*10.25,i*14,i*24,P['passage_M2']/2)).cut(zc(x,j*10.25,i*(seat+2.2),i*24,P['lamage_M2']/2))
    for i,j in grid:a=a.cut(yc(-20.2+i*d,-.1+j*d,11,16,3.05))
    a=a.cut(yc(-20.2,-.1,11,26,3.0))
    return solid(a)
def holder():
    # cadre ouvert, deux traverses et deux flancs profilés
    r=block(-u-3.1,u+3.1,-F,-H,-27.5,27.5,3)
    r=r.cut(block(-u+3.1,u-3.1,-F-2,-H+2,-30,30))
    for j in S:
        t=block(-u-3.1,u+3.1,-F,-H,v-3.1,v+3.1)
        if j==-1:t=t.mirror('XY')
        r=r.fuse(t)
    for i in S:
        seat=18.9 if i==-1 else 17.5
        ear=zc(0,0,seat,24,10.55)
        # décrochement pour libérer boîtier et vis du servo
        link=poly([(-4.3,-5),(7,-5),(8,-11),(6,-14),(0,-14),(-4.3,-8.7)],20.25,24,1)
        beam=poly([(-u-3.1,-F+1.5),(u+3.1,-F+1.5),(u+3.1,-F+10),(10,-16),(9,-5),(5,1),(-5,1),(-5,-7),(0,-12),(-1,-22),(-u-3.1,-F+11)],22.6,27.5,1.65)
        ear=ear.fuse(link,beam)
        for j,k in grid:
            ear=ear.cut(zc(d*j,d*k,16,31,P['passage_M3']/2)).cut(zc(d*j,d*k,seat+3.5,31,P['lamage_M3']/2))
        ear=ear.cut(zc(0,0,16,31,3.2))
        if i>0:
            ear=ear.cut(block(-3.2,3.2,0,12,17,18.5))
            # Fenêtre pour la prise du bus même quand le bras revient sur le servo
            ear=ear.cut(block(-17,1.9,-22.3,-9.2,16,30,1.6,'Z'))
        if i<0:ear=ear.mirror('XY')
        r=r.fuse(ear,block(-u,u,-F,-H,22.6,27.5) if i==1 else block(-u,u,-F,-H,-27.5,-22.6))
    for i,j in grid:r=r.cut(yc(i*u,j*v,-F-1,-H+3,P['passage_M2']/2))
    # selles pour collier fin, sortie latérale
    ay=-C+P['cable_decalage']+P['cable_D']/2
    notch=block(0,40,-F-2,-H+2,cz-6,cz+6)
    r=r.cut(notch if sg>0 else notch.mirror('YZ'))
    tab=block(u+1,gt+4,-F,ay+4,cz-10,cz+10,1.8)
    tab=tab.cut(block(10,gt+6,-F-1,ay,cz-6,cz+6))
    tab=tab.cut(block(10,P['prise_bord']+.8,-F-1,ay+6,cz-6,cz+6))
    for j in S:tab=tab.cut(block(gt-1.8,gt+1.8,ay-1,ay+5,cz+4.4*j-1.1,cz+4.4*j+1.1,.7))
    if sg<0:tab=tab.mirror('YZ')
    # nervures triangulaires à l'intérieur des deux angles d'encastrement
    for j in S:
        for i in S:
            web=cq.Workplane('YZ',origin=(i*u-2.85,0,0)).polyline([(-H-.5,17.1),(-H-.5,23),(-H+5.4,23)]).close().extrude(5.7).val()
            r=r.fuse(web if j>0 else web.mirror('XY'))
    return solid(r.fuse(tab))
def savepart(n,s):
    print(n,bbox(s),s.Volume(),flush=True)
    s.exportStep(n+'.step')
    s.exportStl('tmp/'+n+'.stl',.016,.098,relative=False)
    # impression sur face carte (B) ou face de chant X minimale (A)
    angle=-90 if n.startswith('Wrist') else 90
    p=s.rotate((0,0,0),(0,1,0) if n.startswith('Wrist') else (1,0,0),angle)
    t=-p.BoundingBox().zmin
    p.translate((0,0,t)).exportStl(n+'.stl',.016,.098,relative=False)
    return angle,t
if __name__=='__main__':
    Path('tmp').mkdir(exist_ok=True)
    for n,func in [('Wrist_Adapter',adapter),('Camera_Holder',holder)]:savepart(n,func())
