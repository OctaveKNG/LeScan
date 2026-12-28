"""Depuis ce dossier, python regenerer.py [--tout] [--rendus]"""
import subprocess,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ['OPENBLAS_NUM_THREADS']='1'
for name in ['controles','tmp','vues']:Path(name).mkdir(exist_ok=True)
def run(n,log=None):
    cmd=[sys.executable,'sources/'+n+'.py']
    print(' '.join(cmd),flush=True)
    if log:
        with open('controles/'+log,'w') as f:subprocess.run(cmd,stdout=f,check=True)
    else:subprocess.run(cmd,check=True)
run('scene');run('robot');run('montage');run('impression')
if '--tout' in sys.argv:
    run('tests','contacts_neutre.txt');run('balayage');run('couverture')
if '--rendus' in sys.argv:
    subprocess.run(['blender','-b','-t','6','-P','sources/rendu.py','--'],check=True)
