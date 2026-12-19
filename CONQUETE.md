# CONQUÊTE — suivi du projet

## État
| Étape | Statut |
|---|---|
| 0 — Add-on Blender (`etape0_blender/`) | **abandonné** (décision du 19/12/2026), code gardé pour archive |
| 1 — Environnement | à faire |
| 2 — Systèmes Verse | à faire |
| 3 — HUD | à faire |
| 4 — Personnages | à faire |
| 5 — Finitions | à faire |

## Méthode pour les modèles 3D et les images
- Plus d'add-on maison. Pour chaque modèle 3D ou image : Claude écrit le prompt, l'utilisateur le passe à **ChatGPT**
  (meilleur modèle dispo, accès « Astra »), puis renvoie le résultat à Claude, qui vérifie qu'il est prêt pour UEFN.
- Style de toute l'île : **médiéval-fantastique coloré**, lisible, à la Fortnite.

## Règles de travail (cloud)
- Aucune clé API, aucun service externe payant : travailler comme en local.
- Rien qui tourne en continu : pas de tâche planifiée, de boucle, de webhook ni de serveur laissé allumé.

## Choix techniques (encore valables sans l'add-on)
- **Échelle** : 1 unité Blender = 1 m = 100 cm UEFN. Export FBX « FBX Units Scale ». Pivot au sol, au centre.
  Repères : joueur 1,9 m, étage 3,2 m, case Fortnite 5,12 m.
- **Matériaux partagés** `M_CQ_*` (Pierre, Bois, Platre, Toit, Roche, Mousse, Metal, Sombre, Banniere) : les mêmes pour tous
  les modèles. La couleur propre à chaque modèle est dans les **couleurs de sommets** (`Col`), multipliées dans le matériau UEFN.
  → `M_CQ_Toit` et `M_CQ_Banniere` pourront prendre la couleur du joueur.
- **UV** : projection boîte en espace monde, 1 répétition = 2 m → densité de texel identique partout, textures tuilables.
- **Collisions** : `UCX_<nom>_NN` = enveloppes convexes des volumes du blocking.
- **LOD** : LOD1 (50 %) et LOD2 (20 %) en FBX séparés. Alternative : Nanite à l'import.
- **Passes** : chaque passe relit les volumes de la passe 1 par leur rôle (`cq_role`) → une retouche à la main du blocking est
  gardée par les passes suivantes.
- **Image → modèle** : l'add-on ne « comprend » pas une image (pas d'IA dans Blender). Il en tire la palette et l'affiche
  derrière le modèle ; le bouton « Copier le prompt IA » fait produire à ChatGPT un JSON de réglages à coller dans « Texte ».

## Limites UEFN annoncées (à garder en tête)
- La carte partagée ne survit pas au serveur ; seule la progression perso (Verse `persistable`) est sauvegardée.
- Nombre de gardes IA limité par serveur → armée par joueur plafonnée (ordre de grandeur 5 à 10 à 16 joueurs, à mesurer).
- Combat « à la Elden Ring » : faisable pour les PNJ et les boss ; pour le joueur, UEFN ne permet pas de remplacer
  entièrement ses mouvements → approximation (endurance en Verse, esquive et parade via objets et appareils). À valider à l'étape 4.
- Un royaume hors ligne ne peut pas être attaqué (il n'existe que pendant la connexion).

## Noms
- Modèles : `SM_<Type>_<Variante>_<Lettre>` (ex. `SM_Maison_Colombage_A`). Collections Blender : `<nom>.P1_Blocking` … `.P4_Final`.
- Add-on : `etape0_blender/conquete_gen/` (`core.py` outils/finitions/export, `gens.py` générateurs, `spec.py` références).
- Ajouter un type = 3 fonctions `x_p1/x_p2/x_p3` dans `gens.py` + une ligne dans `GENS` et `CHAMPS`.

## Prochaine action
Étape 1 : concept art de la carte via ChatGPT → plan des régions → kit de pièces modulaires.
