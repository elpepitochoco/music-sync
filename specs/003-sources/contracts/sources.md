# Contrat proposé · Contrôle ponctuel

## Entrées privées

Commande future `python -B -m music_sync.sources` sans argument. Lire `MUSIC_SYNC_PLAYLIST_ID`, `MUSIC_SYNC_API_KEY` (valeur non vide sans caractères de contrôle), `MUSIC_SYNC_SOURCE_DIR` et `MUSIC_SYNC_MAPPING_FILE` depuis l’environnement privé. Réutiliser `MUSIC_SYNC_STATE_DIR` et `MUSIC_SYNC_INTERVAL_SECONDS` de 001. Aucun secret en argument. Chemins locaux absolus distincts, table et dossier d’état hors racine audio, table hors dossier d’état, sans liens dans les composants, hors dépôt et partage sous la responsabilité du propriétaire. Convertir les secondes décimales normalisées par `config.settings` en entier positif pour `evaluate` avant de commencer le cycle. En cas d’échec de conversion, signaler une configuration invalide sans utiliser une autre durée. Ne pas initialiser SQLite.

Configuration absente ou syntaxiquement incorrecte avant le contrôle → `configuration` et code 2. Une panne de lecture de la table configurée relève des attentes. Une racine indisponible ne doit jamais provoquer de recherche ailleurs.

## Exclusion mutuelle

Pour la commande comme pour l’appel interne, utiliser le même dossier privé stable de 001 pour toute l’installation. Avant tout accès à la playlist ou à la table, prendre sans attendre un verrou exclusif sur `sources.lock`, fichier ordinaire privé d’un octet préparé une fois par l’exploitant. Valider le dossier avec `config.settings` et refuser tout lien ou alias du fichier. Ouvrir en lecture seule, sans création ni troncature. Utiliser `fcntl.flock` sur Debian et `msvcrt.locking` sur le premier octet sous Windows. Conserver le descripteur jusqu’à la fin du contrôle et le fermer même en cas d’erreur.

Verrou occupé → `busy` et code 1. Verrou absent ou impossible à garantir → `configuration` et code 2. Dans les deux cas, aucun cycle commencé ni appel au moteur. Aucun remplacement du fichier pendant l’exploitation.

## Lecture externe

Une requête GET HTTPS par page vers `www.googleapis.com/youtube/v3/playlistItems`, certificat vérifié, clé uniquement dans `X-Goog-Api-Key`. Encoder `part=snippet`, `playlistId`, `maxResults=50` puis `pageToken` si fourni. Aucun suivi de redirection. Délai proposé de 10 secondes par opération réseau bloquante, aucun nouvel essai dans le contrôle.

Sur HTTP 200, lire `pageInfo.totalResults`, `nextPageToken` et le tableau `items`. Exiger pour chaque élément `id`, `snippet.playlistId`, `snippet.resourceId.kind` égal à `youtube#video` et `snippet.resourceId.videoId`. Appliquer le [modèle](../data-model.md). Ignorer les autres champs. Rejeter toute page de plus de 50 éléments. Sur une page reçue, examiner d’abord la structure, les identités, le total annoncé et les jetons. Toute contradiction prime sur une fin prématurée. Une dernière page valide sans jeton sous le total est incomplète. Ne jamais solliciter de page supplémentaire après une anomalie.

| Résultat | Statut transmis à 002 |
| --- | --- |
| Réseau, délai, refus, quota ou réponse HTTP autre que 200 avant toute page valide | `unavailable` |
| Même incident après une page valide ou fin prématurée sous le total | `partial` |
| Corps malformé, identité, jeton, progression ou décompte contradictoire | `inconsistent` |
| Fin sans jeton avec décompte exact, y compris zéro | `complete` |

## Table privée

CSV UTF-8, séparateur virgule, guillemets doubles, deux colonnes dans cet ordre. Exemple fictif.

```csv
video_id,relative_path
clip_A,"Sessions/Été, prise 1.m4a"
clip_B,Archive/Original.flac
```

Avant de lire la table, contrôler chaque composant sans suivre les liens ni points de réanalyse. Exiger un fichier ordinaire, sans autre lien physique. Une table absente, interdite ou illisible, un en-tête incorrect, un échec de décodage, une syntaxe CSV indéchiffrable ou une ligne sans identifiant valide rendent la table entière inutilisable (`table_invalid`). Valider la structure entière avant d’ouvrir une cible.

Si la première colonne identifie une vidéo, une ligne au mauvais nombre de colonnes, au chemin vide ou au chemin dépassant la limite de champ initiale du lecteur CSV rend uniquement sa cible `unsafe`. Compter aussi ces lignes pour détecter les ambiguïtés. Appliquer les priorités du modèle par vidéo. Ignorer les associations hors sélection sans ouvrir leurs cibles.

Séparer les composants par `/`. Refuser les chemins absolus, volumes, antislashs, deux-points, caractères de contrôle, segments vides, `.` et `..`. Exiger les noms exacts, casse comprise. Contrôler la racine et ses parents puis chaque composant avant de descendre. Refuser les alias de périphériques Windows, les liens, points de réanalyse, composants intermédiaires non répertoires, cibles non ordinaires et fichiers à liens physiques multiples avant ouverture. Une arborescence privée stable sans remplacement concurrent est un prérequis, y compris pour la table. Dossier absent ou cible introuvable → `missing`, refus de lecture → `unreadable`, chemin interdit ou violation de confinement → `unsafe`. Vérifier la lisibilité par ouverture en lecture seule sans décodage. Ne jamais transmettre de chemin à une commande shell.

## Passage au moteur et sortie

Appel interne avec cycle, date, paramètres, transport substituable, `Tracking` précédent et copies déclarées. Sur échec de playlist, sauter la table et appeler quand même `evaluate` avec sources vides. Sur succès, passer l’inventaire et le relevé à `evaluate`. Aucun accord. Renvoyer en mémoire le bilan, l’état proposé, les attentes et les chemins limités aux décisions `add`. Ne jamais sérialiser ces objets privés.

La commande isolée part d’un état et de copies vides. Elle ne prédit aucun retrait historique. Avant le début du cycle, afficher uniquement le motif fermé du refus. Pour un bilan du moteur, afficher seulement statut, motif de 002, totaux d’occurrences et vidéos sur succès, effectifs par action et attentes triées par position. Exemple fictif de ligne `position=3 reason=missing`. Code 0 pour une lecture complète sans blocage, attentes permises. Code 1 pour `busy`, un échec de lecture ou un blocage de 002. Code 2 pour configuration ou erreur interne (`internal`). En cas d’interruption clavier, libérer le verrou et terminer avec le motif `interrupted` et le code 130. Sortie sur liste fermée de valeurs, sans trace brute même sur erreur. Une reprise avec historique demande un appelant qui conserve l’état entre contrôles.
