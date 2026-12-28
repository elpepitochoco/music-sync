# Spécification 002 · Synchronisation en simulation

**Branche** `002-synchronisation` · **Création** 2026-12-28 · **Statut** En préparation

Le propriétaire veut comprendre ce que deviendrait sa bibliothèque après chaque
changement de sélection, sans risquer ses fichiers. Le prototype travaille hors ligne
sur des relevés fictifs. Il couvre la décision pour [F02, F03, F06, F07 et F10](../../docs/specifications.md).
Aucune proposition de retrait ne déclenche de suppression réelle.

## Décisions validées le 2026-12-28

- Deux absences complètes consécutives espacées d’au moins un intervalle confirment
  le retrait ordinaire. Une erreur interrompt la série.
- Bloquer dès cinq pertes représentant au moins 20 % des titres suivis, **ou**
  dès que plus de la moitié disparaît, même pour une petite sélection.
- Une liste vidée ou une perte massive exige une validation locale ciblée puis une
  nouvelle lecture complète concordante. Un changement de playlist reste bloqué
  sans dérogation dans ce lot.

## Scénarios utilisateurs et recette

### US1 — Comprendre les changements sans rien écrire (P1)

Le propriétaire simule deux fois un même relevé fictif. Cette première étape permet
de contrôler l’identité des titres avant toute décision de retrait.

1. Deux occurrences de A et une de B de même nom donnent deux décisions. Changer
   l’ordre, corriger le nom de A ou retirer une de ses occurrences ne retire aucun titre.
2. Sur trois titres, deux ont une source autorisée et le troisième attend avec un motif.
   Une fois les deux premiers signalés comme présents et la source manquante fournie,
   seul le troisième est à ajouter. Un titre indisponible encore identifié reste présent.
3. Les deux simulations donnent exactement le même bilan sans changer la référence,
   les compteurs, les fichiers ou les validations.

### US2 — Confirmer une absence et permettre le retour (P1)

Le propriétaire suit un titre parmi dix, les autres restant présents. Ce parcours
distingue une disparition temporaire d’un retrait confirmé.

1. Avec un intervalle de 30 minutes, les absences à 0 puis 1 minute restent en attente.
   À 30 minutes, la seconde absence recevable donne une proposition unique.
2. Une erreur entre deux absences impose de repartir de la première. Le retour
   d’une seule occurrence annule l’attente.
3. Après retrait représenté dans l’inventaire fictif, le retour du titre déclenche
   une proposition d’ajout si la source est disponible, une attente motivée sinon.

### US3 — Éviter les retraits accidentels (P1)

Le propriétaire examine un incident isolément à partir d’une sélection connue.
Il doit pouvoir comprendre la suspension avant toute validation exceptionnelle.

1. Après 51 entrées complètes, un relevé tronqué, une page manquante ou un accès
   refusé donne un motif et zéro retrait. La référence antérieure subsiste.
2. Une sélection vide, 4 pertes sur 5, 8 sur 10 ou 20 sur 100 restent bloquées
   malgré des lectures répétées. La liste et le nombre de pertes sont consultables.
3. Après accord local, seule une nouvelle lecture complète de la même playlist
   confirmant les mêmes pertes peut lever ce blocage. Une autre liste de pertes,
   une erreur ou une autre playlist invalide l’accord. Aucun accord ne permet
   de basculer de playlist. Dans ce dernier cas, afficher le refus sans comparer
   les sélections ni attribuer de pertes à la playlist suivie.
4. Un original, un fichier étranger, un lien ou une destination hors bibliothèque
   ne figure jamais dans les propositions de suppression, même après accord.

### US4 — Reprendre un suivi interrompu (P2)

Le propriétaire veut retrouver les décisions déjà prises sans compter deux fois
une lecture. Utiliser un suivi fictif isolé et interrompre son enregistrement.

1. Avant validation de l’enregistrement, la reprise retrouve le dernier état complet.
   Après validation, rejouer la même lecture ne produit ni nouvelle confirmation
   ni seconde proposition pour le même retrait.
2. Deux enregistrements concurrents ne peuvent valider deux fois le même cycle.
   Le suivi reprend avec sa référence, ses absences et ses blocages.

### Cas limites

Sans référence, une première lecture complète non vide établit la sélection de départ
sans retrait. Une première lecture vide reste sans référence et sans retrait.
Une perte de 2 sur 4 ne dépasse pas la moitié. Une perte de 5 sur 10 satisfait
déjà la première règle. Les ajouts simultanés ne compensent pas les disparitions.
La disparition totale d’un identifiant ne prouve pas l’intention du propriétaire.

## Exigences

### Exigences fonctionnelles

- **FR-001** — Comparer par playlist et identifiant stable. Compter les occurrences
  avant regroupement. Ignorer ordre et nom pour l’identité. Une occurrence présente,
  même indisponible, annule toute absence du titre.
