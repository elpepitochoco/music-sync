# Tâches · 004 Audio

Suivre le [plan](plan.md), le [modèle](data-model.md) et le [contrat](contracts/audio.md). Commencer chaque parcours par ses tests en échec. Utiliser uniquement des entrées fictives hors ligne. Les chemins cités partent de la racine du dépôt.

## Phase 1 · Préparation

- [X] T001 Exécuter `python -B tests/run.py` avec Python 3.11.16 sur Windows et Debian et relever la référence de 001 à 003.
- [X] T002 Préparer dans `tests/audio_debian.py` les signaux temporaires non musicaux, les fichiers de recette et les contrôles de disponibilité des outils. Dans `.github/workflows/ci.yml`, installer FFmpeg depuis la distribution Debian, relever les versions et rendre cette suite obligatoire via `tests/run.py` sans exposer de traces privées.

## Phase 2 · Fondations communes

- [X] T003 [P] Dans `tests/test_sources.py`, prouver qu’un appelant peut conserver le verrou de 003 jusqu’à la fin du traitement, sans deuxième lecture ni écriture de la simulation. Couvrir les sélections incomplètes, vides, massives et étrangères. Enchaîner deux commandes avec une référence incluant une vidéo sans source et simuler l’échec de sauvegarde du suivi.
- [X] T004 [P] Dans `tests/test_publication.py`, tester les répertoires imbriqués, les liens, les volumes différents, l’état inconnu et la bibliothèque préexistante sans preuve de propriété.
- [X] T005 Extraire dans `music_sync/sources.py` la partie commune sous verrou en préservant `sources.check` et les décisions de `music_sync/sync.py`. Fournir l’identité, la position et la résolution selon `data-model.md` pour `Candidate.video_key`, `Candidate.position` et `Candidate.relative_path`. Vérifier le volet sous verrou de T003.
- [X] T006 Créer dans `music_sync/publication.py` les contrôles de répertoires privés, le registre versionné et l’inventaire prudent selon `data-model.md` pour `Copy.identity`, `Copy.alias`, `Copy.filename`, `Copy.digest`, `Copy.file_id`, `Copy.inputs`, `Copy.revision` et `Selection.tracking`. Refuser toute réparation implicite. Vérifier T004.

## Phase 3 · US1 · Écouter une copie vérifiée (P1)

Livraison minimale sur bibliothèque d’essai vide. Deux résultats valides sur trois, paquets AAC préservés et défaut isolé. FR-001 à FR-003, FR-006, FR-009, SC-001, SC-002 et SC-006.

- [X] T007 [P] Dans `tests/audio_debian.py`, comparer les paquets AAC avant et après copie, convertir les formats admis et contrôler la piste unique, le décodage complet, la durée et les originaux. Placer un média corrompu en premier.
- [X] T008 [P] Dans `tests/test_audio.py`, simuler outil absent, délai, entrée non autorisée, piste manquante, source remplacée par un lien, réponse incohérente, erreurs privées et interruption. Vérifier les arguments, l’environnement, l’arrêt effectif des processus et les sorties. Injecter une valeur privée témoin dans chaque famille d’erreur de SC-006.
- [X] T009 Dans `music_sync/audio.py`, revalider la source et exécuter les outils avec les restrictions du contrat. Choisir la piste, préparer le M4A privé et vérifier son intégrité selon `data-model.md` pour `Media.mode` et `Media.duration`.
- [X] T010 Dans `tests/test_publication.py`, couvrir la première publication, une collision tardive, un échec avant exposition et la récupération après création interrompue entre les deux liens. Provoquer une interruption pendant la préparation, une cible étrangère de contenu identique et un temporaire inconnu.
- [X] T011 Dans `music_sync/publication.py`, réserver une cible avec libellé neutre par défaut et publier sans écrasement. Enregistrer et rapprocher l’intention selon `data-model.md` pour `Pending.identity`, `Pending.operation`, `Pending.temporary`, `Pending.file_id`, `Pending.inputs` et `Pending.digest`. Vérifier T010.
- [X] T012 Dans `music_sync/audio.py`, relier la commande d’ajout à la sélection acceptée, au traitement séquentiel et au registre sous verrou commun. Charger puis enregistrer le suivi de 002 selon `data-model.md` pour `Selection.tracking` avant toute préparation, y compris lors des lectures refusées. Filtrer les bilans et codes selon `data-model.md` pour `Outcome.status` et `Outcome.reason`. Exécuter T007 et T008.

