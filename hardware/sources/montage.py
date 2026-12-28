from tests import *
from modele import *
from concurrent.futures import ThreadPoolExecutor
def tri(s):
    v,t=s.tessellate(.015,.12)
    return np.array([p.toTuple() for p in v])[np.array(t)]
def check_access():
    rows=[]
    def test(name,tool,against):
        b=Tree(against)
        distance=Tree(tri(tool)).distance(b,10)
        rows.append([name,round(distance,4),'réussi' if distance>0.015 else 'échec'])
    a=group('A');b=group('B')
    for k,(i,j) in enumerate(grid,1):
        # Cylindre couvrant le passage de tête et tige de l'outil
        test('J5_M3_'+str(k),yc(-20.2+i*d,-.1+j*d,-38,20.36,2.7),a)
        xx,zz=(-29,-16.1) if i<0 else (-32.8,15.7)
        test('J6_M2_'+str(k),zc(xx,j*10.25,zz+i*(2.25+P['jeu_flanc']),i*64,1.9),np.concatenate([a,group('pitch case5')]))
        for side in S:
            zz=21 if side>0 else -22.4
            test('J6_M3_'+str(side)+'_'+str(k),zc(i*d,j*d,zz+.05*side,side*76,2.7),np.concatenate([b,group('A bus')]))
        test('PCB_M2_'+str(k),yc(i*u,j*v,-100,-C-T-.05,2),group('optic B'))
        test('PCB_douille_'+str(k),yc(i*u,j*v,-H+.05,-H+16,3),np.concatenate([b,group('plug elect')]))
    test('J6_centre',zc(0,0,-19,-65,2.7),b)
    test('J5_centre',yc(-20.2,-.1,-38,23.2,2.7),a)
    test('B_fiche_USB',block(9,18,-C,-C+8,-4.5,4.5),b) if sg==1 and P['prise_XHZ']==[9,8,9] else None
    write('outils','operation jeu_mm statut',rows)
    print('outils',rows,flush=True)
def insert():
    A=Tree(group('A pitch case5 bolt5'))
    servo_case=case()
    B=Tree(group('B board plug boardfix elect optic'))
    # Les disques tangents sont séparés de la glissière d'essai de 0,02 mm.
    # Le téton passif reste au rayon et à la cote nominaux.
    F=np.concatenate([group('A casebolt bolt5 bus'),servo_case,
        tri(zc(0,0,15.4,17.48,10)),tri(zc(0,0,-18.88,-16.4,10)),tri(zc(0,0,17.48,18.1,3))])
    # Plus économique de déplacer l'obstacle et non le groupe mobile.
    def insert1(dx):
        return ['J6_X',dx,round(Tree(servo_case+[dx,0,0]).distance(A,8),5)]
    def insert2(dy):
        return ['B_Y',-dy,round(Tree(F+[0,dy,0]).distance(B,8),5)]
    with ThreadPoolExecutor(5) as pool:
        a=list(pool.map(insert1,np.arange(52,-.01,-.5)))
        b=list(pool.map(insert2,np.arange(45,-.01,-.5)))
    print('translations',min(a,key=lambda t:t[2]),min(b,key=lambda t:t[2]))
    write('insertion','piece decalage_mm jeu_mm',a+b)
def verif_cao():
    from check import quality
    ori=json.loads(Path('controles/orientations.json').read_text())
    out={}
    for n in ('Wrist_Adapter','Camera_Holder','Assembly'):
        solids=cq.importers.importStep(n+'.step').solids().vals()
        result={'solides':len(solids),'valides':all(s.isValid() for s in solids)}
        if n!='Assembly':
            s=solids[0]
            m=readmesh(n+'.stl')
            result.update(quality(m))
            result.update({'volume_STEP':round(s.Volume(),3),'boite_STEP':bbox(s).tolist()})
            ang,dz=ori[n]
            dev=np.max(np.abs(box((m-[0,0,dz])@R('y' if n.startswith('Wrist') else 'x',ang))-bbox(s)))
            result['ecart_boite_mm']=round(float(dev),4)
            assert result['solides']==1 and result['shells']==1 and result['edges_bad']==result['degenerate']==result['orientation_bad']==0 and abs(result['volume_mm3']/s.Volume()-1)<.001 and dev<.05
        print(n,result,flush=True)
        out[n]=result
    Path('controles/relecture.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':
    check_access();insert();verif_cao()
