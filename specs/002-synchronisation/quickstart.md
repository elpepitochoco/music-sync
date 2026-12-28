# Recette future · 002

Après réalisation des tâches, utiliser depuis la racine Python 3.11.16 avec SQLite
comme en 001. Aucun compte, secret, accès réseau ou dossier musical requis.
Les seuls états écrits pendant les essais appartiennent aux dossiers temporaires de test.

## Simulation

Lancer successivement dans le même terminal les deux commandes suivantes.

```text
python -B -m music_sync.simulate
python -B -m music_sync.simulate
```

Comparer les deux sorties sans les rediriger vers la bibliothèque. Elles doivent être
identiques, code 0. Attendre deux décisions pour A, A, B, l’attente puis l’ajout
du seul titre devenu disponible et le blocage de 4/5. Après accord fictif et relecture
concordante à 1800 secondes, attendre quatre propositions sur les cinq copies gérées. Aucun fichier ne disparaît.
Avec un argument supplémentaire fictif, attendre le code 2 sans reprise de sa valeur.

## Suite automatisée

```text
python -B tests/run.py
python -B tests/run.py
```

Comparer les noms et verdicts des deux passages avec Debian et Windows sur la même
révision. Exiger zéro échec et zéro cas ignoré, y compris les contrôles de 001.

| Groupe | Preuve recherchée |
| --- | --- |
| US1 | Même bilan, entrées inchangées, aucune écriture, aucun appel réseau ni valeur privée dans les diagnostics |
| US2 | À 0, 60 et 1800 secondes, attente, attente puis proposition. Avec une erreur intermédiaire, nouvelle attente. Retour et réajout possibles |
| US3 | Rejouer les huit frontières de SC-004, le vide, le changement de playlist, les accords périmés après erreur ou relecture trop proche et les cibles protégées. Pour une autre playlist, attendre un refus sans liste de pertes. Refuser un relevé partiel après 51 entrées |
| US4 | Interrompre avant et après validation, rouvrir le dossier d’essai, rejouer le cycle puis lancer deux auteurs concurrents. Une seule transition durable, aucun changement de la base de 001 |

Consulter le [contrat](contracts/simulation.md) pour les motifs et le [modèle](data-model.md)
pour les transitions. Les essais ne prouvent ni l’obtention d’un fichier autorisé
ni la sûreté d’une suppression réelle.
