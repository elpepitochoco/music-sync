# Architecture technique · V1

Le [guide de distribution 005](deployment.md) décrit le lancement, la récupération et les limites de validation. Les [règles de retrait de 002](../specs/002-synchronisation/spec.md) commandent les retraits après activation explicite. Les [choix de 003](../specs/003-sources/spec.md) fixent l’accès à la playlist et aux originaux.

## Décision de conception

Le projet développe son propre moteur de synchronisation en Python à partir des [critères de recette](specifications.md). Il gère la comparaison des relevés, les décisions de retrait, la reprise après interruption et la publication des fichiers. SQLite conserve son état. Syncthing distribue les fichiers publiés.

Le comparatif de l’[audit](audit-v1.md) sert uniquement à repérer des comportements utiles. Aucune dépendance à ytmsync, aucun fork et aucune reprise de son code, de ses tests ou de son schéma de données. Les tests de music-sync partent de scénarios fictifs propres au projet.

### Comportements à vérifier en V1

| Comportement | Vérification |
|---|---|
| Simulation explicable | Montrer pour chaque titre l’action prévue et sa raison. Deux simulations successives sur le même état donnent le même plan. Elles ne modifient ni les fichiers ni les compteurs d’absence persistants. |
| Identité indépendante du nom | Corriger le titre d’un morceau sans le traiter comme un retrait suivi d’un ajout. Conserver un seul fichier géré pour son identifiant. |
| Reprise ciblée | Si une source manque sur trois, publier les deux fichiers valides. Quand la troisième arrive, traiter uniquement le morceau en attente. |
| Conservation de la qualité | Pour un flux AAC compatible, vérifier que les données audio restent identiques après mise à jour des métadonnées. |
| Retrait explicable | Distinguer une première absence, un retrait confirmé et un blocage de sécurité. Afficher le motif et le nombre de titres concernés avant toute validation exceptionnelle. |

Un diagnostic de configuration et la réorganisation de toute la bibliothèque après changement de convention de nommage restent des pistes pour une version ultérieure.

## Déploiement

Deux services Docker Compose sur Debian, avec redémarrage automatique et volumes persistants.

| Service | Responsabilité | Accès |
|---|---|---|
| Application Python | Planifier les contrôles, lire la playlist, calculer les changements, préparer les fichiers avec FFmpeg et les vérifier avec ffprobe | Sources locales en lecture seule, état SQLite et bibliothèque en écriture |
| Syncthing | Distribuer la bibliothèque aux appareils associés | Bibliothèque en lecture seule avec marqueur .stfolder précréé, configuration propre en écriture |

Le serveur conserve la totalité des M4A. Prévoir sur chaque appareil l’espace nécessaire à une copie complète. Sur le serveur, ajouter l’espace des sources locales, des traitements temporaires et des sauvegardes. Une synchronisation propage les suppressions et ne remplace pas une sauvegarde.

## Lecture de la sélection

