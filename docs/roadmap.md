# Feuille de route V1

Les [besoins F01 à F10](specifications.md) guident la recette. Les mécanismes de
[l’architecture](architecture.md) restent des propositions lorsqu’ils ne sont pas
imposés. L’[audit](audit-v1.md) fournit les cas limites. La
[constitution](../.specify/memory/constitution.md) encadre chaque lot.

| Lot et apport | Relais vers le lot suivant et preuve attendue |
| --- | --- |
| [001-socle](../specs/001-socle/spec.md) · Python, configuration de l’intervalle (F01), journaux, SQLite, CI | Initialiser puis rouvrir hors ligne sans perte ni fuite. Fournir un état versionné sans figer les tables métier. |
| [002-synchronisation](../specs/002-synchronisation/spec.md) · F02, F03, F06, F07, F10 | Comparer des relevés fictifs par identifiant, distinguer occurrences et titres, conserver la référence et reprendre après interruption. Simuler deux fois le même plan motivé sans écriture. Tester absences, réajout, homonymes, fichier étranger et blocages de l’audit. Aucune suppression réelle pendant le prototype. |
| [003-sources](../specs/003-sources/spec.md) · F01, F02, F10 | Fournir à 002 un relevé complet ou un échec explicite. Compter avant dédoublonnage, couvrir 51 entrées, page manquante et accès expiré. Associer séparément des sources autorisées en lecture seule. Montrer attente motivée et reprise ciblée sans bloquer les autres titres. |
| [004-audio](../specs/004-audio/spec.md) · F02, F04, F05, F07 | Transformer les sources disponibles en M4A AAC vérifiés, préserver le flux compatible, normaliser les métadonnées et les noms Windows. Publier atomiquement, conserver la copie valide en cas d’erreur et éviter une seconde conversion. |
| [005-distribution](../specs/005-distribution/spec.md) · F01, F04, F06, F08, F09 | Documenter déploiement Debian, sauvegarde et restauration, Docker Compose, déclencheur unique sans chevauchement et intervalle de 001. Distribuer uniquement les fichiers publiés via Syncthing et WireGuard. Tester envoi serveur, réception clients, reconnexion, restauration locale, mobilité et écoute hors ligne. |

## Décisions validées pour 002

Le 2026-12-28, le propriétaire a retenu deux absences complètes espacées, le blocage
dès cinq pertes représentant au moins 20 % ou dès que plus de la moitié disparaît,
et une validation locale ciblée suivie d’une relecture pour le vide ou les pertes
massives. Aucun changement de playlist par dérogation. Voir les [règles de retrait](architecture.md#retraits).

## Décisions validées pour 003

Le 2026-12-29, le propriétaire a choisi une playlist non répertoriée avec clé API
et une table manuelle de correspondance vers les fichiers locaux autorisés en
lecture seule. Les originaux conservent leurs noms.

## Décisions validées pour 004

Le 2026-12-29, le propriétaire a retenu le volume d’origine, le titre local puis le titre nettoyé de la playlist puis un libellé neutre, et le remplacement explicite d’une copie valide. Une nouvelle source seule ne déclenche aucun écrasement.

## Périmètre public de 005

Fournir un exemple réutilisable et une recette sur données fictives. Conserver les paramètres d’exploitation, la topologie réelle et les preuves détaillées hors du dépôt public. Garder les secrets hors de tout dépôt. Le [guide de distribution](deployment.md) accompagne le code et l’exemple Compose. Le [bilan de recette](../specs/005-distribution/quickstart.md) distingue les contrôles automatisés des validations sur appareils.

## Décisions à faire valider

- **003** — Vérifier les droits et mesurer sur un échantillon réel combien de titres
  ont une correspondance exploitable. Une disparition sans identifiant reste ambiguë.
- **004** — Confirmer les lectures hors ligne et l’affichage des métadonnées sur les appareils Windows et Android du propriétaire.
- **005** — Valider la recette Windows et Android sur appareils, y compris écran éteint.
  Les 30 minutes par défaut concernent le contrôle serveur. La livraison mobile dépend
  de la reconnexion. Avant les retraits réels, appliquer les prérequis de la constitution
  et démontrer l’import autorisé. Une réplication propage aussi les erreurs.
