from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
import numpy as np,os
from pathlib import Path
for k,name in [('n','DejaVuSans'),('b','DejaVuSans-Bold'),('m','DejaVuSansMono')]:
 fm.registerFont(TTFont(k,'/usr/share/fonts/truetype/dejavu/'+name+'.ttf'))
C=Canvas('LeScan_comparatif_ABC.pdf',pagesize=(595,842))
C.setTitle('LeScan   /   Comparaison de trois architectures de bras caméra')
C.setAuthor('LeScan • étude de simulation')
navy='#142D42';teal='#00786C';slate='#597286';orange='#BB571B';light='#F0F5F7';border='#CFDBE1';white='#FFFFFF'
colors=[slate,teal,orange]
def t(x,y,s,size=9,col=navy,f='n',al='L'):
 C.setFont(f,size);C.setFillColor(HexColor(col));{'L':C.drawString,'R':C.drawRightString,'C':C.drawCentredString}[al](x,y,str(s))
def box(x,y,w,h,col=light):
 C.setFillColor(HexColor(col));C.rect(x,y,w,h,stroke=0,fill=1)
def line(x,y,r,z,c=border,w=.6):
 C.setStrokeColor(HexColor(c));C.setLineWidth(w);C.line(x,y,r,z)
def para(y,s,x=37,w=521,z=9.7,l=14,c=navy,f='n'):
 for p in simpleSplit(s,f,z,w):
    t(x,y,p,z,c,f);y-=l
 return y
def title(y,s):t(37,y,s,12,teal,'b')
def start(i,cat,head):
 global pg
 pg=i
 t(37,801,'LeScan',16,teal,'b')
 t(119,802,'ÉTUDE COMPARATIVE     /     SO-101 FOLLOWER',8.4,slate,'m')
 t(558,802,cat,8.4,navy,'m','R')
 line(37,788,558,788,teal,1.3)
 z=20
 while fm.stringWidth(head,'b',z)>521:z-=.3
 t(37,751,head,z,navy,'b')
 t(37,25,'28.12.2026    /    SIMULATION    •    AUCUN ESSAI MATÉRIEL LESCAN',7.4,slate,'m')
 t(558,25,f'0{i}   /   05',8.4,teal,'b','R')
 line(37,42,558,42)
def table(y,cols,rows,step=25,size=9.1):
 for i,rec in enumerate(rows):
    if i==0:box(37,y-7,521,step,navy)
    elif i%2==1:box(37,y-7,521,step,light)
    for k,(x,v) in enumerate(zip(cols,rec)):
        c=white if not i else teal if (i==2 and rec[0].startswith('B')) else navy
        bold=(not i or (i==2 and rec[0].startswith('B')) or not k)
        font='b' if bold else 'n'
        if fm.stringWidth(v,font,size)>(cols+[559])[k+1]-x-4:print('large',pg,v)
        t(x,y,v,size,c,font)
    y-=step
 return y
def note(y,h,s):
 box(37,y,521,h,'#E6F3F0');box(37,y,3,h,teal)
 floor=para(y+h-18,s,51,494,9.3,13.2,navy,'b')
 if floor<y-5:print('over',pg,floor,y)
def link(y,label,url):
 t(37,y,label,8.7,teal,'b');C.linkURL(url,(37,y-3,556,y+10),relative=0)
