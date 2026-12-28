# Modèle de données · 001

Les noms ci-dessous servent à relier exigences et tâches. Aucune classe n’est imposée.

| Champ canonique | Contrainte |
| --- | --- |
| `Settings.state_dir` | Chemin absolu obligatoire vers un dossier local existant, lisible et traversable. Refuser tout composant symbolique ou point de jonction. |
| `Settings.interval_seconds` | En absence de variable, 1800. Sinon chiffres ASCII seuls, valeur entière strictement positive. Les zéros initiaux sont admis. |
| `State.application_id` | Entier obligatoire égal à `0x4D53594E` dans l’en-tête SQLite. |
| `State.user_version` | Entier obligatoire égal à 1 dans l’en-tête. Aucun objet de schéma utilisateur en version 1. |
| `Report.operation` | Valeur obligatoire parmi `check`, `init`, `unknown`. |
| `Report.reason` | Une seule valeur obligatoire du [contrat](contracts/cli.md). Elle détermine le résultat et le code de sortie. |

Une invocation utilise au plus un couple de réglages et produit un bilan éphémère
si elle atteint sa fin. Le dossier désigne au plus un `state.sqlite3`.
Ne stocker dans la base ni réglages ni bilans.

## Cycle de vie

- `check` ne lit pas la base. Seul `init` peut passer d’absent à prêt.
- Avant toute ouverture ou création, refuser les noms annexes `state.sqlite3-journal`,
  `state.sqlite3-wal` et `state.sqlite3-shm`, même sans fichier principal.
  Ne supprimer aucun de ces fichiers. Demander une reprise séparée.
- Si le nom final existe, refuser lien, point de réanalyse ou fichier non ordinaire.
  Ouvrir en lecture seule avec URI échappée, sans attente de verrou. Dans une même
  transaction de lecture, exiger un contrôle d’intégrité réussi et les deux marqueurs
  avec schéma vide.
  En cas de doute, arrêter sans réparation.
- Sinon, créer un fichier temporaire privé unique dans le dossier, initialiser les deux
  marqueurs dans une transaction, valider, fermer et contrôler avant publication.
  `os.link` crée le nom définitif sans écrasement. En cas de collision, arrêter.
  Retirer uniquement le nom temporaire créé par cet appel, y compris en erreur gérée.
- Une interruption brutale peut laisser un temporaire orphelin. L’ignorer à la
  relance, sans balayage destructif. Après publication, la destination reste valide.
  Avant publication, aucune destination partielle ne doit apparaître.
  Les futurs changements de schéma nécessiteront leur propre stratégie de migration.
