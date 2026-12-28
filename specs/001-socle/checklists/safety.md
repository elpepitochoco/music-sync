# Revue des exigences de protection et de reprise · 001

Revue de PR du [socle](../spec.md) · Créée le 2026-12-28 avec `$speckit-checklist`.
Le relecteur décide seul de cocher chaque critère. Une coche atteste la qualité
de l’exigence, sans attester la réalisation.

## Complétude et clarté

- [x] CHK001 La limite entre simple vérification et préparation est-elle explicite ? [Clarté, Spec §FR-001, §FR-004]
- [x] CHK002 La distinction entre durée omise, vide et invalide est-elle mesurable ? [Complétude, Spec §SC-001]
- [x] CHK003 La responsabilité de l’isolation du dossier est-elle attribuée ? [Hypothèse, Spec §Hypothèses et limites]

## Cohérence et cas limites

- [x] CHK004 La conservation des données est-elle définie aussi pour un état vide ou étranger ? [Couverture, Spec §FR-005]
- [x] CHK005 Les exigences distinguent-elles interruption avant et après publication ? [Reprise, Spec §US2]
- [x] CHK006 Le résultat admis en cas de concurrence exclut-il deux publications ? [Cohérence, Spec §SC-002]
- [x] CHK007 Les erreurs d’accès et le manque d’espace ont-ils une issue explicite ? [Exception, Spec §Cas limites]

## Confidentialité et preuve

- [x] CHK008 Le périmètre des informations exclues comprend-il les erreurs et rapports automatisés ? [Confidentialité, Spec §SC-003]
- [x] CHK009 La preuve de répétabilité précise-t-elle le nombre de passages et les verdicts à comparer ? [Mesure, Spec §SC-004]
- [x] CHK010 La limite entre contrôles du socle et recette des appareils est-elle nette ? [Périmètre, Spec §Hypothèses et limites]

## Notes

`$speckit-implement` lit les marqueurs sans les modifier. Consigner dans la PR
tout désaccord avec la référence indiquée.
