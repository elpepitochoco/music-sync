# Choix de conception · 005

2026-12-30 · Propositions techniques pour le [plan](plan.md). Les exigences métier restent dans la [spécification](spec.md).

## Exécution

Réutiliser le cycle de 004, le verrou par état de 003 et l’intervalle de 001. Une boucle Python suffit. Une minuterie externe doublée d’une boucle risquerait une deuxième exécution. Le temps monotone pilote les attentes, le temps civil les lectures espacées de 002. Un recul d’horloge ne doit jamais accélérer une confirmation.

Séparer lecture et mutation. Aujourd’hui `publication.registry` initialise la base ou exécute `recover()` et `audio.process` enregistre le suivi avant la production. Appeler ce chemin puis annuler une transaction ne protégerait ni les fichiers ni la première initialisation. La prévisualisation lit un état stable sous verrou et refuse un journal en attente.

## Installation et confidentialité

Deux services Docker Compose suffisent. Conserver WireGuard sur l’hôte, sous la responsabilité de l’exploitant. Éviter un conteneur privilégié et la manipulation de clés VPN par l’application. Limiter le contexte de construction au code nécessaire. Les [secrets Compose](https://docs.docker.com/compose/how-tos/use-secrets/) sont des fichiers montés par service. Charger les deux valeurs confidentielles de 003 dans une table en mémoire privée, sans les exporter dans l’environnement des outils enfants. Ne jamais joindre le rendu complet de Compose à un ticket.

Un seul montage parent côté application conserve les liens physiques et renommages de 004 entre préparation et publication. Deux montages distincts peuvent échouer même sur un seul disque. Monter seulement le sous-dossier publié en lecture seule côté Syncthing. Vérifier les droits effectifs sur les fichiers privés de mode 0600 avec le même identifiant utilisateur non privilégié dans les deux services. Initialiser le registre à vide avant de créer le marqueur de partage. Les [montages Compose](https://docs.docker.com/reference/compose-file/services/#volumes) ne doivent pas recréer silencieusement un chemin manquant.

## Transmission

Les [types de dossier Syncthing](https://docs.syncthing.net/users/foldertypes.html) permettent de séparer envoi et réception. Restaurer les écarts locaux peut éliminer d’autres modifications du dossier. Examiner et sauvegarder les écarts avant cette action. Éviter le forçage global depuis le serveur et les options qui ignorent les suppressions.

Appliquer les [réglages réseau de Syncthing](https://docs.syncthing.net/users/config.html) aux deux extrémités, avec adresses statiques joignables dans le [tunnel WireGuard](https://www.wireguard.com/quickstart/). Vérifier l’absence de chemin de secours hors tunnel. Qualifier sur appareil un client Android compatible avec ces réglages. La documentation ne suffit pas à prouver la réception en arrière-plan.

## Retraits et restauration

002 renvoie `approved` après accord valide. 004 n’accepte actuellement que `ok` et parcourt les positions présentes. Traiter les absents à partir des décisions du cycle courant. Une proposition historique n’est jamais une autorisation. Réintégrer à la référence les copies encore gérées après une simulation historique de 004. Une activation repart sans absence acquise.

Conserver l’intention de déplacement dans le registre existant. Déplacer en zone privée avant effacement permet de contrôler le fichier effectivement déplacé et de diagnostiquer une coupure. Seul le processus applicatif peut écrire dans ces dossiers. Refuser un stockage partagé avec d’autres écrivains.

Le registre lie les dossiers et les copies à leurs identités physiques. Une simple recopie des fichiers avec la base peut laisser des identités périmées. Sur un nouveau volume, contrôler un inventaire de confiance complet en isolation puis relier explicitement les seules identités vérifiées. Garder la sauvegarde indépendante intacte. Aucune adoption automatique de fichiers trouvés au démarrage.
