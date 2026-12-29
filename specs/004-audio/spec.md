# 004 · Préparation et publication audio

**Branche** `004-audio` · 29 décembre 2026 · Implémentée, recette sur appareils en attente
[Besoins V1](../../docs/specifications.md) · F02, F04, F05 et F07

Le propriétaire veut écouter ses fichiers autorisés hors ligne sur Windows et Android, retrouver les morceaux dans son lecteur et garder la dernière copie valide en cas d’erreur.

## Décisions confirmées le 29 décembre 2026

- Garder le volume d’origine. La normalisation concerne les noms et les métadonnées. Des écarts de niveau entre morceaux restent possibles.
- À défaut de titre exploitable dans le fichier, nettoyer le titre de la playlist puis utiliser un libellé neutre si nécessaire. Le nom privé de l’original reste confidentiel.
- Conserver une copie valide même si sa source change. Seule une demande explicite et ciblée autorise son remplacement après validation.

## Parcours et recette indépendante

### US1 · Écouter une copie vérifiée (P1)

La première priorité est d’obtenir un fichier lisible sans altérer l’original. Recette avec trois sources locales fictives et une bibliothèque vide.

1. Un flux AAC compatible produit un M4A en conservant ses données audio. Une source décodable nécessitant une conversion produit aussi un M4A AAC. Aucun réglage automatique de volume.
2. Une troisième source corrompue ne publie rien pour ce titre. Les deux autres restent disponibles, même si le défaut survient en premier.
3. Après transfert manuel des deux copies de recette, le propriétaire les lit sur Windows déconnecté et sur Android en mode avion.

### US2 · Retrouver les titres dans le lecteur (P2)

Le classement évite les confusions entre versions et homonymes. Recette indépendante avec fichiers étiquetés ou sans titre et sélection fictive.

1. Le fichier indique « Aube (Live) » et la playlist « Aube ». Le lecteur conserve la mention de version, l’artiste et l’album renseignés.
2. Sans titre local, « Aube (Remix) [Official Video] » devient « Aube (Remix) ». Sans aucun titre exploitable, le lecteur présente un libellé neutre. L’absence de pochette ne bloque aucun cas.
3. Deux vidéos homonymes donnent deux fichiers distincts et utilisables sous Windows. Répéter une vidéo ne crée aucune copie supplémentaire.

### US3 · Reprendre et remplacer sans perte (P3)

Le propriétaire doit pouvoir corriger un morceau sans compromettre sa bibliothèque. Recette indépendante avec une copie gérée valide et une cible étrangère témoin.

1. Rejouer le contrôle ou changer la source conserve la copie existante. Une demande explicite pour ce morceau remplace uniquement cette copie après validation du résultat.
2. Une interruption avant publication, un manque d’espace ou une conversion impossible laisse la copie initiale intacte. Une interruption après publication ne crée pas de doublon à la reprise.
3. Un fichier étranger ou protégé reste intact, même avec une demande de remplacement. Un morceau retiré puis réajouté sans copie restante redevient importable si la source est disponible.

## Cas limites

Sans sélection fiable, aucun ajout ni remplacement. Une source disparue entre contrôle et ouverture, un lien, un média sans piste audio ou un résultat illisible exclut le titre concerné. Si la propriété d’un fichier ou l’état de publication est incertain, suspendre toute écriture susceptible de l’écraser. Les autres titres indépendants peuvent avancer si l’état commun reste fiable.

## Exigences fonctionnelles

- **FR-001** Traiter exclusivement les sources locales autorisées de la sélection acceptée, une fois par vidéo distincte. Préserver les originaux et la table. Maintenir les simulations existantes sans écriture.
- **FR-002** Produire un fichier M4A avec une seule piste audio AAC, sans vidéo, lisible et de durée positive. Conserver les données du flux AAC compatible, convertir les autres sources prises en charge sans normalisation sonore.
- **FR-003** Vérifier le résultat avant de le rendre visible. En cas d’échec isolé, signaler le motif et permettre une nouvelle tentative sur ce titre sans retrait ni blocage des autres.
- **FR-004** Choisir le titre local exploitable, puis celui de la playlist, puis un libellé neutre. Nettoyer les suffixes promotionnels explicites sans perdre les versions. Conserver artiste et album identifiables, laisser les inconnus vides, sans déduire l’artiste de la chaîne. Une pochette absente est admise.
- **FR-005** Fournir des noms distincts, stables et compatibles Windows sans divulguer le chemin d’origine, les identifiants de sélection ni les secrets. Limiter les informations diffusées aux données musicales utiles.
- **FR-006** Ne rendre visible qu’une copie complète. Préserver la dernière copie valide jusqu’au succès. Empêcher les publications concurrentes, protéger les fichiers étrangers, modifiés hors application ou liés.
- **FR-007** Ne remplacer une copie valide que sur demande explicite du propriétaire pour ce seul morceau. Refuser toute demande périmée ou visant une autre copie. Un changement de source ou de titre seul ne déclenche aucun remplacement.
- **FR-008** À entrées inchangées, ne relancer ni conversion ni publication. Après interruption, réconcilier la copie et son état avant reprise. Permettre le réimport après réajout si la copie manque.
- **FR-009** Distinguer dans le bilan les publications, conservations, attentes, refus et échecs. Localiser les titres concernés sans révéler de données personnelles, y compris dans les diagnostics des outils audio.

## Entités

- **Morceau sélectionné** — identité stable, position du contrôle, source autorisée et éventuel titre de secours.
- **Copie gérée** — fichier publié, preuve de propriété et état de validation.
- **Demande de remplacement** — choix local limité à un morceau et à la version visée.

## Critères de réussite

- **SC-001** Sur trois sources dont une corrompue, obtenir exactement deux M4A valides et un échec motivé. Les données audio de l’AAC compatible et les trois originaux restent identiques.
- **SC-002** Lire les deux fichiers de recette hors ligne sur les deux appareils, soit quatre lectures réussies, avec durée positive et son audible pour les signaux audibles.
- **SC-003** Obtenir les trois niveaux de priorité du titre, préserver les deux mentions de version d’US2 et distinguer deux homonymes sans doublon supplémentaire.
- **SC-004** Au deuxième passage et après changement de source sans accord, zéro conversion et zéro écriture sur les copies valides. Une demande valide pour un résultat différent change uniquement la copie ciblée. Si les entrées sont identiques, aucune conversion ni réécriture du fichier. Si le résultat est identique, aucune réécriture du fichier. Dans tous les cas de succès, la demande est consommée et son rejeu ne produit aucun nouveau changement.
- **SC-005** Pour chaque panne d’US3, aucune copie partielle visible, aucun original ou fichier étranger altéré et au plus une copie gérée par vidéo après reprise. Un réajout sans copie permet un nouvel import.
- **SC-006** En simulation, aucune modification durable. Pour chaque famille d’erreur, zéro valeur privée témoin dans les sorties et les journaux.

## Hypothèses et limites

Le propriétaire fournit des fichiers dont l’usage et les métadonnées à partager sont autorisés. Seule la recette sur appareils prouvera F04. Le lot 005 assurera le transfert et la planification. Aucune suppression de musique, récupération distante, gestion de plusieurs playlists, recherche de pochette ou correction automatique du volume dans 004.
