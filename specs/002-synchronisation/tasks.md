# Tâches · 002-synchronisation

Chemins depuis la racine du dépôt. Appliquer le [modèle](data-model.md) et le
[contrat](contracts/simulation.md). Les coches indiquent les tâches terminées. Pour chaque
parcours, constater les échecs des nouveaux tests avant de réaliser le comportement.

## Phase 1 — Préparation

- [X] T001 Relever les verdicts de référence de 001 avec `tests/run.py` et documenter dans `README.md` le périmètre fictif sans accès musical (FR-003, FR-008, SC-005).

## Phase 2 — Prérequis communs

- [X] T002 Couvrir dans `tests/test_config.py` la durée par défaut, une durée personnalisée, les refus et rejouer `tests/test_cli.py` pour la compatibilité des commandes de 001 (FR-005).
- [X] T003 Extraire dans `music_sync/config.py` la validation partagée de l’intervalle indépendamment du dossier privé, en conservant le contrat du socle (FR-005).

## Phase 3 — US1 · Expliquer sans écrire (P1)

Premier incrément utilisable. Deux simulations sur A, A, B doivent donner deux
décisions identiques sans écriture. Vérifier également l’attente d’un titre sur trois.

- [X] T004 [P] [US1] Dans `tests/test_sync.py` couvrir doublons, homonymes, renommage, ordre, indisponibilité, première sélection, source absente puis disponible et entrées inchangées (FR-001, FR-002, SC-001, SC-002).
- [X] T005 [P] [US1] Dans `tests/test_simulate.py` contrôler les deux sorties, le refus des arguments, les motifs, la répétition, le rejeu non consécutif, les collisions de clé, le temps en recul et l’absence de réseau, d’écriture, d’ouverture de base et de fuite de valeurs privées (FR-003, SC-001, SC-005).
- [X] T006 [US1] Définir les entrées dans `music_sync/sync.py` selon `data-model.md` pour `Reading.cycle_id`, `Reading.playlist_id`, `Reading.at`, `Reading.status`, `Reading.total`, `Reading.entries`, `Entry.video_id`, `Entry.title`, `Entry.available`, `Inventory.sources` et `Inventory.copies` (FR-001, FR-002, FR-004).
- [X] T007 [US1] Réaliser dans `music_sync/sync.py` le calcul pur des présences et décisions par clé selon `data-model.md` pour `Tracking.playlist_id`, `Tracking.reference` et `Tracking.counts`. Conserver par défaut les absents avant les protections des phases suivantes (FR-001, FR-002, FR-003).
- [X] T008 [US1] Exposer dans `music_sync/simulate.py` le bilan français ordonné et le premier scénario du contrat, avec erreurs fermées. Ajouter dans `music_sync/sync.py` le contrôle des cycles selon `data-model.md` pour `Reading.cycle_id` et `Reading.at` et l’utiliser avec un index en mémoire, sans persistance (FR-003, SC-001, SC-002).

## Phase 4 — US2 · Confirmer puis permettre le retour (P1)

Sur dix titres, isoler une perte à 0, 60 et 1800 secondes. Vérifier le retour
avant confirmation et le réajout après retrait fictif.

- [X] T009 [P] [US2] Couvrir dans `tests/test_removals.py` la dernière occurrence, les instants limites, un intervalle personnalisé, la séquence absence puis erreur puis absence, le retour et la proposition unique (FR-001, FR-004, FR-005, SC-003).
- [X] T010 [P] [US2] Étendre `tests/test_sync.py` au réajout avec ou sans source et à la conservation des originaux, liens, cibles sortantes, copies absentes ou étrangères (FR-002, FR-008, SC-002, SC-004).
- [X] T011 [US2] Implémenter dans `music_sync/sync.py` le refus des relevés incomplets ou incohérents avant comparaison, le suivi temporel, sa remise à zéro après erreur et la déduplication des propositions selon `data-model.md` pour `Tracking.absences` et `Tracking.proposed`. Ne proposer que des copies gérées admissibles (FR-004, FR-005, FR-008).

## Phase 5 — US3 · Suspendre les retraits dangereux (P1)

Utiliser une référence connue par cas. Distinguer une perte ordinaire d’une
suspension et démontrer qu’aucun accord ne permet de changer de playlist.

