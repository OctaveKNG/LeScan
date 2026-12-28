"""Comparaison exploratoire. Échantillonnage identique de J1 à J5.
Sphère objet, plan de table, sténopé. Ne fournit aucune trajectoire exécutable."""
from scipy.stats import qmc
from scipy.spatial import ConvexHull
from robot import optical
from tests import *
def standard():
    a=np.deg2rad(25)
    t=mat(np.array([[0,0,1],[0,-1,0],[1,0,0]]),[-35.2,-8.15,-24.1])
    center=tf(t,np.array([-47.57375,-34.30895,17.5]))
    f=t[:3,:3]@np.array([np.sin(a),np.cos(a),0])
    x=t[:3,2]
    return mat(np.stack((x,np.cross(f,x),f),axis=1),center+f*(P['entretoise']+P['carte'][2]+P['objectif_DH'][1])),t
def rand(n):
    bounds=np.array([[float(root.find(f'joint[@name="{name}"]/limit').get(side)) for side in ['lower','upper']] for name in joints[:5]])
    x=qmc.Sobol(6,scramble=True,seed=101).random_base2(n)
    return (x-.5)*[0,0,0,0,0,np.pi]+np.c_[bounds[:,0]+x[:,:5]*np.ptp(bounds,axis=1),np.zeros(len(x))]
def rot(q):
    c=np.cos(q);s=np.sin(q)
    r=np.zeros((len(q),4,4))
    r[:,0,0]=r[:,1,1]=c;r[:,0,1]=-s;r[:,1,0]=s;r[:,2,2]=r[:,3,3]=1
    return r
def vf(q):
    g=[np.eye(4)[None]]
    for i in range(5):g.append((g[-1]@orig[i])@rot(q[:,i]))
    return g
def keep_cam(t,p):
    y=p-t[:,:3,3]
    x=np.einsum('bi,bij->bj',y,t[:,:3,:3]);d=np.linalg.norm(y,axis=1)
    h,v=np.deg2rad(P['champ_HV'])/2
    return ((d>=105)&(d<=270)&(y[:,2]<0)&(x[:,2]*np.sin(h)-abs(x[:,0])*np.cos(h)>=25)&(x[:,2]*np.sin(v)-abs(x[:,1])*np.cos(v)>=25))
def first(n):
    objects=np.array([[230,0,25],[310,60,25],[190,-110,25]],float)
    res={(j,k):[] for j in range(len(objects)) for k in ['standard','V1']}
    for q in np.array_split(rand(n),2**(n-14)):
        g=vf(q);m=g[5]@BtoG
        for key,T in [('standard',m@standard()[0]),('V1',m@rot(q[:,5])@optical())]:
            for j,p in enumerate(objects):
                ok=keep_cam(T,p)
                r=q[ok].copy()
                if key=='standard':r[:,5]=0
                res[j,key].append(r)
    return objects,{k:np.vstack(a) for k,a in res.items()}
if __name__=='__main__' and 'quick' in __import__('sys').argv:
    print(standard())
    objects,sel=first(18)
    for k,q in sel.items():print(k,len(q))
def hull(v):
    x=v.reshape(-1,3)
    return x[ConvexHull(x).vertices]
def apply(T,p):
    return np.einsum('bij,bj->bi',T[:,:3,:3],p)+T[:,:3,3]
def stdpart():
    if not Path('tmp/mount.stl').exists():
        from inspecter import ref
        ref('SO-ARM').exportStl('tmp/mount.stl',.02,.15,relative=False)
    opt,t=standard()
    cam=tf(opt@np.linalg.inv(optical()),group('board plug elect optic'))
    return np.concatenate([servo(),mesh('moving'),mesh('wrist_roll_f')@R('x',90).T+[-20.2,24.349706,.118214],tf(t,readmesh('tmp/mount.stl')),cam])
