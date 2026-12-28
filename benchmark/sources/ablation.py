"""Neuf contrôles. Même géométrie LeScan, inclinaison constante, mêmes tirages J1-J5."""
from etude import run,SEEDS,csvout
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    jobs=[('B'+format(k*22.5,'g'),s) for k in range(-4,5) for s in SEEDS]
    with ProcessPoolExecutor(max_workers=4) as pool:
        r=list(pool.map(run,jobs))
    csvout('ablation.csv',sum([i[0] for i in r],[]))
    csvout('espace_B0.csv',sum([i[1] for i in r],[]))
