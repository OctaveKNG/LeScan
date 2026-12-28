# Provenance des modèles

## CamBot

[open-thought/cambot](https://github.com/open-thought/cambot/tree/cd5d4c426df5264c8784246da7a2f0d0cb2eb4b5) • licence Apache 2.0 incluse dans `inputs/CamBot/LICENSE`. Les fichiers d’origine de cette révision sont identifiés par leurs identifiants de contenu Git dans `inputs/CamBot/Git.json`. L’URDF original et les sept STL sont conservés sans modification.

La copie `inputs/CamBot/urdf/cambot_metres.urdf` a été créée pour cette comparaison. Elle applique un facteur de 0,001 aux maillages et ajoute un repère optique médian. Le code lit l’URDF original, convertit les translations en mm et traite les STL comme des mm. Le [solveur amont](https://github.com/open-thought/cambot/blob/cd5d4c426df5264c8784246da7a2f0d0cb2eb4b5/cambot/teleop/ik_solver.py#L33-L141) est cité pour son point cible. Son implémentation ne fait pas partie du calcul.

## SO-101 Follower et LeScan

[TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) • licence Apache 2.0 dans `inputs/SO101/LICENSE`. La liste d’origine des références et la notice du prototype V1 sont reproduites dans `inputs/SO101/SOURCES.txt` et `inputs/SO101/NOTICE.txt`. Elles décrivent le dossier de fabrication complet. Seuls les éléments utiles à l’étude sont repris ici.

L’URDF SO-101 et les treize maillages d’origine sont conservés. Le fichier dérivé `inputs/SO101/geometrie.npz` regroupe des triangles en mm par solide cinématique. Les groupes part0 à part4 sont issus des visuels URDF. Le groupe stock combine l’effecteur standard avec le support officiel, la caméra modélisée et son servo. Les groupes fixed et move proviennent de l’assemblage LeScan V1. La méthode de préparation correspond aux fonctions stdpart et main de `sources/couverture.py` dans le dossier de fabrication V1.

L’URDF de LeScan reprend la V1 avec chemins adaptés. Il remplace la pince par l’adaptateur et l’étrier, définit l’inclinaison de la caméra et ses repères. Les rendus proviennent de l’assemblage V1. Aucun lien avec les auteurs de CamBot ou du SO-101 et aucune approbation de leur part ne sont revendiqués.
