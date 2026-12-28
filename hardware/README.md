# LeScan • SO-101 Follower • Vision Wrist V1

Prototype numérique provisoire, figé le 28 décembre 2026. Commencer par Guide_V1.pdf puis Plan_interfaces.pdf. Utiliser uniquement les deux STL de la racine pour le tranchage en millimètres. Les fichiers dans robot et references servent à la simulation ou à la régénération.

**Aucun fichier de commande.** Aucune course n'est homologuée sur un servo physique. Garder les pièces de la pince, la visserie par côté, les repères et la calibration d'origine. Ne pas appliquer la commande de pince à l'étrier.

## Reproduire les solides

La génération a été conçue pour Linux x86-64, Python 3.12.16 et g++ 14 (C++17). Blender 4.3.2 est facultatif pour les vues. Préparer un environnement virtuel une fois dans une copie du dossier hardware, avec des paquets locaux ou le dépôt Python habituel.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
~~~

Modifier parametres.json puis exécuter depuis le dossier hardware, dans la copie de travail.

~~~sh
python regenerer.py --tout
~~~

La commande sans option produit déjà les deux STEP, les deux STL, Assembly.step, l'URDF, les contrôles d'accès, d'insertion, de relecture et d'orientation. Avec --tout elle ajoute les contacts au neutre, le balayage et la comparaison de couverture. Ajouter --rendus pour Blender. Les résultats écrasent les exports précédents. Les PDF, les notes et les données des itérations historiques restent ceux de la V1. Pour le contrôle volumique supplémentaire, lancer ensuite `python sources/interferences.py`. Vérifier les résultats numériques après chaque modification, même si les exports ont réussi.

La compilation du petit moteur de distance est automatique dans tmp. Les scripts ne communiquent avec aucun matériel. Un avis SciPy de singularité d'Euler pendant l'export URDF correspond au choix d'une écriture de la même rotation. Le script relit les matrices.

## Paramètres de la caméra en mm

| Clé | Signification et provenance |
| --- | --- |
| carte | Dimensions X, Z et épaisseur. 32 × 32 déclaré. Épaisseur 1,6 supposée. |
| entraxe | Pas X puis Z sur la carte, équivalents des deux axes du dessin du PCB. 27 × 27 relevé sur le support officiel, à mesurer sur le PCB. |
| trou_carte, passage_M2 | Ø réel supposé 2,2 du PCB, Ø de fabrication 2,35 des passages M2 dans A et B. Le support STEP de référence est à 2,0. |
| objectif_xz, objectif_DH | Décalage de l'optique dans la carte et diamètre maximal / longueur hors carte. Le fût détaillé reste un gabarit. |
| composants_XHZ | Bloc arrière centré, largeur X, profondeur vers +Y, largeur Z. Ne décrit pas les composants en bord de carte. |
| prise_XHZ, prise_bord, prise_z | Volume fiche comprise, abscisse positive du bord de sortie, déport Z. Le bord intérieur est à prise_bord moins la largeur. |
| sens_sortie_X | +1 ou −1. Retourne la prise, la découpe et le guide. Une prise normale au PCB demanderait de remanier le chemin dans scene.py. |
| distance_dos, entretoise, cadre_ep | Distance radiale du dos PCB, longueur de l'entretoise et épaisseur du cadre. La distance d'appui du cadre vaut distance_dos moins entretoise. |
| cable_D, cable_decalage, guide_X, boucle_R | Ø, distance centre du câble / dos de carte, abscisse de la bride, rayon à la fibre moyenne. Boucle paramétrique de quatre quarts de cercle, rayon inférieur à la demi-distance entre l'axe du câble et le pivot. |
| champ_HV | Champ horizontal puis vertical en degrés. |
| jeu_flanc, jeu_fond | Jeu de chaque côté du STS et jeu contre le fond de A. La face de palonnier est un contact de serrage. |
| passage_M3, lamage_M3, lamage_M2 | Passages des oreilles et logements de tête imprimés. Les trous de J5 sont hérités de la référence et restent fixes. |
| vis_carte, ecrou_plats | Longueur sous tête et ouverture de clé des écrous de la carte. |
| buse, couche | Métadonnées de fabrication. N'agissent pas sur le solide. |

Les paramètres sont locaux à cette famille de cartes. La V1 suppose des dégagements de composants aux quatre coins, une fiche latérale et une optique compacte. Après tout changement, vérifier l'appui des entretoises, l'accès aux écrous, le passage de la prise, la distance à la bride et les sections résiduelles. Une augmentation importante de la carte ou du connecteur peut imposer de déplacer les nervures et les ouvertures dans sources/modele.py. Les valeurs d'outillage des tests et les gabarits de visserie sont ceux du prototype, sans ajustement automatique des tolérances.

## Structure et repères

