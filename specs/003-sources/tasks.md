# Tâches · 003 Sources

Suivre le [plan](plan.md), le [modèle](data-model.md) et le [contrat](contracts/sources.md). Chaque parcours commence par des tests en échec avant réalisation. Les tests sont fictifs, sans accès réseau ni secrets réels.

## Phase 1 · Préparation

- [X] T001 Lancer `python -B tests/run.py` et relever le résultat initial de `tests/run.py` pour 001 et 002.
- [X] T002 Préparer dans `tests/test_playlist.py` un transport fictif séquentiel avec capture des requêtes et refus de tout accès externe.

## Phase 2 · Fondations communes

- [X] T003 Tester dans `tests/test_playlist.py` les clés distinctes avec tiret, soulignement et casse différente ainsi que le rejet des identifiants invalides.
- [X] T004 Définir dans `music_sync/playlist.py` la validation et la conversion communes selon `data-model.md` pour `Item.video_id`, `Item.playlist_id`, `Reading.playlist_id` et `Entry.video_id`. Relancer T003.

## Phase 3 · US1 · Lecture fiable (P1)

Livraison minimale autonome. Sur deux pages fictives obtenir 51 occurrences et 50 vidéos. Distinguer vide, panne et incohérence sans déplacer la référence (FR-001 à FR-004, SC-001 et SC-002).

- [X] T005 [P] [US1] Tester dans `tests/test_playlist.py` les paramètres, la clé hors URL, le délai, les redirections, les refus et quotas, 51 occurrences sur deux pages dont deux homonymes et une vidéo répétée, les pages et champs invalides du contrat, y compris les anomalies combinées.
- [X] T006 [P] [US1] Tester dans `tests/test_sources.py` la transmission à 002 du vide, des pertes massives, du changement de playlist, d’une vidéo indisponible identifiée et d’une interruption entre deux absences. Pour chaque anomalie de FR-003, vérifier le statut, la référence intacte, la série interrompue et l’absence de retrait.
- [X] T007 [US1] Réaliser dans `music_sync/playlist.py` le GET HTTPS substituable du contrat sans redirection, avec fermeture systématique et erreurs filtrées.
- [X] T008 [US1] Valider la pagination et construire les occurrences dans `music_sync/playlist.py` selon `data-model.md` pour `Page.total`, `Page.next_token`, `Item.id`, `Item.playlist_id` et `Item.video_id`.
- [X] T009 [US1] Construire les succès et échecs dans `music_sync/playlist.py` selon `data-model.md` pour `Reading.cycle_id`, `Reading.at`, `Reading.status`, `Reading.total` et `Reading.entries`. Exécuter T005 et T006 avec le moteur existant.

## Phase 4 · US2 · Association locale (P2)

Sur une sélection fictive sans transport, résoudre deux homonymes et isoler la troisième cible défectueuse, sans toucher aux originaux (FR-005 à FR-007, SC-003 et SC-004).

- [X] T010 [P] [US2] Tester dans `tests/test_mapping.py` la table du contrat, les accents et virgules, les doublons de lignes, les entrées étrangères, les erreurs globales et chaque motif local. Distinguer une ligne mal formée attribuable d’une erreur globale. Permuter les homonymes et corriger leurs titres sans changer les associations.
- [X] T011 [P] [US2] Tester dans `tests/test_sources.py` la table et les originaux, y compris les sorties de racine, liens physiques et symboliques, jonctions, variantes de casse, fichiers spéciaux et permissions, avec doublures des attributs indisponibles et contrôle des ouvertures.
- [X] T012 [US2] Lire la table privée dans `music_sync/sources.py` selon `data-model.md` pour `Mapping.video_id` et `Mapping.relative_path` après validation du chemin et du type de la table. Distinguer erreurs globales et défauts locaux selon le contrat.
- [X] T013 [US2] Vérifier les composants et la lisibilité dans `music_sync/sources.py` avec `config.is_link`. Constituer les correspondances sélectionnées et l’inventaire selon `data-model.md` pour `Inventory.sources` et `Inventory.copies`. Relancer T010 et T011.

## Phase 5 · US3 · Reprise et diagnostic (P3)

Après correction, obtenir un seul ajout avec deux copies connues. Comparer les sorties et les originaux de deux contrôles identiques (FR-008 à FR-010, SC-003 à SC-005).