- **FR-002** — Distinguer ajout possible, source manquante et copie à conserver.
  Réexaminer chaque attente au prochain relevé recevable sans retraiter les copies
  valides. Autoriser le réajout après retrait.
- **FR-003** — Fournir en simulation un bilan local déterministe avec une décision
  et un motif par titre concerné, les totaux et le motif global en cas de refus.
  Ne modifier ni les entrées, ni le suivi, ni les fichiers. Exclure toute donnée
  privée des diagnostics et des rapports.
- **FR-004** — Refuser tout relevé inaccessible, incomplet ou incohérent avant
  comparaison. Conserver la référence, interrompre les séries d’absences et
  invalider les accords en cours dans le suivi. Aucune erreur ne vaut liste vide.
- **FR-005** — Exiger deux lectures complètes consécutives sans la dernière
  occurrence, espacées d’au moins l’intervalle configuré dans 001. Une lecture
  trop proche ne compte pas une seconde fois et ne décale pas la première.
- **FR-006** — Mesurer les pertes sur les identifiants distincts de la dernière
  sélection acceptée avant anomalie, sans soustraire les nouveaux titres.
  Suspendre les retraits si la sélection devient vide, si la playlist change,
  si au moins cinq titres et au moins 20 % disparaissent ensemble, ou si plus
  de 50 % disparaissent. Garder la référence fixe pendant la suspension.
- **FR-007** — Pour un vide ou une perte massive, présenter localement les pertes
  suspendues, leur nombre et le motif.
  Pour le vide et les pertes massives seulement, limiter l’accord à cette playlist
  et à cet ensemble exact, sans réutilisation. Exiger ensuite une nouvelle lecture
  complète concordante et respecter FR-005. Ne jamais accepter un ancien accord
  après interruption de la série. Bloquer tout changement de playlist sans dérogation.
- **FR-008** — Limiter les retraits proposés aux copies gérées présentes dont
  la destination enregistrée est sûre. Exclure tout chemin douteux, lien, original
  et fichier étranger. Ne créer, convertir, déplacer ni supprimer aucun fichier musical.
- **FR-009** — Séparer la simulation de l’enregistrement explicite des cycles de
  suivi fictifs. Conserver le dernier état validé, les occurrences, les absences,
  les suspensions et les propositions déjà émises. Empêcher les doubles effets
  après interruption, répétition ou concurrence. Refuser un état douteux sans réparation.

### Entités principales

- Un **relevé** décrit une lecture datée d’une playlist, ses occurrences et sa fiabilité.
- La **référence** contient les titres suivis contre lesquels les pertes sont mesurées.
- L’**inventaire fictif** indique la disponibilité des sources et le statut des copies.
- Le **suivi** mémorise les cycles acceptés ou refusés et leur effet sur les décisions.
- Un **accord** porte sur une suspension précise. Un **bilan** explique le résultat.

## Critères de réussite

### Résultats mesurables

- **SC-001** — Deux simulations identiques donnent deux bilans identiques et zéro
  changement observable. Pour A, A, B, exactement deux décisions motivées.
- **SC-002** — Sur les trois titres de US1, deux ajouts et une attente au premier
  passage, un seul ajout au suivant. Après retrait et retour, aucune exclusion historique.
- **SC-003** — Dans US2, zéro proposition avant 30 minutes et une seule à 30 minutes
  sans erreur. Après une erreur, zéro proposition à la première nouvelle absence.
  Rejouer une lecture déjà comptée ne produit aucune action supplémentaire.
- **SC-004** — Pour 4/25, 5/26 et 2/4, aucun blocage de masse. Pour 5/25, 5/10,
  4/5, 8/10 et 20/100, blocage dès la première lecture. Dans tous les cas de US3,
  zéro retrait tant qu’une protection s’applique et zéro cible étrangère. Sur cinq
  copies gérées sûres, après quatre pertes, accord ciblé puis relecture concordante
  à un intervalle, exactement quatre propositions. Rejouer l’accord n’en ajoute aucune.
- **SC-005** — Après chaque interruption ou course de US4, au plus un effet par
  cycle et aucune perte du dernier état validé. Zéro fichier musical modifié,
  zéro secret fictif dans les sorties, mêmes verdicts hors ligne et en contrôle continu.

## Hypothèses et limites

L’intervalle vaut 30 minutes par défaut. Les essais utilisent exclusivement des
données fictives, sans compte ni réseau. Les statuts des sources et fichiers sont
fournis au prototype. La lecture réelle et la pagination relèvent de 003, le traitement
et la publication de 004, la distribution et l’ordonnancement de 005.
L’autorisation de supprimer réellement reste hors de ce lot et soumise à la
[constitution](../../.specify/memory/constitution.md).
