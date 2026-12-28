# Tâches · 001-socle

À réaliser après revue. Chemins depuis la racine du dépôt. Les références à
[data-model.md](data-model.md) et au [contrat](contracts/cli.md) sont normatives
pour ce plan. Chaque phase suit la précédente. Les tâches marquées [P] dans un même
groupe peuvent avancer ensemble.

## Phase 1 — Préparation

- [X] T001 Créer le module vide `music_sync/__init__.py` et documenter Python et SQLite dans `README.md` (FR-006).

## Phase 2 — Prérequis communs

- [X] T002 Préparer dans `tests/test_cli.py` un lancement isolé sans cache, environnement privé hérité ni réseau, avec dossier temporaire, capture des deux flux et du statut, données fictives et échecs sans valeurs brutes (FR-003, FR-007, SC-003).

## Phase 3 — US1 · Vérifier sans écrire (P1)

Premier incrément utilisable. Recette indépendante avec `check`, durée par défaut,
durée personnalisée et erreurs, sans base ni musique.

- [X] T003 [P] [US1] Couvrir dans `tests/test_config.py` défaut, 900, zéros initiaux, valeurs vides, nulles, signées, fractionnaires et non numériques, dossier absent, relatif, illisible ou lié (FR-001, FR-002, SC-001).
- [X] T004 [P] [US1] Dans `tests/test_cli.py` couvrir les arguments inconnus, les priorités d’erreur, les bilans et statuts de vérification, l’absence d’écriture et de fuite de sentinelles privées (FR-001, FR-003, FR-007, SC-001, SC-003).
- [X] T005 [US1] Lire et valider les variables dans `music_sync/config.py` selon `data-model.md` pour `Settings.state_dir` et `Settings.interval_seconds` (FR-001, FR-002).
- [X] T006 [US1] Dans `music_sync/__main__.py` relier `check` aux réglages et au journal selon `data-model.md` pour `Report.operation` et `Report.reason`, avec le format et les statuts du contrat (FR-001, FR-003, FR-007, SC-003).

## Phase 4 — US2 · Préparer puis rouvrir (P1)

Recette indépendante sur dossier vierge et états fictifs préexistants. Exiger une
seule publication et une reprise sans altération.

- [X] T007 [P] [US2] Dans `tests/test_state.py` couvrir création, réouverture sans changement de contenu ni de date, fichier vide, étranger, corrompu, mauvaise version, schéma inattendu, lien et fichiers annexes avec ou sans base principale (FR-004, FR-005, SC-002).
- [X] T008 [P] [US2] Dans `tests/test_recovery.py` forcer verrou puis libération, espace insuffisant, volume incompatible, collision de deux créations et interruption de part et d’autre de la publication. Contrôler préservation, nettoyage ciblé et relance (FR-005, FR-007, SC-002).
- [X] T009 [P] [US2] Étendre `tests/test_cli.py` à tous les résultats de `init`, y compris réglages invalides, exceptions simulées contenant des secrets fictifs et absence d’écriture hors dossier (FR-002, FR-003, FR-007, SC-003).
- [X] T010 [US2] Réaliser dans `music_sync/state.py` la reconnaissance en lecture seule et la création exclusive selon le cycle de `data-model.md` pour `State.application_id` et `State.user_version`, sans récupération automatique (FR-004, FR-005, SC-002).
- [X] T011 [US2] Brancher `init` après validation dans `music_sync/__main__.py` et traduire les échecs en motifs fermés selon le contrat (FR-002, FR-003, FR-004, FR-005, FR-007).

## Phase 5 — US3 · Reproduire la recette (P2)

Recette indépendante à partir d’une copie neuve. Comparer les verdicts locaux
et distants puis provoquer un échec isolé.

- [X] T012 [P] [US3] Décrire dans `README.md` les commandes du guide, l’isolation du dossier, les versions et le diagnostic d’un échec volontaire sans divulgation (FR-006, FR-007, SC-004).
- [X] T013 [P] [US3] Préparer dans `tests/run.py` le rapport filtré et les refus définis au plan. Définir les deux tâches du plan dans `.github/workflows/ci.yml` avec versions figées, droits minimaux, suite commune, verdict par cas et propagation du statut d’échec (FR-006, FR-007, SC-004).

## Phase 6 — Revue transversale

- [X] T014 Dérouler `specs/001-socle/quickstart.md` avec la suite et `.github/workflows/ci.yml`, comparer les verdicts, contrôler les rapports avec les sentinelles, une suite vide, un cas ignoré et une erreur de découverte et consigner les preuves anonymisées dans la PR (FR-003, FR-006, FR-007, SC-001, SC-002, SC-003, SC-004).

## Dépendances et stratégie de livraison

T001 → T002 → US1 → US2 → US3 → T014. Livrer d’abord US1. Pour chaque parcours,
faire échouer les nouveaux cas avant réalisation puis rejouer les parcours acquis.
US2 réutilise la validation et US3 exige les deux parcours pour comparer la suite entière.

Exemples parallèles par parcours après les prérequis respectifs
— US1 regroupe T003 et T004, US2 regroupe T007 à T009, US3 regroupe T012 et T013.
Rejoindre chaque groupe avant la tâche suivante.

## Phase 7: Convergence

- [X] T015 Refuser dans `music_sync/state.py` les octets hors pages, sans altération, et couvrir le cas dans `tests/test_state.py` selon US2/AC2 et FR-005 (partial).
- [X] T016 Corriger dans `tests/run.py` le verdict du test parent en cas de sous-test défaillant et couvrir le rapport dans `tests/test_report.py` selon SC-004 et T013 (partial).
- [X] T017 Compléter dans `tests/test_cli.py` la preuve de confidentialité sur erreur injectée et de confinement des écritures selon T009, FR-003 et FR-007 (partial).
