# Tâches · 005-distribution

Entrées [spécification](spec.md), [plan](plan.md), [recherche](research.md), [modèle](data-model.md), [contrat](contracts/distribution.md), [recette](quickstart.md). Toutes les tâches sont futures. Écrire les tests et constater leur échec attendu avant le changement correspondant. `[P]` indique des fichiers indépendants au même stade.

## Phase 1 · Préparation

- [ ] T001 Préparer horloge contrôlée, transport fictif de 51 entrées, chemins temporaires et fichiers témoins dans `tests/distribution_fixtures.py` à partir des jeux de 003 et 004.
- [ ] T002 [P] Poser la liste restrictive du contexte de construction dans `.dockerignore` et exclure les fichiers locaux d’exploitation dans `.gitignore` sans masquer les exemples publics.

## Phase 2 · Fondations communes

- [ ] T003 [P] Tester ouverture à froid, migration de 004, versions inconnues, interruption, stockage absent et refus des liens dans `tests/test_distribution.py` (FR-004).
- [ ] T004 [P] Tester secrets absents, vides ou ambigus, témoins privés dans sorties, erreurs et environnement enfant dans `tests/test_deployment.py` (FR-005).
- [ ] T005 Séparer validation, lecture seule et récupération dans `music_sync/publication.py`. Migrer sous verrou selon `data-model.md` pour `Policy.enabled` et conserver les liaisons historiques (FR-004, FR-009).
- [ ] T006 Charger les fichiers privés du contrat dans `music_sync/distribution.py` avec `sources.parameters` et limiter les sorties aux motifs et compteurs autorisés (FR-003, FR-005).
- [ ] T007 Mutualiser le cycle sous `sources.exclusive` entre `music_sync/audio.py` et `music_sync/distribution.py`. Préserver les commandes de 003 et 004, le remplacement explicite et les protections du registre (FR-002, FR-004).

**Jalon** — registre historique rouvert, aucun retrait possible et aucune donnée privée dans les sorties ordinaires.

## Phase 3 · US1 · Mettre le serveur en service (P1)

Recette indépendante avec horloge et transport fictifs, sans client. Deux simulations pures puis un import et un redémarrage sans doublon.

- [ ] T008 [P] [US1] Couvrir simulation à froid et à chaud, refus de récupération, veille, cadence, concurrence manuelle, arrêt, recul d’horloge et reprise plafonnée dans `tests/test_distribution.py` (SC-001, SC-002).
- [ ] T009 [P] [US1] Couvrir montage parent commun, amorçage à vide, droits, arrêt sur erreur et isolation des sources dans `tests/test_deployment.py` (FR-001, FR-004).
- [ ] T010 [US1] Implémenter `preview` et `once` dans `music_sync/distribution.py` avec la sélection de 003, le bilan des décisions et la veille selon `data-model.md` pour `Tracking.reference`, `Tracking.proposed`, `Tracking.counts` et `Tracking.playlist_id` (FR-003, FR-009).
- [ ] T011 [US1] Implémenter `run`, arrêt contrôlé, échéances et reprises dans `music_sync/distribution.py` selon `data-model.md` pour `Schedule.interval`, `Schedule.due` et `Schedule.failures` (FR-002).
- [ ] T012 [P] [US1] Construire le service non privilégié `worker`, ses outils versionnés et ses montages dans `Dockerfile` et `compose.example.yaml` selon le contrat (FR-001, FR-005).
- [ ] T013 [US1] Décrire dans `docs/deployment.md` la préparation Debian hors Git, le verrou, la première simulation, l’import avant marqueur, le diagnostic et l’arrêt. Vérifier la première partie de `quickstart.md` (SC-001, SC-002).

**Jalon minimal** — un serveur autonome fonctionne avec retraits désactivés et sans partage.

## Phase 4 · US2 · Emporter les morceaux (P1)

Recette indépendante à partir de publications fictives existantes. Vérifier la réception, la lecture hors réseau et la restauration locale.

- [ ] T014 [P] [US2] Tester droits effectifs, marqueur absent ou falsifié, intrus, accès interdits et absence de secrets dans le service de réplication dans `tests/test_deployment.py` (SC-002).
- [ ] T015 [P] [US2] Décrire dans `docs/deployment.md` la préparation hors ligne, l’appairage manuel, le filtrage WireGuard, les restrictions de découverte et d’administration et le contrôle sans tunnel (FR-005, FR-006).
- [ ] T016 [US2] Contrôler l’inventaire et le marqueur avant partage dans `music_sync/publication.py` et `music_sync/distribution.py`. Signaler toute anomalie et documenter la suspension avant intervention dans `docs/deployment.md` (FR-004, FR-005).
- [ ] T017 [US2] Ajouter dans `compose.example.yaml` le service `syncthing` à démarrage explicite, configuration privée et publication seule en lecture seule. Vérifier les permissions sur une sortie de 004 (FR-005, FR-006).
- [ ] T018 [US2] Documenter Windows et Android, sens des dossiers, autorisations mobiles, contrôle des écarts et sauvegarde avant rétablissement local dans `docs/deployment.md` (FR-007, FR-008).
- [ ] T019 [US2] Exécuter avec le propriétaire les essais sur appareils de `specs/005-distribution/quickstart.md` partie 2. Garder les preuves privées et signaler toute recette non exécutée (SC-002, SC-003, SC-004).

