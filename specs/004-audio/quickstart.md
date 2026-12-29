# Recette prévue après réalisation de 004

Les commandes audio et leurs tests restent à implémenter. Aucun morceau personnel ni clé réelle dans la CI.

## Recette automatisée

Depuis la racine du dépôt, avec Python 3.11.16. Le banc de test crée ses dossiers privés, son verrou et une table fictive. Il remplace la lecture distante de 003, produit des signaux de test non musicaux en fichiers temporaires et injecte les défaillances.

Sur Debian Bookworm, installer le paquet `ffmpeg` dans l’environnement de test puis vérifier les versions et lancer deux fois la suite.

```text
ffmpeg -version
ffprobe -version
python -B tests/run.py
python -B tests/run.py
```

Sur Windows, lancer deux fois `python -B tests/run.py` avec le même Python pour les tests portables, notamment noms, règles de classement, simulations et erreurs sous doublures. Les essais réels des outils serveur constituent une suite Debian obligatoire, sélectionnée explicitement par la CI sur cette plateforme. Aucun test ignoré dans une suite chargée.

| Scénario | Résultat attendu |
| --- | --- |
| AAC-LC compatible, WAV PCM et fichier corrompu présenté en premier | Deux publications, un échec motivé, paquets AAC identiques, originaux inchangés |
| Titre local, titre de secours, aucun titre, deux homonymes, une occurrence répétée | Priorités et noms du [contrat](contracts/audio.md), aucun doublon ni commentaire privé |
| Rejeu, modification de source, remplacement explicite et répétition de la demande | Aucun nouvel encodage ordinaire, une seule nouvelle révision ciblée, ancien accord refusé |
| Panne avant publication, interruption après exposition, espace insuffisant, cible étrangère | Ancienne ou nouvelle copie complète, reprise sans doublon et aucun écrasement étranger |
| Réajout après retrait simulé dans la fixture | Une publication si la source reste disponible |
| Lecture incomplète, verrou occupé, outils absents, diagnostic contenant une valeur témoin | Aucun ajout, aucune fuite et code prévu |

Pour les scénarios de reprise, conserver le même dossier temporaire entre les passages d’un même test. Comparer les empreintes des fichiers, les révisions et le nombre d’appels aux outils. Deux exécutions indépendantes de la suite vérifient sa reproductibilité.

## Recette privée sur appareils

Après validation des droits, préparer une bibliothèque vide isolée, un espace temporaire privé et les [variables du contrat](contracts/audio.md). Désactiver toute distribution. Lancer `python -B -m music_sync.audio` sur le serveur avec deux sources autorisées, puis relancer à l’identique. Attendre deux publications puis deux conservations. Sur cette seule bibliothèque d’essai, utiliser `python -B -m music_sync.audio --replace ALIAS REVISION` avec les valeurs de la copie choisie après modification de sa source.

Copier manuellement les deux résultats validés sur Windows et Android. Couper le réseau Windows et activer le mode avion Android. Lire chaque fichier du début à la fin, vérifier le son, la durée et les informations du lecteur. Consigner quatre verdicts, la plateforme, la version du lecteur et les éventuelles réserves sans nom de fichier ou donnée personnelle. Laisser F04 ouvert tant que cette preuve manque.
