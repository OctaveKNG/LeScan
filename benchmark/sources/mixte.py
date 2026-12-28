"""Recherche de poses à budget fixe. Chaque point Sobol ne sert qu'une fois."""
from etude import OUT,TARGETS,SEEDS,csvout,stats
from silhouettes import expected
import numpy as np
rows=[]
for j,p in enumerate(TARGETS,1):
    for seed in SEEDS:
        for fraction in (0,.25,.5,.75,1.):
            a=[]
            for key in ('B','B-90'):
                d=np.load(OUT/f'poses_{key}_{seed}_{j}.npz')
                take=d['sobol']<fraction*(2**19)
                if key=='B':take=~take
                a.append(d['optique'][take,:3,3])
            obs=np.vstack(a)
            u=obs-p;u/=np.linalg.norm(u,axis=1)[:,None]
            az=np.arctan2(u[:,1],u[:,0])%(2*np.pi)
            bins=(24*az/(2*np.pi)).astype(int)*6+(u[:,2]*6).astype(int)
            rows.append(dict(cible=j,seed=seed,part_moins90=fraction,**stats(obs,p),aires=len(np.unique(bins)),egal500=expected(np.bincount(bins))))
csvout('repartition.csv',rows)
