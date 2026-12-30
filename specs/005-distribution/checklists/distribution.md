# Revue des exigences de distribution

2026-12-30 · [Spécification 005](../spec.md) · Checklist Spec Kit destinée à la personne chargée de la revue avant réalisation. Une case cochée signifie que la formulation du besoin a été examinée et jugée suffisante. Elle ne prouve aucune exécution.

## Publication et exploitation

- [x] CHK001 La limite entre exemple public, configuration privée et preuve publiable est-elle explicite pour chaque support, y compris les diagnostics ? [Complétude, FR-001, FR-005]
- [x] CHK002 Les destinataires autorisés et les catégories de fichiers exclues du partage sont-ils définis sans ambiguïté ? [Clarté, FR-005]
- [x] CHK003 Les exigences distinguent-elles l’amorçage légitime d’un stockage disparu après installation ? [Sécurité, FR-004, US1]
- [x] CHK004 Le comportement attendu face à un fichier étranger avant et pendant le partage est-il suffisamment précisé ? [Cas limite, FR-004, FR-005]
- [x] CHK005 Les conditions d’arrêt, de mise à jour et de retour à une version sauvegardée sont-elles délimitées ? [Reprise, FR-001, FR-014]

## Cadence et simulation

- [x] CHK006 Le point de départ des échéances et le sort des échéances manquées sont-ils compréhensibles pour un cycle long ? [Clarté, FR-002, SC-001]
- [x] CHK007 Les erreurs entraînant une nouvelle tentative sont-elles distinguées des blocages exigeant une intervention ? [Précision, FR-002 à FR-004]
- [x] CHK008 L’exclusion mutuelle couvre-t-elle les commandes manuelles et la maintenance autant que la planification ? [Couverture, FR-002, FR-014]
- [x] CHK009 La définition d’une simulation pure couvre-t-elle l’état initial, les accords, les confirmations et la reprise en attente ? [Mesurabilité, FR-003, SC-002]

## Réception et mobilité

- [x] CHK010 La fin de réception est-elle distinguée de la publication et de l’échéance du prochain contrôle ? [Clarté, FR-002, FR-007]
- [x] CHK011 Les critères couvrent-ils explicitement la coupure du tunnel et la reprise sans réseau de secours public ? [Sécurité, FR-006]
- [x] CHK012 Les attentes écran éteint sont-elles distinguées d’une suspension imposée par le système mobile ? [Cas limite, FR-006, SC-003]
- [x] CHK013 La preuve de lecture locale précise-t-elle les deux plateformes et l’indisponibilité simultanée du serveur et du réseau ? [Mesurabilité, FR-007, SC-003]
- [x] CHK014 Le rétablissement local tient-il compte des autres écarts que l’utilisateur souhaite conserver ? [Protection, FR-008, SC-004]

## Retraits et restauration

- [x] CHK015 Les quatre preuves préalables et la personne responsable de l’activation sont-elles identifiables ? [Traçabilité, FR-009]
- [x] CHK016 Le passage de la veille au mode actif exclut-il clairement l’exécution d’anciennes propositions ? [Reprise, FR-009, US3]
- [x] CHK017 Les absences rapprochées, doublons, erreurs intermédiaires et présences indisponibles ont-ils un résultat explicite ? [Couverture, FR-010]
- [x] CHK018 Le dénominateur, les égalités aux seuils et la conservation de la référence sont-ils définis ? [Précision, FR-011]
- [x] CHK019 La portée et la durée de l’accord excluent-elles un changement de playlist, une liste modifiée et un rejeu ? [Sécurité, FR-011, FR-012]
- [x] CHK020 Les critères de reprise couvrent-ils une copie substituée, un retrait partiel et le retour du morceau ? [Protection, FR-010, FR-013]
- [x] CHK021 L’effet attendu sur les appareils déconnectés puis reconnectés est-il vérifiable indépendamment du contrôle serveur ? [Mesurabilité, FR-013, SC-005]
- [x] CHK022 La restauration précise-t-elle le périmètre sauvegardé, la preuve d’intégrité et les motifs interdisant la remise en service ? [Complétude, FR-014, SC-006]

## Justificatifs de la revue du 2026-12-30

| Points | Fondement de la validation documentaire |
| --- | --- |
| CHK001 à CHK004 | Le [contrat](../contracts/distribution.md) réserve les détails au terminal privé, distingue `init` du redémarrage et impose le contrôle de l’inventaire avant ouverture et en cours de cycle. Un écart suspend le partage avant réparation. |
| CHK005 | La [recette, partie 3](../quickstart.md) impose l’arrêt, la sauvegarde, la migration isolée et la comparaison après retour de version. Une identité physique incertaine bloque le retour à 004. |
| CHK006 à CHK009 | Le [contrat des commandes](../contracts/distribution.md) fixe les échéances, les reprises et le verrou commun. Les transitions 1, 3 et 4 du [modèle](../data-model.md) délimitent la simulation à froid et en reprise, sans consommation d’accord. |
| CHK010 à CHK014 | La [recette, partie 2](../quickstart.md) sépare publication, réception et écoute hors ligne. Elle distingue le transfert avant réveil de celui qui exige un réveil, vérifie la coupure du tunnel et protège les écarts locaux avant rétablissement. |
| CHK015 à CHK019 | Les [exigences FR-009 à FR-012](../spec.md) et les transitions 3 et 4 du modèle précisent les preuves à attester par l’exploitant, la remise à zéro, les seuils sur titres distincts et la consommation unique de l’accord. |
| CHK020 et CHK021 | Les transitions 5 et 6 du modèle distinguent les copies publiées, isolées ou substituées. La recette vérifie séparément le retrait sur le client connecté, le rattrapage après reconnexion et le réajout. |
| CHK022 | Les [contrôles de maintenance](../contracts/distribution.md) définissent les fichiers couverts, l’empreinte indépendante du manifeste et les écarts bloquants. Toute réouverture exige un contrôle préalable. |

Les essais sur appareils, la restauration effective et l’autorisation des retraits restent à établir séparément.
