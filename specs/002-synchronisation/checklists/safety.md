# Revue des exigences de simulation et de retrait · 002

**Objet** — Examiner la précision des protections et de la reprise avant réalisation.
**Création** — 2026-12-28 · [Spécification](../spec.md)

Liste créée avec `$speckit-checklist` pour la revue documentaire. Le relecteur
décide des coches. Une coche atteste que l’exigence est suffisamment définie,
sans valider son implémentation.

## Identité et sélection

- [ ] CHK001 La distinction entre occurrence, titre et playlist suffit-elle à traiter doublons, homonymes, renommage et indisponibilité ? [Clarté, Spec §FR-001]
- [ ] CHK002 La reprise d’un titre en attente et le réajout après retrait ont-ils chacun une issue avec ou sans source ? [Complétude, Spec §FR-002, §US2]
- [ ] CHK003 Les critères distinguent-ils une première lecture vide, un vidage et une réponse incomplète ? [Cas limites, Spec §FR-004, §Cas limites]

## Confirmation et seuils

- [ ] CHK004 Les effets d’une lecture rapprochée, d’une erreur et du retour d’une occurrence sont-ils mesurables ? [Mesure, Spec §FR-005, §SC-003]
- [ ] CHK005 La référence servant au calcul des pertes reste-t-elle définie en présence d’ajouts simultanés et de blocages répétés ? [Cohérence, Spec §FR-006]
- [ ] CHK006 Les limites de cinq titres, de 20 % inclus et de 50 % strictement dépassés sont-elles illustrées des deux côtés ? [Mesure, Spec §SC-004]
- [ ] CHK007 Les conditions de reprise après changement de playlist excluent-elles une dérogation implicite ? [Couverture, Spec §FR-007, §US3]

## Accord local et données protégées

- [ ] CHK008 Les informations nécessaires avant l’accord incluent-elles les pertes exactes, leur effectif et le motif ? [Complétude, Spec §FR-007]
- [ ] CHK009 La portée, la durée de validité et les motifs d’annulation de l’accord sont-ils suffisamment précis, y compris si la relecture est trop proche ? [Hypothèse, Spec §FR-005, §FR-007, Plan §Contexte technique]
- [ ] CHK010 La protection des originaux, liens et fichiers étrangers reste-t-elle explicite après un accord valide ? [Cohérence, Spec §FR-008, §US3]

## Simulation et reprise

- [ ] CHK011 Les effets autorisés en suivi fictif sont-ils clairement séparés de la simulation sans écriture ? [Périmètre, Spec §FR-003, §FR-009]
- [ ] CHK012 Les exigences de reprise couvrent-elles les interruptions avant et après validation, la concurrence et le rejeu ? [Couverture, Spec §US4, §SC-005]
- [ ] CHK013 Les preuves de répétabilité et de confidentialité couvrent-elles bilans, diagnostics et rapports automatisés ? [Mesure, Spec §SC-001, §SC-005]
- [ ] CHK014 La frontière entre inventaire fictif et vérification physique future est-elle explicite pour les sources et les copies ? [Dépendances, Spec §Hypothèses et limites, §FR-008]

## Notes

`$speckit-implement` consulte les marqueurs sans les modifier.
Consigner les désaccords et les décisions de revue avec les références concernées.
