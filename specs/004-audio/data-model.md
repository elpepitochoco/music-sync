# Modèle de données · Audio

Les objets décrivent des données logiques. Les entrées de sélection et les titres de secours restent en mémoire. Seules les copies et intentions en cours exigent une persistance privée.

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

Registre privé `audio.sqlite3` version 1. Une seule playlist liée après une première sélection acceptée. Unicité de la vidéo dans cette playlist et de la cible sans distinction de casse. Un registre absent devant une bibliothèque non vide, inconnu ou illisible bloque les écritures jusqu’à réconciliation manuelle.

- `Copy.identity` — couple de clés playlist et vidéo de 003, unique et privé.
- `Copy.digest` — empreinte SHA-256 du fichier complet validé, absente avant la première publication. Sert à reconnaître les changements externes.
- `Copy.revision` — entier commençant à 1 à la première publication et incrémenté pour chaque nouvelle version publiée. Une réinstallation du même morceau après disparition conserve la progression.
- `Replacement.target` — couple alias et révision demandés explicitement pour une seule copie existante. Non persistant. Refuser toute divergence avant écriture.
- `Pending.identity` — référence unique à la ligne de copie réservée. Au plus une intention active par vidéo.
- `Pending.temporary` — nom aléatoire simple dans le dossier privé de préparation. Aucun chemin de destination libre.
- `Pending.digest` — empreinte complète attendue du résultat vérifié. La ligne de copie conserve l’empreinte précédente et la révision jusqu’à validation de l’intention.

### Transitions sous verrou

1. **Inventorier** — cible conforme au registre → `managed`. Cible absente → aucune copie, historique conservé. Fichier non reconnu, lien ou contenu différent → `protected`. Traiter les intentions pendantes avant ce classement.
2. **Préparer** — ouvrir uniquement les candidats autorisés. Travailler hors partage dans un espace temporaire privé dédié. Réserver la cible et enregistrer l’intention dans une transaction après validation, avant exposition. Si le résultat est identique à la copie valide, conserver sans republier.
3. **Publier** — revérifier la cible, exécuter l’opération atomique puis confirmer empreinte et révision et retirer l’intention en une transaction. Un incident sur le registre suspend le lot.
4. **Reprendre** — si la cible porte déjà l’empreinte attendue, finaliser une seule fois, sans reconversion. Après une création interrompue entre les deux liens, vérifier le même fichier et exactement deux liens avant de détacher le nom temporaire privé. Si l’ancienne cible est intacte ou la nouvelle cible encore absente, abandonner la préparation non publiée et réévaluer la sélection. Exiger une nouvelle demande pour remplacer. Toute autre situation ambiguë est bloquée, sans écrasement.
5. Nettoyer uniquement les temporaires appartenant au traitement dans son espace réservé, sans suivre de lien. Un fichier inconnu reste intact. Aucune transition de retrait dans ce lot.
