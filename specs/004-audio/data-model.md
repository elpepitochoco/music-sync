# Modèle de données · Audio

Les objets décrivent des données logiques. Les entrées de sélection et les titres de secours restent en mémoire. Le registre privé conserve les copies, les intentions et le suivi de sélection nécessaire au moteur.

## US1 · Candidat et résultat

- `Candidate.video_key` — clé interne de 003 dans la playlist acceptée. Une seule préparation par clé et par contrôle.
- `Candidate.relative_path` — chemin privé issu de la résolution locale, revalidé avant ouverture. Aucun chemin arbitraire fourni à la commande.
- `Candidate.position` — rang entier positif de la première occurrence dans le relevé courant. Diagnostic local uniquement.
- `Media.mode` — `copy` pour une piste compatible ou `encode` pour une conversion admise par le [contrat](contracts/audio.md).
- `Media.duration` — durée audio finie strictement positive en secondes, vérifiée après production.
- `Outcome.status` — `published`, `kept`, `waiting`, `refused` ou `failed`.
- `Outcome.reason` — motif fermé compatible avec le statut selon le contrat. Aucune exception brute.

## US2 · Étiquettes et identité locale

- `Candidate.fallback_title` — première valeur textuelle exploitable parmi les occurrences de la même vidéo, sinon absente. Ne pas la conserver dans le suivi fictif.
- `Tags.title` — chaîne non vide après nettoyage et choix de la première valeur exploitable. Dernier recours `Sans titre`.
- `Tags.artist` et `Tags.album` — textes locaux facultatifs, omis si vides ou inconnus.
- `Copy.alias` — identifiant local aléatoire unique, 32 caractères hexadécimaux minuscules, sans dérivation de la clé vidéo. Attribué une seule fois.
- `Copy.filename` — nom simple unique et stable terminé par ` - <alias>.m4a`. La partie lisible initiale vient du titre nettoyé. Un remplacement met à jour les étiquettes et conserve le chemin.

## US3 · Registre et remplacement

Registre privé `audio.sqlite3` version 1. Une seule playlist liée après une première sélection acceptée, même si aucune source n’est disponible. Unicité de la vidéo dans cette playlist et de la cible sans distinction de casse. Un registre absent devant une bibliothèque non vide, inconnu ou illisible bloque les écritures jusqu’à réconciliation manuelle.

- `Selection.tracking` — dernier état `Tracking` renvoyé par 002, initialement vide. Persister ses clés et compteurs privés, jamais les titres, le relevé brut, les secrets ou les chemins sources. Aucun accord fourni au moteur.
- `Copy.file_id` — couple périphérique et numéro de fichier relevé sur Debian, absent avant première publication. Reconnaître une copie uniquement si son identité physique, son nom enregistré et son empreinte concordent sur un fichier ordinaire à lien unique.
- `Copy.inputs` — empreinte privée du contenu source et des étiquettes utiles normalisées, absente avant le premier succès. Permet de reconnaître des entrées identiques sans encoder.
- `Copy.identity` — couple de clés playlist et vidéo de 003, unique et privé.
- `Copy.digest` — empreinte SHA-256 du fichier complet validé, absente avant la première publication. Sert à reconnaître les changements externes.
- `Copy.revision` — zéro pour une réservation initiale, 1 à la première publication, puis incrément de 1 à chaque publication ou demande explicite satisfaite, même à résultat identique. Ce numéro sert aussi à invalider la demande consommée. Une réinstallation du même morceau après disparition conserve la progression.
- `Replacement.target` — couple alias et révision demandés explicitement pour une seule copie existante. Non persistant. Refuser toute divergence avant écriture.
- `Pending.identity` — référence unique à la ligne de copie réservée. Au plus une intention active par vidéo.
- `Pending.operation` — `create` quand la cible était absente, même lors d’un réajout avec historique, ou `replace` quand la cible gérée existait et que le propriétaire avait demandé son remplacement. Ne jamais déduire ce choix du seul numéro de révision.
- `Pending.temporary` — nom aléatoire simple dans le dossier privé de préparation. Aucun chemin de destination libre.
- `Pending.file_id` — identité physique du temporaire privé créé exclusivement, conservée par liaison ou renommage.
- `Pending.inputs` — empreinte des entrées destinées à devenir `Copy.inputs` au succès.
- `Pending.digest` — absente pendant la préparation, puis empreinte complète attendue du résultat vérifié. La ligne de copie conserve l’empreinte précédente et la révision jusqu’à validation de l’intention.

### Transitions sous verrou

1. **Inventorier** — cible conforme au registre → `managed`. Cible absente → aucune copie, historique conservé. Fichier non reconnu, lien ou contenu différent → `protected`. Traiter les intentions pendantes avant ce classement.
2. **Préparer** — ouvrir uniquement les candidats autorisés. Avant de créer un temporaire de remplacement, comparer les entrées à celles de la copie intacte. Si elles sont identiques, consommer la demande en avançant uniquement la révision du registre dans une transaction, puis terminer sans conversion. Pour toute autre préparation, travailler hors partage dans un espace temporaire privé dédié. Réserver la cible et enregistrer l’intention avec l’identité du temporaire vide avant d’y produire l’audio. Une fois la validation réussie, enregistrer l’empreinte attendue dans une transaction avant exposition. Si le résultat d’un remplacement est identique à la copie intacte, détacher uniquement le temporaire reconnu, puis enregistrer les nouvelles entrées, avancer la révision et retirer l’intention en une transaction, sans republier. Cette optimisation ne concerne jamais une création.
3. **Publier** — revérifier la cible, exécuter l’opération atomique puis confirmer identité physique, empreintes et révision et retirer l’intention en une transaction. Un incident sur le registre suspend le lot.
4. **Reprendre** — si l’empreinte attendue est renseignée et que la cible ordinaire porte cette empreinte et l’identité physique du temporaire, finaliser une seule fois, sans reconversion. Exiger un lien unique sauf dans le cas précis ci-dessous. Une empreinte seule ne donne aucun droit sur un fichier, même identique. Après une création interrompue entre les deux liens, vérifier le même fichier et exactement deux liens avant de détacher le nom temporaire privé. Si la cible de remplacement est toujours la copie enregistrée intacte ou si la cible de création est encore absente, abandonner la préparation non publiée et réévaluer la sélection. Sans confirmation transactionnelle du remplacement, conserver la révision précédente et ne jamais réexécuter automatiquement la demande. Seule une nouvelle invocation explicite peut réessayer. Toute autre situation ambiguë est bloquée, sans écrasement.
5. **Nettoyer** — nettoyer uniquement les temporaires appartenant au traitement dans son espace réservé, sans suivre de lien. Vérifier le nom et l’identité physique du temporaire avant nettoyage, puis retirer l’intention. Un fichier inconnu, y compris un orphelin créé avant enregistrement de l’intention, reste intact et doit être signalé pour examen local. Aucune transition de retrait dans ce lot.
