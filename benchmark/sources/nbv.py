"""Next Best View expérimental, acquisition virtuelle de silhouettes.
La décision ne reçoit ni la forme de référence ni les masques à venir.
Grille de planification de 2 mm. Mesure sur la grille de 1 mm de silhouettes.py.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from concurrent.futures import ProcessPoolExecutor
from silhouettes import choose, occupied, voxels, carve, SHAPES, save, P
import csv

N=25
V=voxels(N)
def project(centers):
    # Toutes les projections utilisent un plan tangent centré sur l'objet.
    # Chaque estimation approxime le cône de vue depuis le vrai centre.
    distance=np.linalg.norm(centers,axis=1)
    w=centers/distance[:,None]
    u=np.cross(w,[0.,0.,1.])
    u/=np.linalg.norm(u,axis=1)[:,None]
    v=np.cross(w,u)
    factor=distance[:,None]/(distance[:,None]-w@V.T)
    a=np.floor((u@V.T)*factor/2.5+32).astype(np.int32)
    b=np.floor((v@V.T)*factor/2.5+32).astype(np.int32)
    assert a.min()>=0 and b.min()>=0 and a.max()<64 and b.max()<64
    return (a+64*b+4096*np.arange(len(w),dtype=np.int32)[:,None]).copy(order='F')
def next_view(hull,projections,directions,used):
    # Hypothèse de travail pour le choix seulement. Un arrondi des arêtes du
    # volume visuel approxime les portions de silhouette les moins certaines.
    density=gaussian_filter(hull.reshape(N,N,N).astype(float),1.25,mode='constant').ravel()
    mask=hull&(density>=.5)
    unstable=hull&~mask
    hits=np.zeros(len(directions)*4096,bool)
    hits[projections[:,mask]]=True
    # Gain estimé = voxels actuels exclus par la silhouette prédite.
    gain=(~hits[projections[:,unstable]]).sum(axis=1)
    nearest=np.clip(np.max(directions@directions[used].T,axis=1),-1,1)
    # Pénalité continue pour les vues très voisines, départage par écart.
    novelty=np.sqrt(2-2*nearest)
    merit=(gain+1.)*novelty
    merit[used]=-1
    k=int(merit.argmax())
    return k,int(gain[k])
def benchmark(file):
    _,model,seed,target=file.stem.split('_')
    id=dict(bras=model,seed=int(seed),cible=int(target))
    rows=[];selections=[]
    with np.load(file) as h:
        cam=h['optique'];d=cam[:,:3,3]-h['objet'];idx=h['sobol']
    u=d/np.linalg.norm(d,axis=1)[:,None]
    for angle in range(0,360,45):
        candidate=choose(u,np.deg2rad(angle),n=40)
        centers=d[candidate]
        directions=u[candidate]
        projections=project(centers)
        for name,shape in SHAPES.items():
            fine=voxels(50);count=occupied(fine,shape).sum()
            current=np.ones(len(V),dtype=bool)
            used=[];k=0;gain=''
            for step in range(1,13):
                assert k not in used
                used.append(k)
                # Seul endroit où l'observation courante est fournie au planificateur.
                current[current]=carve(V[current],centers[k],shape)
                fine=fine[carve(fine,centers[k],shape)]
                selections.append(dict(**id,depart_deg=angle,forme=name,ordre=step,index_sobol=idx[candidate[k]],
                    gain_prevu_voxels_2mm=gain,reste_voxels_2mm=int(current.sum())))
                if step in [4,8,12]:
                    tp=occupied(fine,shape).sum()
                    assert tp==count
                    rows.append(dict(**id,depart_deg=angle,forme=name,n=step,iou=tp/len(fine),exces_mm3=len(fine)-tp))
                if step<12:k,gain=next_view(current,projections,directions,used)
    return rows,selections
if __name__=='__main__':
    files=sorted(P.glob('poses_[ABC]_*.npz'))+sorted(P.glob('poses_B-90_*.npz'))
    with ProcessPoolExecutor(max_workers=4) as pool:r=list(pool.map(benchmark,files))
    scores=sum([i[0] for i in r],[])
    baseline=[]
    for f in ('silhouettes.csv','silhouettes_moins90.csv'):
        with open(P/f) as fp:baseline.extend(list(csv.DictReader(fp)))
    assert len(baseline)==len(scores)==4*3*4*8*2*3
    for b,a in zip(baseline,scores):
        assert all(str(a[k])==b[k] for k in ('bras','seed','cible','depart_deg','forme','n'))
        a['iou_maximin']=float(b['iou'])
        a['delta_points']=100*(a['iou']-a['iou_maximin'])
    save('nbv.csv',scores)
    save('nbv_selection.csv',sum([i[1] for i in r],[]))
    print('NBV',len(scores),'comparaisons appariées.')
