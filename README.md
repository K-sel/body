# body

Corps humain en 3D pour localiser précisément une douleur : on choisit une vue ou un mode focus, on pose des points et on les copie pour les envoyer à son physio.

Site : https://k-sel.github.io/body/

## Utilisation
- Sur mobile, toucher un muscle ouvre son menu (« Poser un point ici », masquer, transparence légère, afficher seulement ce muscle, isoler un côté, ouvrir ou masquer le groupe). À la souris, un clic met le muscle en surbrillance (comme l'appui long sur mobile) et le clic droit ouvre ce menu.
- Toucher deux fois rapidement, ou double-cliquer : pose un point.
- Appui long : affiche le nom du muscle ; glisser en gardant le doigt passe d'un muscle à l'autre ; relâcher ne fait rien.
- Menu cube (vues) : Corps/Squelette, côté, « Région seule » ou « Corps entier », puis les régions (tête, cou et nuque, épaule, bras et coude, avant-bras et main, thorax et abdomen, dos, bassin et hanche, cuisse et genou, jambe et pied). Chaque région propose ses vues et des modes focus nommés (muscles de la mastication, profonds de la nuque, fléchisseurs de la hanche…). En « Région seule », le reste du corps est masqué.
- Mes modes : « ＋ Créer un mode » pour choisir ses propres muscles et nommer le mode. Les modes sont gardés dans le navigateur (localStorage) et ne quittent pas l'appareil.
- Menu calques : région > loge > muscle, avec recherche (anciens noms acceptés : péronier, fessier, couturier…).
- Menu épingle : liste des points, copie, effacement. Les points restent dans le navigateur (localStorage) ; rien n'est envoyé ni stocké dans ce dépôt.
- En haut à droite, Retour et Avancer : annuler ou refaire la dernière action (vue, région, mode, muscles affichés). En haut à gauche : tout remettre à zéro, après confirmation. Les menus sont en bas à droite.

## Organisation anatomique
Régions et loges suivent la Terminologia Anatomica 2 et la « Liste des muscles du corps humain » de Wikipédia FR, avec Kenhub, TeachMeAnatomy, StatPearls et IMAIOS ; les quatre couches des muscles de la face suivent Freilinger et al. (1987). Table complète : `dev/za_layout.py` (elle garde aussi un ordre de profondeur par région, utilisé pour trier les listes).

Absents du modèle Z-Anatomy (vérifié dans `Startup.blend`) : semi-épineux de la tête, muscles du périnée (bulbo-spongieux, ischio-caverneux, transverses), petit psoas, articulaire du genou (seules ses insertions existent), court palmaire, subcostaux, muscles auriculaires. Z-Anatomy ne contient pas la direction des fibres.

## Contenu
`index.html` est autonome (three.js r128, OrbitControls et modèle intégrés). Les sources sont dans `dev/` :
- `coretti_export.py`, `coretti.py` : crâne et dents de Mariano Coretti (22 os et 32 dents séparés), recalés sur le crâne Z-Anatomy (similitude sur les centroïdes des os homologues puis ICP ; écart médian de surface 2,6 mm) et décimés à environ 25 %. Les deux côtés sont des pièces réelles, sans miroir.
- `za_export2.py`, `za_patches.py` : export des maillages (os : maillage évalué, modificateurs appliqués) et des repères osseux depuis `Startup.blend` de Z-Anatomy (Blender en module Python, `bpy`).
- `convert_za2.py`, `za_names.py`, `za_layout.py` : sélection, noms français, régions, loges, ordre de profondeur, couleurs, alignement (similitude qui conserve le plan sagittal, pour que le miroir gauche rejoigne les structures médianes), décimation (pyfqmr ; os Z-Anatomy en pleine résolution), positions au quart de millimètre, repères. Crâne Coretti : `SKULL=coretti.npz`.
- `app.html` : l'application ; `build.py` assemble `index.html`.

## Licences
- Modèles 3D : [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (CC BY-SA 4.0), dérivé de [BodyParts3D](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html), © The Database Center for Life Science. Les données du modèle intégrées dans `index.html` (sélection, simplification, recoloration, noms français) sont partagées sous la même licence, CC BY-SA 4.0.
- Crâne et dents : « Study and implementation of a decomposable virtual skull in 54 anatomically correct elements », thèse de Mariano Coretti (Université de L'Aquila), CC BY 3.0, « Created by Mariano Coretti. » ([Blender Artists](https://blenderartists.org/t/high-quality-skull-free-asset-download/1100360), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:High_quality_skull.stl)). Recalé et simplifié ; redistribué ici sous CC BY-SA 4.0 avec le reste du modèle.
- three.js et OrbitControls : licence MIT.
