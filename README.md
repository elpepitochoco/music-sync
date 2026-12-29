# music-sync

Projet de synchronisation d’une bibliothèque musicale entre un serveur Debian, des PC Windows et un téléphone Android pour une écoute hors ligne.

**État du projet — Contrôle ponctuel 003.** Le prototype peut lire une playlist et vérifier les correspondances locales en lecture seule. La conversion, la publication, la suppression réelle et la planification restent à développer.

## Contrôler une playlist et ses sources

Utiliser Python 3.11 depuis la racine du dépôt. La simulation 002 ci-dessous reste utilisable sans réseau. Le contrôle 003 contacte YouTube et ne télécharge aucun fichier audio. Vérifier les droits sur chaque original avant de l’associer. Toute personne disposant du lien non répertorié peut consulter la sélection.

Préparer un environnement privé hors dépôt et hors partage. Conserver des dossiers locaux distincts, sans liens, accessibles uniquement aux personnes autorisées.

| Variable | Valeur |
| --- | --- |
| `MUSIC_SYNC_PLAYLIST_ID` | Identifiant de la playlist non répertoriée, sans URL |
| `MUSIC_SYNC_API_KEY` | Clé restreinte à YouTube Data API v3, injectée en privé, jamais en argument |
| `MUSIC_SYNC_SOURCE_DIR` | Chemin absolu du dossier des originaux autorisés, en lecture seule |
| `MUSIC_SYNC_MAPPING_FILE` | Chemin absolu du CSV privé, hors des dossiers audio et d’état |
| `MUSIC_SYNC_STATE_DIR` | Dossier privé du socle commun à tous les lancements sur cette installation |
| `MUSIC_SYNC_INTERVAL_SECONDS` | Intervalle de confirmation du moteur, 1 800 secondes par défaut |

Une seule fois, après avoir défini le dossier d’état existant, créer son verrou avec cette commande. Elle refuse d’écraser un fichier existant. Le contrôle lui-même ne crée ni verrou ni base.

```text
python -B -c "import os, pathlib; p = pathlib.Path(os.environ['MUSIC_SYNC_STATE_DIR']) / 'sources.lock'; p.open('xb').write(b'0')"
```

Le verrou doit rester un fichier ordinaire d’un octet. Ne jamais le remplacer pendant un contrôle. Garder la table et l’arborescence stables pendant la lecture. Utiliser un CSV UTF-8 avec cet en-tête et une ligne par vidéo. Respecter la casse, séparer les dossiers par `/` et entourer les chemins contenant une virgule de guillemets. Exemple fictif.

```csv
video_id,relative_path
clip_A,"Sessions/Été, prise 1.m4a"
clip_B,Archive/Original.flac
```

Lancer le contrôle ponctuel avec les variables privées déjà chargées.

```text
python -B -m music_sync.sources
```

Le bilan affiche les décomptes. Une attente indique le rang de la première occurrence dans ce relevé, à partir de 1. Par exemple, `position=3 reason=missing` invite à vérifier le fichier du troisième élément. Corriger la cause et relancer. Consulter le [contrat des sorties](specs/003-sources/contracts/sources.md) et les [motifs d’attente](specs/003-sources/data-model.md).

- Code 0 — lecture complète, attentes possibles. Un ajout proposé signifie que le fichier est lisible. Son contenu audio reste à vérifier.
- Code 1 — lecture impossible, incomplète ou incohérente, sélection bloquée ou verrou occupé (`busy`). Attendre la fin du contrôle en cours avant de réessayer.
- Code 130 — contrôle interrompu au clavier (`interrupted`). Le verrou est libéré et le contrôle peut être relancé.
- Code 2 — vérifier la configuration et le verrou. En cas d’erreur interne, garder les données privées et reproduire avec des entrées fictives.

La commande repart sans historique ni copies déclarées. Une nouvelle exécution peut donc reproposer les mêmes ajouts. La [recette hors ligne](specs/003-sources/quickstart.md) vérifie la reprise avec un état explicitement fourni au moteur.

## Simuler la synchronisation

Depuis la racine du dépôt avec Python 3.11, sans compte, configuration ni initialisation préalable, lancer

```text
python -B -m music_sync.simulate
```

Le premier scénario regroupe les trois occurrences A, A, B en deux titres et montre
comment B passe de l’attente à l’ajout. Le second bloque quatre pertes sur cinq.
Un accord fictif ciblé puis une relecture concordante à 1 800 secondes produisent
quatre propositions de retrait. La démonstration ne modifie aucun fichier.

Les scénarios sont fixes et utilisent l’intervalle par défaut. La simulation reste en
mémoire. Seuls les essais de reprise enregistrent des cycles dans une base de recette
temporaire distincte de `state.sqlite3`. Voir la [recette 002](specs/002-synchronisation/quickstart.md).

## Préparer le socle hors ligne

Depuis la racine du dépôt, utiliser Python 3.11 avec sa bibliothèque standard.
Définir `MUSIC_SYNC_STATE_DIR` sur le chemin absolu d’un dossier local privé
existant, hors dépôt, sources et partage. Choisir un volume acceptant les liens
physiques. `MUSIC_SYNC_INTERVAL_SECONDS` accepte des secondes entières positives
et vaut 1800 par défaut. Aucun contrôle périodique ne démarre en 001.

```text
python -B -m music_sync check
python -B -m music_sync init
```

`check` valide les réglages sans écriture. `init` crée ou reconnaît
`state.sqlite3`. Le [contrat](specs/001-socle/contracts/cli.md) décrit les bilans
sur la sortie d’erreur et les codes 0 (succès), 2 (réglages) et 3 (stockage).
En cas de refus, conserver la base et ses fichiers annexes. Corriger la cause
avant de relancer. Aucune réparation automatique.

## Reproduire les tests

Lancer `python -B tests/run.py` deux fois sans configurer de dossier. Les tests
créent leurs propres données temporaires. La CI utilise Python 3.11.16 sur Debian
et Windows. Le rapport indique aussi la version SQLite. Sur Windows, `uv` 0.12.5
fournit cette version de Python en CI. Il reste facultatif en local.

Suivre la [recette](specs/001-socle/quickstart.md) pour préparer un dossier vierge
et provoquer un échec dans une copie isolée. Le nom du cas permet de retrouver
le test sans publier de trace brute ni de valeur privée.

## Fonctionnement prévu

Une playlist YouTube définit la sélection. Toutes les 30 minutes, le serveur vérifie les changements, prépare les fichiers M4A à partir des sources audio autorisées disponibles et distribue les ajouts et retraits par Syncthing via WireGuard. Chaque appareil conserve une copie locale.

Un titre sans source audio associée reste en attente. L’accès à la playlist donne accès à la liste des titres et ne fournit pas les fichiers audio.

## Documentation

- [Constitution](.specify/memory/constitution.md) et [feuille de route V1](docs/roadmap.md)
- [Audit de faisabilité V1 et premier lot de tests](docs/audit-v1.md)
- [Cahier des charges fonctionnel et critères de recette](docs/specifications.md)
- [Architecture, gestion des retraits et plan de tests](docs/architecture.md)

La configuration personnelle, les clés d’accès et les fichiers audio restent hors du dépôt public.

## Licence

La [licence MIT](LICENSE) couvre le projet. Les fichiers audio conservent leurs licences respectives.
