# Plan de réalisation · Distribution

**Branche** `005-distribution` · 2026-12-30 · [Spécification](spec.md)

## Synthèse

Compléter le cycle existant par une planification unique, une prévisualisation sans écriture et un parcours de déploiement public. Distribuer les seules publications validées. Introduire les retraits effectifs derrière une activation locale avec récupération vérifiable. Aucun accès à une installation existante n’est requis pour développer ce lot.

## Contexte technique

| Sujet | Proposition |
| --- | --- |
| Langage et dépendances | Python 3.11.16, bibliothèque standard, SQLite, FFmpeg et ffprobe de 004. Docker Compose et Syncthing pour la distribution, WireGuard géré par l’exploitant. |
| Cibles et taille | Un serveur Debian, une playlist pouvant dépasser 50 entrées, plusieurs clients Windows et Android. Une copie complète par appareil. |
| Stockage | Registre privé de 004, montage commun pour préparation et publication, sauvegarde indépendante. Aucun service de base de données supplémentaire. |
| Objectifs | Contrôle immédiat puis toutes les 1 800 secondes par défaut, un seul cycle, aucune conversion d’une copie inchangée. Livraison conditionnée à la connectivité et au client. |
| Vérification | `unittest` via `python -B tests/run.py` sur Windows et Debian. Validation de Compose sur Debian, doubles hors ligne et recette séparée sur appareils. |
| Contraintes | Aucun accès externe en tests métier, aucune donnée personnelle dans les exemples ou les traces publiques. Un seul écrivain autorisé. |

## Contrôle constitutionnel avant et après conception

| Principe | Décision initiale | Disposition retenue et preuve attendue |
| --- | --- | --- |
| I · Simplicité | Réemployer 001 à 004 | Une boucle, deux services, aucune bibliothèque Python ajoutée. |
| II · Indépendance | Conception propre | Contrats et jeux fictifs du projet, aucune reprise de ytmsync. |
| III · Données | Retraits inactifs à l’installation | Activation attestée, accord ciblé, vérification des identités et restauration isolée SC-005 et SC-006. |
| IV · Confidentialité | Exemples neutres | Accès séparés, données témoins absentes des sorties et du partage SC-002. |
| V · Reprise | Verrou commun | Simulation pure, intentions durables et tests de coupure SC-001 à SC-005. |
| VI · Preuves | Recettes reproductibles | Horloge et transport fictifs en CI, résultats matériels consignés séparément. |
| VII · Compatibilité | Préserver le format 004 | Recette Debian, Windows, Android et lecture sans réseau SC-003 et SC-004. |

Aucune dérogation proposée. Ces contrôles portent sur la conception. Les preuves d’exécution restent à produire.

### Coût des choix de distribution

| Besoin | Solution examinée | Choix et entretien |
| --- | --- | --- |
| Reproduire les deux services Debian | Installation native et unités système séparées | Compose regroupe versions, droits et montages dans un exemple testable. À chaque mise à jour, figer les images par empreinte, contrôler la configuration et répéter la restauration. |
| Rattraper les écarts après déconnexion | Copie ponctuelle par script | Syncthing fournit la réception différée et le rétablissement local de F09. Maintenir les versions compatibles, contrôler les permissions et refaire la recette des deux clients à chaque changement. |
| Garder une liaison privée en mobilité | Exposition directe du service de synchronisation | WireGuard répond à F08. Réutiliser le tunnel de l’hôte évite la gestion d’un troisième service et de ses clés dans Compose. L’exploitant maintient les pairs et vérifie le filtrage après mise à jour. |

## Organisation

- Phase 0 — [Recherche et choix](research.md). Contraintes des montages, du verrou et du registre.
- Phase 1 — [État](data-model.md), [contrat local et déploiement](contracts/distribution.md), [recette](quickstart.md).
- Phase 2 — [Tâches](tasks.md). Livrer d’abord US1 sans partage, puis US2 avec retraits inactifs. Préparer la restauration avant les retraits de US3.

| Emplacement prévu | Intervention |
| --- | --- |
| `music_sync/distribution.py` | Commandes, chargement des secrets, horloge et orchestration. |
| `music_sync/audio.py`, `music_sync/sources.py`, `music_sync/sync.py` | Partager la sélection, la décision et la publication. Conserver l’autorité de 002 sur les seuils et confirmations. |
| `music_sync/publication.py` | Ouverture en lecture seule, migration, intentions et récupération dans le registre. |
| `music_sync/maintenance.py` | Inventaire à froid et rattachement après restauration contrôlée. |
| `tests/distribution_fixtures.py`, `tests/test_distribution.py`, `tests/test_deployment.py`, `tests/test_removals.py`, `tests/test_maintenance.py` | Tests isolés et régressions des commandes historiques, avec adaptation des préparations de `tests/test_audio.py`, `tests/audio_debian.py` et `tests/test_publication.py`. |
| `.gitignore`, `Dockerfile`, `.dockerignore`, `compose.example.yaml`, `docs/deployment.md`, `README.md` | Exemple public minimal et procédures génériques. |

La suite passe par `tests/run.py` et `.github/workflows/ci.yml`. Reporter les limites de recette dans `docs/architecture.md` et `docs/roadmap.md`. Les nouvelles commandes restent dans les modules prévus. La branche de décision de `music_sync/sync.py` est réutilisée sans modification des seuils.

## Complexité et limites

Écarter ordonnanceur supplémentaire, API d’administration, client mobile dédié et automatisation du VPN. La migration et le journal des retraits répondent au risque de perte lors d’une coupure. La réception et la remise en service sur matériel demandent une validation humaine. Aucun secret ni plan d’installation privé dans ce lot.
