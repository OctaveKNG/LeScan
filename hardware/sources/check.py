from meshes import *
from split import split
def quality(v):
    u,i=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
    t=i.reshape(-1,3)
    e=np.stack([t.ravel(),np.roll(t,1,1).ravel()],1)
    ed,n=np.unique(np.sort(e,1),axis=0,return_counts=True)
    area=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    vol=np.sum(area*v[:,0])/6
    m={'triangles':len(v),'bound_mm':box(v).tolist(),'volume_mm3':round(float(vol),3),'edges_bad':int((n!=2).sum()),'orientation_bad':len(e)-len(np.unique(e,axis=0)),'degenerate':int((np.linalg.norm(area,axis=1)<1e-10).sum()),'shells':len(split(v))}
    return m
if __name__=='__main__':
    for n in ('Wrist_Adapter','Camera_Holder'):
        print(n,quality(readmesh(n+'.stl')))
