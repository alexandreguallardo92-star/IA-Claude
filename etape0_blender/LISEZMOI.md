# Add-on « Conquête » pour Blender (4.2 ou plus récent)

## Installer
Edit > Preferences > Add-ons > ▾ > **Install from Disk** > `conquete_gen.zip` > coche l'add-on.
Panneau : Vue 3D, touche **N**, onglet **Conquête**.

## Utiliser
1. **Référence** : un texte (`maison colombage 2 étages toit rouge`, `tour carrée créneaux 18 m`, `rocher pointu amas mousse`)
   et/ou une image, puis **Analyser**. Avec une image : **Copier le prompt IA** → colle-le dans ChatGPT avec l'image → colle le
   JSON reçu dans « Texte » → **Analyser**.
2. **Réglages** : corrige à la main si besoin. **Graine** ou **Variante** pour une autre version.
3. **Passes** 1 → 4. Tu peux retoucher le blocking à la main (déplacer, étirer) : les passes 2 à 4 suivent.
   Relancer une passe efface seulement les passes suivantes.
4. **Exporter FBX** → `SM_x.fbx` (avec collisions `UCX_`) + `SM_x_LOD1.fbx` et `SM_x_LOD2.fbx`.

## Importer dans UEFN
- Glisse le FBX dans le Content Browser. Options : *Vertex Color Import* = **Replace** ; *Auto Generate Collision* = **off**
  (les `UCX_` sont lues) ; *Build Nanite* au choix.
- Matériaux : à la 1re importation, garde les `M_CQ_*` créés ; ensuite réutilise-les (Search Location = All Assets).
  Dans chaque `M_CQ_*`, multiplie la texture par **Vertex Color**.
- LOD : ouvre le mesh > LOD Import > LOD 1 puis LOD 2 (inutile si Nanite).

## À essayer (validation de l'étape 0)
- [ ] `maison colombage 2 étages toit rouge` : passes 1 à 4, on voit chaque étape ; environ 3 700 triangles.
- [ ] `tour ronde 16 m toit conique`, puis `tour carrée créneaux`.
- [ ] `rocher pointu amas mousse`, puis **Variante** deux fois.
- [ ] Étirer le blocking d'une maison, relancer la passe 2 : la forme suit.
- [ ] Export puis import dans UEFN : bonne taille à côté d'un joueur, collision OK, couleurs visibles.
