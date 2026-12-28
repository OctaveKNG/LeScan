from meshes import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def split(v):
    u,i=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
    i=i.reshape(-1,3)
    a=coo_matrix((np.ones(i.size),(i.ravel(),np.roll(i,1,1).ravel())),shape=(len(u),len(u)))
    n,l=connected_components(a,directed=False)
    return sorted([v[l[i[:,0]]==k] for k in range(n)],key=len,reverse=True)
if __name__=='__main__':
    for n in ('sts3215_03a_v','sts3215_03a_n'):
        for i,v in enumerate(split(mesh(n))[:24]):print(i,len(v),box(v).flatten())
