# État et transitions · 005

Conserver `audio.sqlite3` et le verrou `sources.lock`. Réutiliser les contrôles d’intégrité, le format des enregistrements et les transactions de 004. Les noms ci-dessous décrivent les données utiles, sans imposer une table par objet.

| Objet | Champs et invariants |
| --- | --- |
| `Schedule` en mémoire | `interval` entier positif de 001 en secondes, `due` échéance monotone, `failures` entier initialement nul, remis à zéro après succès. Aucun rattrapage persistant. |
| `Policy` privée | `enabled` booléen initialement faux, lié à la bibliothèque et à la playlist du registre. Seule une activation locale attestée le rend vrai. Désactivation et restauration le remettent à faux. |
| `Tracking` de 002 | `reference` ensemble des identifiants distincts acceptés, `absences` instant initial et confirmation par identifiant, `challenge` accord sollicité ou nul, `proposed` historique sans pouvoir d’exécution. Conserver `playlist_id` et `counts`. |
| `Approval` de 002 | `playlist_id` et `cycle_id` non vides, `losses` ensemble exact non vide. Le cycle identifie une seule suspension. Aucune valeur libre fournie par le client distant. |
| `Removal` privée | `video_id` clé connue unique, `cycle_id` du cycle autorisé, `alias` et `revision` positive de la copie, `file_id` et `digest` de 004. Nom issu uniquement de `Copy.filename`. Destination privée dérivée de l’alias, jamais écrasée. |
| `Manifest` privé | `version` de format connue, `entries` liste exhaustive sans doublon de chemins relatifs sûrs, tailles non négatives et empreintes SHA-256. Conserver avec une sauvegarde protégée indépendante, hors du partage. |

Les associations et l’état de réception restent dans Syncthing. Aucune table applicative d’appareils. Les preuves humaines restent hors du dépôt.

## Transitions

1. **Lecture seule** — registre absent et dossiers vides, construire un état initial en mémoire. Sinon vérifier la base sans récupération ni création. Refuser toute opération inachevée.
2. **Migration** — sur premier cycle normal, reconnaître le format 004 vérifié, migrer en transaction vers la version suivante avec retraits désactivés. Conserver copies, alias, révisions et référence. Refuser les versions inconnues. Le retour à 004 se fait depuis la sauvegarde préalable.
3. **Veille** — calculer les propositions sans retirer les copies perdues de la référence surveillée. Sur activation ou désactivation, réunir référence et copies gérées, vider absences, propositions et accords. Refuser l’activation sans playlist liée ou en reprise indécise.
4. **Décision** — sous verrou, évaluer une lecture fraîche selon 002. Un échec invalide série et accord. Enregistrer toute suspension et sa référence inchangée. Un accord est consommé par la prochaine tentative de relecture dédiée, même en cas d’échec. Après interruption de cette tentative, redemander une validation. Une simple consultation ou simulation ne consomme rien.
5. **Application** — pour `ok` ou `approved` en mode actif, inscrire ensemble suivi et intentions exactes pour les seules décisions `propose_removal`. Vérifier la copie juste avant déplacement et après isolation hors partage. Si elle concorde, effacer la cible isolée puis solder intention et enregistrement de copie en transaction. Une présence ultérieure permet une nouvelle publication.
6. **Interruption** — avant déplacement, conserver la copie et réintroduire sa clé dans la référence pour une nouvelle confirmation. Après déplacement, si seule la copie isolée concorde, la conserver jusqu’à une nouvelle lecture valide. Sur retour du titre ou désactivation, la remettre sans écraser. Sur absence, refaire les confirmations et éventuel accord avant effacement. Si les deux chemins sont absents après effacement, solder sans autre suppression et relire pour réimport. En cas de substitution, double présence ou doute, bloquer et préserver les fichiers. Traiter chaque intention indépendamment.
7. **Restauration** — vérifier la sauvegarde à l’arrêt avant copie, puis les fichiers restaurés avant toute réécriture. Contrôler le registre et toutes les correspondances. Actualiser les identités physiques ensemble, conserver noms, révisions et empreintes. Repartir en veille.