- Lire une playlist **non répertoriée** avec clé API limitée à YouTube Data API v3. Toute personne disposant du lien pourra la consulter. Le changement de visibilité appartient au propriétaire.
- Un refus d’accès bloque les retraits. Aucun changement de visibilité automatique ni recours à OAuth dans 003.
- Interroger [playlistItems.list](https://developers.google.com/youtube/v3/docs/playlistItems/list) avec les identifiants de vidéos et les informations de titre. Suivre tous les jetons de pagination. Compter les entrées avant dédoublonnage. Rejeter une page manquante, un jeton répété, un identifiant absent ou un total incohérent.
- Conserver le dernier relevé complet. Relire au démarrage puis toutes les 1 800 secondes par défaut. Une seule exécution à la fois. En cas d’erreur, consigner le motif sans URL ni secret et réessayer avec un délai croissant plafonné à l’intervalle normal.

## Sources audio et traitement

La liste des vidéos fournit la sélection. L’API ne livre aucun fichier audio. Le propriétaire associe les identifiants vidéo aux chemins relatifs des fichiers locaux autorisés au moyen d’une table privée hors dépôt et partage. Lire les originaux sans les renommer. Aucun téléchargement audio ni accès aux cookies dans 003.

1. Rechercher la source par identifiant stable. Une source absente met ce morceau en attente sans bloquer les autres.
2. Préférer les métadonnées fiables du fichier. Si le titre manque, employer celui de la playlist, puis un libellé neutre. Ne jamais reprendre le nom privé de l’original. Retirer les suffixes promotionnels explicites du titre, préserver les indications de version comme « Live » ou « Remix ». Ne pas assimiler automatiquement la chaîne à l’artiste. Laisser les champs inconnus vides.
3. Conserver le volume d’origine sans correction automatique. Copier le flux AAC compatible sans réencodage, sinon encoder en AAC dans un conteneur M4A. Exclure les flux vidéo. Vérifier codec, durée positive et lisibilité avant publication.
4. Utiliser un nom compatible Windows incluant un identifiant local stable sans révéler la clé vidéo. Écrire hors du dossier partagé sur le même système de fichiers, puis publier par renommage atomique. Un échec conserve la dernière copie valide. Son remplacement exige une demande explicite et ciblée, même après modification de la source. Voir le [parcours de publication](../specs/004-audio/spec.md).

## État et reprise

SQLite conserve les cycles, les occurrences de playlist et les morceaux avec leur identifiant, chemin relatif, état, dernière présence, compteur d’absences et motif d’erreur. Une contrainte unique sur le couple playlist et vidéo empêche les doublons. Au démarrage, rapprocher les opérations interrompues des fichiers présents. Une seconde exécution sans changement ne doit ni modifier les fichiers ni relancer leur conversion.

## Retraits

- Une occurrence encore présente annule tout retrait en attente. Un identifiant toujours visible, même pour une vidéo indisponible, compte comme présent.
- Attendre deux lectures complètes consécutives sans l’identifiant, espacées d’au moins un intervalle. Une erreur interrompt cette série. À 30 minutes par cycle, un retrait ordinaire prend environ 30 à 60 minutes avant propagation.
- Suspendre les suppressions si la playlist devient vide, si son identifiant change, si au moins cinq retraits représentent au moins 20 % des titres distincts suivis ou si plus de 50 % disparaissent. Comparer à la dernière sélection acceptée avant l’anomalie, sans déplacer cette référence pendant le blocage.
- Afficher localement la liste des retraits suspendus. Pour une sélection vidée ou une perte massive, exiger un accord local pour cette liste exacte et cette playlist, puis une nouvelle lecture complète concordante. L’accord ne dispense pas de confirmer les absences. Aucun accord ne permet de changer de playlist dans 002.
- Limiter chaque suppression au chemin enregistré dans la bibliothèque gérée. Refuser liens symboliques et chemins sortants. Garder les originaux et autoriser un nouvel import après réajout.

## Réseau et confidentialité

Associer chaque client au serveur par identifiant Syncthing et adresse WireGuard fixe. Désactiver découverte globale, découverte locale, relais publics et traversée NAT pour ce déploiement. Limiter l’écoute de synchronisation à l’interface VPN et l’administration à l’hôte local. Garder le VPN accessible en données mobiles et autoriser les données en arrière-plan sur Android.

Configurer le serveur en [envoi uniquement et les clients en réception uniquement](https://docs.syncthing.net/users/foldertypes.html). Partager uniquement le dossier musical. Garder clé API, lien de playlist, jetons, base, journaux et clés des appareils hors du dépôt et du dossier partagé.

## Plan de vérification

| Niveau | Scénarios | Couverture |
|---|---|---|
| Tests unitaires en CI | Pagination avec 51 entrées, doublons, homonymes, retrait d’une occurrence, nettoyage du titre | F01, F03, F05 |
| Intégration locale | Import d’un signal de test fourni, absence de source puis ajout, AAC sans réencodage, interruption avant publication, réajout | F02, F04, F07 |
| Tests de retrait en CI | Deux absences, erreur entre deux lectures, réponse vide, seuil massif, changement de playlist, fichier étranger | F06, F10 |
| Recette réelle | PC éteint puis reconnecté, Android sur réseau mobile puis en mode avion, suppression locale et restauration | F04, F06, F08, F09 |

Les tests automatisés utilisent des données fictives sans clé Google. La recette réelle reste à exécuter. Commencer par un relevé en simulation affichant les ajouts, attentes et retraits prévus avant d’activer l’écriture.

[Retour au cahier des charges](specifications.md)
