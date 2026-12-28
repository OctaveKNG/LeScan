"""Depuis le dossier décompressé, exécuter python reproduire.py dans une copie."""
from pathlib import Path
import os,subprocess,sys
os.chdir(Path(__file__).resolve().parent)
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
Path('out').mkdir(exist_ok=True)
for stage in ('repere','etude','silhouettes','ik_lescan','ablation','supplement','mixte','nbv'):
    print(stage,flush=True)
    subprocess.run([sys.executable,'sources/'+stage+'.py'],check=True)
