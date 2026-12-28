# music-sync

Projet de synchronisation d’une bibliothèque musicale entre un serveur Debian, des PC Windows et un téléphone Android pour une écoute hors ligne.

**État du projet — Cadrage V1.** Le dépôt contient les spécifications. L’application et le déploiement Docker Compose restent à développer.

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
