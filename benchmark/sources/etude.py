"""Benchmark numérique LeScan. Calcul de poses uniquement, mm et radians."""
from pathlib import Path
import math, json, csv, os, sys
import xml.etree.ElementTree as ET
import numpy as np
from scipy.stats import qmc
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from distance import Tree,lib,ct,ptr,readmesh
from functools import lru_cache

TARGETS=np.array([[230,0,25],[310,60,25],[190,-110,25]],float)
SEEDS=[101,102,103,104]
FILES=['inputs/SO101/so101_new_calib.urdf','inputs/LeScan/vision.urdf','inputs/CamBot/urdf/cambot.urdf']
OUT=Path('out')
def csvout(file,items):
    with open(OUT/file,'w',newline='',encoding='utf-8') as fp:
        w=csv.DictWriter(fp,fieldnames=items[0].keys());w.writeheader();w.writerows(items)
def xyz(e,key):
    return np.fromstring(e.get(key,'0 0 0'),sep=' ')
def mat(R=np.eye(3),t=np.zeros(3)):
    T=np.eye(4);T[:3,:3]=R;T[:3,3]=t
    return T
def origin(e):
    o=e.find('origin')
    return mat(Rotation.from_euler('xyz',xyz(o,'rpy')).as_matrix(),1000*xyz(o,'xyz'))
def trans(T,p):
    return p@T[:3,:3].T+T[:3,3]
def std():
    # Calage V1 sur les deux ancrages de la pince, élévation de la plaque de 25°.
    a=math.radians(25)
    t=mat(np.array([[0,0,1],[0,-1,0],[1,0,0]]),[-35.2,-8.15,-24.1])
    center=trans(t,np.array([-47.57375,-34.30895,17.5]))
    f=t[:3,:3]@np.array([np.sin(a),np.cos(a),0])
    x=t[:3,2]
    return mat(np.stack((x,np.cross(f,x),f),axis=1),center+f*20.6)
M=mat(Rotation.from_euler('x',90,degrees=True).as_matrix(),[20.2,-.1,-23.4])
def rot(axis,angle):
    R=np.zeros((len(angle),4,4));R[:,3,3]=1
    R[:,:3,:3]=Rotation.from_rotvec(angle[:,None]*axis).as_matrix()
    return R
class Chain:
    def __init__(self,id):
        self.id=id
        self.path=Path(FILES['ABC'.index(id)])
        root=ET.parse(self.path)
        self.root=root
        names='shoulder_pan shoulder_lift elbow_flex wrist_flex wrist_roll'.split()
        if id=='B':names+=['camera_tilt']
        if id=='C':names='base_yaw shoulder_pitch elbow_pitch wrist_pitch wrist_yaw camera_roll'.split()
        self.names=names
        joint=lambda n:root.find(f'joint[@name="{n}"]')
        self.orig=[origin(joint(n)) for n in names]
        self.axes=[xyz(joint(n).find('axis'),'xyz') for n in names]
        self.bounds=np.array([[float(joint(n).find('limit').get(a)) for a in ('lower','upper')] for n in names])
        if id=='A':self.tip=M@std()
        if id=='B':
            self.tip=origin(joint('camera_fixed'))@origin(joint('optical_fixed'))
            assert np.allclose(self.orig[-1],M,atol=1.e-7)
        if id=='C':
            self.left,self.right=[origin(joint(k+'_camera_joint'))@origin(joint(k+'_camera_optical_joint')) for k in ('left','right')]
            assert np.allclose(self.left[:3,:3],self.right[:3,:3])
            self.tip=(self.left+self.right)/2
            # Variante de sensibilité, axes optiques identiques, seule l'origine est changée.
            self.ik=self.tip.copy();self.ik[:3,3]=[-30,0,0]
            assert np.allclose(self.tip[:3,3],[56.507,0,0])
    def fk(self,q):
        g=[np.broadcast_to(np.eye(4),(len(q),4,4))]
        for i,(p,a) in enumerate(zip(self.orig,self.axes)):
            g.append(g[-1]@p@rot(a,q[:,i]))
        return g,g[-1]@self.tip
    def geometry(self):
        if self.id=='C':
            v=[]
            for n in ['base_link','link1','link2','link3','link4','link5','zed_mini_mount']:
                e=self.root.find(f'link[@name="{n}"]/visual')
                mesh=readmesh(self.path.parent/e.find('geometry/mesh').get('filename'))
                v.append(trans(origin(e),mesh))
            assert abs(mesh[:,:,0].max()-114.507)<.01  # STL en mm
            return v
        with np.load('inputs/SO101/geometrie.npz') as data:
            return [data[f'part{i}'] for i in range(5)]+([data['stock']] if self.id=='A' else [data['fixed'],data['move']])
    def poses(self,g):
        if self.id=='C':return g,g[-1][:,:3,3]
        p=g[5]@M
        return g[:5]+[p]+g[6:],p[:,:3,3]
    def jacobian(self,g,t,L=200.):
        # Cinq lignes. Déplacement du centre normalisé puis dérivée du rayon dans la base image.
        rows=[]
        for i,axis in enumerate(self.axes):
            a=g[i+1][:,:3,:3]@axis
            v=np.cross(a,t[:,:3,3]-g[i+1][:,:3,3])/L
            f=np.cross(a,t[:,:3,2])
            r=np.einsum('bi,bij->bj',f,t[:,:3,:2])
            rows.append(np.column_stack((v,r)))
        return np.stack(rows,axis=2)