## Phase 4 · US2 · Retrouver les titres (P2)

Recette indépendante sur candidats fictifs et conteneurs temporaires. Vérifier les trois priorités, les versions et deux homonymes. FR-004, FR-005, SC-003 et SC-006.

- [X] T013 [P] Dans `tests/test_playlist.py`, couvrir les titres absents, invalides, indisponibles, corrigés et dupliqués sans altération de l’identité ni des décomptes.
- [X] T014 [P] Dans `tests/test_audio.py`, vérifier les priorités, les suffixes fermés, Live et Remix, les artistes inconnus, les valeurs locales invalides suivies d’une valeur valide du conteneur, les données privées injectées dans les champs autorisés, les accents, caractères interdits, noms réservés, titres longs et collisions de casse.
- [X] T015 [P] Dans `tests/audio_debian.py`, relire les champs des fichiers publiés et prouver l’absence de valeur privée témoin dans les étiquettes et noms, de commentaire privé, image ou vidéo, la conservation de l’AAC et la distinction des homonymes.
- [X] T016 Dans `music_sync/playlist.py` et `music_sync/sources.py`, transmettre en mémoire le titre disponible selon `data-model.md` pour `Candidate.fallback_title`. Conserver les sorties publiques de 003 et relancer T013.
- [X] T017 Dans `music_sync/audio.py`, filtrer les valeurs privées avant et après nettoyage et écrire les seuls champs admis selon `data-model.md` pour `Tags.title`, `Tags.artist` et `Tags.album`. Construire le nom initial avec `music_sync/publication.py` selon `data-model.md` pour `Copy.alias` et `Copy.filename`. Relancer T014 et T015.

## Phase 5 · US3 · Reprise et remplacement (P3)

Recette avec registre fictif et copie existante. Seule la révision ciblée peut changer. FR-006 à FR-009, SC-004 à SC-006.

- [X] T018 [P] Dans `tests/test_publication.py`, injecter les interruptions avant et après remplacement, une panne de registre, le manque d’espace, les liens, les modifications externes et les cibles étrangères. Vérifier empreintes et absence de doublons à la reprise. Distinguer une création interrompue avec historique d’un remplacement interrompu. Interrompre les deux cas de résultat inchangé de part et d’autre de la confirmation de révision.
- [X] T019 [P] Dans `tests/test_audio.py`, simuler deux contrôles simultanés, un changement de source sans accord, un remplacement explicite, un rejeu, des entrées identiques, un résultat identique malgré un changement d’entrée, une demande périmée ou hors sélection et un réajout sans copie. Compter les appels aux outils et les écritures.
- [X] T020 Dans `music_sync/publication.py`, rapprocher ancien et nouveau contenu, finaliser une seule fois les publications interrompues et limiter le nettoyage aux préparations reconnues. Vérifier l’identité physique et l’empreinte au dernier moment, remplacer atomiquement ou consommer la demande sans réécriture selon `data-model.md` pour `Pending.operation`, `Copy.file_id`, `Copy.inputs`, `Copy.digest`, `Copy.revision` et `Replacement.target`. Relancer T018.
- [X] T021 Dans `music_sync/audio.py`, traiter la demande unique selon `data-model.md` pour `Replacement.target`, y compris pour une copie conservée par 002. Refuser les cibles protégées, maintenir le parcours ordinaire sans reconversion et relancer T019.
- [X] T022 Dans `tests/audio_debian.py`, exécuter la commande sur une sélection fictive avec outils réels, rejouer à état identique et après changement de source, remplacer une copie puis vérifier qu’une ancienne demande ne modifie aucun fichier.

