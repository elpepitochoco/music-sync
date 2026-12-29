# 003 · Lecture de la sélection et sources locales

**Branche** `003-sources` · 29 décembre 2026 · En préparation
[Besoin V1](../../docs/specifications.md) · F01, F02 et F10

Le propriétaire veut savoir quels morceaux pourront être importés sans renommer ses originaux ni confondre une panne avec un retrait.

## Décisions confirmées le 29 décembre 2026

- Lecture d’une playlist YouTube non répertoriée avec clé API. Le propriétaire gère sa visibilité et accepte que toute personne disposant du lien puisse la consulter.
- Fichiers audio autorisés fournis localement en lecture seule. Le propriétaire tient une table de correspondance entre identifiant vidéo et fichier existant.

## Parcours et recette indépendante

### US1 · Obtenir une sélection fiable (P1)

Le propriétaire doit pouvoir distinguer une lecture complète d’une interruption avant de décider quoi que ce soit sur sa bibliothèque. Recette avec une playlist fictive sans dossier audio.

1. Étant donné 51 occurrences dont la dernière répète la première, quand les deux pages arrivent, le relevé indique 51 occurrences et 50 identifiants distincts.
2. Si la seconde page manque ou répète la première, le relevé échoue, la référence reste intacte et la série d’absences est interrompue.
3. Si la lecture complète annonce zéro entrée, le moteur signale le vide. Un refus d’accès signale un échec distinct.

### US2 · Retrouver les originaux par correspondance (P2)

Le propriétaire veut conserver ses noms de fichiers et éviter les erreurs sur les homonymes. Recette avec une sélection fictive complète et un dossier temporaire, hors réseau.

1. Pour deux vidéos homonymes associées à des fichiers différents, chacune retrouve son fichier même après correction du titre ou permutation des occurrences.
2. Sur trois identifiants dont deux ont une correspondance exploitable, deux sources sont proposées et le troisième titre reçoit un motif d’attente. Une ligne étrangère à la sélection ne crée aucun ajout.
3. Deux cibles concurrentes pour la même vidéo ou une cible hors du dossier autorisé laissent uniquement la vidéo concernée en attente. Aucun original ne change.

### US3 · Comprendre et reprendre une attente (P3)

Le propriétaire veut corriger une association sans relancer les imports déjà réussis. Recette avec deux contrôles simulés et les copies existantes déclarées au second.

1. Après dépôt du troisième fichier manquant, seul son identifiant passe à ajouter. Les deux copies gérées restent en place.
2. Si le propriétaire retire une ligne de la table, la vidéo reste sélectionnée et sa copie est conservée.
3. En cas d’erreur contenant une valeur privée, le bilan indique un motif exploitable sans reproduire cette valeur.

## Cas limites

Une vidéo indisponible encore identifiée reste présente. Une occurrence sans identité invalide le relevé. Une disparition totale peut être impossible à distinguer d’un retrait volontaire. Les protections de 002 restent applicables. Une table illisible empêche l’association de toutes les nouvelles sources, sans modifier la sélection.

## Exigences fonctionnelles

- **FR-001** Lire uniquement la playlist non répertoriée désignée avec la clé fournie, sans modifier sa visibilité, son contenu ou le compte.
- **FR-002** Parcourir toutes les pages et compter chaque occurrence avant regroupement par identifiant vidéo, indépendamment du titre, de l’ordre ou de la disponibilité en ligne.
- **FR-003** Distinguer accès impossible, lecture interrompue et données incohérentes. Rejeter une page ou occurrence répétée, un changement de playlist en cours de lecture, un total absent ou divergent et toute identité manquante.
- **FR-004** Transmettre à 002 un relevé complet, même vide, ou un échec explicite sans sélection partielle. Préserver ses protections sur les absences, changements de playlist et pertes massives.
- **FR-005** Pour chaque vidéo distincte sélectionnée, chercher exclusivement sa correspondance explicite dans la table privée. Ne déduire aucune association du nom, du titre ou de la proximité des fichiers.
- **FR-006** Accepter uniquement un fichier ordinaire lisible du dossier autorisé, sans suivre de lien ni sortir de ce dossier. Ne jamais modifier les originaux ou la table, ni récupérer d’audio en ligne.
- **FR-007** Distinguer table inutilisable, correspondance absente ou ambiguë, cible interdite, fichier absent ou illisible. Isoler les défauts attribuables à un seul identifiant. Une attente ne vaut jamais absence de la playlist.
- **FR-008** Réexaminer les attentes à chaque nouveau contrôle, conserver les copies protégées et les copies gérées des vidéos toujours sélectionnées et proposer une seule source par vidéo à ajouter. À entrées inchangées, reproduire le même bilan lors de contrôles successifs.
- **FR-009** Permettre de repérer localement chaque attente et son motif. Exclure des sorties, journaux et erreurs les clés, liens, identifiants réels, titres, chemins et réponses brutes. Garder les données privées hors dépôt et partage.
- **FR-010** Limiter le contrôle à la simulation sans écriture persistante, conversion, publication, suppression ou validation de retrait. Refuser un second contrôle simultané et permettre la reprise après interruption.

## Entités

- **Sélection** — playlist, occurrences identifiées et résultat de lecture.
- **Correspondance** — association déclarée entre vidéo et original local.
- **Bilan** — décisions simulées et motifs d’attente rattachés à la sélection du contrôle.

## Critères de réussite

- **SC-001** Sur la recette de 51 occurrences, dénombrer exactement 50 vidéos et conserver deux homonymes distincts.
- **SC-002** Pour chaque anomalie de FR-003, aucune décision de retrait et aucune modification de référence. Une lecture vide complète reste reconnaissable.
- **SC-003** Sur trois vidéos, obtenir deux ajouts et une attente motivée, puis un seul ajout après correction et déclaration des deux copies.
- **SC-004** Pour chaque défaut de FR-007, identifier les attentes concernées, sans accès hors périmètre ni faux retrait. Aucun fichier modifié.
- **SC-005** Deux simulations successives à entrées et état identiques donnent le même bilan, sans valeur privée témoin dans les sorties ni changement d’état durable. Lors de deux lancements concurrents valides sur la même installation, un seul accède à la playlist. Après interruption, un nouveau lancement peut la lire.

## Hypothèses et limites

Le propriétaire fournit les droits, la table et les fichiers. La couverture d’un échantillon réel reste à vérifier par lui. La lisibilité ne garantit ni la qualité ni le format. 004 vérifiera et traitera l’audio. 005 déclenchera les contrôles selon l’intervalle de 001 et assurera la distribution. Le contrôle unique de 003 ne promet aucun délai de livraison.
