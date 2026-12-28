"""Cinématique inverse exploratoire hors ligne de la caméra LeScan.
Cible centre + direction. Aucune commande, aucun accès robot, aucune trajectoire."""
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import qmc
from etude import Chain,csvout,OUT
arm=Chain('B')
def solve(position,direction,qinit):
    unit=direction/np.linalg.norm(direction)
    def cost(q):
        _,pose=arm.fk(q[None,:])
        return np.r_[(pose[0,:3,3]-position)/200,pose[0,:3,2]-unit]
    def derivative(q):
        links,t=arm.fk(q[None,:])
        J=arm.jacobian(links,t)[0]
        return np.vstack([J[:3],t[0,:3,:2]@J[3:]])
    z=least_squares(cost,qinit,jac=derivative,bounds=tuple(arm.bounds.T),max_nfev=100,gtol=1.e-10)
    r=cost(z.x)
    return z.x,np.linalg.norm(r[:3])*200,np.rad2deg(2*np.arcsin(min(1.,np.linalg.norm(r[3:])/2))),z.nfev
def test():
    # Calculer des cibles hors de l'échantillon d'initialisation.
    # L'index de recherche utilise uniquement les configurations de la graine 101.
    x=qmc.Sobol(6,scramble=True,seed=101).random_base2(19)
    rows=[]
    for j in (1,2,3):
        lib=np.load(OUT/f'poses_B_101_{j}.npz')
        testset=np.load(OUT/f'poses_B_104_{j}.npz')
        q=arm.bounds[:,0]+x[lib['sobol']]*np.ptp(arm.bounds,axis=1)
        pred=lib['optique']
        assert np.allclose(arm.fk(q)[1],pred)
        for k,t in enumerate(testset['optique'][::len(testset['optique'])//40][:40]):
            center,axis=t[:3,3],t[:3,2]
            d=np.linalg.norm(pred[:,:3,3]-center,axis=1)/200+np.linalg.norm(pred[:,:3,2]-axis,axis=1)
            for tag,seed in [('milieu',arm.bounds.mean(1)),('voisin',q[np.argmin(d)])]:
                _,p,f,n=solve(center,axis,seed)
                rows.append(dict(cible=j,essai=k,initialisation=tag,mm=p,degres=f,evaluations=n,succes=int(p<=.5 and f<=.5)))
    csvout('ik_lescan.csv',rows)
    for tag in ('milieu','voisin'):
        r=[v for v in rows if v['initialisation']==tag]
        print(tag,sum(t['succes'] for t in r),len(r))
if __name__=='__main__':test()