def within(t,p):
    v=p-t[:,:3,3]
    xyz=np.einsum('bi,bij->bj',v,t[:,:3,:3]);d=np.linalg.norm(v,axis=1)
    h,w=np.deg2rad([35,27])
    return ((d>=105)&(d<=270)&(v[:,2]<0)&(xyz[:,2]*np.sin(h)-abs(xyz[:,0])*np.cos(h)>=25)&(xyz[:,2]*np.sin(w)-abs(xyz[:,1])*np.cos(w)>=25))
def stats(places,p):
    diff=places-p
    az=np.degrees(np.arctan2(diff[:,1],diff[:,0]))%360
    el=np.degrees(np.arctan2(diff[:,2],np.linalg.norm(diff[:,:2],axis=1)))
    cells=np.floor(az/15).astype(int)*6+np.minimum(5,np.floor(el/15).astype(int))
    return dict(vues=len(el),cases=len(np.unique(cells)),secteurs=len(np.unique(cells//6)),elev_min=round(el.min(),3) if len(el) else '',elev_max=round(el.max(),3) if len(el) else '')
def obstacles(p,cam,ts,poses):
    lib.raytest.argtypes=[ptr,ptr,ptr,ct.c_int];lib.raytest.restype=ct.c_int
    ok=np.ones(len(cam),bool)
    center=cam[:,:3,3];w=p-center;w/=np.linalg.norm(w,axis=1)[:,None]
    u=np.cross(w,[0,0,1]);u/=np.linalg.norm(u,axis=1)[:,None]
    v=np.cross(w,u)
    rays=np.array([p+0*w]+[p+23*(np.cos(r)*u+np.sin(r)*v) for r in np.arange(8)*np.pi/4]).transpose(1,0,2)
    for t,T in zip(ts,poses):
        inv=np.linalg.inv(T)
        start=np.ascontiguousarray(np.einsum('bij,bj->bi',inv[:,:3,:3],center+w*1.5)+inv[:,:3,3])
        end=np.ascontiguousarray(np.einsum('bij,bkj->bki',inv[:,:3,:3],rays)+inv[:,None,:3,3])
        for k in np.flatnonzero(ok):
            if lib.raytest(t.obj,start[k].ctypes.data,end[k].ctypes.data,9):ok[k]=False
            elif t.distance(Tree(np.tile(end[k,0],(1,3,1))),27)<27:ok[k]=False
    return ok
def cond(J):
    sv=np.linalg.svd(J,compute_uv=False)
    return sv[:,-1]/sv[:,0]
def condstats(s):
    return dict(p05=np.percentile(s,5),mediane=np.median(s),sous_001=100*(s<.01).mean(),sous_005=100*(s<.05).mean())
def run(job):
    id,seed=job
    locked=id.startswith('B') and id!='B'
    chain=Chain('B' if locked else id)
    geom=chain.geometry()
    trees=[Tree(v) for v in geom]
    hull=[]
    for v in geom[1:]:
        w=v.reshape(-1,3);hull.append(w[ConvexHull(w).vertices])
    n=19
    raw=qmc.Sobol(6,scramble=True,seed=seed).random_base2(n)
    q=chain.bounds[:,0]+raw[:,:len(chain.axes)]*np.ptp(chain.bounds,axis=1)
    if locked:q[:,5]=np.radians(float(id[1:]))
    positions=[];sigs=[];results=[];sensitivity=[];workspace=[];cand=[[] for p in TARGETS]
    tests={k:[[] for p in TARGETS] for k in ('centre','gauche','IK') if id=='C'}
    for ix in np.array_split(np.arange(len(q)),2**(n-14)):
        g,t=chain.fk(q[ix])
        positions.append(t[:,:3,3].copy())
        J=chain.jacobian(g,t)
        sigs.append(cond(J[:,:,:5] if locked else J))
        for j,p in enumerate(TARGETS):cand[j].append(ix[within(t,p)])
        if id=='C':
            for k,tip in zip(tests,(chain.tip,chain.left,chain.ik)):
                tc=g[-1]@tip
                for j,p in enumerate(TARGETS):tests[k][j].append(tc[within(tc,p),:3,3].copy())
    for k in tests:
        for j,p in enumerate(TARGETS):
            sensitivity.append(dict(seed=seed,repere=k,cible=j+1,**stats(np.vstack(tests[k][j]),p)))
    pp=np.vstack(positions);sig=np.hstack(sigs)
    f=pp[pp[:,2]>=0]
    for width in (20,40):
        v=np.unique(np.floor(f/width).astype(int),axis=0)
        workspace.append(dict(bras=id,seed=seed,pas_mm=width,voxels=len(v),volume_discret_L=len(v)*width**3/1e6,
            rayon_max=np.linalg.norm(f[:,:2],axis=1).max(),z_max=f[:,2].max(),**condstats(sig)))
    np.save(OUT/f'sigma_{id}_{seed}.npy',np.histogram(sig,bins=np.linspace(0,1,1001))[0])
    for j,p in enumerate(TARGETS):
        ix=np.concatenate(cand[j])
        g,cam=chain.fk(q[ix])
        poses,pivot=chain.poses(g)
        ok=np.ones(len(ix),bool)
        for T,h in zip(poses[1:],hull):
            low=np.hstack([(b[:,2,:3]@h.T).min(1)+b[:,2,3] for b in np.array_split(T,max(1,len(T)//128))])
            ok&=low>=3
        table=ok.sum()
        for k in (0,1,2):ok&=np.linalg.norm(pivot-poses[k][:,:3,3],axis=1)>95
        ok[ok]=obstacles(p,cam[ok],trees,[t[ok] for t in poses])
        selected=ix[ok]
        r=dict(bras=id,seed=seed,cible=j+1,N=len(q),cadres=len(ix),table=table,**stats(cam[ok,:3,3],p),**condstats(sig[selected]))
        results.append(r)
        np.savez_compressed(OUT/f'poses_{id}_{seed}_{j+1}.npz',optique=cam[ok],sobol=selected,ratio=sig[selected],objet=p)
        print(id,seed,j+1,r['vues'],r['cases'],r['secteurs'],flush=True)
    return results,workspace,sensitivity
def verify():
    res=[]
    for name in 'ABC':
        chain=Chain(name)
        q=np.random.default_rng(42).uniform(*chain.bounds.T,size=(64,len(chain.axes)))
        g,t=chain.fk(q);jac=chain.jacobian(g,t);resid=[]
        for i in range(q.shape[1]):
            h=np.zeros(q.shape[1]);h[i]=1.e-6
            dt=(chain.fk(q+h)[1]-chain.fk(q-h)[1])/(2.e-6)
            deriv=np.column_stack([dt[:,:3,3]/200,np.einsum('bi,bij->bj',dt[:,:3,2],t[:,:3,:2])])
            resid.append(np.max(abs(deriv-jac[:,:,i])))
        assert max(resid)<1.e-6
        res.append(dict(bras=name,ddl=q.shape[1],erreur_J=max(resid),rang_min=int(np.linalg.matrix_rank(jac).min()),
            derniere_col_norme=float(np.max(np.linalg.norm(jac[:,:,-1],axis=1)))))
    csvout('verification.csv',res)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(exist_ok=True)
    verify()
    seeds=SEEDS[:1] if '--court' in sys.argv else SEEDS
    with ProcessPoolExecutor(max_workers=3) as pool:
        r=list(pool.map(run,[(k,s) for s in seeds for k in 'ABC']))
    for i,name in enumerate(('couverture.csv','espace.csv','sensibilite.csv')):
        csvout(name,sum([item[i] for item in r],[]))
    old=list(csv.DictReader(open('inputs/LeScan/v1_reference.csv')))
    for row in r[0][0]+r[1][0]:
        prev=old[2*(row['cible']-1)+(row['bras']=='B')]
        assert row['vues']==int(prev['vues']) and row['cases']==int(prev['cellules']), (row,prev)
    print('Régression des six lignes de la V1 réussie.')
