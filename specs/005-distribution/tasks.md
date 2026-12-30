# Tâches · 005-distribution

Entrées [spécification](spec.md), [plan](plan.md), [recherche](research.md), [modèle](data-model.md), [contrat](contracts/distribution.md), [recette](quickstart.md). Toutes les tâches sont futures. Écrire les tests et constater leur échec attendu avant le changement correspondant. `[P]` indique des fichiers indépendants au même stade.

Pour T003, T008, T014, T020, T021 et T026, automatiser le succès et le refus de chaque commande associée, puis la répétition et l’interruption de chaque écriture, y compris migration, activation, désactivation, accord et rattachement. Contrôler l’état après réouverture et l’absence de toute perte ou fuite. La recette matérielle reste séparée.

## Phase 1 · Préparation

- [X] T001 Préparer horloge contrôlée, transport fictif de 51 entrées, chemins temporaires et fichiers témoins dans `tests/distribution_fixtures.py` à partir des jeux de 003 et 004.
- [X] T002 [P] Poser la liste restrictive du contexte de construction dans `.dockerignore` et exclure les fichiers locaux d’exploitation dans `.gitignore` sans masquer les exemples publics.

## Phase 2 · Fondations communes

- [X] T003 [P] Tester initialisation explicite, perte du registre après installation, ouverture à froid, migration de 004 et adaptation des jeux historiques qui initialisaient implicitement la base, versions inconnues, interruption, stockage absent et refus des liens dans `tests/test_distribution.py`. Mettre à jour la préparation de `tests/test_audio.py`, `tests/audio_debian.py` et `tests/test_publication.py` en conservant les assertions de protection (FR-004).
- [X] T004 [P] Tester secrets absents, vides ou ambigus, témoins privés dans sorties, erreurs et environnement enfant dans `tests/test_deployment.py` (FR-005).
- [X] T005 Séparer validation, lecture seule et récupération dans `music_sync/publication.py`. Réserver la création à `init`, refuser tout registre manquant en exploitation et migrer sous verrou selon `data-model.md` pour `Policy.enabled` et conserver les liaisons historiques (FR-004, FR-009).
- [X] T006 Charger les fichiers privés du contrat dans `music_sync/distribution.py` avec `sources.parameters` et limiter les sorties aux motifs et compteurs autorisés (FR-003, FR-005).
- [X] T007 Mutualiser le cycle sous `sources.exclusive` entre `music_sync/audio.py` et `music_sync/distribution.py`. Préserver les commandes de 003 et 004, le remplacement explicite et les protections du registre (FR-002, FR-004).

**Jalon** — registre historique rouvert, aucun retrait possible et aucune donnée privée dans les sorties ordinaires.

## Phase 3 · US1 · Mettre le serveur en service (P1)

Recette indépendante avec horloge et transport fictifs, sans client. Deux simulations pures puis un import et un redémarrage sans doublon.

- [X] T008 [P] [US1] Couvrir simulation à froid et à chaud, refus de récupération, veille, cadence, concurrence manuelle, arrêt, échéance exacte, distinction erreur temporaire et suspension, recul d’horloge et reprise plafonnée dans `tests/test_distribution.py` (SC-001, SC-002).
- [X] T009 [P] [US1] Couvrir montage parent commun, amorçage à vide, droits, arrêt sur erreur et isolation des sources dans `tests/test_deployment.py` (FR-001, FR-004).
- [X] T010 [US1] Implémenter `init`, `preview` avec et sans `--initial` et `once` dans `music_sync/distribution.py` avec la sélection de 003, le bilan des décisions et la veille selon `data-model.md` pour `Tracking.reference`, `Tracking.proposed`, `Tracking.counts`, `Tracking.block` et `Tracking.playlist_id` (FR-003, FR-009).
- [X] T011 [US1] Implémenter `run`, arrêt contrôlé, échéances, distinction des erreurs et reprises selon le contrat dans `music_sync/distribution.py` selon `data-model.md` pour `Schedule.interval`, `Schedule.due` et `Schedule.failures` (FR-002).
- [X] T012 [P] [US1] Construire le service non privilégié `worker`, ses outils versionnés et ses montages dans `Dockerfile` et `compose.example.yaml` selon le contrat (FR-001, FR-005).
- [X] T013 [US1] Décrire dans `docs/deployment.md` la transition du premier lancement de 004 vers `init`, la préparation Debian hors Git, le verrou, la première simulation, l’import avant marqueur, le diagnostic et l’arrêt. Vérifier la première partie de `quickstart.md` (SC-001, SC-002).

