# Plan de réalisation · 001-socle

Branche `001-socle` · 2026-12-28 · [Spécification](spec.md)

## Résumé

Deux opérations ponctuelles séparent la vérification des réglages et la création
explicite de l’état. Le bilan va au journal local. Aucun processus permanent.

## Contexte technique

- Python 3.11, bibliothèque standard, SQLite local et `unittest`. Aucune dépendance
  applicative tierce. Un seul exploitant, un dossier privé et une base.
- Debian cible le serveur. Windows sert aussi à la validation de portabilité du socle.
  Android reçoit les fichiers du lot 005. Aucun objectif de latence en 001.
- GitHub Actions sur `pull_request` avec accès `contents: read`, sans secret
  personnel. Deux tâches, conteneur Debian avec Python 3.11 et Windows avec Python
  3.11. Figer les actions par empreinte de commit et l’image par digest lors de
  l’implémentation. Consigner versions Python et SQLite. Après préparation de
  l’environnement, aucun service externe pour les scénarios.

### Rapports de tests

Utiliser le même point d’entrée localement et en CI. Dans `tests/run.py`,
rendre la racine du dépôt importable et découvrir les cas avec `unittest`.
Ne transmettre que leurs noms statiques, verdicts et totaux. Capturer les flux
sans publier leur contenu, les traces, valeurs d’assertion ou chemins. Les erreurs
de découverte doivent donner un échec générique. Refuser une suite vide ou un cas
ignoré. Aucun rapport brut en pièce jointe. Un échec injecté avec chemin et jeton
fictifs doit laisser le nom du cas visible et les deux sentinelles absentes.

## Contrôle constitutionnel

| Principe | Avant conception | Après conception |
| --- | --- | --- |
| I | Réduire les dépendances | Deux opérations, bibliothèque standard, CI du dépôt |
| II | Partir des parcours propres | Modèle minimal original, cas fictifs |
| III | Protéger l’existant | Lecture seule ou création exclusive, refus des états douteux |
| IV | Séparer état et partage | Dossier privé et journal à vocabulaire fermé |
| V | Répéter sans effet supplémentaire | Réouverture sans écriture, conflit sans écrasement |
| VI | Reproduire les échecs | Guide commun et tests isolés sur deux environnements |
| VII | Distinguer les cibles | Debian et Windows dès 001, fichiers et recette mobile en 004–005 |

La [constitution](../../.specify/memory/constitution.md) ne requiert aucune dérogation
pour ce plan. Ce contrôle documentaire reste distinct de la recette.

## Structure du projet

### Documentation et phases

0. [Recherche](research.md) — arbitrages techniques et limites.
1. [Modèle](data-model.md), [contrat local](contracts/cli.md) et
   [guide de validation](quickstart.md) — contraintes et observations attendues.
2. [Tâches](tasks.md) — séquence de réalisation ultérieure par parcours.

### Fichiers futurs depuis la racine

| Emplacement | Rôle |
| --- | --- |
| `music_sync/__init__.py` et `music_sync/__main__.py` | Module, choix de l’opération et journal |
| `music_sync/config.py` | Lecture et validation des réglages |
| `music_sync/state.py` | Création et reconnaissance de l’état |
| `tests/test_config.py` et `tests/test_cli.py` | Réglages, contrat et confidentialité |
| `tests/test_state.py` et `tests/test_recovery.py` | Intégrité, courses et interruptions |
| `.github/workflows/ci.yml` et `README.md` | Recette reproductible et instructions |

## Suivi de la complexité

Les liens physiques exigent un volume compatible. Cette contrainte vise à empêcher
un écrasement concurrent, sans service de verrouillage. Le lot 002 devra traiter les
alias résiduels avant toute mutation, définir les tables et isoler la simulation.
003 fournira les relevés, 004 publiera les fichiers et 005 choisira un déclencheur
unique. Aucun adaptateur anticipé.
