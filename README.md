# body

Corps humain en 3D pour localiser précisément une douleur : on isole un côté, on choisit une vue ou un mode focus, on pose des points et on les copie pour les envoyer à son physio.

Site : https://k-sel.github.io/body/

## Utilisation
- Toucher une partie du corps isole ce côté ; toucher ensuite l'endroit douloureux pose un point.
- Appui long sur un muscle : son nom s'affiche ; glisser en gardant le doigt passe d'un muscle à l'autre.
- Menu cube : côté, vue d'ensemble, vues et modes focus par région.
- Menu calques : afficher ou masquer par région, groupe ou muscle, avec recherche.
- Menu épingle : liste des points, copie, effacement. Les points restent dans le navigateur (localStorage).
- Clic droit (ou appui long sur mobile) : masquer, transparence légère, afficher seulement ce muscle, isoler un côté, ouvrir ou masquer le groupe, retour.
- Mode squelette (menu cube) : os colorés par groupe ; origines (rouge) et terminaisons (bleu) des muscles.
- Tendons en blanc et cartilages articulaires en bleu clair, d'après les matériaux Z-Anatomy.
- Bouton ↺ : remet tout à zéro (vue, muscles, squelette, transparence, isolement).

## Contenu
`index.html` est autonome (three.js r128, OrbitControls et modèle intégrés). Les sources sont dans `dev/` :
- `za_export2.py`, `za_patches.py` : export des maillages et des repères osseux depuis `Startup.blend` de Z-Anatomy (Blender en module Python, `bpy`).
- `convert_za2.py`, `za_names.py` : sélection, noms français, groupes, couleurs, alignement, décimation (pyfqmr) et repères.
- `app.html` : l'application ; `build.py` assemble `index.html`.

## Licences
- Modèles 3D : [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (CC BY-SA 4.0), dérivé de [BodyParts3D](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html), © The Database Center for Life Science. Les données du modèle intégrées dans `index.html` (sélection, simplification, recoloration, noms français) sont partagées sous la même licence, CC BY-SA 4.0.
- three.js et OrbitControls : licence MIT.
