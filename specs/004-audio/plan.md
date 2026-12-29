# Plan de réalisation · 004 Audio

**Branche** `004-audio` · 29 décembre 2026 · [Spécification](spec.md)

## Synthèse

Transformer les ajouts autorisés en M4A vérifiés et les publier sous le verrou commun de 003. Le remplacement reste explicite. Les paramètres du [contrat](contracts/audio.md) constituent des propositions de réalisation.

## Contexte technique

- Commande Python 3.11.16 sur serveur Debian Bookworm. Bibliothèque standard pour les processus, les chemins, les empreintes et SQLite. Windows sert aux vérifications portables. Android et Windows sont les cibles d’écoute.
- Dépendance système unique pour le multimédia, le paquet FFmpeg incluant ffprobe. La bibliothèque standard ne sait pas produire et contrôler les formats retenus. Éviter les liaisons natives supplémentaires. Prévoir les mises à jour de sécurité et relever les versions dans la CI. Voir les [alternatives](research.md).
- Une playlist, traitement séquentiel, un temporaire audio à la fois hors partage. Espace libre nécessaire pour préparer une copie en conservant la précédente. Zéro encodage pour une copie compatible ou déjà publiée sans demande.
- Registre privé versionné séparé des bases de 001 et 002. Conserver dans ce registre le suivi minimal de 002 entre commandes audio, distinct des simulations. Un seul auteur, dossiers stables sans liens, même système de fichiers pour la préparation et la bibliothèque. Aucune suppression de musique.
- Tests `unittest` via `python -B tests/run.py`, sans accès distant pendant les essais. Sur Debian, FFmpeg et ffprobe réels obligatoires. Sur Windows, suite portable et doublures du serveur. La [recette matérielle](quickstart.md) est distincte.

## Constitution avant et après conception

| Principe | Avant | Après conception |
| --- | --- | --- |
| I Simplicité | Réutiliser le moteur et les protections | Deux modules dédiés, une seule suite d’outils audio |
| II Indépendance | Scénarios de music-sync | Signaux fictifs originaux et documentation publique |
| III Conservation | Protéger originaux et dernière copie | Contrôle d’identité, préparation privée, validation et publication atomique |
| IV Confidentialité | Limiter les données distribuées | Champs autorisés, alias local, sorties filtrées et outils sans secrets |
| V Idempotence | Exclure deux cycles simultanés | Verrou commun, registre de reprise et contrôle de révision |
| VI Reproductibilité | Aucun service distant en test | Suite portable et intégration réelle Debian, pannes injectées |
| VII Compatibilité | Lire hors ligne | Profil AAC proposé, noms Windows et preuve sur deux appareils à obtenir |

Aucune dérogation prévue. Cette revue de conception ne valide aucune exécution.

## Structure et phases

0. [Recherche](research.md) — outils, compatibilité, interfaces existantes et publication.
1. [Modèle](data-model.md), [contrat](contracts/audio.md) et [recette](quickstart.md) — règles d’échange, versions et reprise.
2. [Tâches](tasks.md) — réalisation future par parcours après revue.

| Emplacement futur | Responsabilité |
| --- | --- |
| `music_sync/playlist.py`, `music_sync/sources.py` | Titre de secours, positions, extraction du contrôle sous verrou, validation des sources |
| `music_sync/audio.py` | Commande, préparation, classement, validation et bilan |
| `music_sync/publication.py` | Registre privé, suivi de sélection, propriété des cibles, publication et réconciliation |
| `music_sync/config.py`, `music_sync/sync.py` | Réutiliser la configuration et les décisions sans modifier les règles de retrait |
| `tests/test_audio.py`, `tests/test_publication.py`, `tests/test_sources.py`, `tests/test_playlist.py` | Cas portables, erreurs et non-régression |
| `tests/audio_debian.py`, `tests/run.py`, `.github/workflows/ci.yml` | Charger explicitement l’intégration serveur sous Debian, échouer si les outils manquent, garder le rapport filtré |
| `README.md` | Entrées privées, commandes, hypothèses de stockage, erreurs et reprise |

## Limites de complexité

Le dossier de préparation et la bibliothèque doivent aussi permettre les liens physiques et fournir des identités de fichiers stables. En cas de doute sur ces propriétés, refuser la publication. Le registre résout l’écart entre transaction SQLite et publication sur disque. Un simple contrôle d’existence ne suffit pas pour autoriser un remplacement. Aucun planificateur, service réseau supplémentaire, récupération d’illustration ou réglage automatique du niveau. Le lot 005 montera les répertoires, distribuera uniquement les résultats validés et reprendra les codes de sortie.
