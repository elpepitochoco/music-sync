# Revue des exigences · Audio et publication

**Objet** — examiner la précision des critères d’écoute, de classement et de protection des copies.
**Création** — 29 décembre 2026 · [004 Audio](../spec.md) · `$speckit-checklist`

La personne chargée de la revue coche `[x]` lorsqu’elle juge le critère satisfait par les exigences. La coche atteste la qualité de la rédaction. Elle ne prouve aucune réalisation.

## Sélection et fidélité

- [x] CHK001 La distinction entre sélection acceptée, attente de source et blocage de la sélection est-elle explicite ? [Clarté, Spec §FR-001 et contrat §Passage de 003 à 004]
- [x] CHK002 La définition du flux compatible et de la conversion admise permet-elle de trancher chaque cas du périmètre ? [Précision, Spec §FR-002 et contrat §Préparation et vérification]
- [x] CHK003 La preuve de conservation du flux distingue-t-elle données audio et conteneur après changement de métadonnées ? [Mesurabilité, Spec §SC-001 et recherche §Flux et validation]
- [x] CHK004 Le maintien du volume d’origine exclut-il clairement toute correction automatique du niveau ? [Cohérence, Spec §Décisions confirmées et §FR-002]
- [x] CHK005 Les conditions de validation couvrent-elles les sources sans audio, la durée, la lecture complète et les échecs isolés ? [Couverture, Spec §FR-002, §FR-003 et §Cas limites]

## Classement et confidentialité

- [x] CHK006 Les priorités du titre et la conduite à tenir après un nettoyage donnant une valeur vide sont-elles définies ? [Complétude, Spec §FR-004 et contrat §Métadonnées et noms]
- [x] CHK007 Les règles de nettoyage distinguent-elles les mentions promotionnelles et les indications de version à préserver ? [Précision, Spec §US2 et §SC-003]
- [x] CHK008 Le traitement des artistes, albums et pochettes inconnus évite-t-il toute attribution inventée ou bloquante ? [Clarté, Spec §FR-004]
- [x] CHK009 La stabilité et l’unicité des noms couvrent-elles les homonymes, caractères interdits et titres longs sous Windows ? [Compatibilité, Spec §FR-005 et contrat §Métadonnées et noms]
- [x] CHK010 Le périmètre des données publiables et des diagnostics autorisés protège-t-il aussi les identifiants réversibles et les erreurs des outils ? [Confidentialité, Spec §FR-005, §FR-009 et §SC-006]

## Protection et reprise

- [x] CHK011 Les exigences distinguent-elles une copie reconnue, une cible étrangère, un lien et un fichier modifié hors application ? [Sécurité, Spec §FR-006 et modèle §Transitions sous verrou]
- [x] CHK012 La portée et la péremption d’une demande de remplacement sont-elles assez précises pour exclure une autre vidéo ou une autre révision ? [Cohérence, Spec §FR-007 et §SC-004]
- [x] CHK013 Les critères définissent-ils la conservation attendue en cas d’espace insuffisant ou de panne avant publication ? [Protection, Spec §US3 et §SC-005]
- [x] CHK014 Le comportement après exposition mais avant confirmation du registre est-il défini, y compris si l’état est ambigu ? [Reprise, Spec §FR-008 et modèle §Transitions sous verrou]
- [x] CHK015 La recette distingue-t-elle une répétition sans changement, une source modifiée et un réajout sans copie ? [Idempotence, Spec §SC-004 et §SC-005]
- [x] CHK016 Les limites entre simulation, publication explicite et distribution ultérieure sont-elles vérifiables ? [Périmètre, Spec §FR-001 et §Hypothèses et limites]

## Recette sur appareils

- [x] CHK017 La preuve attendue sur Windows et Android précise-t-elle les fichiers, les conditions hors réseau et le nombre de lectures ? [Mesurabilité, Spec §SC-002 et guide §Recette privée sur appareils]
- [x] CHK018 Le statut de compatibilité reste-t-il distinct du résultat de la CI tant que les lecteurs réels ne sont pas vérifiés ? [Traçabilité, Spec §Hypothèses et limites et constitution VII]

## Notes

`$speckit-implement` lit ces marqueurs sans les modifier. Revue du 29 décembre 2026 sur `514caf5`. Aucun critère documentaire en réserve.

- **CHK001 à CHK005** — Le [contrat](../contracts/audio.md) distingue sélection bloquée et attente individuelle, fixe les formats et le profil de copie, interdit le gain automatique et exige durée, décodage complet et comparaison des paquets AAC.
- **CHK006 à CHK010** — Les champs passent du fichier à la playlist puis au libellé neutre pour le titre. Suffixes, versions, champs inconnus, alias local, longueur Windows et filtrage des valeurs privées ont des règles explicites.
- **CHK011 à CHK016** — Le [modèle](../data-model.md) distingue création et remplacement, impose identité physique et empreinte, et invalide chaque demande consommée. Les transitions avant et après exposition protègent la cible et distinguent rejeu et réajout. La simulation reste sans écriture.
- **CHK017 et CHK018** — Le [guide](../quickstart.md) demande quatre lectures réelles de deux fichiers sur deux appareils hors réseau. Ces preuves restent à obtenir séparément.
