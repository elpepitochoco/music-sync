# Modèle en mémoire de 003

Les noms ci-dessous désignent aussi des champs de réponses ou de fichiers. Aucun nouveau schéma persistant.

## US1 · Relevé

- `Page.total` — entier naturel strictement typé, identique sur chaque page, égal au nombre final d’occurrences.
- `Page.next_token` — absent à la fin, sinon chaîne opaque non vide jamais rencontrée. Une page intermédiaire doit faire progresser le décompte sans atteindre le total.
- `Item.id` — chaîne d’occurrence non vide, sans espaces seuls, unique dans le relevé.
- `Item.playlist_id` — identifiant brut identique à la playlist demandée.
- `Item.video_id` — identifiant brut obligatoire et sensible à la casse. Les répétitions entre occurrences sont légitimes.

Les identifiants bruts de playlist et de vidéo suivent `[A-Za-z0-9_-]+`, sans correction silencieuse. Clé interne par encodage des octets ASCII en hexadécimal minuscule précédé de `p-` ou `v-` respectivement, y compris pour les copies et la table.

Réutiliser les objets de [002](../../music_sync/sync.py).

- `Reading.cycle_id` — clé de cycle fournie par l’appelant, conforme à `valid_key`. Un cycle par appel distinct.
- `Reading.at` — seconde entière positive ou nulle, chronologie non décroissante sous la responsabilité de l’appelant.
- `Reading.playlist_id` — clé interne de la sélection demandée.
- `Reading.status` — `complete`, `unavailable`, `partial` ou `inconsistent` selon le [contrat](contracts/sources.md).
- `Reading.total` et `Reading.entries` — total validé et tuple ordonné des occurrences pour un succès, sinon `None` et tuple vide.
- `Entry.video_id` — clé vidéo interne. Garder les valeurs par défaut de 002 pour les champs facultatifs. Aucune inférence de disponibilité depuis le titre, aucune dépendance à la lecture en ligne.

## US2 · Table et inventaire

- `Mapping.video_id` — identifiant brut de vidéo. Plusieurs lignes pour la même clé donnent une ambiguïté, même si les lignes sont identiques.
- `Mapping.relative_path` — texte non vide exact, selon la grammaire du [contrat](contracts/sources.md). Plusieurs vidéos peuvent désigner le même original.
- `Inventory.sources` — ensemble de clés vidéo sélectionnées avec cible validée. Conserver en mémoire le chemin relatif associé pour le seul passage à 004.
- `Inventory.copies` — dictionnaire de clés vidéo internes vers `managed` ou `protected`, fourni par l’appelant.

## US3 · Restitution

- `Wait.position` — rang de la première occurrence, à partir de 1, unique dans le bilan, valable seulement pour ce contrôle.
- `Wait.reason` — une valeur parmi `table_invalid`, `unmapped`, `ambiguous`, `unsafe`, `missing`, `unreadable`, par ordre de priorité.

Pour une vidéo absente de la sélection, 002 conserve la maîtrise des propositions de retrait. Seule une décision `wait_source` reçoit un motif. Recalculer les associations à chaque contrôle. Une correction rend possible `add`, une copie protégée ou une copie gérée toujours sélectionnée donne `keep`. L’état suivant provient uniquement de 002. Un échec de lecture interrompt les absences sans changer la référence. Aucun compteur de reprise supplémentaire.
