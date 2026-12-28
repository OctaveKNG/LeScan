from meshes import *
import subprocess, ctypes as ct
f=Path('sources/dist.cpp')
Path('tmp').mkdir(exist_ok=True)
o=Path('tmp/dist.so')
if not o.exists() or o.stat().st_mtime<f.stat().st_mtime:
    subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',str(f),'-o',str(o)],check=True)
lib=ct.CDLL(str(o))
ptr=ct.c_void_p
lib.build.argtypes=[ptr,ct.c_int];lib.build.restype=ptr
lib.drop.argtypes=[ptr];lib.drop.restype=None
lib.dist.argtypes=[ptr,ptr,ct.c_double,ptr];lib.dist.restype=ct.c_double
class Tree:
    def __init__(self,v):
        v=np.ascontiguousarray(v,dtype='float64')
        assert v.shape[1:]==(3,3) and len(v)
        self.obj=lib.build(v.ctypes.data,len(v))
    def __del__(self):
        if hasattr(self,'obj'):lib.drop(self.obj)
    def distance(self,b,cap=1000,show=False):
        a=np.zeros((2,3,3))
        d=lib.dist(self.obj,b.obj,cap,a.ctypes.data)
        if show:print(round(d,5),a.round(3))
        return d