**Jalon minimal** — un serveur autonome fonctionne avec retraits désactivés et sans partage.

## Phase 4 · US2 · Emporter les morceaux (P1)

Recette indépendante à partir de publications fictives existantes. Vérifier la réception, la lecture hors réseau et la restauration locale.

- [X] T014 [P] [US2] Tester droits effectifs, première ouverture, réouverture, marqueur absent ou falsifié après initialisation, intrus avant ouverture et pendant un cycle, arrêt des échanges en cas d’écart, accès interdits et absence de secrets dans le service de réplication dans `tests/test_deployment.py` (SC-002).
- [X] T015 [P] [US2] Décrire dans `docs/deployment.md` la préparation hors ligne, l’appairage manuel, le filtrage WireGuard, les restrictions de découverte et d’administration et le contrôle sans tunnel (FR-005, FR-006).
- [X] T016 [US2] Implémenter `check-share` et les contrôles d’inventaire à chaque cycle dans `music_sync/publication.py` et `music_sync/distribution.py`. Mémoriser l’ouverture selon `data-model.md` pour `Policy.share_initialized`. Bloquer en cas d’écart et documenter la suspension locale avant intervention puis la reprise dans `docs/deployment.md` (FR-004, FR-005).
- [X] T017 [US2] Ajouter dans `compose.example.yaml` le service `syncthing` à démarrage explicite conditionné au succès de `check-share`, configuration privée et publication seule en lecture seule. Vérifier les permissions sur une sortie de 004 (FR-005, FR-006).
- [X] T018 [US2] Documenter Windows et Android, sens des dossiers, autorisations mobiles, contrôle des écarts et sauvegarde avant rétablissement local dans `docs/deployment.md` (FR-007, FR-008).
- [ ] T019 [US2] Exécuter avec le propriétaire les essais sur appareils de `specs/005-distribution/quickstart.md` partie 2. Garder les preuves privées et signaler toute recette non exécutée (SC-002, SC-003, SC-004).

## Phase 5 · US3 · Retirer et récupérer en sécurité (P2)

Recette indépendante sur 25 titres jetables avec état sauvegardé. Aucun essai destructif sur la bibliothèque d’exploitation.

