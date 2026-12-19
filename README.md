# IA-Claude

## IA 3D locale : ComfyUI + Hunyuan3D 2.1

Installe sur ton PC Windows une IA qui transforme **une image en modèle 3D** (`.glb`), 100 % en local et gratuitement.

### Ce qu'il te faut
- Windows 10 ou 11
- Une carte graphique **NVIDIA** avec **8 Go de VRAM ou plus** (pilote à jour)
- Environ **25 Go** d'espace libre
- Une connexion internet pour l'installation (environ 9 Go à télécharger)

### Installation (une seule fois)
1. Télécharge ce dépôt : bouton vert **Code** > **Download ZIP**, puis décompresse-le.
2. Ouvre le dossier `installateur-3d` et double-clique sur **`INSTALLER.bat`**.
   Si Windows affiche « Windows a protégé votre ordinateur », clique sur **Informations complémentaires** > **Exécuter quand même**.
3. Attends : le script installe tout seul ComfyUI, le modèle Hunyuan3D 2.1 et le workflow 3D dans `C:\IA-3D`.
   Si la connexion coupe, relance `INSTALLER.bat` : il reprend là où il s'était arrêté.

À la fin, ComfyUI s'ouvre dans ton navigateur et un raccourci **IA 3D (ComfyUI)** est créé sur le Bureau.

### Créer un modèle 3D
1. Lance **IA 3D (ComfyUI)** depuis le Bureau (le navigateur s'ouvre sur http://127.0.0.1:8188).
2. Dans le panneau de gauche, ouvre **Workflows** > **Modele 3D - Hunyuan3D 2.1**.
3. Dans le bloc **Load Image**, charge ton image (un seul objet, fond uni de préférence).
4. Clique sur **Run**. Le modèle s'affiche dans l'aperçu 3D et est enregistré dans
   `C:\IA-3D\ComfyUI_windows_portable\ComfyUI\output\3d\`.

Le fichier `.glb` s'ouvre dans Blender, Windows Visionneuse 3D, Unreal/UEFN, Unity, etc.

### À savoir
- Le modèle produit une **forme sans texture** (maillage gris). Les textures pourront être ajoutées ensuite dans Blender.
- Pour partir d'un texte, génère d'abord une image de l'objet (avec n'importe quel générateur d'images), puis donne-la au workflow.
- Installer ailleurs que `C:\IA-3D` : dans PowerShell, lance `.\install.ps1 -Dossier "D:\IA-3D"`.
