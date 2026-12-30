# Contrat proposé · Exploitation de 005

Interfaces à construire. Les commandes de 001 à 004 restent utilisables. Aucune commande historique ne doit pouvoir contourner le verrou, la reprise ou les confirmations.

## Commandes locales

Préfixe `python -B -m music_sync.distribution`. Les commandes s’excluent avec tout cycle via `sources.exclusive`. Le service libère le verrou pendant l’attente. Utiliser une seule instance planifiée par état.

| Argument | Effet attendu |
| --- | --- |
| `preview` | Lecture fraîche, simulation et décomptes par motif, y compris les propositions en veille. Aucun changement de registre, fichier, accord ou compteur. |
| `once` | Un cycle normal, avec initialisation si les deux dossiers sont vides et le registre absent. |
| `run` | Un cycle immédiat puis échéances régulières. Attendre la première échéance strictement future après un dépassement. Après erreur transitoire numéro n à partir de 1, attendre le minimum entre l’intervalle et 30 secondes doublées n−1 fois, calcul saturé. Repartir du début de la tentative réussie. Arrêt contrôlé sans nouveau cycle. |
| `enable-removals --confirm-checks` | L’exploitant atteste localement les quatre preuves FR-009 après consultation de la simulation. Refuser sans confirmation. Aucun effacement lors de l’activation. Répéter à état égal reste sans effet. |
| `disable-removals` | Suspendre immédiatement les retraits futurs au prochain accès exclusif et préserver les fichiers en reprise. |
| `review` | Consultation privée sur terminal local interactif, service planifié arrêté. Montrer motif, nombre et liste exacte des alias et noms gérés, distinguer les pertes sans copie par identifiant privé. Demander confirmation explicite, refus par défaut. Lier à la suspension affichée, invalider durablement l’accord avant la relecture immédiate et transmettre en mémoire la décision à 002. Refuser toute divergence. |
| `snapshot` | À l’arrêt, contrôler la cohérence et produire le manifeste dans une destination privée vide montée pour la maintenance. L’exploitant conserve cet inventaire avec la copie à froid. |
| `restore --confirm-isolated` | Hors réseau sur copie isolée, contrôler l’inventaire et relier le registre restauré selon le [modèle](../data-model.md). Refuser sans confirmation. Ne jamais démarrer le partage. |

Sorties ordinaires limitées à des codes stables et compteurs, par exemple `status=blocked reason=mass losses=5`. Détails de `review` sur terminal privé uniquement, sans capture dans les journaux du service. Codes ponctuels 0 succès même avec attente de source, 1 suspension ou erreur transitoire dont verrou occupé, 2 configuration, intégrité ou prérequis invalides, 130 interruption. `run` réessaie les erreurs de niveau 1, s’arrête au niveau 2. Aucun message brut de tiers.

Le cycle de 004 conserve son remplacement explicite. En mode actif, tout cycle d’écriture partage la même gestion du suivi et des intentions. Un remplacement manuel ne doit pas appliquer de retrait ni avancer ses confirmations. Une erreur de lecture invalide toujours une série.

## Exemple public à fournir

- `compose.example.yaml` avec `worker` et `syncthing`. Images et outils versionnés, utilisateur non privilégié, aucune clé intégrée. Construction limitée au nécessaire. Montage explicite sans création implicite des emplacements. Politique de redémarrage qui respecte un arrêt sur erreur de configuration.
- `worker` seul reçoit `api_key` et `playlist_id` sous `/run/secrets`, traduits en mémoire vers `MUSIC_SYNC_API_KEY` et `MUSIC_SYNC_PLAYLIST_ID`. Refuser absence, valeur vide ou double définition. Conserver `MUSIC_SYNC_INTERVAL_SECONDS` et les chemins internes de 003 et 004. Fournir l’original et la table en lecture seule, l’état en écriture. Monter une fois le parent de `published` et `staging`. Réserver la destination `/maintenance` aux commandes de sauvegarde et restauration.
- `syncthing` voit uniquement `published` en lecture seule et sa configuration indépendante en écriture. Préparer hors ligne, désactiver tout partage initial automatique puis autoriser explicitement le seul dossier validé. Vérifier le marqueur `.stfolder` réel, vide et sans lien. Restreindre l’écriture au service applicatif. Suspendre le partage avant toute intervention manuelle.
- Appairages explicites, serveur en envoi seul et clients en réception seule. Adresses fixes du tunnel, découverte locale et globale, relais et traversée NAT désactivés. Administration locale protégée. Restreindre écoute, routage et filtrage au VPN pour la synchronisation, y compris en IPv6. Vérifier tunnel coupé. Aucun secret WireGuard dans Compose.
- Les chemins hôtes, paramètres réseau, identités, journaux de tiers et justificatifs restent privés. Le guide indique les variables à fournir et les vérifications, sans configuration personnelle.