- [X] T012 [P] [US3] Dans `tests/test_safeguards.py` couvrir les huit frontières de SC-004, premier vide, vidage, renouvellement du blocage, ajouts simultanés, changement de playlist, accord exact, relecture trop proche, accord périmé après erreur, différent ou rejoué, suspension renouvelée à pertes identiques et priorité des copies protégées (FR-006, FR-007, FR-008).
- [X] T013 [P] [US3] Dans `tests/test_sync.py` simuler 51 entrées puis une lecture partielle, un identifiant manquant, un total incohérent et un accès refusé. Exiger référence intacte, série interrompue et zéro action (FR-004, SC-004).
- [X] T014 [P] [US3] Étendre `tests/test_simulate.py` au bilan de suspension, à la liste exacte des pertes, au nombre et au motif avant et après relecture, aux quatre propositions de SC-004 et au refus sans liste pour une autre playlist (FR-003, FR-007, SC-004).
- [X] T015 [US3] Dans `music_sync/sync.py` refuser les changements de playlist sans calcul des pertes, appliquer les seuils sur référence figée, renouveler la clé à chaque blocage et contrôler l’accord selon `data-model.md` pour `Tracking.block`, `Approval.playlist_id`, `Approval.losses` et `Approval.cycle_id` (FR-004, FR-006, FR-007, FR-008).
- [X] T016 [US3] Compléter `music_sync/simulate.py` avec le scénario de quatre pertes sur cinq, la suspension expliquée et sa levée ciblée après relecture fictive (FR-003, FR-007, SC-004).

## Phase 6 — US4 · Reprendre un cycle (P2)

Sur une base temporaire dédiée, interrompre et rejouer le même cycle. Contrôler
la reprise de la référence et des protections avec une seule transition validée.

- [X] T017 [P] [US4] Tester dans `tests/test_tracking.py` le stockage isolé, le refus des alias et états inconnus, les collisions, le temps en recul, le rejeu non consécutif, la reprise après une lecture partielle enregistrée sans seconde transition au rejeu, l’accord périmé après reprise, les erreurs, deux auteurs, les interruptions et la réouverture avec blocage actif (FR-009, SC-005).
- [X] T018 [P] [US4] Dans `tests/test_simulate.py` démontrer que la simulation laisse intacts l’état de 001, le suivi fictif, les compteurs et l’accord en attente (FR-003, FR-009, SC-001).
- [X] T019 [US4] Créer et contrôler dans `music_sync/tracking.py` le stockage temporaire versionné selon `data-model.md` pour `Reading.cycle_id` et les règles de persistance, sans migration du socle (FR-009).
- [X] T020 [US4] Dans `music_sync/tracking.py` relire et valider transactionnellement le cycle, le bilan et le suivi calculé. Réutiliser le contrôle des cycles de T008 sous transaction pour refuser les conflits et restituer un statut sans seconde action lors du rejeu (FR-004, FR-009, SC-005).

## Phase 7 — Recette transversale

- [X] T021 Finaliser les commandes dans `README.md` et dérouler `specs/002-synchronisation/quickstart.md`. Comparer les deux passages de `tests/run.py` aux verdicts de `.github/workflows/ci.yml` sans publier de données privées (SC-001, SC-002, SC-003, SC-004, SC-005).

## Dépendances et stratégie de livraison

T001 → T002 → T003 → US1 → US2 → US3 → US4 → T021.
Pour chaque parcours, terminer les tests marqués [P] avant la réalisation puis
rejouer les parcours précédents. US1 suffit à montrer le premier bilan.
US2 reste interne jusqu’à la mise en place de toutes les protections de US3.
US4 réutilise le calcul complet sans ajouter de mode d’écriture à la simulation.

Exemples de travaux parallèles après les prérequis de chaque phase —
US1 regroupe T004 et T005, US2 T009 et T010, US3 T012 à T014, US4 T017 et T018.

## Phase 8: Convergence

- [X] T022 CRITICAL — Dans `music_sync/sync.py`, couper les absences et invalider tout accord lors du refus d’une lecture sans identifiant de playlist. Couvrir le retour à une lecture fiable dans `tests/test_removals.py` et `tests/test_tracking.py` selon Constitution III, FR-004 et FR-005 (contradicts).
- [X] T023 CRITICAL — Dans `music_sync/tracking.py`, refuser les journaux SQLite douteux avant ouverture sans les modifier. Vérifier la préservation des annexes et la reprise après interruption dans `tests/test_tracking.py` selon Constitution III et FR-009 (contradicts).
- [X] T024 Valider les structures des entrées et de la reprise avant écriture dans `music_sync/sync.py` et `music_sync/tracking.py`. Tester accord mal formé, inventaire corrompu et refus sans exception brute dans `tests/test_tracking.py` selon T006, T020 et FR-009 (partial).
- [X] T025 Distinguer après accord la liste complète des pertes des propositions admissibles dans `music_sync/simulate.py` et vérifier la présence de cibles protégées dans `tests/test_simulate.py` selon FR-003, FR-007 et T014 (partial).

## Phase 9: Convergence

- [X] T026 CRITICAL — Figer les pertes présentées et approuvées dans `music_sync/sync.py`. Vérifier dans `tests/test_safeguards.py` que le passage de quatre pertes à trois rend l’accord initial inapplicable selon Constitution III, FR-007 et US3/AC3 (contradicts).
