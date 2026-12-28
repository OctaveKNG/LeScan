import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
def readmesh(file):
    return np.fromfile(file,dtype='3f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
def mesh(name):return readmesh(next(Path('references/Simulation/SO101/assets').glob(name+'*.stl')))*1000
def R(axis,a):return Rotation.from_euler(axis,a,degrees=True).as_matrix()
def box(v):return np.array([v.reshape(-1,3).min(0),v.reshape(-1,3).max(0)]).round(5)
if __name__=='__main__':
    for name in ['moving','wrist_roll_f','wrist_roll_p','sts3215_03a_v','sts3215_03a_n']:
        v=mesh(name)
        print(name,box(v))
        if name.startswith('sts'):
            import collections
            for i in range(3):print(collections.Counter(v.reshape(-1,3)[:,i].round(2).tolist()).most_common(27))
