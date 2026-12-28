# Modèle de décision et de reprise · 002

Modèle logique du prototype. Les noms qualifiés servent de références aux tâches.
Seuls des alias fictifs sont admis. Les clés de playlist, de cycle et de titre sont
des chaînes ASCII non vides composées de lettres, chiffres et tirets.
Les champs sont obligatoires sauf mention contraire.

## Entrées

| Champ | Contrainte |
| --- | --- |
| `Reading.cycle_id` | Clé unique dans le suivi. Une répétition identique désigne le même événement. |
| `Reading.playlist_id` | Clé de la playlist attendue, à comparer à celle de la référence. |
| `Reading.at` | Secondes entières positives ou nulles sur une horloge fictive. Pour un nouveau cycle, pas de retour en arrière. |
| `Reading.status` | `complete`, `partial`, `unavailable` ou `inconsistent`. Seul `complete` permet une comparaison. |
| `Reading.total` | Nombre entier non négatif avant regroupement. Obligatoire pour une lecture complète, sinon absent. |
| `Reading.entries` | Suite d’occurrences, éventuellement vide. Un identifiant manquant ou un total discordant invalide la lecture. |
| `Entry.video_id` | Clé stable du titre dans sa playlist. Des occurrences peuvent partager cette clé. |
| `Entry.title` | Texte fictif facultatif, sans rôle dans l’identité ni dans les journaux. |
| `Entry.available` | Booléen. La valeur fausse ne retire pas l’occurrence. |
| `Inventory.sources` | Ensemble des clés de titres ayant une source autorisée fictive. |
| `Inventory.copies` | Au plus un statut par clé de titre. `managed` désigne uniquement une copie valide au chemin enregistré et sûr, `protected` une cible étrangère, originale, liée, sortante ou incertaine. Clé absente si aucune copie. |

La qualification d’une copie est une donnée fictive explicite, jamais déduite d’un nom.
Aucun chemin fourni par l’utilisateur n’est ouvert. La vérification physique devra
être renouvelée au moment de toute future opération réelle.

## Suivi et accord

| Champ | Contrainte |
| --- | --- |
| `Tracking.playlist_id` | Clé de la première sélection complète non vide, absente avant celle-ci. Immuable dans 002. |
| `Tracking.reference` | Ensemble de clés distinctes encore suivies, vide au départ. |
| `Tracking.counts` | Nombre strictement positif d’occurrences par clé du dernier relevé complet de la bonne playlist. Distinct de la référence figée. |
| `Tracking.absences` | Par clé absente, instant de première absence recevable en secondes et indicateur booléen de confirmation. Aucun compteur pour une clé présente. |
| `Tracking.block` | Aucun, ou motif `empty`, `mass`, `playlist_changed` avec ensemble exact des pertes et cycle d’origine. |
| `Tracking.proposed` | Ensemble des clés dont le retrait a déjà été proposé et qui ne sont pas revenues. |
| `Approval.playlist_id` | Clé identique à la playlist suivie. |
| `Approval.losses` | Ensemble non vide exactement égal aux pertes du blocage soumis. |
| `Approval.cycle_id` | Clé du cycle de suspension présenté à l’exploitant. Un seul accord utilisable pour cette suspension. |

L’accord est un événement local facultatif entre deux relevés. Un accord sans
suspension correspondante est refusé. Un blocage `playlist_changed` ne reçoit
jamais d’accord. Seul le retour à la playlist suivie permet de reprendre son examen.

## Transitions

1. Vérifier l’identité du cycle avant toute transition. Un doublon exact ne fait
   avancer ni série ni accord. Une collision de clé avec données différentes
   ou une date en recul refuse l’enregistrement sans écraser le suivi.
2. Une erreur de lecture coupe les séries et annule l’accord. Garder la référence,
   les derniers comptes fiables et toute suspension antérieure. Un changement
   de playlist bloque la comparaison et coupe également les séries.
3. Sur lecture fiable de la bonne playlist, compter avant de dédupliquer.
   Calculer les pertes par différence entre référence et présents. Annuler
   absence et proposition à chaque retour. Mémoriser la première absence, puis
   confirmer si le temps écoulé atteint l’intervalle. Une lecture rapprochée
   ne déplace pas l’origine. Ces observations continuent pendant un blocage de masse ou de vide.
4. Pour `N` titres de référence et `L` pertes, si `N > 0`, bloquer pour masse
   lorsque `(L >= 5 and 5 * L >= N) or 2 * L > N`. Le vide a priorité.
   Avant toute référence, un vide n’autorise ni retrait ni accord.
5. Conserver la référence pendant le blocage. Recalculer les pertes à chaque
   lecture fiable. Si elles changent, invalider l’accord et réévaluer les règles
   sur la référence figée. Une anomalie persistante ne devient jamais normale
   par répétition. Lever la dérogation uniquement pour le lot exact, après accord
   et relecture concordante avec absences confirmées. Consommer l’accord à la
   première relecture, même trop proche. Dans ce cas un nouvel accord est nécessaire.
6. Hors blocage ou après levée valide, retenir les présents et les absents encore
   en confirmation. Sortir les pertes confirmées du suivi actif. Proposer une seule
   fois le retrait des seules copies gérées. Pour une copie protégée ou absente,
   signaler la conservation ou l’absence de cible, sans opération. Le retour
   ultérieur repart de l’inventaire courant.

## Persistance de recette

Une transaction par enregistrement explicite. Une table de cycles, indexée par
`Reading.cycle_id` unique, conserve dans l’ordre de validation les entrées fictives
canoniques, l’accord éventuel, l’intervalle, le bilan et le suivi obtenu. Utiliser
une représentation déterministe des ensembles. La dernière ligne validée fait foi.
Aucune copie audio ni donnée d’accès. Une interruption avant validation ne laisse
aucun cycle partiel. Après validation, une répétition indique le cycle déjà enregistré
sans réémettre les actions. La simulation ne consulte jamais cette table.
