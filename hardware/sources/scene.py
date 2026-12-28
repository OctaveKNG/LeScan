"""Représentations volumiques de montage. Les boîtiers sont simplifiés.
Les validations emploient en plus les STL originaux."""
from modele import *
import re
def hexprism(flat,z,h):
    return cq.Workplane(origin=(0,0,z)).polygon(6,float(flat*2/math.sqrt(3))).extrude(h).val()
def screw(major,length,head,height):
    s=zc(0,0,-length,0,major/2).fuse(zc(0,0,0,height,head/2))
    s=cq.Workplane(obj=s).edges('>Z').fillet(.23).val()
    return s.cut(hexprism(2 if major==3 else 1.5,height*.55,height))
def orient(s,axis,point):
    ang={'+y':-90,'-y':90,'+z':0,'-z':180}[axis]
    return s.rotate((0,0,0),(1,0,0),ang).translate(point)
def cable():
    r=P['boucle_R']; y=P['cable_decalage']-C
    x=gt+4.8
    # Boucle libre montante en quatre quarts de cercle, extrémité sur l'axe J6
    pt=np.array([P['prise_bord'],y,cz],float)
    edges=[]
    def line(q):
        nonlocal pt
        edges.append(cq.Edge.makeLine(cq.Vector(*pt),cq.Vector(*q)));pt=np.array(q)
    def bend(a,b):
        nonlocal pt
        a=np.array(a)*r;b=np.array(b)*r
        q=pt+a+b;through=pt+b+(a-b)/np.sqrt(2)
        edges.append(cq.Edge.makeThreePointArc(*[cq.Vector(*p) for p in (pt,through,q)]));pt=q
    line((x,y,cz));bend((1,0,0),(0,0,1))
    line((x+r,y,cz+r+15));bend((0,0,1),(-1,0,0))
    line((r,y,pt[2]));bend((-1,0,0),(0,1,0))
    line((0,-r,pt[2]));bend((0,1,0),(0,0,1))
    line((0,0,pt[2]+14))
    w=cq.Wire.assembleEdges(edges)
    path=cq.Workplane('YZ',origin=(P['prise_bord'],y,cz)).circle(P['cable_D']/2).sweep(w).val()
    Path('controles/longueur_usb.txt').write_text(f'{w.Length():.3f} mm, de la prise au point {tuple(pt.tolist())}')
    return path if sg>0 else path.mirror('YZ')