start(1,'01    RÉSULTATS','LeScan couvre plus de directions sur les trois cibles')
para(726,'LeScan transforme la pince du SO-101 en un poignet caméra à deux pièces imprimées. Pour comparer les architectures, on simule le même champ monoculaire sur les trois bras. CamBot conserve la géométrie de sa tête stéréo.')
box(37,480,521,188,'#EFF4FA')
C.drawImage('presentation/bras.jpg',37,480,width=249,height=188)
t(298,632,'105,2',30,teal,'b');t(405,632,'/ 144 cases',12,navy,'b')
para(608,'Moyenne des directions trouvées avec LeScan sur une grille de 15° par 15°. CamBot en atteint 86,5 et le SO-101 standard 81,3.',298,240,9.8,14)
para(535,'Vue CAO de LeScan, incliné de −50°. La carte 32 × 32 mm reste à mesurer.',298,237,8.5,12,slate)
title(454,'Nombre moyen de cases angulaires occupées')
table(420,[45,212,296,380,466],[['Architecture','Cible 1','Cible 2','Cible 3','Moyenne'],['A   SO-101 standard','83,00','79,25','81,50','81,25'],['B   LeScan V1','112,25','90,00','113,25','105,17'],['C   CamBot','89,00','85,25','85,25','86,50']],25)
para(323,'Centres en mm dans le repère de base de chaque bras. Cible 1 (230, 0, 25), cible 2 (310, 60, 25), cible 3 (190, −110, 25). Sphère de 50 mm de diamètre. Quatre séries appariées de 524 288 tirages par architecture, réutilisées sur les trois cibles.',37,521,8.8,12.5,slate)
title(261,'Ce que ces résultats permettent de dire')
para(239,'LeScan explore davantage de combinaisons d’azimut et d’élévation. La cible 2 réduit son avance sur CamBot à 4,75 cases. Sur cette même cible, le SO-101 standard atteint les 24 secteurs d’azimut en moyenne, contre 21,25 pour chacun des deux autres bras.')
para(177,'CamBot conserve la plus grande portée géométrique. Avec douze silhouettes idéales, son score de reconstruction est très voisin de celui de LeScan. Cette étude ne permet pas de départager deux caméras réelles.')
note(62,59,'Positionnement proposé pour le projet en anglais. LeScan is a reversible, two-part SO-101 camera conversion for research on active 3D reconstruction. The current prototype has been evaluated in simulation only.')
C.showPage()
start(2,'02    COUVERTURE','Où les bras trouvent-ils des points de vue ?')
para(725,'Chaque carte regroupe quatre séries. Une case foncée contient au moins une vue retenue dans les quatre séries. Une case claire peut signaler une direction rare ou inaccessible. L’élévation croît vers le haut, depuis l’horizon jusqu’à la verticale.')
for j,name in enumerate(['1   ·   axe de la base','2   ·   cible éloignée','3   ·   cible décalée']):
 x=100+156*j;t(x+72,662,name,8.6,navy,'b','C')
for i,name in enumerate(['A  SO-101','B  LeScan','C  CamBot']):
 y0=596-79*i;t(37,y0+22,name,9,colors[i],'b')
 for j in range(3):
    x=100+156*j;counts=np.zeros((24,6))
    for seed in range(101,105):
        h=np.load(f"out/poses_{'ABC'[i]}_{seed}_{j+1}.npz");v=h['optique'][:,:3,3]-h['objet']
        az=(np.degrees(np.arctan2(v[:,1],v[:,0]))%360)//15
        el=np.degrees(np.arctan2(v[:,2],np.linalg.norm(v[:,:2],axis=1)))//15
        b=np.zeros((24,6));b[az.astype(int),el.astype(int)]=1;counts+=b
    col=np.array([int(colors[i][k:k+2],16) for k in (1,3,5)])
    for m in range(24):
        for r in range(6):
            fc=counts[m,r]/4;rgb=np.rint(col*fc+(1-fc)*np.array([231,237,240])).astype(int)
            box(x+m*6,y0+r*9,5.5,8.4,'#%02x%02x%02x'%tuple(rgb))
    for k in (0,180,360):t(x+144*k/360,y0-10,str(k)+'°',6.9,slate,'m','C')
