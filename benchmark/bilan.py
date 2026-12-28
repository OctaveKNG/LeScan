"""Contrôles de cohérence et résumé recalculé. Aucun paquet supplémentaire."""
from pathlib import Path
import csv, math, statistics as st
out=Path(__file__).resolve().parent/'out'
def tab(name):
    with open(out/(name+'.csv'),encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def keep(rows,**filters):
    return [r for r in rows if all(r[k]==str(v) for k,v in filters.items())]
def avg(rows,key):
    return st.mean(float(r[key]) for r in rows)
def near(v,ref):
    assert abs(v-ref)<.00501, (v,ref)
cov,area,ws,abl,adapt=[tab(k) for k in ('couverture','aire_egale','espace','ablation','nbv')]
assert [len(x) for x in (cov,area,ws,abl,adapt)]==[36,36,24,108,2304]
print('Colonnes : bras, cases, cases à aires égales, à 500 vues, rayon (mm), volume discret (L), taux sous 0,01 (%).')
for name,expected in zip('ABC',[(81.25,418.5),(105.17,472.5),(86.50,531.0)]):
    c=keep(cov,bras=name);a=keep(area,bras=name);e=keep(ws,bras=name,pas_mm=20)
    vals=[avg(c,'cases'),avg(a,'cases_aire_egale'),avg(a,'esperance_500'),avg(e,'rayon_max'),avg(e,'volume_discret_L'),avg(e,'sous_001')]
    print(name,*[round(x,4) for x in vals])
    near(vals[0],expected[0])
    assert abs(vals[3]-expected[1])<.051
    print('  par cible',*[round(avg(keep(c,cible=k),'cases'),2) for k in (1,2,3)])
    assert all(int(x['N'])>=int(x['cadres'])>=int(x['table'])>=int(x['vues'])>=int(x['cases']) for x in c)
assert all(float(r['erreur_J'])<1e-6 for r in tab('verification'))
print('Inclinaison fixe de B en degrés et nombre de cases')
for angle in range(-4,5):
    key='B'+format(22.5*angle,'g')
    v=avg(keep(abl,bras=key),'cases')
    print(key,round(v,3))
    if angle==-4:near(v,123.08)
print('Bras, nombre de vues, IoU angulaire et NBV (%), écart en points, essais favorables.')
for name,ref in zip(('A','B','C','B-90'),(96.36,98.64,98.57,98.63)):
    for n in (4,8,12):
        data=keep(adapt,bras=name,n=n)
        assert len(data)==192 and all(0.<float(r['iou'])<=1 for r in data)
        x,y=[100*avg(data,col) for col in ('iou_maximin','iou')]
        delta=avg(data,'delta_points')
        assert abs(delta-(y-x))<1e-9
        if n==12:near(x,ref)
        print(name,n,round(x,3),round(y,3),round(delta,3),sum(float(r['delta_points'])>0 for r in data))
ik=tab('ik_lescan')
passed=[{(r['cible'],r['essai']) for r in keep(ik,initialisation=k) if float(r['mm'])<=.5 and float(r['degres'])<=.5} for k in ('milieu','voisin')]
v=(len(passed[0]),len(passed[1]),len(set.union(*passed)))
print('IK, milieu, voisin, union des succès sur 120',*v)
assert v==(118,119,120)
print('Résultats de référence vérifiés.')
