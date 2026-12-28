# Contrat local · 001

Depuis la racine du dépôt, `python -B -m music_sync check` valide les réglages
sans écriture. `python -B -m music_sync init` les valide avant de préparer l’état.
Tout autre nombre ou nom d’arguments donne `unknown`. Aucun argument libre
n’est reproduit. Aucun accès au réseau, à la playlist ou à la bibliothèque.

Lire `MUSIC_SYNC_STATE_DIR` puis `MUSIC_SYNC_INTERVAL_SECONDS` selon
[les réglages](../data-model.md). Le dossier doit être privé et séparé du dépôt,
des originaux et de tout partage. Cette isolation relève de l’exploitant qui connaît
les montages. La vérification ne promet ni espace disponible ni droit d’écriture.

## Journal et statut

Une ligne sur la sortie d’erreur, sortie standard vide. Utiliser uniquement le nom
d’opération, le résultat français « succès » ou « échec », le motif technique et
son libellé français ci-dessous. Ajouter la durée effective en secondes uniquement
pour `checked`. Aucun horodatage variable ni exception brute. Traiter le premier
échec dans l’ordre arguments, dossier, intervalle, stockage.

| Motif | Code | Libellé |
| --- | --- | --- |
| `checked` | 0 | Réglages valides |
| `created` | 0 | État créé |
| `ready` | 0 | État reconnu |
| `usage` | 2 | Commande attendue |
| `directory` | 2 | Dossier privé invalide |
| `interval` | 2 | Intervalle invalide |
| `invalid_state` | 3 | État inconnu ou incompatible |
| `storage` | 3 | Stockage occupé ou inaccessible |

Les motifs `created`, `ready` et les erreurs de stockage concernent `init`.
Un fichier annexe inattendu, un fichier endommagé ou un lien à destination donne `invalid_state`.
Verrou exclusif, collision, manque d’espace ou lien physique impossible donnent
`storage`. Aucune nouvelle tentative automatique. Corriger la cause et relancer.
Une interruption forcée peut empêcher l’émission du bilan.
