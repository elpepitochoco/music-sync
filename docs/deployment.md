# Déployer music-sync sur Debian

Cet exemple public concerne une bibliothèque gérée par une personne. Adapter les paramètres en dehors du dépôt. Garder les secrets hors de Git, y compris dans un dépôt privé. Les commandes de recette utilisent des fichiers fictifs ou des sons dont l’utilisation est autorisée.

## Préparer les volumes et les accès

Utiliser Docker Engine sur Linux et Compose prenant en charge `start_interval`. La [définition publique](../compose.example.yaml) isole la production des fichiers et leur réplication. Le tunnel WireGuard est un prérequis de l’hôte. Aucun conteneur ne gère ses clés.

Définir `PRIVATE_ROOT` dans le shell sur un répertoire absolu privé hors dépôt. Préparer les éléments suivants sous cette racine, sans liens symboliques, points de montage imbriqués dans `media` ni droits d’écriture pour d’autres utilisateurs. Vérifier les droits effectifs sous UID et GID 10001, en tenant compte d’un éventuel remappage Docker. Prévoir la taille des originaux, des sorties, du travail en cours et d’une sauvegarde indépendante.

| Emplacement relatif | Préparation |
| --- | --- |
| `state` | Dossier privé accessible en écriture. Avant la première utilisation, créer une fois `sources.lock` contenant un seul octet. Ne jamais le remplacer en service. |
| `media/published` et `media/staging` | Dossiers vides à la première installation, propriétaire 10001, mode 0700. Un montage parent unique pour permettre liens physiques et renommages atomiques. |
| `sources` et `mapping.csv` | Originaux autorisés et [table de 003](../README.md#contrôler-une-playlist-et-ses-sources) en lecture seule. |
| `secrets/api_key` et `secrets/playlist_id` | Un fichier régulier par valeur, lisible par le compte de service seul. Ne jamais saisir les valeurs en ligne de commande. |
| `syncthing` | Configuration et identité de réplication privées, indépendantes du registre. |

Pour une première installation, cet exemple Bash prépare une **nouvelle** racine privée avec Docker sur Debian sans remappage des identifiants. Le premier `mkdir` refuse un chemin déjà présent. Adaptez les droits si votre moteur utilise un autre mappage. N’exécutez pas cette préparation sur une installation existante.

```bash
export PRIVATE_ROOT="$HOME/music-sync-private"
(
  set -eu
  umask 077
  mkdir "$PRIVATE_ROOT"
  cd "$PRIVATE_ROOT"
  mkdir -p state media/published media/staging sources secrets syncthing
  printf 0 >state/sources.lock
  printf 'video_id,relative_path\n' >mapping.csv
)
```

Ajoutez vos originaux dans `sources` et complétez `mapping.csv`. Créez `secrets/api_key` et `secrets/playlist_id` avec un éditeur privé. Pour cette arborescence neuve, donnez au compte 10001 l’accès en lecture aux deux fichiers, au CSV et aux originaux. Réservez-lui l’écriture sur `state`, `media` et `syncthing`. Le compte qui lance Docker doit pouvoir parcourir la racine. N’utilisez pas de permissions globales pour contourner une erreur d’accès.

Les [secrets Compose](https://docs.docker.com/compose/how-tos/use-secrets/) sont lus par le producteur sous `/run/secrets`. Ne pas fournir simultanément les variables directes du [mode Python](../README.md). Ne jamais joindre le rendu de Compose, des journaux bruts, la sélection ou un inventaire à un ticket. Conserver les preuves détaillées localement. Un bilan public peut indiquer les versions, compteurs et motifs prédéfinis.

## Démarrer sans partage

Depuis la racine du projet, dans le shell où `PRIVATE_ROOT` est exporté, vérifier la configuration puis construire l’image. La fonction `dc` ci-dessous est à définir à nouveau dans chaque terminal. Le Dockerfile fixe les versions de Python et de FFmpeg. Si Debian retire la version du paquet, vérifier et tester la nouvelle version avec la suite Debian avant de mettre à jour ce verrou. Pour une installation entièrement neuve uniquement, exécuter les deux dernières commandes.

```sh
dc() { docker compose -f compose.example.yaml "$@"; }
dc --profile share config --quiet
dc build worker
dc run --rm --no-deps worker preview --initial
dc run --rm --no-deps worker init
```

La prévisualisation contacte la playlist et n’écrit ni fichier ni compteur. Examiner les motifs avant d’autoriser le premier cycle. Pour passer de 004 à 005, arrêter les traitements et sauvegarder d’abord le volume complet, la base et la version précédente. Conserver les identités physiques. Utiliser `preview` sans `--initial` sur le registre existant. La première exécution normale migre le registre vérifié en version 2 avec retraits inactifs. Une base disparue exige une restauration. Ne jamais relancer `init` pour réparer une perte.

```sh
dc run --rm --no-deps worker preview
dc run --rm --no-deps worker once
```

Contrôler les M4A, leurs noms et les métadonnées avant partage. Le lancement isolé `dc run --rm --no-deps -e MUSIC_SYNC_STANDALONE=1 worker run` effectue un cycle immédiat puis des contrôles toutes les 1 800 secondes par défaut. Régler `MUSIC_SYNC_INTERVAL_SECONDS` avec un entier positif. Un seul planificateur par état. Ne pas ajouter de cron. Réserver `MUSIC_SYNC_STANDALONE=1` à cette invocation sans réplication. Elle permet les cycles sans marqueur avant la première ouverture.

Les échéances partent du début du dernier cycle réussi, sans rattrapage des échéances dépassées. Les erreurs temporaires déclenchent des délais de 30, 60, 120 secondes et ainsi de suite jusqu’à l’intervalle choisi. Un blocage de sélection attend l’échéance normale. Les codes 0, 1, 2 et 130 correspondent à succès avec attentes possibles, suspension ou échec temporaire, intervention requise et interruption. Voir le [contrat des commandes](../specs/005-distribution/contracts/distribution.md).

## Préparer et ouvrir la réplication

1. Arrêter le producteur. Créer une seule fois le répertoire vide `media/published/.stfolder` **après** initialisation du registre. Ne jamais recréer aveuglément un marqueur disparu. Vérifier le volume, son identité et l’inventaire.
2. Préparer Syncthing hors réseau. Sur une installation vierge, la commande suivante génère une identité privée. La lancer dans un terminal confidentiel. Ne jamais publier les identifiants affichés. Conserver les clés existantes lors d’une mise à jour.

```sh
docker run --rm --network none --user 10001:10001 \
  --mount "type=bind,src=$PRIVATE_ROOT/syncthing,dst=/config" \
  --entrypoint /bin/syncthing \
  syncthing/syncthing@sha256:49a99e4b6c1304ecd7b726a0fc04c6481a51aa47b5b1cecfb7b595f2ef4f9078 \
  generate --home=/config --no-port-probing
```

3. **Avant tout démarrage connecté**, régler la [configuration Syncthing](https://docs.syncthing.net/users/config.html) hors ligne. Supprimer le dossier par défaut. Configurer un unique dossier `/published` en envoi seul et les deux clients en réception seule, sans ignorer les suppressions. Les clients utilisent chacun un dossier dédié vide avec assez d’espace pour la totalité de la bibliothèque. N’associer que les identités vérifiées localement. L’administration est réservée à la boucle locale avec authentification.
4. Le service utilise le réseau de l’hôte pour joindre le tunnel. Fixer l’écoute de synchronisation à l’adresse de l’interface WireGuard et les adresses des pairs à leurs seules adresses de tunnel. Sur chaque client et le serveur, désactiver découverte globale et locale, relais, traversée NAT et adresses dynamiques. Filtrer les flux de synchronisation hors tunnel dans les deux sens, y compris en IPv6. Vérifier les règles avant le démarrage. Compose ne configure ni le VPN ni le pare-feu. Un fichier de configuration généré avec les réglages par défaut ne suffit pas.
5. Contrôler le partage, puis démarrer les deux services ensemble au premier plan. Le [contrôle de santé Compose](https://docs.docker.com/compose/how-tos/startup-order/) conditionne le démarrage de Syncthing. Le montage en lecture seule lui donne accès aux seuls fichiers publiés. Le compte du producteur reste le seul écrivain.

```sh
dc run --rm --no-deps worker check-share
dc --profile share up --abort-on-container-exit
```

Conserver le processus Compose sous supervision avec arrêt conjoint. Une erreur d’intégrité interrompt le producteur. L’option d’arrêt conjoint arrête alors la réplication. Le contrôle de santé vérifie le partage toutes les cinq minutes après démarrage. Sur défaut, il demande l’arrêt du planificateur par SIGTERM dans le conteneur du producteur. Un verrou occupé diffère le contrôle sans arrêter le service. Conserver l’espace de processus privé de Docker et le lancement conjoint au premier plan. Un contrôle expiré ou une interruption de Compose exige de vérifier l’arrêt effectif des deux services. À la moindre anomalie, arrêter les deux services avec `dc --profile share stop` avant toute intervention, préserver les fichiers inconnus et refaire `check-share` avant réouverture. Aucune surveillance périodique ne peut empêcher la fuite d’un fichier déposé directement par un autre écrivain. Ne jamais donner accès en écriture au dossier publié à un autre processus.

## Vérifier les appareils

Vérifier l’absence de transfert tunnel coupé, puis la réception après reconnexion. Sur Windows, éteindre puis rallumer le PC après un ajout. Sur Android, utiliser un client compatible avec les modes de dossier requis. Autoriser les données mobiles, l’accès au dossier et l’activité en arrière-plan pour le client et le VPN. Essayer Wi-Fi, données mobiles et retour, écran allumé puis éteint. Si le transfert attend le réveil, consigner le blocage. La cadence serveur ne garantit aucun délai de réception.

Comparer les empreintes des fichiers reçus, arrêter le serveur, couper le réseau et lire localement sur chaque appareil. Pour rétablir une suppression locale sur PC, examiner **tous** les écarts du dossier puis sauvegarder les modifications personnelles ailleurs. L’action de rétablissement du [dossier en réception seule](https://docs.syncthing.net/users/foldertypes.html) peut annuler d’autres changements locaux. Vérifier les exemplaires du serveur et du téléphone avant et après. Éviter le forçage global depuis le serveur.

## Sauvegarder et restaurer

La réplication propage aussi les erreurs. Arrêter les deux services et les commandes manuelles. Préparer un dossier `BACKUP_ROOT` privé, indépendant et vide, accessible au compte 10001, hors du dépôt et des volumes gérés.

```sh
dc --profile share stop
dc run --rm --no-deps -v "$BACKUP_ROOT:/maintenance" worker snapshot
```

`snapshot` exige un registre de version 2. Pour une base 004, sauvegarder le volume entier avant migration. `snapshot` écrit uniquement `manifest.json`. Conserver son empreinte SHA-256 sur un support de confiance séparé. À l’arrêt, copier `state/audio.sqlite3` et les M4A de `media/published` sur le support indépendant. Vérifier le nombre, les tailles et les empreintes de chaque fichier par rapport au manifeste avant reprise. Garder séparément les originaux, la table, la version de l’image, les accès et la configuration de réplication sous protection appropriée. Un état en attente impose de résoudre la reprise avant sauvegarde.

Pour un essai, préparer **une nouvelle racine isolée**, sans partage et sans réseau. Définir `RESTORE_ROOT` vers cette racine. Y restaurer la base dans `state` et les M4A dans `media/published`. Créer un verrou neuf d’un octet et un dossier `media/staging` vide. Vérifier l’empreinte indépendante du manifeste avant de le monter en lecture seule. La commande suivante ne nécessite ni clé API ni fichiers originaux.

```sh
docker run --rm --network none --read-only \
  --mount "type=bind,src=$RESTORE_ROOT/state,dst=/state" \
  --mount "type=bind,src=$RESTORE_ROOT/media,dst=/media" \
  --mount "type=bind,src=$BACKUP_ROOT,dst=/maintenance,readonly" \
  -e MUSIC_SYNC_STATE_DIR=/state -e MUSIC_SYNC_SOURCE_DIR=/sources \
  -e MUSIC_SYNC_MAPPING_FILE=/mapping.csv -e MUSIC_SYNC_LIBRARY_DIR=/media/published \
  -e MUSIC_SYNC_STAGING_DIR=/media/staging music-sync-worker:005 restore --confirm-isolated
```

La commande vérifie l’ensemble avant de rattacher les nouvelles identités physiques. Vérifier les M4A et la cohérence du registre après rattachement. Les retraits sont désactivés. En cas d’écart ou de coupure, préserver le diagnostic et reprendre depuis une copie intacte. Aucune réouverture automatique. Réinstaller les accès sur l’environnement retenu, simuler puis contrôler le marqueur et le partage avant reprise.

Pour mettre à jour, sauvegarder et tester la restauration, conserver l’ancienne image par empreinte, puis valider la version suivante en isolation. Pour revenir en arrière, restaurer ensemble ancienne version, base et fichiers correspondants avec la procédure de cette version. Pour 004, exiger un instantané conservant les identités physiques. Maintenir le partage arrêté en cas de doute.

## Retraits et arrêt d’urgence

Les retraits sont inactifs au départ. Leur activation exige quatre preuves privées de l’exploitant, soit un import autorisé, une simulation, les tests des protections et une restauration indépendante vérifiée. Le logiciel reçoit une attestation locale. Il ne vérifie pas lui-même la possession des preuves.

- Arrêter la planification et le partage. Pour désactiver, utiliser `dc run --rm --no-deps worker disable-removals`. Attendre la libération du verrou. Sans accès aux secrets Compose, utiliser la commande Python hors ligne sur les mêmes volumes et chemins. Ne jamais supprimer le verrou ou le registre.
- Seulement après accord, lancer `dc run --rm --no-deps worker enable-removals --confirm-checks`. Aucune ancienne proposition n’est exécutée. Deux absences complètes espacées sont nécessaires. Une lecture en erreur interrompt la série. La disparition sans identifiant peut rester ambiguë.
- Les [seuils de 002](architecture.md#retraits) restent applicables. Pour un vide ou une perte massive, utiliser `dc run --rm --no-deps worker review` sur terminal privé sans capture. Vérifier la liste avant de saisir `CONFIRM`. L’accord porte sur ce cycle, cette playlist et ces pertes. Une relecture immédiate doit concorder. Aucune dérogation pour changer de playlist.
- Après interruption, garder le partage fermé. Exécuter un cycle normal sous verrou. Une copie isolée reste privée jusqu’au retour du titre ou à une nouvelle décision autorisée. En cas de substitution, conserver les deux fichiers et examiner l’état hors ligne. Vérifier de nouveau le partage avant de relancer les appareils.

Effectuer la [recette complète](../specs/005-distribution/quickstart.md) avec un jeu jetable avant toute exploitation.