- [X] T014 [P] [US3] Tester dans `tests/test_sources.py` le parcours complet avec transport fictif, correction, disparition de ligne, copie protégée, état précédent, erreur de lecture sans accès à la table et absence d’écriture. Comparer les bilans de deux simulations identiques, les originaux, la table et l’état avant et après. Vérifier les décomptes de SC-003 et les seuls chemins proposés.
- [X] T015 [P] [US3] Tester dans `tests/test_mapping.py` la première position d’une attente répétée et la priorité des motifs sur les défauts combinés.
- [X] T016 [US3] Tester dans `tests/test_sources.py` la commande isolée, ses codes, les paramètres manquants, les intervalles par défaut, personnalisé et invalide, les refus avant cycle sans requête et les erreurs injectées contenant des valeurs privées témoins sur les deux flux de sortie. Couvrir le verrou absent, invalide ou occupé, deux processus concurrents, la libération sur erreur et la reprise après interruption, sans service distant.
- [X] T017 [US3] Relier lecture, inventaire et `sync.evaluate` dans `music_sync/sources.py` sous le verrou commun du contrat avec intervalle de 001 converti en secondes entières selon le contrat, état fourni et chemins réservés aux ajouts. Construire les attentes selon `data-model.md` pour `Wait.position` et `Wait.reason`.
- [X] T018 [US3] Ajouter dans `music_sync/sources.py` la commande ponctuelle, les contrôles de configuration de 001 et des chemins privés, le bilan filtré et les codes du contrat. Relancer T014 à T016.

## Phase 6 · Finalisation

- [X] T019 [P] Documenter dans `README.md` les entrées privées, la préparation unique du verrou et son usage commun à tous les contrôles, les droits, la stabilité de la racine, un exemple fictif de table et les limites de la commande sans historique.
- [X] T020 [P] Exécuter `specs/003-sources/quickstart.md` hors ligne et contrôler les résultats de `tests/run.py` sur Debian et Windows via `.github/workflows/ci.yml`. Signaler toute plateforme non vérifiée.

### Résultats de T020 et T025

Le 29 décembre 2026, 69 tests ont réussi deux fois avec Python 3.11.16 sur Windows et dans le conteneur Debian Bookworm épinglé par la CI, sans réseau pour le conteneur. La commande Windows du workflow a également été vérifiée avec `uv` hors ligne. La [CI de la PR nº 4](https://github.com/elpepitochoco/music-sync/actions/runs/52425973520) a ensuite validé le code corrigé de `f4a4ac6` avec 73 tests réussis et zéro échec sur [Debian](https://github.com/elpepitochoco/music-sync/actions/runs/52425973520/job/162173442060) et [Windows](https://github.com/elpepitochoco/music-sync/actions/runs/52425973520/job/162173442551). Aucun appel réel à YouTube ni essai sur des fichiers personnels.

## Ordre et parallélisme

T001 à T004 précèdent les parcours. Livrer US1 seule pour démontrer la lecture. US2 peut démarrer après T004 avec une sélection fabriquée. US3 dépend de US1 et US2. Terminer après validation de chaque parcours et de la suite globale.

Exemples parallèles dans des fichiers distincts — US1 T005 avec T006, US2 T010 avec T011, US3 T014 avec T015. Sérialiser les modifications de `tests/test_sources.py` entre parcours. T019 et T020 peuvent avancer ensemble après T018. La recette privée reste distincte de la CI.

## Phase 7: Convergence

- [X] T021 CRITICAL · F1 — Constitution IV, FR-009, FR-010, SC-005 (contradicts). Dans `music_sync/sources.py`, intercepter l’interruption clavier à la frontière de la commande et limiter le diagnostic à un motif prédéfini. Dans `tests/test_sources.py`, interrompre un contrôle fictif sous verrou et vérifier le code d’échec, les deux flux sans trace, chemin ou valeur privée, puis la réussite du contrôle suivant. Documenter le résultat dans `README.md`.
- [X] T022 F2 — FR-007, SC-004, T012 (partial). Dans `music_sync/sources.py`, isoler le chemin CSV trop long d’une ligne attribuable à une vidéo. Dans `tests/test_mapping.py`, associer A à un fichier valide et B à un champ dépassant la limite par défaut de `csv.field_size_limit()`. Vérifier que A reste disponible et que seule B reçoit un motif local. Préserver le refus global des tables réellement indéchiffrables.
- [X] T023 F3 — Plan, contexte technique, T013 (partial). Dans `music_sync/sources.py`, limiter les noms conservés aux composants recherchés pendant le parcours des dossiers. Dans `tests/test_mapping.py`, vérifier qu’une cible parmi mille fichiers étrangers ne fait pas conserver tout le répertoire. Préserver le contrôle de casse, le refus des liens et le parcours unique par dossier.
- [X] T024 F4 — US2 scénario 1, FR-005, T010 (partial). Dans `tests/test_mapping.py`, faire passer deux vidéos homonymes par la lecture fictive puis par la résolution locale, corriger un titre et inverser les occurrences au second passage. Vérifier que chaque identifiant conserve son propre chemin.
- [X] T025 F5 — T020, plan de validation (partial). À l’ouverture de la pull request, contrôler les résultats hébergés des jobs `debian` et `windows` de `.github/workflows/ci.yml` pour la révision proposée. Consigner les résultats et ne solder T020 qu’après confirmation des deux jobs. Les 69 tests réussis localement sur chaque plateforme ne prouvent pas cette exécution hébergée.
