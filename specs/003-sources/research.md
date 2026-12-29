# Choix techniques proposés pour 003

Les deux décisions métier figurent dans [la spécification](spec.md). Les choix ci-dessous restent remplaçables à comportement égal.

## Lecture

Utiliser [playlistItems.list](https://developers.google.com/youtube/v3/docs/playlistItems/list) avec 50 éléments par page. La [ressource](https://developers.google.com/youtube/v3/docs/playlistItems) distingue l’identité de l’occurrence de celle de la vidéo. Cela permet de rejeter une page rejouée tout en conservant les doublons légitimes. Compter aussi les occurrences dont le titre est absent. Le total seul ne garantit pas un instantané si la playlist change en cours de lecture.

Un appel HTTPS direct via `http.client` évite un SDK, les redirections automatiques et la transmission de la clé à un autre hôte. Suivre les [conseils Google sur les clés](https://docs.cloud.google.com/docs/authentication/api-keys-best-practices) et limiter la clé à YouTube Data API v3. Confirmer l’accès par en-tête lors de la recette privée. Le [lien non répertorié](https://support.google.com/youtube/answer/3127309?hl=fr) reste partageable. OAuth et cookies sont inutiles pour le parcours retenu.

## Correspondances

Proposer une table CSV UTF-8 privée, relue à chaque contrôle avec `csv`. Le propriétaire peut garder les espaces, accents, virgules et sous-dossiers. Une base supplémentaire imposerait un outil de saisie. Chercher par titre ferait confondre les homonymes. Refuser les lignes concurrentes pour une vidéo, sans imposer l’unicité inverse à des associations explicites.

Protéger la racine par les permissions du serveur et réutiliser `config.is_link`. La vérification des composants suppose une arborescence stable durant le contrôle. Si un autre processus non fiable peut la remplacer, isoler le montage avant utilisation. 004 devra revérifier la cible au moment de l’ouverture.

## Passage à 002

`sync.valid_key` exclut le soulignement. Encoder localement tous les identifiants en hexadécimal ASCII préfixé évite les collisions d’un remplacement par tiret sans changer les contrats existants. L’encodage réversible ne protège aucune donnée.

Réutiliser `sync.evaluate` en mémoire. `simulate.show` expose les clés et `tracking.record` persiste les entrées. Les réserver aux données fictives de 002. Un numéro d’occurrence permet de repérer une attente dans la lecture courante sans afficher la vidéo. Une commande ponctuelle ne dispose pas de l’historique des contrôles précédents.
