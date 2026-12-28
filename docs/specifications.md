# Cahier des charges fonctionnel · V1

## Usage

Une personne gère sa sélection depuis une seule playlist YouTube. Son serveur conserve une copie des morceaux disponibles et les envoie aux PC Windows et au téléphone Android. Chaque appareil lit ses propres fichiers avec le lecteur de son choix, même sans réseau et serveur éteint.

Exemple de parcours : un titre est ajouté depuis le téléphone pendant que le PC est éteint. Au prochain contrôle, le serveur recherche sa source audio autorisée. Si elle est disponible, il prépare le fichier et le transmet au téléphone. Le PC récupère le même fichier à sa prochaine connexion. Retirer le titre de la sélection doit ensuite le retirer de tous les appareils.

## Comportements attendus

| ID | Besoin | Critère de recette |
|---|---|---|
| F01 | Suivre une playlist toutes les 30 minutes par défaut | L’intervalle est configurable. Une lecture complète couvre aussi les playlists de plus de 50 entrées. |
| F02 | Ajouter automatiquement les morceaux disponibles | Un fichier fourni ou une source autorisée associée permet l’import. Sans correspondance, le titre reste en attente avec un motif visible et sera réessayé. |
| F03 | Éviter les doublons | Deux occurrences du même identifiant produisent un fichier. Deux vidéos distinctes de même titre restent distinctes. |
| F04 | Écouter hors connexion | Le fichier M4A contient de l’audio AAC et se lit en mode avion sur Android et sans réseau sur Windows. |
| F05 | Classer les fichiers | Le lecteur affiche le titre nettoyé, l’artiste et l’album lorsqu’ils sont identifiables. Une pochette manquante ne bloque rien. |
| F06 | Répercuter les retraits | Après confirmation automatique de l’absence de la dernière occurrence, le serveur supprime le fichier géré. Les clients connectés appliquent le retrait, les autres le font à la reconnexion. |
| F07 | Réintégrer un morceau | Après retrait puis réajout, le fichier est recréé si sa source reste disponible. L’historique ne bloque pas cet import. |
| F08 | Synchroniser sur réseau mobile | Android reçoit les fichiers en Wi-Fi et en 4G/5G via WireGuard. Un changement de réseau temporaire ne nécessite aucune nouvelle association. |
| F09 | Isoler les changements locaux | Une suppression sur un PC ne touche ni le serveur ni le téléphone. Le client peut rétablir sa copie avec Syncthing. |
| F10 | Préserver la bibliothèque en cas d’erreur | Playlist inaccessible, lecture partielle, résultat vide inattendu ou retrait massif suspendent les suppressions. Le motif est consultable. |

## Règles et limites de la recette

- La playlist est la référence pour la sélection. Son ordre n’a pas d’effet sur le stockage. Un retrait concerne uniquement les copies gérées, jamais les originaux fournis.
- Une vidéo signalée indisponible avec son identifiant conserve son fichier. Si elle disparaît totalement de la réponse, le système ne peut pas toujours distinguer cette disparition d’un retrait volontaire. Les protections retenues pour la simulation sont décrites dans le [dossier technique](architecture.md#retraits).
- Vider volontairement toute la playlist exige une validation locale explicite. Cette exception protège contre une perte totale sur une réponse erronée.
- L’objectif est de limiter l’action courante à l’ajout dans la playlist. La disponibilité d’une source audio autorisée pour chaque titre reste à valider. Le lien YouTube seul ne garantit pas cet import.

## Hors périmètre

Streaming, lecteur dédié, synchronisation des favoris, historique, reprise de lecture, gestion de plusieurs playlists et interface web métier.

[Architecture et plan de tests](architecture.md) · [Accueil](../README.md)
