# Plan de réalisation · 002-synchronisation

Branche `002-synchronisation` · 2026-12-28 · [Spécification](spec.md)

## Résumé

Calculer un bilan explicable à partir d’un relevé fictif et d’un suivi antérieur.
La simulation enchaîne les transitions en mémoire. Un scénario de recette distinct
enregistre explicitement les cycles pour prouver la reprise. Le prototype ne sait
ni télécharger ni modifier de musique.

## Contexte technique

- Python 3.11.16, bibliothèque standard, `sqlite3` et `unittest`. Réutiliser
  le lanceur de tests et la CI Debian et Windows de 001. Aucun paquet supplémentaire.
- Une playlist, plusieurs occurrences par titre. Comparaison par ensembles,
  tri uniquement pour le bilan. Recette avec au moins 51 entrées et 100 titres
  pour les seuils. Aucun objectif de débit imposé.
- Isoler la lecture de l’intervalle de `music_sync/config.py` pour partager sa
  validation sans imposer de dossier à la simulation. Les scénarios intégrés
  fixent les entrées, y compris le temps et l’intervalle.
- Base de recette temporaire dédiée `tracking.sqlite3`. Création explicite dans
  un dossier privé vierge, jamais par repli sur erreur. Marqueur de format distinct
  de 001 et version 1. Avant écriture, refuser lien, point de réanalyse, alias
  physique multiple, schéma ou version inconnus et corruption. Réutiliser les
  contrôles pertinents du socle sans assouplir `state.validate`.
  Sérialiser les auteurs par `BEGIN IMMEDIATE` sans attente. Aucune migration
  de `state.sqlite3` et aucune base de production supplémentaire.
- Les choix de représentation sont révisables. Pour la recette, une relecture
  après accord qui ne confirme pas encore toutes les absences rend l’accord caduc
  par précaution. Cette convention
  devra être confirmée avant mise en service réelle.

## Contrôle constitutionnel

| Principe | Avant conception | Après conception |
| --- | --- | --- |
| I | Réutiliser le socle | Un calcul partagé, aucune dépendance nouvelle |
| II | Partir des parcours propres | Modèle et jeux fictifs indépendants de ytmsync |
| III | Préserver les données | Propositions uniquement, référence gelée et cibles protégées |
| IV | Exclure les données privées | Alias fictifs, diagnostics fermés et espace de test isolé |
| V | Distinguer consultation et écriture | Simulation pure, accord ciblé, cycle unique et transaction |
| VI | Reproduire les limites et pannes | Horloge injectée, suite commune et guide de recette |
| VII | Respecter les rôles des appareils | Debian et Windows pour le moteur, recette Android réservée à 005 |

Aucune dérogation à la [constitution](../../.specify/memory/constitution.md).
Le périmètre de recette ne lève aucun préalable à une suppression réelle.

## Structure du projet

### Documentation et phases

0. [Recherche](research.md) sur le calcul, les seuils et l’isolation du suivi.
1. [Modèle](data-model.md), [contrat](contracts/simulation.md) et
   [recette](quickstart.md) pour les parcours locaux.
2. [Tâches](tasks.md) de réalisation ultérieure, du calcul à la reprise.

### Fichiers visés lors de l’implémentation

| Chemin depuis la racine | Responsabilité |
| --- | --- |
| `music_sync/config.py` et `tests/test_config.py` | Réglage de durée partagé avec 001 |
| `music_sync/sync.py` | Entrées, calcul pur, suivi, protections et identification des cycles déjà traités |
| `music_sync/simulate.py` | Démonstration locale et présentation des bilans |
| `music_sync/tracking.py` | Enregistrement transactionnel et reprise de recette |
| `tests/test_sync.py` et `tests/test_simulate.py` | Identité, sources, affichage, absence d’effets |
| `tests/test_removals.py` et `tests/test_safeguards.py` | Temps, seuils, erreurs, accords et cibles |
| `tests/test_tracking.py` | Réouverture, conflits et interruptions |
| `README.md`, `tests/run.py` et `.github/workflows/ci.yml` | Documenter les usages et réutiliser la découverte existante |

## Suivi de la complexité

Les scénarios intégrés évitent un nouveau format de fichier utilisateur.
Le stockage de recette sert uniquement à démontrer la reprise. L’intégration du
suivi dans l’inventaire réel nécessitera une migration explicitement validée.
Le lot 003 fournira les relevés et les sources autorisées, 004 traitera les copies,
005 assurera l’ordonnancement et la distribution.
