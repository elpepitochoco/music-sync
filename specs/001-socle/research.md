# Phase 0 · Choix de conception

Ces choix techniques sont révisables. Le [cadrage](../../docs/architecture.md) et
l’[audit](../../docs/audit-v1.md) distinguent le moteur de son futur déploiement.

| Question | Décision proposée et justification | Alternative écartée pour 001 |
| --- | --- | --- |
| Comment lancer le socle ? | Un module Python 3.11 depuis le dépôt, deux commandes ponctuelles et deux variables d’environnement. Aucun fichier de réglages personnel à distribuer. | Paquet installable, analyseur de fichiers et service permanent ajoutent des étapes sans besoin actuel. |
| Comment expliquer un échec ? | Une ligne par appel via `logging` avec un vocabulaire fermé. L’exploitant connaît l’étape à reprendre sans recevoir les données brutes. | Filtrer après sérialisation des exceptions laisserait passer des formats imprévus. |
| Que conserver ? | `sqlite3` et deux marqueurs d’en-tête pour distinguer format et version. Lecture seule à la réouverture. | Un serveur, un ORM ou un inventaire de morceaux anticiperaient les règles de 002. |
| Comment résister à une course ? | Préparer dans le même dossier puis créer le nom final par lien physique exclusif. Exiger un système de fichiers local compatible ou échouer. | Un test d’existence suivi d’un remplacement peut écraser un fichier arrivé entre les deux. |
| Comment reproduire la recette ? | `unittest`, dossiers temporaires, mêmes commandes sur Debian et Windows. GitHub Actions orchestre les contrôles du dépôt. | Aucun besoin de bibliothèque de tests externe, de clé API ou d’émulateur mobile. |

Le modèle suppose un dossier privé sous contrôle de l’exploitant. Les marqueurs
identifient un format, sans authentifier son auteur. La récupération après coupure
matérielle dépend du support et des sauvegardes. Le scénario de 001 porte sur
l’interruption du processus.
