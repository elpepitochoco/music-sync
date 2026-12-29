# Plan de réalisation · 003 Sources

**Branche** `003-sources` · 29 décembre 2026 · [Spécification](spec.md)

## Synthèse

Lire une playlist non répertoriée, valider toutes les occurrences puis résoudre les fichiers explicitement associés. Fournir à 002 un succès complet ou un échec exploitable. Le contrôle ponctuel reste sans écriture. Les choix de réalisation sont des propositions.

## Contexte technique

- Projet Python en ligne de commande, version de référence 3.11.16. Bibliothèque standard `http.client`, `urllib.parse`, `json`, `csv` et `pathlib`. Aucune installation supplémentaire.
- Debian pour le serveur, Windows pour la compatibilité des chemins et des tests. Android reçoit les fichiers publiés en 005.
- Données en mémoire, table et originaux locaux en lecture seule. Pas de migration SQLite.
- Une playlist, une requête par page, un passage sur la table et au plus une validation de cible par vidéo distincte. Mémoire proportionnelle aux occurrences et correspondances. Recette sur au moins deux pages.
- `unittest` via `python -B tests/run.py` sur la CI existante. Remplacer le transport en test et isoler les fichiers temporaires.

## Constitution avant et après conception

| Principe | Avant | Après conception |
| --- | --- | --- |
| I Simplicité | Réutiliser 001 et 002 | Deux modules, aucune dépendance nouvelle |
| II Indépendance | Partir des besoins V1 | Documentation publique et exemples originaux uniquement |
| III Conservation | Protéger les originaux et la référence | Lecture seule, échec explicite, aucun retrait exécuté |
| IV Confidentialité | Limiter les données exposées | Clé hors URL, table privée, motifs fermés et positions |
| V Idempotence | Un seul contrôle à la fois | Verrou système non bloquant pour tout contrôle dès 003, déclencheur unique en 005 |
| VI Reproductibilité | Aucune clé requise en CI | Transport fictif, deux systèmes et données temporaires |
| VII Compatibilité | Préserver le déploiement cible | Chemins contrôlés sur Debian et Windows, aucun changement client |

Aucune dérogation nécessaire à la conception. Les preuves d’exécution restent à produire.

## Structure et phases

0. [Recherche](research.md) — pagination, table, confidentialité et réutilisation du moteur.
1. [Modèle](data-model.md), [contrat](contracts/sources.md) et [guide de recette](quickstart.md) — interfaces et résultats attendus.
2. [Tâches](tasks.md) — livraison progressive par parcours après revue.

| Emplacement futur | Responsabilité |
| --- | --- |
| `music_sync/playlist.py` | Transport, validation des pages et adaptation au relevé de 002 |
| `music_sync/sources.py` | Exclusion mutuelle, table, validation locale, appel à 002 et commande ponctuelle |
| `music_sync/config.py` et `music_sync/sync.py` | Réutiliser les contrôles existants et la décision pure sans changer les contrats |
| `tests/test_playlist.py`, `tests/test_mapping.py` et `tests/test_sources.py` | Recettes indépendantes puis intégration hors ligne |
| `README.md` | Utilisation privée et limites du contrôle |

## Limites de complexité

Réutiliser le dossier privé de 001 et un fichier de verrouillage préexistant. Le verrou système se libère à la fermeture ou à la fin du processus, sans écriture de journal ni création de base. Un simple indicateur en mémoire laisserait passer deux commandes distinctes.

Aucun service permanent, cache, téléchargement audio ou moteur de comparaison parallèle. La vérification du flux appartient à 004. Le déclencheur, les délais de reprise et l’exploitation durable relèvent de 005. Le propriétaire doit encore valider les droits et la couverture réelle de sa table.
