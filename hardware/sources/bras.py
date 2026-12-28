"""Rendu complémentaire du bras. Exécuter avec python sources/bras.py après la génération."""
from kin import *
import subprocess,json
# Les liens 0 à 3 occupent leurs positions URDF en coordonnées M.
G=fk([0,0,0,0,np.degrees(.0486795)])
T=np.linalg.inv(G[-1]@BtoG)
idx=json.loads(Path('tmp/scene.json').read_text())
for k in range(4):
    for n,v in visuals(links[k]):
        name=f'Origine_{k}_{n}'
        t=tf(T@G[k],v).astype('f')
        m=np.zeros(len(t),dtype='3f4,(3,3)f4,u2')
        m['f1']=t
        with open('tmp/'+name+'.stl','wb') as f:
            f.write(bytes(80));np.array([len(t)],dtype='<u4').tofile(f);m.tofile(f)
        idx[name]=['242e39' if 'sts' in n else '92a5b7','origine',[0,0,0]]
script=Path('sources/rendu.py').read_text().split('for key in sys.argv')[0]
script=script.replace("data=json.loads(Path('tmp/scene.json').read_text())","data="+repr(idx))
script+="\nrender('bras_complet',-50,(.52,-.72,1.8),(1,0,0),1850,1400)\n"
Path('tmp/run_blender.py').write_text(script)
subprocess.run(['blender','-b','-t','6','-P','tmp/run_blender.py'],check=True)
