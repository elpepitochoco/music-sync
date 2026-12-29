# Contrat proposé · Publication audio

## Commandes futures

- `python -B -m music_sync.audio` prépare les ajouts éligibles d’une seule lecture.
- `python -B -m music_sync.audio --replace ALIAS REVISION` limite la transaction métier à cette seule copie. Le propriétaire reprend le suffixe local du fichier et sa révision courante, indiquée pour les copies gérées par position dans le bilan. L’alias local figure dans le nom publié, jamais dans les journaux. Aucun chemin, secret ou identifiant YouTube en argument.
- `music_sync.sources` et `music_sync.simulate` restent des simulations sans écriture. Aucun lancement implicite de 004.

Reprendre les [entrées privées de 003](../../003-sources/contracts/sources.md), dont le verrou commun. Ajouter `MUSIC_SYNC_LIBRARY_DIR` et `MUSIC_SYNC_STAGING_DIR`, chemins absolus locaux de répertoires existants distincts sur le même système de fichiers, sans liens, hors dépôt, sources et état. La table reste en dehors. Réserver la préparation à l’application. Seule la bibliothèque finale est destinée à la distribution. Refuser chevauchement, stockage douteux, outil manquant ou verrou indisponible avant production. L’exploitation suppose des arborescences stables, un seul auteur et un montage des originaux en lecture seule.

## Passage de 003 à 004

Sous un seul `sources.exclusive`, réconcilier le registre, construire l’inventaire et exécuter la lecture commune de 003. Charger le suivi de 002 depuis le registre, initialement vide, et appeler `sync.evaluate` sans accord de retrait avec l’intervalle de 001. Enregistrer transactionnellement l’état renvoyé avant toute nouvelle préparation, même après un échec de lecture ou un blocage. Cela interrompt les séries d’absences concernées sans déplacer une référence bloquée. Refuser toute production si la sauvegarde échoue. Ne jamais déduire cette référence des seuls fichiers déjà importés. N’accepter que `complete` avec motif `ok` pour la playlist liée ou pour la première sélection acceptée lors de la constitution du registre. Une erreur ou un blocage ne démarre aucune production. Les protections de retrait demeurent dans 002.

L’entrée interne fournit positions, titres de secours et résolution par clé pour le contrôle courant. Conserver le contrat public de `sources.check`, y compris les chemins limités aux ajouts. En mode normal, traiter uniquement `add` et conserver les copies valides. En remplacement, retrouver la clé depuis le registre et exiger simultanément sélection courante, révision concordante, copie gérée intacte et source autorisée résolue pour cette clé. Une cible absente ou protégée ne peut être remplacée. Ignorer les autres ajouts dans ce mode. Contrôler la révision avant de préparer. Pour une demande valide, comparer les entrées à celles du dernier succès avant encodage. En cas d’identité des entrées ou du résultat, ne renvoyer `kept/identical` qu’après confirmation de la nouvelle révision dans le registre. Une interruption avant cette confirmation laisse la demande sans effet sur la copie intacte. Après confirmation, un rejeu est périmé, même si le bilan n’a pas été affiché. Une révision dépassée donne `refused/stale` sans nouvel encodage.

## Préparation et vérification

