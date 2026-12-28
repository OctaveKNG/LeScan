from distance import *
from kin import *
import json,itertools,csv
info=json.loads(Path('tmp/scene.json').read_text())
P=json.loads(Path('parametres.json').read_text())
def group(names):
    return np.concatenate([readmesh('tmp/'+n+'.stl') for n,(c,g,e) in info.items() if g in names.split()])
def items(names):
    return {n:readmesh('tmp/'+n+'.stl') for n,(c,g,e) in info.items() if g in names.split()}
def write(file,keys,li):
    with open('controles/'+file+'.csv','w',newline='') as f:
        c=csv.writer(f);c.writerow(keys.split());c.writerows(li)
if __name__=='__main__':
    allm=items(' '.join(set(v[1] for v in info.values())))
    ts={k:Tree(x) for k,x in allm.items()}
    for n,m in itertools.combinations(ts,2):
        d=ts[n].distance(ts[m],1)
        if d<.3 and (not n.startswith('PCB_') or not m.startswith('PCB_')):print(n,m,round(d,3))
    for n in ('board plug elect optic boardfix','B bolt','usb','bus','A','casebolt'):
        print(n)
        t=Tree(group(n))
        for m in ['A','bus','B','usb','casebolt']:
            if n==m:continue
            print(m,t.distance(Tree(group(m)),40))
    print('nominal wrist',box(group('pitch')),box(group('case5')))
