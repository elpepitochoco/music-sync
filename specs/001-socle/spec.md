# Spécification 001 · Socle local

**Branche** `001-socle` · **Création** 2026-12-28 · **Statut** En revue

L’exploitant prépare le serveur sans connecter de compte ni toucher à la musique.
Le contributeur doit pouvoir reproduire les contrôles sur une installation vierge.
Ce lot prépare le réglage de fréquence de [F01](../../docs/specifications.md).

## Scénarios utilisateurs et recette

### US1 — Préparer les réglages en confiance (P1)

L’exploitant veut détecter une erreur avant toute écriture. C’est la première protection
contre une mauvaise installation. Isoler la recette avec un dossier privé vide.

1. Sans intervalle indiqué, la vérification annonce 30 minutes. Avec 15 minutes,
   elle annonce 15 minutes. Dans les deux cas, aucun fichier ne change.
2. Avec une valeur invalide ou un emplacement manquant, la vérification échoue,
   indique la catégorie à corriger et ne révèle aucune valeur rejetée.

### US2 — Retrouver un état intact (P1)

L’exploitant veut relancer la préparation après une interruption sans perdre de données.
La continuité en dépend. Utiliser uniquement des copies fictives dans un dossier isolé.

1. Dans un emplacement vierge valide, la préparation crée un état reconnu.
   Une deuxième préparation le rouvre sans le réécrire.
2. En présence de données inconnues, endommagées, incompatibles ou verrouillées
   pour écriture exclusive, elle échoue sans les remplacer. Après levée du verrou,
   un état valide redevient utilisable.
3. Une interruption avant publication laisse la destination absente. La relance réussit.
   Après publication, même si le nettoyage est interrompu, la relance reconnaît
   le même état sans seconde publication. Un reste de transaction, même isolé,
   impose un arrêt sans modification jusqu’à résolution par l’exploitant.
   Deux préparations simultanées ne peuvent publier chacune leur propre état.

### US3 — Reproduire les contrôles (P2)

Le contributeur veut détecter une régression avant fusion. Sur une copie neuve,
suivre le guide avec les seules données fictives du projet.

1. Localement et sur une proposition de changement, les mêmes cas donnent le même
   verdict. Un échec rend le contrôle global négatif et identifie le cas concerné.
2. Les résultats restent compréhensibles sans accès à des journaux privés.

### Cas limites

Un dossier absent, inaccessible ou non dédié selon les prérequis ne doit jamais être
remplacé automatiquement. Un fichier vide existant est une donnée inconnue.
En cas de manque d’espace, préserver l’existant et signaler l’échec.
Une erreur ne doit jamais être assimilée à une sélection vide.

## Exigences

### Exigences fonctionnelles

- **FR-001** — Permettre une vérification sans écriture de l’emplacement privé fourni
  et de l’intervalle. Restituer la durée retenue, 30 minutes par défaut.
- **FR-002** — Refuser avant préparation un emplacement absent ou illisible et toute
  durée fournie qui ne représente pas un nombre entier strictement positif de secondes.
- **FR-003** — Pour chaque tentative, produire un bilan textuel local en français
  indiquant opération, résultat et motif, avec un statut exploitable automatiquement.
  Exclure secrets, URL, chemins, identifiants privés et erreurs brutes de toutes les sorties.
- **FR-004** — Sur demande explicite, créer un seul état local versionné si absent
  ou reconnaître et préserver l’état compatible, sans intervention manuelle.
- **FR-005** — Refuser toute réparation, substitution ou migration implicite.
  En cas de conflit, panne ou interruption, préserver le dernier état valide et
  permettre une relance après correction de la cause.
- **FR-006** — Documenter et automatiser les contrôles sur chaque proposition de
  changement et localement, avec verdict par cas et échec global dès qu’un cas échoue.
- **FR-007** — Limiter les opérations à l’espace privé dédié et les essais à des
  espaces temporaires fictifs. Fonctionner hors ligne sans secret ni accès musical.

### Entités principales

- Les **réglages** désignent le dossier privé et la fréquence prévue pour le serveur.
- L’**état** appartient à ce dossier et possède une version de format.
- Le **bilan** décrit une tentative. Il reste distinct de l’état durable.

## Critères de réussite

### Résultats mesurables

- **SC-001** — Les deux durées de US1 sont restituées correctement. Zéro écriture
  pour les vérifications, y compris intervalle vide, nul, négatif, fractionnaire ou texte.
- **SC-002** — Après deux préparations, une seule copie, contenu et date de modification
  inchangés à la seconde. Dans chaque cas de US2 et des cas limites, zéro perte de
  données préexistantes et au plus une publication réussie par destination vierge.
- **SC-003** — Pour chaque fin normale ou erreur gérée, un bilan permet de distinguer
  réussite, réglage invalide et problème de stockage. Aucune des valeurs privées
  fictives injectées ne figure dans les sorties ni dans les rapports de contrôle.
- **SC-004** — Deux passages locaux et un contrôle automatisé sur la même révision
  donnent les mêmes verdicts pour tous les cas, sans compte utilisateur externe.
  Un cas rendu volontairement défaillant est nommé et empêche un succès global.

## Hypothèses et limites

L’exploitant fournit un dossier local privé réservé au projet, hors dépôt, sources et
partage. Il en maîtrise les droits. Les essais hors ligne commencent une fois les outils
installés. Aucune cadence de livraison sur appareil n’est promise.
Les lots [002 à 005](../../docs/roadmap.md) portent la simulation, les relevés,
la musique, les retraits, la planification et le déploiement. Aucun diagnostic général
de l’installation ni service permanent dans ce lot.