title(394,'Deux contrôles du résultat')
para(371,'Les cases de 15° couvrent moins de surface près du sommet. On recalcule la grille avec six bandes égales en sinus de l’élévation. On évalue ensuite le nombre attendu de cases occupées après tirage sans remise de 500 vues parmi celles retenues.')
table(304,[45,196,326,446],[['Architecture','Vues retenues¹','Aires égales','À 500 vues'],['A   SO-101','1 208,5','57,0','51,2'],['B   LeScan','1 352,5','93,5','81,8'],['C   CamBot','1 404,3','78,2','66,7']],23)
para(214,'¹ Moyenne par cible et série. Les deux dernières colonnes sont exprimées en cases sur 144. Une direction trouvée ne garantit pas de trajectoire entre deux poses.',37,521,8.8,12,slate)
title(166,'Faut-il faire varier J6 à chaque tirage ?')
para(144,'Neuf inclinaisons fixes de −90° à +90° ont été comparées à budget identique. À −90°, LeScan atteint 123,1 cases classiques en moyenne, contre 105,2 en tirant J6 uniformément. À 0°, il tombe à 20,1. Le bras mobile peut aussi prendre ces poses, mais le tirage uniforme les explore moins densément.')
para(83,'Pour tester la sélection de vues, conserver −90° comme référence numérique et comparer le gain des autres inclinaisons sur de nouveaux objets. Aucun de ces angles n’est une consigne moteur.',37,521,9.1,13,teal,'b')
C.showPage()
start(3,'03    CINÉMATIQUE','Une plus grande portée ne suffit pas à mieux viser')
para(724,'Pour A, la pince reste fixe et cinq axes pilotent la vue. Pour B, le sixième axe incline l’optique. Sur C, il est parallèle à la visée. Au milieu des capteurs, le roulis change le cadrage rectangulaire sans déplacer le centre ni le rayon principal. Chaque capteur réel, décalé de 31,5 mm, décrit en revanche un cercle.')
title(642,'Portée et sensibilité aux singularités')
table(606,[45,167,278,384,478],[['Architecture','Rayon max.¹','Volume²','Indice méd.','Indice < 0,01'],['A   SO-101','418,5 mm','145,6 L','0,0474','14,57 %'],['B   LeScan','472,5 mm','207,5 L','0,0868','2,25 %'],['C   CamBot','531,0 mm','322,7 L','0,0570','12,29 %']],24,8.8)
para(507,'¹ Rayon horizontal maximal échantillonné, moyenné sur quatre séries. ² Nombre de cubes de 20 mm visités par le centre optique à Z ≥ 0, multiplié par leur volume. Avant filtrage des collisions. Avec un pas de 40 mm, les volumes deviennent 168,2, 236,3 et 366,8 L. Le classement reste stable.',37,521,8.7,12.4,slate)
para(449,'L’indice est le rapport entre les plus petite et plus grande valeurs singulières du jacobien de visée. Le centre optique est normalisé par 200 mm et la direction par sa variation dans le plan image. Un indice faible signale une direction de mouvement difficile. Le seuil 0,01 est exploratoire. Les pourcentages portent sur les tirages articulaires bruts.')
title(369,'Reconstruction à nombre de vues égal')
para(347,'Intersection de silhouettes parfaites de deux objets synthétiques, un ellipsoïde et une forme à lobes. On retient successivement la vue la plus éloignée angulairement des précédentes. Huit directions de départ sont essayées. L’IoU mesure le volume commun à la référence et à la reconstruction divisé par leur union.')
table(268,[45,237,344,450],[['IoU volumique moyenne','4 vues','8 vues','12 vues'],['A   SO-101','90,39 %','95,18 %','96,36 %'],['B   LeScan','89,49 %','97,18 %','98,64 %'],['C   CamBot','90,64 %','97,21 %','98,57 %'],['B   LeScan, J6 à −90°','88,60 %','97,13 %','98,63 %']],22)
para(149,'Grille de 50³ voxels de 1 mm dans une boîte connue. Chaque valeur regroupe 192 essais. Les vues et les poses sont exactes par construction. Aucun bruit, texture, recalage ou signal stéréo.',37,521,8.8,12.4,slate)
note(61,50,'À douze vues, l’écart entre LeScan et CamBot est de 0,07 point. À quatre vues, CamBot est devant. Cette expérience ne démontre aucun avantage de photogrammétrie RGB réelle.')
C.showPage()
start(4,'04    CHOIX DES VUES','La sélection adaptative aide surtout au début')
para(725,'À chaque étape, LeScan peut choisir une vue en fonction des silhouettes déjà observées. Cette première méthode de Next Best View (NBV) estime les volumes qui pourraient disparaître après la prochaine image. Elle ignore la forme réelle et les vues à venir.')
title(653,'Gain moyen du NBV sur l’espacement angulaire')
table(620,[45,221,330,439],[['Architecture','4 vues','8 vues','12 vues'],['A   SO-101','−0,67','−0,38','−0,31'],['B   LeScan','+1,41','−0,16','−0,24'],['C   CamBot','+0,70','−0,26','−0,27'],['B   LeScan, J6 à −90°','+2,17','−0,20','−0,20']],22)
para(500,'Écart d’IoU en points de pourcentage. Même première vue et même ensemble de 40 poses candidates. Sur LeScan, le NBV gagne dans 141 des 192 essais à quatre vues et 38 à douze. Ces essais partagent deux formes et des poses communes. Ils ne constituent pas 192 objets indépendants.',37,521,8.85,12.7,slate)
title(438,'À quatre vues, le résultat dépend déjà de la forme')
import csv,sys
sys.path.insert(0,'sources')
from silhouettes import carve, SHAPES, voxels, occupied
h=np.load('out/poses_B_101_1.npz')
centres=dict(zip(h['sobol'],h['optique'][:,:3,3]-h['objet']))
for l,name in enumerate(('ellipsoide','lobes')):
    shape=SHAPES[name]
    for j,key in enumerate(('selection','nbv_selection')):
        lines=list(csv.DictReader(open('out/'+key+'.csv')))
        sel=[int(r['index_sobol']) for r in lines if r['bras']=='B' and r['seed']=='101' and r['cible']=='1' and r['depart_deg']=='0' and r.get('forme',name)==name][:4]
        points=voxels(50);truth=occupied(points,shape)
        live=np.ones(len(points),bool)
        for k in sel:live&=carve(points,centres[k],shape)
        cut=(live.astype(int)+truth.astype(int)).reshape(50,50,50)[:,25,:]
        x=41+132*(2*l+j);y=278
        t(x+57,407,['Angles','NBV'][j],9,navy,'b','C')
        box(x,y,114,114,'#F1F4F7')
        for z in range(50):
            line0=cut[:,z]
            starts=np.flatnonzero(np.r_[True,np.diff(line0)!=0,True])
            for a,b in zip(starts[:-1],starts[1:]):
                if line0[a]:box(x+a*2.28,y+z*2.28,(b-a)*2.28,2.31,[white,'#ED9853',teal][line0[a]])
        t(x+57,261,('%.2f'%float(100*truth.sum()/live.sum())).replace('.',',')+' %',10,navy,'b','C')
