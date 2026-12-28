# LeScan • Étude A/B/C

Commencer par **[LeScan_comparatif_ABC.pdf](LeScan_comparatif_ABC.pdf)**. Les pages 1 et 2 présentent les résultats par cible. La page 3 compare la cinématique et la reconstruction. La page 4 décrit le choix adaptatif des vues et la page 5 rassemble hypothèses et limites.

**Dossier de simulation hors ligne.** Les maillages de ce dossier sont en repères d’assemblage. Pour imprimer les deux pièces, utiliser les deux STL à la racine de [hardware](../hardware) après contrôle des cotes réelles. Aucun fichier ne pilote de servomoteur.

## Les trois configurations

| Code | Modèle | Définition du point de vue |
| --- | --- | --- |
| A | SO-101 Follower, pince au zéro géométrique | Support 32 × 32, inclinaison nominale de 25°, cinq axes agissant sur la vue |
| B | LeScan V1, deux pièces remplaçant la pince | Axe transverse J6, centre optique à 67,6 mm du pivot, inclinaison de −90° à +90° en simulation |
| C | CamBot | Caméra monoculaire virtuelle au milieu des capteurs de l’URDF, roulis J6 autour de la visée |

Le même sténopé est utilisé sur chaque bras. Les dimensions et limites des bras restent celles des modèles, ce qui empêche d’attribuer tous les écarts à J6. Les codes B−90 à B90 désignent la même géométrie B avec une inclinaison constante. Ces neuf contrôles isolent l’influence de la répartition des tirages.

## Reproduire les calculs

