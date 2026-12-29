# Contrat proposé · Contrôle ponctuel

## Entrées privées

Commande future `python -B -m music_sync.sources` sans argument. Lire `MUSIC_SYNC_PLAYLIST_ID`, `MUSIC_SYNC_API_KEY` (valeur non vide sans caractères de contrôle), `MUSIC_SYNC_SOURCE_DIR` et `MUSIC_SYNC_MAPPING_FILE` depuis l’environnement privé. Réutiliser `MUSIC_SYNC_INTERVAL_SECONDS` de 001. Aucun secret en argument. Deux chemins locaux absolus distincts, table hors racine audio, sans liens dans les composants, hors dépôt et partage sous la responsabilité du propriétaire. Ne pas initialiser SQLite.

Configuration absente ou syntaxiquement incorrecte avant le contrôle → `configuration` et code 2. Une panne de lecture de la table configurée relève des attentes. Une racine indisponible ne doit jamais provoquer de recherche ailleurs.

## Lecture externe

Une requête GET HTTPS par page vers `www.googleapis.com/youtube/v3/playlistItems`, certificat vérifié, clé uniquement dans `X-Goog-Api-Key`. Encoder `part=snippet`, `playlistId`, `maxResults=50` puis `pageToken` si fourni. Aucun suivi de redirection. Délai proposé de 10 secondes par opération réseau bloquante, aucun nouvel essai dans le contrôle.

Sur HTTP 200, lire `pageInfo.totalResults`, `nextPageToken` et le tableau `items`. Exiger pour chaque élément `id`, `snippet.playlistId` et `snippet.resourceId` de type `youtube#video` avec `videoId`. Appliquer le [modèle](../data-model.md). Ignorer les autres champs. Terminer dès la première anomalie.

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

En-tête incorrect, lecture impossible, encodage, syntaxe CSV, nombre de colonnes ou identifiant invalide rendent la table inutilisable. Pour une ligne valide, appliquer les priorités du modèle par vidéo. Ignorer les associations hors sélection sans ouvrir leurs cibles.

Séparer les composants par `/`. Refuser les chemins absolus, volumes, antislashs, deux-points, caractères de contrôle, segments vides, `.` et `..`. Exiger les noms exacts, casse comprise. Refuser les alias de périphériques Windows, les liens, points de réanalyse et cibles non ordinaires avant ouverture. Dossier absent ou cible introuvable → `missing`, refus de lecture → `unreadable`, violation de confinement → `unsafe`. Vérifier la lisibilité par ouverture en lecture seule sans décodage. Ne jamais transmettre de chemin à une commande shell.

## Passage au moteur et sortie

Appel interne avec cycle, date, paramètres, transport substituable, `Tracking` précédent et copies déclarées. Sur échec de playlist, sauter la table et appeler quand même `evaluate` avec sources vides. Sur succès, passer l’inventaire et le relevé à `evaluate`. Aucun accord. Renvoyer en mémoire le bilan, l’état proposé, les attentes et les chemins limités aux décisions `add`. Ne jamais sérialiser ces objets privés.

La commande isolée part d’un état et de copies vides. Elle ne prédit aucun retrait historique. Afficher seulement statut, motif de 002, totaux d’occurrences et vidéos sur succès, effectifs par action et attentes triées par position. Exemple fictif de ligne `position=3 reason=missing`. Code 0 pour une lecture complète sans blocage, attentes permises. Code 1 pour un échec de lecture ou un blocage de 002. Code 2 pour configuration ou erreur interne (`internal`). Sortie sur liste fermée de valeurs, sans trace brute même sur erreur. Une reprise avec historique demande un appelant qui conserve l’état entre contrôles.
