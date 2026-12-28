# Constitution de music-sync

## Principes fondamentaux

### I. Simplicité et maintenance

Chaque composant doit servir un scénario identifié. Préférer l’existant puis la bibliothèque
standard. Toute dépendance ou tout service ajouté exige dans le plan un besoin concret,
une alternative examinée et une justification du coût de maintenance.

### II. Développement indépendant

Concevoir à partir des besoins de music-sync et de scénarios fictifs originaux.
Le comparatif de l’audit est exclusivement fonctionnel. Interdiction de dériver le projet
de ytmsync, d’en dépendre ou de reprendre son code, ses tests ou son schéma.

### III. Protection des données

Préserver les originaux, les fichiers étrangers et la dernière copie valide en cas d’échec.
Seul le moteur peut décider un retrait confirmé, limité à un chemin enregistré dans
la bibliothèque gérée, sans lien ni sortie du dossier. Un relevé douteux, incomplet,
vide inattendu ou un retrait massif bloque les suppressions et conserve la référence.
Documenter le motif et la reprise. Avant toute suppression réelle, exiger une simulation,
des protections validées et une sauvegarde indépendante dont la restauration a été vérifiée.

### IV. Secrets et vie privée

Garder configuration personnelle, identifiants réels, secrets, état et journaux hors du
dépôt et du partage. Ne publier aucune donnée personnelle. Seuls les fichiers musicaux
validés sont distribués aux appareils autorisés. Limiter les droits au besoin.
Limiter les diagnostics à des informations prédéfinies, sans URL, chemin privé, jeton
ni exception brute, y compris en échec. Utiliser uniquement des sources audio autorisées.

### V. Idempotence et reprise

À entrées et état identiques, répéter une opération doit produire le même résultat utile
sans doublon, reconversion ni effet destructeur supplémentaire. Empêcher les cycles
concurrents. Une interruption doit permettre une reprise sans double action.
La simulation doit expliquer ses décisions sans modifier fichiers ni état persistant.

### VI. Preuves reproductibles

Chaque changement de comportement exige des tests automatisés couvrant réussite,
échec et, pour une écriture, répétition et interruption. Documenter les versions et les
commandes reproductibles en local et en intégration continue. Isoler les tests avec des
données fictives, sans compte, secret réel ni service distant. Distinguer la recette réelle.

### VII. Compatibilité de bout en bout

Le serveur Debian prépare la bibliothèque. Windows et Android doivent pouvoir la lire
localement hors réseau et rattraper les changements à la reconnexion. Vérifier noms,
formats et usages sur les cibles concernées avant de déclarer la compatibilité.
Une réussite en intégration continue ne vaut pas recette sur appareil.

## Périmètre et conventions

Une playlist définit la sélection. Son accès ne fournit aucun droit ni fichier audio.
Séparer sélection, acquisition autorisée, publication et distribution afin qu’une panne
ne devienne pas un retrait. Rédiger en français, nommer code et identifiants en anglais.

## Revue des changements

Pour chaque spécification, relier besoins, scénarios, critères et tâches. Contrôler les
sept principes avant et après conception. Chaque PR indique périmètre, preuves,
limites et décisions humaines restantes. Consigner tout écart et le résoudre avant
fusion. Une hypothèse du plan reste révisable et ne fixe aucune règle métier.

## Gouvernance

La constitution prévaut en cas de conflit. Toute modification exige une PR motivée
avec impacts, transition et approbation explicite du responsable du projet. Mettre à jour
les documents concernés et la date. Incrémenter la version majeure pour un retrait
ou changement incompatible, mineure pour un ajout compatible, corrective pour une
clarification sans changement de sens.

**Version** 1.0.0 | **Ratification initiale** 2026-12-28 | **Dernière modification** 2026-12-28