Environnement testé sous Linux x86-64, Python 3.12.16 et g++ avec C++17. Depuis une copie du dossier benchmark, exécuter les commandes suivantes.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python reproduire.py
python bilan.py
```

Le dépôt contient les CSV. Les tableaux binaires de poses et les histogrammes sont régénérés par reproduire.py. Les calculs peuvent ensuite être relancés sans accès réseau. Ils écrasent les fichiers de résultats et la copie métrique de l’URDF CamBot. Le code C++ se compile dans tmp. Aucune bibliothèque compilée n’est fournie. Le calcul parallèle utilise jusqu’à quatre processus. Prévoir quelques minutes selon le processeur.

Le rapport est une édition figée des résultats. Son script facultatif, `python presentation/rapport.py`, utilise en plus ReportLab et les fontes DejaVu installées dans /usr/share/fonts/truetype/dejavu. Les cartes et les coupes sont recalculées depuis les fichiers de poses. Les tableaux et le texte du rapport sont ceux du protocole livré et doivent être revus si ce protocole change.

## Protocole

1. **Échantillonnage.** Quatre séries Sobol brouillées, graines 101 à 104, avec 2¹⁹ configurations par série et architecture, réutilisées aux trois positions. Les mêmes coordonnées unitaires sont projetées sur les limites URDF de chaque bras. Les centres des objets sont (230, 0, 25), (310, 60, 25) et (190, −110, 25) en mm dans le repère de base propre à chaque bras. Il n’y a pas de recalage entre deux bâtis physiques.
2. **Cadrage.** La sphère de rayon 25 mm tient dans le champ de 70° × 54°. Le centre de projection est au-dessus du centre de la sphère, à une distance de 105 à 270 mm. On impose 3 mm entre table et composants mobiles. Le pivot distal doit rester à plus de 95 mm de chacune des trois premières origines de la chaîne. C’est un filtre grossier des replis. Le jeu à la sphère est de 2 mm. Neuf rayons testent le centre et huit points périphériques à 23 mm dans un plan normal à la visée de l’objet.
3. **Couverture.** La position du centre optique vue depuis l’objet est classée par azimut et élévation dans 24 × 6 cases de 15°. On compte les cases ayant au moins une vue après filtrage. Une seconde grille divise le sinus de l’élévation en six intervalles égaux. Le tirage sans remise de 500 vues y est évalué par espérance hypergéométrique exacte. Une valeur vide ou NaN signifie moins de 500 vues disponibles. Aucune case vide ne prouve l’inaccessibilité d’une direction.
4. **Cinématique.** On différencie la position du centre optique divisée par 200 mm et le vecteur de visée dans les deux axes du plan image. Le rapport des valeurs singulières extrêmes de ce jacobien à cinq lignes décrit la sensibilité de cette tâche sans roulis imposé. Le seuil 0,01 est exploratoire. Les volumes parcourus sont des décomptes de cubes visités au-dessus de la table avant filtrage. Les taux de configurations mal conditionnées ne sont pas des taux de collision.
5. **Reconstruction.** Deux formes analytiques dans une boîte connue de 50 mm. Huit départs espacés de 45° en azimut visent une élévation de 45°. La référence prend la vue la plus éloignée de sa voisine la plus proche parmi les vues déjà choisies. Les silhouettes parfaites délimitent un volume par intersection de cônes. Les mesures d’IoU utilisent des voxels de 1 mm. Les grilles ne contiennent ni texture ni bruit, et les formes ont peu de concavités. Les comparaisons sont descriptives.
6. **Choix adaptatif.** La référence angulaire fournit une liste de 40 vues et la première vue commune. Le NBV recalcule à chaque étape un volume à 2 mm à partir des seules silhouettes acquises. Il en lisse l’occupation avec une gaussienne de 2,5 mm d’écart type et un seuil de 0,5. Pour chaque candidat, le nombre de voxels que sa silhouette prédite écarterait, augmenté de un, est multiplié par la distance à la direction déjà choisie la plus proche sur la sphère unité. Le score de reconstruction est toujours calculé séparément à 1 mm. Les deux méthodes emploient le même nombre de vues. Le temps de calcul et la longueur du trajet peuvent différer.
7. **Cinématique inverse.** Le solveur à moindres carrés bornés de LeScan vise la position et la direction. Les 120 tests accessibles de la série 104 sont tentés depuis le milieu des limites et depuis un voisin de la série 101. L’acceptation exige au plus 0,5 mm et 0,5° d’erreur. Les solutions restent à vérifier pour les collisions, le roulis et la continuité.

## Données dans out

| Fichier | Contenu |
| --- | --- |
| couverture.csv, aire_egale.csv | Cadrage, garde à la table, vues finales et deux découpages angulaires |
| espace.csv, verification.csv | Espaces bruts, distributions et contrôle du jacobien par différences finies |
| sensibilite.csv | Origines de CamBot au milieu des capteurs, au capteur gauche et à la cible du solveur, avant filtrage des obstacles |
| ablation.csv, espace_B0.csv, angles_fixes.csv | Neuf angles fixes de J6. Le fichier espace_B0 couvre lui aussi les neuf angles |
| repartition.csv | Part du budget concentrée à −90°, les autres points conservent le tirage libre |
| selection.csv, silhouettes.csv, silhouettes_moins90.csv | Indices choisis par la référence angulaire et résultats des intersections |
| nbv_selection.csv, nbv.csv | Décisions du NBV et écarts appariés par rapport à la référence angulaire |
| ik_lescan.csv | Erreurs par cible et initialisation du solveur |
| poses_*.npz | optique contient les matrices homogènes caméra vers base en mm, objet le centre de la cible, sobol les indices à partir de zéro, ratio le conditionnement inverse |
| sigma_*.npy | Histogrammes bruts du rapport des valeurs singulières sur 1 000 intervalles de 0 à 1 |

Les fichiers CSV sont en UTF-8 avec virgules comme séparateurs et points décimaux. Les angles des fichiers sont en degrés, les rotations du code en radians. Les URDF emploient des mètres. Voir NOTICE.md pour les références et les transformations des fichiers.

## Interprétation et suite expérimentale

Comparer d’abord B mobile à B à inclinaison fixe, notamment −90°, sur d’autres objets et d’autres positions. Cette valeur est une référence de simulation sélectionnée sur les mêmes cibles. Elle ne constitue pas un réglage matériel. L’échantillonnage uniforme ne prouve aucun avantage de l’actionnement sur cette référence. Une approche adaptative peut réserver une partie du budget aux vues présentant une forte incertitude et intégrer la longueur des déplacements.

Le protocole ne modélise ni la flexion des câbles ni les trajectoires. Les enveloppes géométriques varient entre robots et les auto-collisions ne sont pas toutes testées. La portée maximale et les scores de silhouettes ne permettent pas de conclure sur un scan RGB réel. Pour le protocole physique, mesurer les intrinsèques, calibrer les transformations main-caméra, vérifier l’indexation et les jeux du poignet, puis comparer des objets inédits à temps de capture et nombre de vues fixés.
