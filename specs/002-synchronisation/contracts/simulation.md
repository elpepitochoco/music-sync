# Contrat de simulation et de suivi fictif

## Calcul interne

`evaluate(tracking, reading, inventory, interval_seconds, approval=None)` renvoie
un bilan et un nouveau suivi indépendant des entrées. Utiliser les champs et les
transitions du [modèle](../data-model.md). Le calcul ne consulte ni disque, ni
horloge système, ni réseau. L’intervalle est celui de 001, en secondes strictement
positives, 1800 par défaut. Un paramètre invalide interrompt le calcul sans effet.

Dans une séquence fictive, passer le suivi proposé au relevé suivant en mémoire.
Repartir des mêmes entrées initiales pour une seconde simulation. La validation
locale est représentée par un accord explicite entre deux lectures, jamais déduite
de la répétition d’un relevé.

## Bilan local

Présenter en français le résultat global, le nombre d’occurrences avant regroupement,
le nombre de titres distincts, les totaux par décision et, en cas de suspension,
la liste exacte des alias fictifs concernés, son effectif et la raison. Trier les
décisions par alias. Une ligne par clé de l’union entre référence et relevé fiable.
Un rejet global de lecture n’utilise aucune ligne partielle et indique le motif seul
avec zéro action. Les journaux et erreurs n’incluent ni entrée brute ni chemin.

| Décision | Motif attendu |
| --- | --- |
| `keep` | Copie valide, présence indisponible encore identifiée, cible protégée ou aucune copie à retirer |
| `add` | Titre présent sans copie et source autorisée disponible |
| `wait_source` | Titre présent sans copie ni source disponible |
| `wait_absence` | Dernière occurrence absente mais confirmation incomplète |
| `blocked` | Retrait suspendu pour vide ou perte massive |
| `propose_removal` | Absence confirmée, protections levées et copie gérée sûre |

Une cible protégée ne peut jamais être remplacée. Une indisponibilité avec
identifiant conserve une copie existante. En son absence, seule la disponibilité
d’une source autorisée détermine ajout ou attente. Le blocage de masse suspend
les retraits et laisse visibles les ajouts possibles. Une playlist différente
donne un refus global sans action sur ses titres.

## Démonstration locale

Depuis la racine, `python -B -m music_sync.simulate` présente une séquence
fictive intégrée, sans argument libre ni lecture de configuration personnelle.
Couvrir les alias A, A, B de même titre affiché, une source manquante, puis sa
disponibilité, et le blocage de quatre titres sur cinq avant et après accord.
Sortie standard pour le bilan, sortie d’erreur pour un diagnostic fermé.
Code 0 pour une simulation terminée, même avec blocage expliqué, 2 pour des
arguments inattendus. Les commandes `check` et `init` conservent leur contrat.

## Enregistrement de recette

`record` est un point d’entrée interne distinct, réservé aux scénarios isolés.
Sous transaction d’écriture exclusive entre auteurs, relire le dernier suivi,
détecter les répétitions puis appeler le même calcul. Valider bilan et suivi ensemble.
Distinguer cycle enregistré, déjà enregistré, conflit et stockage indisponible.
Un échec de lecture est une observation à enregistrer pour rompre les séries.
Un échec de stockage n’autorise aucune action. Aucun mode d’application à la musique.