def scene(a,b):
    items={}
    def add(name,s,color,group,explode=(0,0,0)):
        assert s.isValid(),name
        items[name]=(s,color,group,explode)
    metal='a8b4c2';black='252c36';dark='414c5b';gold='dd9c47'
    add('A_Wrist_Adapter',a,'11788a','A')
    add('B_Camera_Holder',b,'f29b36','B',(0,-42,0))
    pitch=ref('Wrist_Roll_P').rotate((0,0,0),(0,1,0),90).rotate((0,0,0),(0,0,1),90)
    # P (x,y,z) -> (-y,z,-x)
    add('J4_Berceau_STEP',pitch.translate((-20.2,56.5,-.1)),'9daebb','pitch',(0,44,0))
    def body():
        s=block(-35.2,10.2,-12.4,12.4,-14.6,14,2,'Z')
        s=s.fuse(block(-34.8,5,-12.35,12.35,-16.1,-14.5,2,'Z'),block(-34.9,5,-12.35,12.35,13.95,15.7,2,'Z'))
        s=s.fuse(block(-29.9,-16.55,-9.2,9.2,15.65,17.5,1,'Z'),block(-34.5,-9,-7,7,-17.2,-16,1,'Z'))
        s=s.cut(zc(0,0,-19,-14.65,10.4),zc(0,0,14.25,18,10.4))
        for i,j in grid:
            x,z=(-29,-16.1) if i<0 else (-32.8,15.7)
            s=s.cut(zc(x,j*10.25,z+i,z-5*i,1))
        return s.cut(block(-16.54,-11.2,-9.9,9.9,14.2,18),zc(0,0,-18,-11,1.5))
    m=body()
    add('J6_STS3215_gabarit',m,black,'case',(40,0,0))
    # Position de la coque de J5, centre + axe suivant le modèle fourni
    # M6 local (x,y,z) -> (-y,z,x) à J5 avec le décalage d'origine du boîtier.
    def j5body(s):
        return s.rotate((0,0,0),(1,0,0),-90).rotate((0,0,0),(0,1,0),-90).translate((-20.2,42.3,-.1))
    add('J5_STS3215_gabarit',j5body(m).cut(pitch.translate((-20.2,56.5,-.1))),black,'case5',(0,44,0))
    def horn(side):
        z=17.5 if side>0 else 18.9
        s=zc(0,0,z-2.5,z,10).cut(zc(0,0,z-4,z+1,1.55))
        for i,j in grid:s=s.cut(zc(i*d,j*d,z-4,z+1,1.5))
        return s if side==1 else s.mirror('XY')
    h=horn(-1)
    add('J5_Palonnier',j5body(h),dark,'horn5',(0,20,0))
    add('J6_Palonnier_actif',h,dark,'horn',(16,0,-24))
    add('J6_Palonnier_passif',horn(1),dark,'horn',(16,0,24))
    s3=screw(3,6,5.4,1.65);s2=screw(2,6,3.8,1.6)
    add('J6_M3_centre',orient(s3,'-z',(0,0,-18.9)),metal,'horn',(16,0,-35))
    add('J5_M3_centre',orient(s3,'-y',J5),metal,'horn5',(0,15,0))
    for k,(i,j) in enumerate(grid,1):
        for side in S:
            zz=21 if side>0 else -22.4
            add(f'J6_M3_{"P" if side>0 else "A"}{k}',orient(s3,'+z' if side>0 else '-z',(i*d,j*d,zz)),metal,'bolt',(0,-42,side*20))
        add(f'J5_M3_{k}',orient(s3,'-y',(-20.2+i*d,20.4,-.1+j*d)),metal,'bolt5',(0,-9,0))
        xx,zz=(-29,-16.1) if i<0 else (-32.8,15.7)
        add(f'J6_M2_{k}',orient(s2,'+z' if i>0 else '-z',(xx,j*10.25,zz+i*(2.2+P['jeu_flanc']))),metal,'casebolt',(0,0,18*i))
    add('J6_Prise_bus_hyp',block(-16.5,-11.6,.9,9.5,14.2,23), 'efe9da','bus',(40,0,7))
    add('J6_Depart_bus_hyp',block(-15.9,-12.2,3,7.4,23,32), '904d41','bus',(40,0,7))
    pcb=block(-X/2,X/2,-C-T,-C,-Z/2,Z/2,.8)
    for k,(i,j) in enumerate(grid,1):
        x,z=i*u,j*v
        pcb=pcb.cut(yc(x,z,-C-T-1,1-C,P['trou_carte']/2))
        add('PCB_Entretoise_'+str(k),yc(x,z,-C,-F,2.25).cut(yc(x,z,-C-1,-F+1,1.15)), 'e0deda','boardfix',(0,-58,0))
        nut=hexprism(P['ecrou_plats'],0,1.6).cut(zc(0,0,-1,2.6,1))
        add('PCB_Ecrou_'+str(k),orient(nut,'+y',(x,-H,z)),metal,'boardfix',(0,-31,0))
        add('PCB_M2_'+str(k),orient(screw(2,P['vis_carte'],3.8,1.6),'-y',(x,-C-T,z)),metal,'boardfix',(0,-97,0))
    add('Camera_PCB',pcb,'236957','board',(0,-73,0))
    bw,bh,bz=P['composants_XHZ']
    add('Camera_Composants',block(-bw/2,bw/2,-C,-C+bh,-bz/2,bz/2,1.1),dark,'elect',(0,-73,0))
    px,py,pz=P['prise_XHZ'];edge=P['prise_bord']
    plug=block(edge-px,edge,-C,-C+py,cz-pz/2,cz+pz/2,.5,'X')
    add('Camera_Prise_USB',plug if sg>0 else plug.mirror('YZ'),'f0e2c3','plug',(0,-73,0))
    add('USB_Boucle_ideale',cable(),'343941','usb',(0,-73,0))
    # Collier souple, section 2,5 x 0,9. Représentation avant mise en tension.
    ym=-C+P['cable_decalage'];ay=ym+P['cable_D']/2
    low=ym-P['cable_D']/2;high=ay+4
    strap=block(gt-1.25,gt+1.25,low-.9,high+.9,cz-4.85,cz+4.85,1.4,'X')
    strap=strap.cut(block(gt-2,gt+2,low,high,cz-3.95,cz+3.95,.5,'X'))
    lock=block(gt-2.1,gt+2.1,high,high+3.6,cz-2.2,cz+2.2,.35,'Y')
    strap=solid(strap.fuse(lock))
    add('USB_Collier_gabarit',strap if sg>0 else strap.mirror('YZ'),'36424f','lien',(0,-42,0))
    x,z=P['objectif_xz'];D,L=P['objectif_DH'];l=-C-T
    opt=yc(x,z,l-4,l,D/2).fuse(yc(x,z,l-L,l-3,D*.42))
    for y in (l-L+1,l-L+3.1,l-5.4):opt=opt.fuse(yc(x,z,y,y+1,D*.465))
    opt=opt.cut(yc(x,z,l-L-1,l-L+.65,D*.31))
    add('Camera_Objectif',opt,black,'optic',(0,-83,0))
    add('Camera_Lentille',yc(x,z,l-L+.15,l-L+.65,D*.30),'2c7499','optic',(0,-83,0))
    return items
if __name__=='__main__':
    Path('tmp').mkdir(exist_ok=True)
    a=adapter();b=holder()
    printinfo={n:savepart(n,s) for n,s in [('Wrist_Adapter',a),('Camera_Holder',b)]}
    items=scene(a,b)
    ass=cq.Assembly(name='SO101_Vision_Wrist_V1')
    index={}
    for n,(s,col,g,e) in items.items():
        ass.add(s,name=n,color=cq.Color(*[int(col[k:k+2],16)/255 for k in (0,2,4)]))
        s.exportStl('tmp/'+n+'.stl',.02,.12,relative=False)
        index[n]=[col,g,e]
    Path('tmp/scene.json').write_text(json.dumps(index,indent=2))
    Path('controles/orientations.json').write_text(json.dumps(printinfo))
    ass.export('Assembly.step')
    print(len(index),'composants')
