# Audit de faisabilité V1

**Décision recommandée — lancer un prototype local en simulation.** Conserver Syncthing et WireGuard. La [décision de conception](architecture.md#décision-de-conception) retient un moteur maison. Les outils comparés ci-dessous servent de références fonctionnelles. Différer toute suppression sur une bibliothèque réelle. Le projet peut prouver la synchronisation hors ligne indépendamment de la disponibilité des sources.

Cet audit confronte les [besoins](specifications.md) à [l’architecture proposée](architecture.md), aux documentations et au code des outils cités. Aucun essai sur appareil, serveur ou playlist réelle n’a été réalisé. Les valeurs de protection restent des propositions.

## Ce qui conditionne l’automatisation

**F01 et F02 — ajout depuis la playlist.** Lire une sélection et obtenir un fichier audio sont deux opérations distinctes. [playlistItems.list](https://developers.google.com/youtube/v3/docs/playlistItems/list) fournit les entrées. Le mode privé nécessite une autorisation OAuth. Le mode non répertorié simplifie la lecture et rend la sélection accessible aux détenteurs du lien. Aucun changement de visibilité n’est requis pour les essais locaux.

Les [règles applicables aux clients de l’API YouTube](https://developers.google.com/youtube/terms/developer-policies/) restreignent la copie des contenus audiovisuels et la lecture hors ligne. Une mention « libre de droits » ne suffit pas à valider le canal d’obtention. Pour chaque famille de sources, vérifier la disponibilité d’un fichier fourni ou d’un accès de téléchargement permis par le créateur et la plateforme. La promesse d’un seul geste par ajout dépend d’une correspondance automatique fiable entre vidéo et source. Sans correspondance, rendre le motif visible et réessayer sans bloquer les autres titres.

**Test de décision.** Examiner localement quelques titres représentatifs, dont un sans source associée. Distinguer les correspondances automatiques, manuelles et impossibles. Un fichier déposé à la main valide la distribution mais ne prouve pas l’automatisation de bout en bout.

## Comparatif fonctionnel

| Solution examinée | Apport | Limite pour cette V1 |
|---|---|---|
| [ytmsync](https://github.com/zaxx-q/ytmsync/tree/fa993a6986261f162f0a552e11dc6b164993cbd7) | Candidat le plus proche. M4A, métadonnées, état SQLite, simulation et gestion des retraits. | Orienté YouTube Music. La prise en charge du parcours exact et des sources autorisées reste à démontrer. Les seuils de retrait diffèrent. |
| [ytdl-sub](https://github.com/jmbannon/ytdl-sub) | Automatisation et normalisation des métadonnées par configuration. | La documentation consultée ne démontre pas la confirmation des retraits sur deux relevés complets. |
| [TubeSync](https://github.com/meeb/tubesync) | Gestion de chaînes et playlists, relances et interface web. | Périmètre plus large que le besoin d’un dossier audio unique. Aucun bénéfice établi pour la distribution Windows et Android. |
| [Syncthing](https://docs.syncthing.net/users/foldertypes.html) | Distribution des fichiers et reprise à la reconnexion. | Ne connaît pas les intentions de l’utilisateur. Une suppression émise par le serveur se propage. |

La fonction [check_removals](https://github.com/zaxx-q/ytmsync/blob/fa993a6986261f162f0a552e11dc6b164993cbd7/src/ytmsync/plan.py) et son [appel](https://github.com/zaxx-q/ytmsync/blob/fa993a6986261f162f0a552e11dc6b164993cbd7/src/ytmsync/syncer.py) protègent la réponse vide et, par défaut, les pertes de plus de dix titres représentant strictement plus de la moitié de la sélection. Ce contrôle ne garantit pas les deux relevés espacés. Exemples déduits du code, hors dérogation et avec des réponses considérées complètes :

| Titres disparus | Contrôle de masse ytmsync | Règle proposée dans music-sync |
|---|---|---|
| 1 sur 10 | Passe | Attendre le second relevé |
| 8 sur 10 | Passe | Suspendre |
| 20 sur 100 | Passe | Suspendre |
| 10 sur 10 | Bloque la sélection vide | Suspendre |

Le seuil proposé laisse aussi passer 4 retraits sur 5 après deux cycles. Tester ce cas avant activation. Pour les petites sélections, envisager en plus une suspension au-delà de 50 % de pertes. Cette variante reste à valider.

## Architecture minimale recommandée

- Garder Docker Compose et un seul déclencheur périodique. Sur Debian, un minuteur systemd peut exécuter une tâche ponctuelle toutes les 30 minutes. Éviter un second ordonnanceur et empêcher le chevauchement.
- Commencer par une fonction Python qui compare deux relevés fictifs et renvoie un plan lisible. Pour ce test, aucun service de base de données ni accès réseau. En exploitation, persister les absences entre deux cycles et les opérations interrompues. Utiliser un seul inventaire SQLite via la bibliothèque standard de Python.
- Seul music-sync décide des retraits après validation du relevé et des protections. Isoler l’état interne, les originaux et les fichiers temporaires du dossier Syncthing. Publier uniquement des M4A vérifiés.
- La comparaison ne doit pas interpréter une erreur d’accès comme un retrait. Conserver la référence précédente en cas de réponse douteuse. Deux lectures complètes ne prouvent pas l’intention si une vidéo disparaît définitivement sans identifiant. Prévoir une sauvegarde indépendante avant activation.

## Premier lot pour Codex CLI

Créer sur une branche de travail un prototype hors ligne et ses tests automatisés. Utiliser uniquement des identifiants fictifs et un répertoire temporaire. Afficher les décisions et motifs sans modifier les fichiers musicaux. N’utiliser ni secret, ni identifiant réel, ni téléchargement.

| Scénario | Résultat attendu |
|---|---|
| 51 entrées sur deux pages, puis seconde page manquante | Premier relevé accepté, suivant refusé sans changement de référence |
| Deux occurrences puis une, deux titres homonymes | Aucun retrait de la dernière copie encore référencée, identifiants distincts conservés |
| Absence, erreur, absence | Compteur réinitialisé par l’erreur, aucun retrait |
| Deux lectures à une minute d’écart, intervalle de 30 minutes | Une seule absence comptabilisée |
| Deux absences espacées de 30 minutes, puis réajout | Retrait proposé une seule fois après confirmation, réimport possible |
| Sélection vide, changement de playlist, 8 retraits sur 10 ou 20 sur 100 | Blocage persistant même après plusieurs relevés identiques, référence initiale conservée |
| Source manquante, titre indisponible encore identifié, fichier étranger | Attente pour le premier, conservation pour les deux autres |
| Nouveau lancement après interruption | Pas de double action, aucune suppression réelle |

## Recette sur appareils après le prototype

1. Utiliser un dossier de test dédié. Associer les appareils par adresse VPN fixe. En réseau Docker isolé, publier le port de synchronisation sur l’adresse WireGuard de l’hôte et vérifier le filtrage depuis l’extérieur du VPN. L’adresse de l’hôte peut être absente du conteneur. Garder l’interface d’administration privée.
2. Sur Windows, couper le PC, ajouter un fichier test sur le serveur et vérifier le rattrapage au redémarrage. Vérifier la lecture hors réseau et le retrait sur le client après suppression volontaire du fichier de test côté serveur.
3. Sur Android, tester [Syncthing-Fork](https://github.com/researchxxl/syncthing-android) en Wi-Fi puis sur données mobiles, écran éteint et après redémarrage. Vérifier le tunnel WireGuard, les restrictions de données et la visibilité du fichier dans le lecteur local. Passer en mode avion et lire le morceau jusqu’au bout.
4. Mesurer séparément la détection serveur et la réception mobile. [Android Doze](https://developer.android.com/training/monitoring-device-state/doze-standby) peut différer le réseau en arrière-plan. Les 30 minutes définissent la fréquence de contrôle du serveur, sans garantir un délai de livraison au téléphone.

**Critère de passage.** Les tests locaux doivent passer, la source d’import doit être démontrée sur un échantillon autorisé et la protection des petites playlists doit être tranchée avant toute suppression sur la bibliothèque réelle.