def low(T,v):
    # Height of the lowest vertex of the convex hull, exact for a plane
    h=hull(v)
    return np.hstack([(b[:,2,:3]@h.T).min(1)+b[:,2,3] for b in np.array_split(T,max(1,len(T)//128))])
def okview(cam,obj,body,poses):
    lib.raytest.argtypes=[ptr,ptr,ptr,ct.c_int];lib.raytest.restype=ct.c_int
    N=len(cam);ok=np.ones(N,dtype=bool)
    center=cam[:,:3,3];w=obj-center;w/=np.linalg.norm(w,axis=1)[:,None]
    u=np.cross(w,[0,0,1]);u/=np.linalg.norm(u,axis=1)[:,None]
    v=np.cross(w,u)
    rays=np.array([obj+0*w]+[obj+23*(np.cos(r)*u+np.sin(r)*v) for r in np.arange(8)*np.pi/4]).transpose(1,0,2)
    for b,T in zip(body,poses):
        t=Tree(b)
        inv=np.linalg.inv(T)
        start=apply(inv,center+w*1.5)
        end=np.einsum('bij,bkj->bki',inv[:,:3,:3],rays)+inv[:,None,:3,3]
        start=np.ascontiguousarray(start)
        end=np.ascontiguousarray(end)
        for k in np.flatnonzero(ok):
            if lib.raytest(t.obj,start[k].ctypes.data,end[k].ctypes.data,9):ok[k]=False
            elif t.distance(Tree(np.tile(end[k,0],(1,3,1))),27)<27:ok[k]=False
    return ok
def main(n=19):
    objects,cand=first(n);summary=[];data=[]
    parts=[np.concatenate([v for _,v in visuals(l)]) for l in links[:5]]
    fixed=np.concatenate([servo(),group('A bus casebolt bolt5')])
    mob=group('B board plug elect optic bolt boardfix lien')
    stock=stdpart()
    for (j,key),q in cand.items():
        p=objects[j]
        G=vf(q);m=G[-1]@BtoG;rot6=m@rot(q[:,5])
        cam=m@standard()[0] if key=='standard' else rot6@optical()
        extra=[stock] if key=='standard' else [fixed,mob]
        bodies=parts+extra
        poses=[np.broadcast_to(np.eye(4),(len(q),4,4))]+G[1:5]+([m] if key=='standard' else [m,rot6])
        good=np.ones(len(q),dtype=bool)
        for v,T in zip(bodies[1:],poses[1:]):good&=low(T,v)>=3
        n0=good.sum()
        # Filtre grossier des replis extrêmes commun aux deux poignets.
        for k in (0,1,2):
            good&=np.linalg.norm(m[:,:3,3]-poses[k][:,:3,3],axis=1)>95
        good[good]=okview(cam[good],p,bodies,[t[good] for t in poses])
        diff=cam[good,:3,3]-p
        az=np.degrees(np.arctan2(diff[:,1],diff[:,0]))%360
        el=np.degrees(np.arctan2(diff[:,2],np.linalg.norm(diff[:,:2],axis=1)))
        sectors=set(np.floor(az/15).astype(int))
        bins=set(zip(np.floor(az/15).astype(int),np.floor(el/15).astype(int)))
        gap=np.max(np.diff(np.r_[np.sort(az),az.min()+360])) if len(az) else 360
        summary.append([j+1,key,2**n,len(q),n0,good.sum(),len(sectors),len(bins),round(360-gap,2),round(el.min(),1) if len(el) else '',round(el.max(),1) if len(el) else ''])
        for a,e in zip(az,el):data.append([j+1,key,round(a,4),round(e,4)])
        print(summary[-1],flush=True)
    write('comparatif_final','objet modele tirages cadres table vues secteurs_az cellules arc_englobant el_min el_max',summary)
    write('vues_finales','objet modele azimut elevation',data)
if __name__=='__main__' and 'quick' not in __import__('sys').argv:main()