para(232,'Coupe XZ à Y = +0,5 mm. Le vert représente l’objet, l’orange la matière prédite en trop. Les scores portent sur le volume entier. LeScan, cible 1, série 101, départ à 0°. À gauche, l’ellipsoïde. À droite, la forme à lobes.',37,521,8.85,12.7,slate)
title(178,'Comment la vue est choisie')
para(156,'Le programme lisse le volume encore compatible avec les masques reçus. Il projette ce volume lissé depuis les vues candidates et compte les voxels que chaque silhouette prédite écarterait. Il favorise aussi les directions éloignées des vues précédentes. Le choix utilise des voxels de 2 mm. Le score est calculé séparément à 1 mm.',37,521,9.3,13.3)
note(57,44,'À tester sur des objets inédits avec de vraies images. Une comparaison complète devra intégrer le coût du déplacement, les collisions et les erreurs de segmentation.')
C.showPage()
start(5,'05    PROTOCOLE','Ce qui doit encore être validé')
title(714,'01    Deux points de référence distincts chez CamBot')
para(692,'Dans le repère zed_mini_mount, les centres optiques publiés sont à X = +56,507 mm et Y = ±31,5 mm. Le solveur IKPy ajoute sa cible à X = −30 mm. Les deux conventions diffèrent donc de 86,507 mm. Le bord avant du STL est cohérent avec le premier choix. Il ne prouve pas la position du centre de projection réel.')
para(617,'En conservant les mêmes axes et en changeant uniquement l’origine, la cible 1 passe de 93,75 cases au milieu URDF à 124,75 au point logiciel, avant filtrage des obstacles. Le capteur gauche donne 92,00. Les résultats principaux prennent le milieu URDF.',37,521,9.5,13.5,slate)
title(554,'02    Les conditions communes et leurs limites')
para(530,'Champ de 70° × 54°, distance de 105 à 270 mm, sphère entière cadrée, caméra au-dessus du centre. Garde de 3 mm sous les liens mobiles, marge objet de 2 mm, neuf rayons de visibilité et exclusion des replis extrêmes. Les ensembles de maillages diffèrent. Aucune vérification exhaustive des auto-collisions, des câbles ni des trajectoires.')
para(455,'Le solveur de visée hors ligne de LeScan retrouve 118 des 120 poses connues à partir du milieu des limites, 119 avec une pose voisine. Les deux essais combinés couvrent les 120 cibles à 0,5 mm et 0,5° près. Le roulis, les collisions et la continuité ne font pas partie du critère de convergence.')
title(383,'03    Le coût dépend de ce qui est déjà disponible')
para(359,'Pour un SO-101 équipé de sa caméra, LeScan conserve six servos et le contrôleur. Deux pièces totalisent 26,71 cm³ de matière pleine équivalente, soit environ 33 g avec une densité supposée de 1,24 g/cm³. À 20 €/kg, cela représente 0,66 € théoriques hors supports, pertes et visserie. Le coût réel dépend du tranchage.')
para(285,'La référence standard réutilise la pince et demande un support si celui-ci manque. CamBot est un bras complet à sept pièces imprimées. LeRobotDepot affiche environ 110 € hors caméra. Ce montant de catalogue n’est pas le surcoût d’une conversion.',37,521,9.4,13.4,slate)
title(220,'04    Sources et reproductibilité')
repo='https://github.com/open-thought/cambot/blob/cd5d4c426df5264c8784246da7a2f0d0cb2eb4b5/'
link(197,'CamBot   /   URDF et repères optiques   •   cd5d4c4',repo+'urdf/cambot.urdf')
link(180,'CamBot   /   solveur IKPy, lignes 33 à 37 et 113 à 141',repo+'cambot/teleop/ik_solver.py#L33-L141')
link(163,'CamBot   /   guide de montage et références des moteurs',repo+'docs/BUILD_GUIDE.md')
link(146,'LeRobotDepot   /   Vision and teleoperation', 'https://github.com/maximilienroberti/lerobotdepot#catalog-cambot')
para(119,'LeScan reprend le guide V1 et les références SO-101 de TheRobotStudio. Le script reproduit les six résultats A/B du guide pour la graine 101. Les fichiers URDF, paramètres, scripts, distributions et résultats sont inclus dans le dossier joint. Les vues synthétiques ne constituent pas une validation physique.',37,521,9.2,13)
C.showPage();C.save()