1. Revérifier la cible locale avec les protections de 003. N’admettre pour cette première réalisation que des fichiers locaux autonomes WAV PCM, FLAC, MP3 et MP4/M4A avec piste AAC. Refuser les listes, références externes, pistes chiffrées et entrées sans piste audio. Prendre la première piste audio. Ignorer vidéo, sous-titres, chapitres et images.
2. Exécuter FFmpeg et ffprobe en arguments séparés sans interpréteur de commandes, entrée interactive désactivée, environnement sans secrets, sorties capturées et limites proposées de 30 secondes pour les informations de structure et 15 minutes par opération de décodage, encodage ou lecture des paquets. À expiration, arrêter le processus, attendre sa fin et écarter la sortie partielle. Renvoyer `failed/timeout` pour ce titre. Restreindre les démultiplexeurs aux formats retenus et les protocoles au fichier local pour les entrées. Désactiver les références externes du conteneur. Aucun téléchargement, même pour les illustrations.
3. Profil proposé de copie directe — AAC-LC mono ou stéréo à 44,1 ou 48 kHz dans MP4/M4A. Sinon encoder en AAC-LC, conserver mono ou stéréo, ramener les autres configurations à stéréo et les fréquences hors profil à 48 kHz. Cible proposée de 192 kbit/s en stéréo et 96 kbit/s en mono. Aucun filtre de gain ou de normalisation.
4. Écrire un M4A temporaire privé. Vérifier conteneur, unique piste AAC conforme, durée positive, décodage complet sans erreur et étiquettes attendues. Refuser une différence de durée supérieure à 100 ms avec l’audio source mesuré. En copie directe, comparer aussi la séquence des empreintes de paquets audio. Un échec de copie ne justifie aucun réencodage silencieux.
5. Appliquer les [transitions de publication](../data-model.md). Pour une création, lier le fichier validé à une destination absente sans écrasement puis détacher le temporaire. Pour un remplacement ciblé, vérifier à nouveau la propriété, le nombre de liens et l’ancienne empreinte puis utiliser un remplacement atomique. Aucune écriture progressive, même en cas d’échec du système de fichiers.

## Métadonnées et noms

Évaluer chaque champ de la piste locale puis du conteneur si le premier est absent ou inexploitable après nettoyage. Pour le titre, poursuivre ensuite par ordre des occurrences de la playlist puis par le libellé neutre. Utiliser uniquement `title`, `artist` et `album` comme champs descriptifs. Écarter les autres métadonnées entrantes. Supprimer les contrôles, réduire les blancs et normaliser en Unicode NFC. Pour chaque candidat au titre, enlever uniquement les suffixes finaux isolés entre parenthèses ou crochets `Official Video`, `Official Music Video` et `Official Audio`, sans distinction de casse. Après nettoyage, ignorer une valeur vide ou un marqueur d’indisponibilité `Private video` ou `Deleted video`. Garder `Live`, `Remix` et toute autre version. Appliquer la priorité du [modèle](../data-model.md). Aucun enrichissement distant. Avant de retenir un champ ou de former le nom, rejeter toute valeur contenant un chemin privé, une URL, une clé d’accès ou un identifiant privé connu du contrôle, y compris sous sa forme encodée de 003. Répéter ce contrôle après normalisation et lors de la relecture. Une valeur rejetée suit les règles d’absence du champ. Le propriétaire reste responsable des renseignements personnels non détectables dans le texte libre. Les seuls champs techniques admis en plus des trois étiquettes sont ceux nécessaires au conteneur et à la lecture, sans reprise de texte privé.

Dans la partie lisible du nom, remplacer les caractères interdits sous Windows par un tiret, supprimer points et espaces terminaux, neutraliser les noms réservés, puis limiter le nom complet à 150 unités UTF-16 sans couper un caractère ni le suffixe. Reprendre le libellé neutre si nécessaire. Sur collision ou dépassement de la capacité du chemin cible, refuser sans écraser.

## Bilan filtré

| Statut | Motifs admis |
| --- | --- |
| `published` | `created`, `replaced` |
| `kept` | `current`, `identical` |
| `waiting` | Motifs de source de 003 |
| `refused` | `protected`, `stale`, `not_selected`, `collision` |
| `failed` | `unsupported`, `decode`, `encode`, `timeout`, `validation`, `storage` |

Afficher les totaux et, par titre, le rang courant si connu, le statut, le motif et la révision gérée si applicable. Aucun titre, identifiant brut ou encodé, chemin, clé, trace ou texte libre des outils. Les erreurs individuelles laissent avancer les autres titres admissibles.

Un temporaire sans preuve de propriété est conservé et signalé par le motif global `registry`, sans afficher son chemin. Code 0 pour un lot sans refus ni échec, attentes ordinaires admises. Code 1 pour un refus, un échec individuel, une attente sur remplacement ou un contrôle bloqué par 003. Code 2 pour configuration, outil indisponible, registre douteux ou panne globale. Code 130 sur interruption clavier. Réutiliser les motifs fermés de 003 pour les refus communs, plus `tool_missing` et `registry` pour les échecs globaux propres à 004.