- [X] T020 [P] [US3] Couvrir sauvegarde incohérente, manifestes et données altérés, absence ou ajout de fichier, chemin sortant, restauration sur nouveau volume et refus de reprise dans `tests/test_maintenance.py` (SC-006).
- [X] T021 [P] [US3] Tester veille, activation, anciennes propositions, bornes de 002, accord exact, refus, erreur, rejeu, réajout et interaction avec remplacement dans `tests/test_removals.py` (SC-005).
- [X] T022 [US3] Implémenter `snapshot` et `restore` dans `music_sync/maintenance.py` et les relier à `music_sync/distribution.py` selon `data-model.md` pour `Manifest.version`, `Manifest.entries`, `Policy.enabled` et `Policy.share_initialized`. Vérifier l’ensemble avant rattachement transactionnel en veille (FR-014).
- [X] T023 [US3] Décrire la copie à froid, la restauration isolée, la mise à jour et le retour de version dans `docs/deployment.md` puis démontrer la récupération sur jeu temporaire selon `quickstart.md` (SC-006).
- [X] T024 [US3] Implémenter activation attestée et désactivation dans `music_sync/distribution.py` et `music_sync/publication.py` selon `data-model.md` pour `Policy.enabled`, `Tracking.reference`, `Tracking.absences`, `Tracking.challenge` et `Tracking.proposed` (FR-009, FR-010).
- [X] T025 [US3] Relier `review` sur terminal privé et relecture dédiée à `sync.evaluate` via `music_sync/sources.py` et `music_sync/distribution.py` selon `data-model.md` pour `Approval.playlist_id`, `Approval.cycle_id` et `Approval.losses`. Conserver le contexte en mémoire sous verrou et invalider durablement l’accord avant relecture. Couvrir les coupures avant et après consommation (FR-011, FR-012).
- [X] T026 [US3] Injecter coupures avant et après déplacement et effacement, liens multiples, substitutions, réapparition et lot partiel, deux redémarrages et absence de republication transitoire dans `tests/test_removals.py` (SC-005).
- [X] T027 [US3] Sauvegarder l’état de secours avant lecture puis inscrire les intentions avec le suivi dans `music_sync/publication.py` selon `data-model.md` pour `Removal.video_id`, `Removal.cycle_id`, `Removal.alias`, `Removal.revision`, `Removal.file_id`, `Removal.digest`, `Removal.recovering` et `Copy.filename`. Valider le lot entier, vérifier, isoler et solder chaque copie (FR-010, FR-013).
- [X] T028 [US3] Raccorder décisions courantes et reprise à `music_sync/audio.py` et `music_sync/distribution.py`, traiter les absents séparément, intégrer les copies isolées à l’inventaire de reprise et les remettre sans écraser uniquement sur présence confirmée, préserver les fichiers incertains et permettre un réimport sans doublon (FR-010 à FR-013).
- [ ] T029 [US3] Documenter les quatre preuves, la revue ciblée et l’arrêt d’urgence dans `docs/deployment.md`. Vérifier avec le propriétaire la propagation et la récupération selon `specs/005-distribution/quickstart.md` partie 3, uniquement après accord (SC-005, SC-006).

## Phase 6 · Livraison publique

- [X] T030 [P] Relier le guide et les limites de recette dans `README.md`, `docs/architecture.md` et `docs/roadmap.md`. Relire les exemples pour écarter toute donnée personnelle (FR-001, FR-005).
- [X] T031 [P] Vérifier la découverte par `tests/run.py` et la CI Windows et Debian de `.github/workflows/ci.yml`. Exécuter la suite hors ligne et valider `compose.example.yaml` avec données fictives.
- [X] T032 Distinguer preuves automatiques, contrôles matériels et éventuels blocages dans le bilan de `specs/005-distribution/quickstart.md`. Ne publier aucun résultat privé ni annoncer une recette non exécutée.

## Dépendances et parallélisme

Phases 1 puis 2 avant les parcours. US1 fournit le service à US2 et US3. Les tests de maintenance de US3 peuvent commencer dès les fondations. La propagation de T029 dépend de T017 et des appareils. T023 précède toute activation de recette. T019 et T029 restent ouverts si le matériel ou les preuves manquent, sans empêcher les tests automatisés.

Exemples de travaux indépendants par parcours · US1 T008 et T009, US2 T014 et T015, US3 T020 et T021. Intégrer successivement les modifications du registre et de la commande commune. Livrer US1 puis US2 en veille avant toute mise en service des retraits.

## Phase 7: Convergence

- [X] T033 CRITICAL Arrêter le producteur et la réplication en cas de défaut d’intégrité détecté au contrôle de santé, distinguer la contention et tester le chemin Compose selon FR-005 et T014 (partial)
- [X] T034 Empêcher un remplacement suspendu de confirmer une absence dans music_sync/audio.py et couvrir le cas par un test selon FR-010 et T021 (contradicts)
- [X] T035 Revérifier l’inventaire après une lecture suspendue ou divergente et tester une substitution pendant le relevé selon FR-004 et FR-005 (partial)
- [X] T036 Compter en simulation les seuls motifs des attentes réelles et tester une copie déjà disponible selon FR-003 (partial)
- [ ] T037 Consigner sur matériel les preuves de réception, de mobilité et de rétablissement local attendues par T019 et SC-002 à SC-004 (partial)
- [ ] T038 Consigner avec le propriétaire les preuves de propagation et de récupération sur jeu autorisé attendues par T029 et SC-005 à SC-006 (partial)