## Phase 6 · Finalisation

- [X] T023 [P] Documenter dans `README.md` les outils, les répertoires, les permissions, les commandes, les motifs, la reprise et la séparation entre simulation et publication.
- [X] T024 [P] Exécuter la partie automatisée de `specs/004-audio/quickstart.md` deux fois par plateforme via `tests/run.py` puis contrôler les jobs de `.github/workflows/ci.yml`. Signaler toute preuve manquante.
- [X] T025 Consigner dans `specs/004-audio/quickstart.md` la recette humaine de SC-002 sur les deux appareils ou son statut en attente. Seules les quatre lectures effectives et l’observation des champs du lecteur permettent de confirmer la compatibilité.

## Preuves de réalisation

- T001 — 73 tests réussis sur chaque plateforme avant modification.
- T024 — deux passages locaux réussis avec Python 3.11.16. La [CI du code de la PR nº 5](https://github.com/elpepitochoco/music-sync/actions/runs/52526579683) confirme 98 tests sur Windows et 103 sur Debian Bookworm, dont cinq essais serveur avec FFmpeg et ffprobe 5.1.9. Aucun échec.
- T025 — le [statut de recette](quickstart.md#recette-privée-sur-appareils) est consigné. Les quatre lectures réelles de SC-002 restent en attente. Aucun fichier personnel ni accès à la playlist réelle pendant la validation automatisée.

## Dépendances et livraison

T001 et T002 préparent la référence. T003 et T004 peuvent avancer ensemble. T005 vérifie le passage sous verrou avec un suivi fourni. T006 prépare sa persistance et T012 vérifie les séquences de T003 entre commandes. US1 donne une première copie vérifiée en environnement isolé. US2 complète les informations musicales. US3 s’appuie sur l’identité publiée et la préparation validée. Ne pas mettre en service avant les protections de reprise.

Exemples de travaux parallèles dans des fichiers distincts — US1 T007 avec T008, US2 T013 avec T014 et T015, US3 T018 avec T019. T023 et T024 suivent T022. La recette humaine T025 suit les contrôles automatisés et reste indépendante de la mise en place de 005.

## Phase 7: Convergence

- [X] T026 CRITICAL · F1 — Constitution III, FR-006, SC-005 (contradicts). Dans `music_sync/publication.py`, contrôler les fichiers annexes du registre avant ouverture SQLite. Dans `tests/test_publication.py`, préserver un faux journal et vérifier la reprise avec un vrai journal de transaction interrompue.
- [X] T027 CRITICAL · F2 — Constitution V, FR-008, T020 (contradicts). Lier le registre aux répertoires de publication et de préparation dans `music_sync/publication.py`. Tester dans `tests/test_publication.py` le changement de chaque répertoire en cours de reprise et la relance avec les bons dossiers. Documenter le refus dans `README.md`.
- [X] T028 CRITICAL · F3 — Constitution IV, FR-005, T017 (contradicts). Filtrer les références locales et chemins privés dans `music_sync/audio.py`. Vérifier le repli du titre et des étiquettes dans `tests/test_audio.py` et dans les fichiers réels de `tests/audio_debian.py`.
- [X] T029 F4 — FR-003, FR-009, T008 (partial). Dans `music_sync/audio.py`, traiter les structures de sonde incohérentes comme une erreur locale. Vérifier dans `tests/test_audio.py` la poursuite du lot et l’absence de diagnostics bruts.
- [X] T030 F5 — FR-007, T019 (missing). Dans `tests/test_audio.py`, simuler une demande pour une copie gérée hors sélection acceptée. Vérifier le refus sans traitement des autres ajouts ni modification du fichier ou de sa révision.
