# Phase 0 · Arbitrages techniques de 002

Les [décisions du propriétaire](spec.md) fixent les protections. Les choix suivants
concernent uniquement le prototype et peuvent évoluer.

| Décision | Motif | Alternative examinée |
| --- | --- | --- |
| Une fonction Python sans entrée ni sortie externe, alimentée par des relevés fictifs | Réutiliser le même calcul pour simuler et enregistrer. L’heure de lecture fait partie des données. | Une boucle temps réel rendrait les limites de 30 minutes difficiles à reproduire et anticiperait 005. |
| Une séquence de cycles en mémoire, avec accord local représenté par un événement distinct | Tester la relecture et la portée de l’accord sans ouvrir de voie de suppression. | Une option générale de forçage pourrait autoriser une autre liste de retraits. |
| Comparer les ensembles d’identifiants et les proportions par produits entiers | Éviter les arrondis aux seuils, conserver les occurrences séparément. | Le nombre brut de lignes ou la variation nette de taille masque des pertes. |
| Une base SQLite de recette par scénario persistant, dans un espace temporaire privé | Le validateur de 001 exige un schéma vide. Une base de test dédiée permet de prouver reprise et concurrence sans migrer la base installée. | Modifier implicitement `state.sqlite3` violerait le contrat de 001. Avant une intégration réelle, prévoir sauvegarde, vérification des alias et migration explicite vers un inventaire unique. |
| Bibliothèque standard, tests et CI existants | Aucun outil réseau, service ou dépendance supplémentaire. | Un nouvel ordonnanceur et une interface web sortent du lot. |

Les cas de l’[audit initial](../../docs/audit-v1.md) restent utiles comme jeux de
recette. Sa variante de protection des petites listes est désormais retenue.
Une source fictive disponible n’établit aucun droit d’accès réel.
