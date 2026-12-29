# Recherche · Choix de réalisation pour 004

Les [trois décisions du propriétaire](spec.md) fixent le comportement attendu. Les mécanismes suivants sont des propositions techniques révisables.

## Flux et validation

Retenir les exécutables [FFmpeg](https://ffmpeg.org/ffmpeg.html) et [ffprobe](https://ffmpeg.org/ffprobe.html) sur Debian. La bibliothèque standard Python ne couvre pas le décodage des formats retenus. Un second moteur ou une liaison Python native ajouterait des versions à maintenir. Les deux outils proviennent du même paquet et exigent un suivi des mises à jour et de la provenance des binaires.

La copie directe permet de préserver les paquets AAC. Un filtre de volume nécessiterait de décoder le signal. Pour la preuve, comparer dans l’ordre les empreintes des paquets avec `-show_packets -show_data_hash sha256`, sans comparer les conteneurs dont les étiquettes changent. Ajouter un décodage complet car une durée déclarée ne garantit pas la lecture jusqu’au bout.

Le [tableau Android](https://developer.android.com/media/platform/supported-formats) motive le profil AAC-LC proposé. La compatibilité avec les lecteurs du propriétaire sera vérifiée sur appareils. Pour limiter les accès indirects, restreindre les [protocoles](https://ffmpeg.org/ffmpeg-protocols.html) et les [formats d’entrée](https://ffmpeg.org/ffmpeg-formats.html) et ne traiter que des fichiers locaux autorisés.

## Titre et confidentialité

`playlist.read` ignore le titre, mais `Entry.title` existe déjà. Le renseigner en mémoire sans modifier l’identité. Le titre distant n’est utile qu’en dernier recours avant le libellé neutre. Conserver une liste fermée de champs à publier plutôt que recopier commentaires, chemins, clés ou images privées. Choisir un suffixe local aléatoire mémorisé par vidéo, car les clés de 003 sont réversibles. Respecter les [conventions de nommage Windows](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file).

## Publication et reprise

`sources.check` libère le verrou avant de rendre les résultats. Sectionner le contrôle en une entrée verrouillée et une partie commune sous verrou. Partager cette dernière avec 004 évite deux lectures de playlist et une fenêtre entre sélection et publication. Laisser les simulations strictement séparées de l’écriture.

Le validateur de 001 rejette les tables métier dans `state.sqlite3`. La persistance de 002 est réservée à la recette. Utiliser un registre audio privé distinct et versionné dans le dossier d’état, sans migration implicite. La simple présence d’un fichier ne prouve pas sa propriété.

Sur Debian, créer une nouvelle cible sans écrasement par [lien physique](https://docs.python.org/3.11/library/os.html#os.link) depuis la préparation privée puis retirer ce seul lien temporaire. Pour une copie déjà reconnue et un remplacement autorisé, employer [os.replace](https://docs.python.org/3.11/library/os.html#os.replace) sur le même système de fichiers. Le renommage seul peut écraser un fichier étranger. Exiger une bibliothèque contrôlée avec un seul auteur et rapprocher les empreintes lors de la reprise. Aucun repli par copie progressive dans le partage.
