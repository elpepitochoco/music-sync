# Revue des exigences · Sélection et sources

**Objet** — juger la précision des protections et de la reprise avant réalisation.
**Création** — 29 décembre 2026 · [003 Sources](../spec.md) · `$speckit-checklist`

La personne chargée de la revue coche `[x]` uniquement après avoir jugé le critère satisfait dans les exigences. La coche atteste la qualité de la rédaction et ne prouve aucune réalisation.

## Sélection

- [x] CHK001 Les responsabilités relatives à la visibilité du lien et à l’accès en lecture sont-elles explicites ? [Clarté, Spec §FR-001]
- [x] CHK002 La recette distingue-t-elle une occurrence rejouée et une seconde occurrence légitime de la même vidéo ? [Cohérence, Spec §FR-002 et §FR-003]
- [x] CHK003 Les critères distinguent-ils le vide complet, la fin prématurée et le refus d’accès ? [Couverture, Spec §US1 et §SC-002]
- [x] CHK004 Le devenir des absences en cours et de la référence après échec est-il défini sans ambiguïté ? [Reprise, Spec §FR-004 et §US1]
- [x] CHK005 Les limites d’identification d’une vidéo indisponible sont-elles explicites ? [Cas limites, Spec §Cas limites]

## Table privée et originaux

- [x] CHK006 Les critères excluent-ils une association implicite entre homonymes ou après renommage ? [Précision, Spec §FR-005]
- [x] CHK007 Les règles distinguent-elles une erreur globale de table et un conflit limité à une vidéo ? [Complétude, Spec §FR-007 et contrat §Table privée]
- [x] CHK008 Le périmètre des cibles autorisées couvre-t-il les liens intermédiaires et les chemins sortants sur les deux plateformes ? [Sécurité, Spec §FR-006 et contrat §Table privée]
- [x] CHK009 La responsabilité de vérifier les droits et la distinction entre lisibilité et qualité audio sont-elles établies ? [Hypothèses, Spec §Hypothèses et limites]

## Reprise et confidentialité

- [x] CHK010 La recette précise-t-elle quelles copies sont déjà connues pour mesurer la reprise ciblée ? [Mesurabilité, Spec §US3 et §SC-003]
- [x] CHK011 L’absence de correspondance est-elle distinguée du retrait de la vidéo, y compris pour une copie existante ? [Cohérence, Spec §FR-007 et §FR-008]
- [x] CHK012 Le moyen de localiser une attente sans révéler d’identifiant est-il défini avec sa durée de validité ? [Clarté, Spec §FR-009 et modèle §US3]
- [x] CHK013 Les exigences de confidentialité couvrent-elles les sorties d’erreur et les données de diagnostic ? [Sécurité, Spec §FR-009 et §SC-005]
- [x] CHK014 Les effets interdits d’un contrôle et les limites du contrôle isolé sont-ils vérifiables ? [Périmètre, Spec §FR-010 et contrat §Passage au moteur et sortie]

## Notes

`$speckit-implement` lit ces marqueurs sans les modifier. Revue documentaire du 29 décembre 2026 sur la version `55e61ee`. Aucune réserve sur les 14 critères.

### Justification des décisions

- **CHK001 à CHK005** — Le propriétaire contrôle la visibilité. Le [modèle](../data-model.md) impose une identité unique par occurrence et autorise la répétition de la vidéo. Le [contrat](../contracts/sources.md) distingue zéro complet, interruption et refus initial. Un échec interrompt les absences sans déplacer la référence. Une disparition totale reste ambiguë.
- **CHK006 à CHK009** — Seule la correspondance explicite compte. Une table indéchiffrable bloque toutes les associations, tandis qu’une cible interdite identifiable ne bloque que sa vidéo. Le contrat couvre les parents, les liens et les points de réanalyse. Il suppose une arborescence stable. Le propriétaire vérifie les droits et 004 vérifiera le contenu audio.
- **CHK010 à CHK011** — Dans la [recette](../quickstart.md), les copies de `clip_A` et `clip_B` sont déclarées avant la reprise de `clip_C`. Retirer une ligne de la table ne retire pas la vidéo de la sélection.
- **CHK012 à CHK014** — Le rang de première occurrence vaut pour le contrôle courant. Les sorties se limitent aux valeurs prévues, même en erreur. La simulation ne modifie aucun état durable. La commande isolée démarre sans copies ni historique et ne peut donc pas démontrer seule une reprise entre cycles.
