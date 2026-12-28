![LeScan • Poignet caméra du SO-101 Follower](docs/hero.jpg)

<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <strong>Français</strong> &nbsp; | &nbsp; <a href="hardware/Guide_V1.pdf">Guide de montage</a> &nbsp;·&nbsp; <a href="hardware/Plan_interfaces.pdf">Plan coté</a> &nbsp;·&nbsp; <a href="benchmark/LeScan_comparatif_ABC.pdf">Comparatif</a></p>

# LeScan

LeScan transforme la pince du **SO-101 Follower** en poignet caméra pour étudier la reconstruction 3D active. Deux pièces imprimées suffisent pour réaffecter le moteur de pince à l’inclinaison d’une caméra USB de 32 × 32 mm. La conception conserve le contrôleur, les six servos STS3215 et les palonniers. Les éléments d’origine permettent de remonter la pince.

> [!IMPORTANT]
> **Prototype numérique V1.** La compatibilité physique, le comportement des câbles, les zéros moteur et la reconstruction à partir de photographies restent à vérifier. L’URDF sert à la visualisation. Ne pas appliquer les commandes de la pince à l’étrier.

| Bras complet | Inclinaison de la caméra en CAO |
| :---: | :---: |
| <img src="docs/bras_complet.jpg" width="460" alt="Bras avec caméra inclinée à −50°"> | <img src="docs/tilt.gif" width="460" alt="Balayage simulé de J6 de −90 à +90 degrés"> |

## Fabriquer deux pièces

| Pièce | Fonction | Impression | CAO |
| --- | --- | --- | --- |
| Adaptateur | Fixe le boîtier de J6 sur la sortie de J5 | [STL](hardware/Wrist_Adapter.stl) | [STEP](hardware/Wrist_Adapter.step) |
| Étrier | Porte la caméra et pivote sur les deux palonniers de J6 | [STL](hardware/Camera_Holder.stl) | [STEP](hardware/Camera_Holder.step) |

Ouvrir [l’assemblage STEP](hardware/Assembly.step), puis le [guide illustré](hardware/Guide_V1.pdf). Seuls les deux STL du tableau sont orientés pour le tranchage en millimètres.

![Vue éclatée du poignet](docs/eclatee.jpg)

1. Contrôler l’entraxe supposé de 27 × 27 mm, les trous Ø2,2 mm, l’épaisseur de 1,6 mm et les quatre surfaces libres Ø4,5 mm. Mesurer l’optique, les composants arrière et la fiche USB branchée.
2. Comparer les 36,4 mm entre les faces externes des palonniers, le pion passif et les têtes de vis avec le [plan coté](hardware/Plan_interfaces.pdf). Le modèle suppose une prise latérale de 9 × 8 × 9 mm et un câble Ø3,4 mm de rayon de courbure 17 mm.
3. Prévoir quatre vis M2 × 12, quatre écrous M2, quatre entretoises isolantes de 4 mm et un petit collier pour la caméra. Conserver la visserie du poignet. Ajuster [les paramètres](hardware/parametres.json) si nécessaire.
4. Vérifier les supports locaux dans le trancheur. Le profil de départ utilise une buse de 0,4 mm, des couches de 0,2 mm, cinq périmètres et 35 à 45 % de remplissage. Effectuer un premier montage à blanc hors tension.

| Orientation d’impression | Prise et reprise d’effort, servo masqué |
| :---: | :---: |
| <img src="docs/impression.jpg" width="460" alt="Les deux pièces sur leurs faces d’impression"> | <img src="docs/arriere.jpg" width="460" alt="Vue de l’arrière et du collier"> |

## Contrôles de la V1

Les [exports relus](hardware/controles/relecture.json) comptent un solide valide et une coque fermée par pièce. Le [balayage](hardware/controles/balayage.csv) couvre 8 463 configurations, dont 21 combinaisons de J4 et J5, avec J1 à J3 à zéro. Dans la plage simulée de −90° à +90°, le jeu mobile minimal atteint 1,05 mm. Le bras entre dans le champ sur 137 des 1 911 poses de la grille régulière. La boucle USB est une enveloppe rigide idéale.

Le [solveur hors ligne](benchmark/sources/ik_lescan.py) retrouve les 120 cibles accessibles en combinant deux initialisations, avec un seuil de 0,5 mm et 0,5°. Le test porte sur le centre optique et la direction de visée. Les déplacements entre poses et le roulis ne sont pas validés.

## Choisir les vues d’un objet

![Couverture des trois architectures pour la première cible](docs/maps.jpg)

Chaque colonne correspond à 15° d’azimut. L’élévation croît vers le haut. Les cases les plus foncées sont occupées dans les quatre séries. La figure montre la première cible. Le tableau donne les moyennes sur les trois positions.

| Architecture | Cases trouvées sur 144 | Rayon horizontal brut | IoU à 12 vues |
| --- | ---: | ---: | ---: |
| A · SO-101 standard | 81,25 | 418,5 mm | 96,36 % |
| **B · LeScan** | **105,17** | **472,5 mm** | **98,64 %** |
| C · CamBot | 86,50 | 531,0 mm | 98,57 % |

Le protocole emploie la même caméra monoculaire virtuelle et quatre séries de 524 288 poses par bras. Le rayon est mesuré avant filtrage des collisions. Pour CamBot, le point de vue correspond au milieu des capteurs de l’URDF. L’IoU mesure le recouvrement volumique obtenu avec les silhouettes parfaites de deux formes synthétiques. L’écart de 0,07 point à douze vues entre LeScan et CamBot ne permet aucune conclusion sur des images RGB réelles.

**Quel est l’apport du sixième axe ?** À budget de recherche égal, fixer J6 à −90° en simulation trouve 123,08 cases, davantage que le tirage uniforme. Ce résultat invite à comparer le poignet mobile avec cette référence sur des objets inédits. La [sélection adaptative](benchmark/sources/nbv.py) gagne 1,41 point d’IoU sur LeScan à quatre vues et en perd 0,24 à douze face à l’espacement angulaire.

## Reproduire les calculs

Depuis une copie du dépôt sous Linux, avec Python 3.12 et g++ compatible C++17, utiliser les commandes suivantes. La régénération remplace les exports.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r hardware/requirements.txt
python tools/check.py
python hardware/regenerer.py --tout
python benchmark/reproduire.py
python benchmark/bilan.py
```

Le [dossier mécanique](hardware/README.md) décrit le paramétrage et les repères. L’[étude comparative](benchmark/README.md) utilise une copie figée de la V1, indépendante des modifications CAO ultérieures. Consulter le [rapport complet](benchmark/LeScan_comparatif_ABC.pdf) et le [guide de contribution](CONTRIBUTING.md).

## Crédits et licences

Les références [SO-101 de TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100) et [CamBot d’open-thought](https://github.com/open-thought/cambot) conservent leurs licences Apache 2.0. Voir les [modifications du SO-101](hardware/NOTICE.txt), sa [licence](hardware/references/LICENSE), la [provenance des données](benchmark/NOTICE.md) et la [licence CamBot](benchmark/inputs/CamBot/LICENSE). Cette version ne déclare pas de licence supplémentaire pour les contributions originales de LeScan.