## Phase 5 · US3 · Retirer et récupérer en sécurité (P2)

Recette indépendante sur 25 titres jetables avec état sauvegardé. Aucun essai destructif sur la bibliothèque d’exploitation.

- [ ] T020 [P] [US3] Couvrir sauvegarde incohérente, manifeste altéré, chemin sortant, restauration sur nouveau volume et refus de reprise dans `tests/test_maintenance.py` (SC-006).
- [ ] T021 [P] [US3] Tester veille, activation, anciennes propositions, bornes de 002, accord exact, refus, erreur, rejeu, réajout et interaction avec remplacement dans `tests/test_removals.py` (SC-005).
- [ ] T022 [US3] Implémenter `snapshot` et `restore` dans `music_sync/maintenance.py` et les relier à `music_sync/distribution.py` selon `data-model.md` pour `Manifest.version` et `Manifest.entries`. Vérifier l’ensemble avant rattachement transactionnel en veille (FR-014).
- [ ] T023 [US3] Décrire la copie à froid, la restauration isolée et le retour de version dans `docs/deployment.md` puis démontrer la récupération sur jeu temporaire selon `quickstart.md` (SC-006).
- [ ] T024 [US3] Implémenter activation attestée et désactivation dans `music_sync/distribution.py` et `music_sync/publication.py` selon `data-model.md` pour `Policy.enabled`, `Tracking.reference`, `Tracking.absences`, `Tracking.challenge` et `Tracking.proposed` (FR-009, FR-010).
- [ ] T025 [US3] Relier `review` sur terminal privé et relecture dédiée à `sync.evaluate` via `music_sync/sources.py` et `music_sync/distribution.py` selon `data-model.md` pour `Approval.playlist_id`, `Approval.cycle_id` et `Approval.losses`. Invalider l’accord avant usage (FR-011, FR-012).
- [ ] T026 [US3] Injecter coupures avant et après déplacement et effacement, liens multiples, substitutions, réapparition et lot partiel dans `tests/test_removals.py` (SC-005).
- [ ] T027 [US3] Inscrire les intentions avec le suivi dans `music_sync/publication.py` selon `data-model.md` pour `Removal.video_id`, `Removal.cycle_id`, `Removal.alias`, `Removal.revision`, `Removal.file_id`, `Removal.digest` et `Copy.filename`. Vérifier, isoler et solder chaque copie (FR-010, FR-013).
- [ ] T028 [US3] Raccorder décisions courantes et reprise à `music_sync/audio.py` et `music_sync/distribution.py`, traiter les absents séparément, préserver les fichiers incertains et permettre un réimport sans doublon (FR-010 à FR-013).
- [ ] T029 [US3] Documenter les quatre preuves, la revue ciblée et l’arrêt d’urgence dans `docs/deployment.md`. Vérifier avec le propriétaire la propagation et la récupération selon `specs/005-distribution/quickstart.md` partie 3, uniquement après accord (SC-005, SC-006).

## Phase 6 · Livraison publique

- [ ] T030 [P] Relier le guide et les limites de recette dans `README.md`, `docs/architecture.md` et `docs/roadmap.md`. Relire les exemples pour écarter toute donnée personnelle (FR-001, FR-005).
- [ ] T031 [P] Vérifier la découverte par `tests/run.py` et la CI Windows et Debian de `.github/workflows/ci.yml`. Exécuter la suite hors ligne et valider `compose.example.yaml` avec données fictives.
- [ ] T032 Distinguer preuves automatiques, contrôles matériels et éventuels blocages dans le bilan de `specs/005-distribution/quickstart.md`. Ne publier aucun résultat privé ni annoncer une recette non exécutée.

## Dépendances et parallélisme

Phases 1 puis 2 avant les parcours. US1 fournit le service à US2 et US3. Les tests de maintenance de US3 peuvent commencer dès les fondations. La propagation de T029 dépend de T017 et des appareils. T023 précède toute activation de recette. T019 et T029 restent ouverts si le matériel ou les preuves manquent, sans empêcher les tests automatisés.

Exemples de travaux indépendants par parcours · US1 T008 et T009, US2 T014 et T015, US3 T020 et T021. Intégrer successivement les modifications du registre et de la commande commune. Livrer US1 puis US2 en veille avant toute mise en service des retraits.