- sources/modele.py construit les deux solides par opérations natives CadQuery. sources/scene.py crée les accessoires et l'assemblage. Les STEP sont des B-rep réimportables. Le paramétrage et l'historique constructif sont dans Python.
- sources/inspecter.py relit les quatre références et leurs faces. Le relevé brut est dans controles/origines.txt. Les coordonnées brutes sont celles de chaque STEP. Les sections et les cotes fonctionnelles sont rapportées à M sur le plan.
- M est centré sur J6 à mi-largeur du mors d'origine. Son axe +Z pointe vers le passif et −Y vers l'avant au neutre. Coordonnées M du STEP Follower = (x − 20,2, 24,349706 − z, y + 0,118214). Le STEP du mors est déjà dans M. Les STL d'origine en mètres sont multipliés par 1 000 pour ces calculs. Le mors mesure 22,3 × 92 × 48 mm sur le STEP et environ 22,298 × 91,995 × 48 sur le STL.
- Dans gripper_link, la transformation du repère de B vaut T(20,2 | −0,1 | −23,4 mm) Rx(90°) Rz(q6). Le même axe de rotation peut être défini à l'origine de l'ancienne articulation en déplaçant son origine de 18,9 mm le long de l'axe. J5 est inchangé. Le zéro de conception reprend la direction longitudinale du mors au zéro géométrique ancien. L'indexation mécanique et la valeur d'encodeur à ce zéro restent à établir.
- Le STEP d'ensemble présente le berceau J4, les deux servos distaux et leurs interfaces. Il correspond à J5 ≈ +2,789° dans la convention URDF. Les servos, palonniers et vis sont des volumes simplifiés, sans filet. Le gabarit J5 est ajusté au berceau STEP par soustraction. Pour les balayages, les STL Feetech fournis priment sur ces représentations. Le robot complet est accessible via robot/vision.urdf.
- Dans tilt_link, camera_link est au milieu de la face arrière du PCB. Son avant est −Y de M, sa gauche −Z et son haut +X. L'origine optique nominale est (0, −67,6, 0) mm, à l'avant du fût, avec droite +Z, bas −X, avant −Y. Le centre de projection réel, les intrinsèques, la distorsion, le roulis de la carte et la transformation main-caméra sont à calibrer.
- La plage URDF de camera_tilt est ±π/2 pour visualisation uniquement. Les coefficients effort et vitesse sont des valeurs de syntaxe provisoires. Les inerties obsolètes de la pince sont retirées. Les disques du STL de J6 restent solidaires du boîtier dans cette visualisation. Les fixations de détail sont dans le STEP. L'enveloppe USB est seulement visuelle dans l'URDF.
- sources/robot.py vérifie J1 à J5, les chemins, la pose optique en cinq configurations et l'inversion des transformations d'impression. Pour A, la rotation d'impression est Ry(−90°), translation verticale 36,5 mm. Pour B, Rx(+90°), puis 47 mm. Les fichiers en mm sont référencés à l'échelle 0,001 dans l'URDF. Garder les dossiers voisins.

## Lire les contrôles

- controles/balayage.csv contient la grille et ses raffinements. J4, J5, J6 sont en degrés. Les distances en mm sont plafonnées à 8. Zéro indique un contact ou un croisement de surfaces. Les deux dernières colonnes donnent la profondeur axiale de la première intersection du champ, tout le robot puis uniquement le poignet et la boucle. 500 signifie libre jusqu'à cette profondeur. fixes.csv examine séparément l'adaptateur et les éléments fixes.
- sources/dist.cpp calcule la distance entre surfaces triangulées en parcourant deux arbres de boîtes. Tests sommet-face, arête-arête et traversée de face. Un recouvrement par inclusion totale sans croisement peut lui échapper. Le contrôle volumique STEP au neutre est complémentaire. Les tolérances de facettisation et les incertitudes physiques dépassent les dernières décimales des sorties.
- Les portées du palonnier et les filets sont fonctionnels. Pour le STS de J6, les triangles du groupe central sont retirés suivant le rayon et la cote axiale de leur centre de gravité. Pour J5, le disque est écarté du contrôle de la face d'appui de A. Les têtes externes des vis de B sont incluses. Les queues filetées engagées ne constituent pas des obstacles pendant la rotation.
- L'accès outil est une vérification par cylindre libre jusqu'à 0,04 ou 0,05 mm avant le siège. Le minimum de cette colonne est souvent cette distance axiale choisie. Ce nombre ne représente pas une tolérance radiale. Les outils et les longueurs de tige réels restent à contrôler. La visserie n'a pas de modèle de serrage.
- Le fichier contacts_neutre.txt liste aussi des contacts normaux et des recherches plafonnées. Les fichiers historiques avant_degagement.txt et apres_degagement.txt montrent une expérience ciblée avec une boîte de fiche. La validation finale est celle du balayage complet. Le fichier comparatif_final.csv et les directions de vues sont des estimations statistiques sans planification de trajectoire.
- Le collier est un gabarit présent dans le STEP et le balayage, absent de l’URDF. Les modèles du départ du bus s'arrêtent à Z = 32 mm et de l'USB à Z = 80 mm. Le trajet jusqu'au bras et à l'ordinateur, le serrage du collier, la torsion, l'élasticité, la gravité et les frottements ne sont pas simulés. Aucune conclusion de sécurité ne découle de ces données.

## Vues et versions

Le complément `python sources/bras.py` après la génération produit la vue bras_complet avec Blender, à J6 = −50°. La vue arriere masque les servos pour rendre la prise et la bride visibles. Les arrondis et les matériaux ajoutés dans Blender sont visuels. Les deux vues limites illustrent l'orientation de B par rapport à A. La posture de J5 retenue pour toutes les images du sous-ensemble est celle du STEP. Le balayage indique quelles postures du bras entier provoquent effectivement les contacts.

Les sauvegardes de développement ont été conservées à part pour éviter de confondre les anciennes versions et les deux STL de fabrication. Le journal controles/iterations.md reprend les corrections et les critères de contrôle au montage. Les fichiers sources et le dossier references permettent de reconstruire la version livrée. Les vues de cette version sont publiées au format JPEG dans le dossier docs à la racine du dépôt.
