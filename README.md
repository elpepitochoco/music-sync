# music-sync

Projet de synchronisation d’une bibliothèque musicale entre un serveur Debian, des PC Windows et un téléphone Android pour une écoute hors ligne.

**État du projet — Simulation 002.** Le prototype compare des relevés fictifs hors ligne. Il ne consulte aucune playlist réelle et ne lit, ne crée ni ne supprime de musique. Le déploiement reste à développer.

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
