"""Reconstruction par intersection de cônes de silhouettes parfaites.
Test d'information géométrique disponible, sans texture ni correspondances."""
import numpy as np
from pathlib import Path
import csv, sys
from scipy.special import gammaln
from concurrent.futures import ProcessPoolExecutor
P=Path('out')
SHAPES={'ellipsoide':[([0,0,0],[14,19,25])],
        'lobes':[([0,0,-14],[11]*3),([0,0,0],[10]*3),([6,0,7],[13]*3)]}
def voxels(n):
    x=np.arange(n)*50/n-25+25/n
    return np.array(np.meshgrid(x,x,x,indexing='ij')).reshape(3,-1).T
def occupied(v,shape):
    return np.logical_or.reduce([np.sum(((v-c)/r)**2,axis=1)<=1 for c,r in shape])
def carve(v,center,shape):
    ray=v-center
    keep=np.zeros(len(v),bool)
    for c,r in shape:
        o=(center-c)/r;d=ray/r
        a=np.einsum('ij,ij->i',d,d);b=d@o
        keep|=(b<0)&(b*b>=a*(o@o-1)-1.e-10)
    return keep
def choose(u,az,n=12):
    # départ proche de 45 degrés de site, puis maximin sur la sphère
    s=np.array([np.cos(az),np.sin(az),1])/np.sqrt(2)
    ix=[np.argmax(u@s)]
    best=u@u[ix[0]]
    for i in range(1,n):
        ix.append(np.argmin(best));best=np.maximum(best,u@u[ix[-1]])
    assert len(set(ix))==n
    return ix
def expected(counts,k=500):
    # Espérance exacte du nombre de cases occupées après sous-échantillonnage
    N=counts.sum()
    if N<k:return np.nan
    def lc(n):return gammaln(n+1)-gammaln(k+1)-gammaln(n-k+1)
    return np.sum(1-np.exp(lc(N-counts)-lc(N)))
def evaluate(file):
    _,model,seed,target=file.stem.split('_')
    id=dict(bras=model,seed=int(seed),cible=int(target))
    rows=[];selections=[]
    with np.load(file) as h:
        cam=h['optique'];d=cam[:,:3,3]-h['objet'];idx=h['sobol']
    u=d/np.linalg.norm(d,axis=1)[:,None]
    az=np.arctan2(u[:,1],u[:,0])%(2*np.pi)
    bins=np.floor(24*az/(2*np.pi)).astype(int)
    bins=bins*6+np.minimum(5,(u[:,2]*6).astype(int))
    c=np.bincount(bins,minlength=144)
    extra=dict(**id,nb=len(u),cases_aire_egale=(c>0).sum(),esperance_500=expected(c))
    for angle in range(0,360,45):
        sel=choose(u,np.deg2rad(angle))
        for order,ix in enumerate(sel):
            selections.append(dict(**id,depart_deg=angle,ordre=order+1,index_sobol=idx[ix]))
        for name,shape in SHAPES.items():
            n=50
            v=voxels(n)
            count=occupied(v,shape).sum()
            for k,ix in enumerate(sel,1):
                v=v[carve(v,d[ix],shape)]
                if k in [4,8,12]:
                    tp=occupied(v,shape).sum()
                    assert tp==count
                    rows.append(dict(**id,depart_deg=angle,forme=name,n=k,iou=tp/len(v),exces_mm3=len(v)-tp))
    return rows,extra,selections
def save(name,lines):
    with open(P/name,'w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=lines[0].keys());w.writeheader();w.writerows(lines)
if __name__=='__main__':
    files=sorted(P.glob('poses_[ABC]_*.npz'))
    if '--court' in sys.argv:files=[f for f in files if '_101_' in f.name]
    with ProcessPoolExecutor(max_workers=3) as pool:r=list(pool.map(evaluate,files))
    save('silhouettes.csv',sum([i[0] for i in r],[]))
    save('aire_egale.csv',[i[1] for i in r])
    save('selection.csv',sum([i[2] for i in r],[]))
    print(len(r),'ensembles de poses. Vérification des voxels intérieurs réussie.')
