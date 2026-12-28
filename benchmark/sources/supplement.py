import numpy as np
from etude import OUT,csvout
from silhouettes import expected,evaluate
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    rows=[]
    for f in sorted(OUT.glob('poses_B?*_*.npz')):
        _,arm,seed,t=f.stem.split('_')
        if arm=='B':continue
        h=np.load(f)
        d=h['optique'][:,:3,3]-h['objet']
        u=d/np.linalg.norm(d,axis=1)[:,None]
        az=np.arctan2(u[:,1],u[:,0])%(2*np.pi)
        b=(24*az/(2*np.pi)).astype(int)*6+(u[:,2]*6).astype(int)
        rows.append(dict(bras=arm,angle=float(arm[1:]),seed=seed,cible=t,vues=len(u),
              aire_egale=len(np.unique(b)),esperance_500=expected(np.bincount(b))))
    csvout('angles_fixes.csv',rows)
    with ProcessPoolExecutor(max_workers=2) as pool:
        r=list(pool.map(evaluate,sorted(OUT.glob('poses_B-90_*.npz'))))
    csvout('silhouettes_moins90.csv',sum([i[0] for i in r],[]))
