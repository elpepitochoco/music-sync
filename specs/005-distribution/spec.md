# 005 · Distribuer la bibliothèque et la retrouver hors ligne

**Branche** `005-distribution` · **Création** 2026-12-30 · **Statut** Brouillon

Demande issue de la [feuille de route](../../docs/roadmap.md) et des [besoins V1](../../docs/specifications.md). Une personne doit pouvoir installer le projet à partir du dépôt public, puis exploiter sa bibliothèque sans divulguer sa configuration. La sélection reste celle de 003 et les originaux restent en lecture seule.

## Parcours et recette

### US1 · Mettre le serveur en service (P1)

Le propriétaire veut des contrôles réguliers sans intervention. C’est le premier incrément utile même sans appareil associé. Recette indépendante avec une sélection fictive, une source autorisée et une horloge contrôlée.

1. Étant donné une installation neuve, quand le propriétaire prévisualise un cycle, il voit les ajouts, attentes et retraits motivés sans modification persistante. Au premier démarrage normal, un contrôle publie le morceau disponible.
2. Si un contrôle dure deux intervalles, aucune seconde exécution ne démarre en parallèle et aucune rafale ne suit. Une panne de lecture déclenche une nouvelle tentative différée. Au retour du service, une seule copie demeure.
3. Si un emplacement indispensable manque au redémarrage, le service signale l’erreur et conserve la bibliothèque. Une configuration corrigée permet de reprendre.

### US2 · Emporter les morceaux (P1)

La valeur pour l’auditeur est la lecture locale, même serveur éteint. Recette indépendante avec une bibliothèque fictive déjà publiée et deux appareils associés.

1. Le PC déconnecté manque un ajout. Dès son retour et la fin du transfert, il lit le même fichier que le téléphone. Les deux appareils le lisent ensuite sans réseau.
2. Pendant un transfert, le téléphone passe du Wi-Fi aux données mobiles puis revient en Wi-Fi. Après rétablissement du tunnel et reprise du client, il termine sans nouvel appairage. Répéter écran éteint.
3. Une suppression locale sur le PC reste locale. Après examen des écarts et mise à l’abri de ses propres modifications, l’utilisateur rétablit sa copie sans toucher au téléphone ni au serveur.

### US3 · Retirer et récupérer en sécurité (P2)

Une erreur se propage à chaque appareil. Cette étape exige donc une preuve de récupération. Recette indépendante sur des copies jetables, avec une sauvegarde séparée et des relevés contrôlés.

1. Avant activation, deux absences confirmées expliquent le retrait prévu sans effacer le fichier. Après activation, une nouvelle série valide déclenche automatiquement le retrait ordinaire. Le téléphone connecté l’applique puis le PC à sa reconnexion. Un réajout avec source disponible produit une seule copie.
2. Si cinq titres sur vingt-cinq disparaissent, le propriétaire voit le blocage. Un accord sur ces cinq titres ne vaut plus si la liste change. Un accord exact suivi d’une relecture concordante peut lever ce seul blocage.
3. Après une interruption au milieu d’un retrait, la reprise préserve tout fichier de remplacement. Une restauration isolée permet de retrouver les morceaux sauvegardés sans diffuser un état intermédiaire.

### Cas limites

- Une occurrence sur deux disparaît, ou une vidéo indisponible garde son identifiant. Le fichier reste présent.
- Une réponse incomplète entre deux absences interrompt la série. Une disparition totale sans identifiant peut rester indiscernable d’un retrait voulu.
- Une perte de 2 sur 4 seule ne franchit aucun seuil. Une perte de 3 sur 4 déclenche le blocage.
- Un fichier inconnu dans le dossier publié risque d’être diffusé. Isoler le partage jusqu’à résolution, sans supprimer cet intrus. Un disque plein ne doit pas produire de copie partielle publiée.
- Un téléphone dont le système suspend le client reste en retard. Documenter le diagnostic, les autorisations nécessaires et la reprise.

## Exigences fonctionnelles

- **FR-001** Fournir un parcours public reproductible d’installation sur Debian, de contrôle, d’arrêt, de mise à jour et de retour à la version sauvegardée. Utiliser uniquement des valeurs fictives, sans description d’une installation personnelle.
- **FR-002** Contrôler au démarrage puis à intervalle configurable de 30 minutes par défaut. Exclure les cycles simultanés, y compris manuels, sauter les échéances manquées et plafonner les délais croissants après erreur à l’intervalle choisi.
- **FR-003** Offrir une simulation sans écriture métier, y compris à froid. Expliquer par motif et décompte les actions, attentes, refus et reprises. Garder les détails nécessaires à une décision individuelle dans la consultation locale privée.
- **FR-004** Préserver originaux, copies valides et état à la reprise. Refuser toute destination absente, ambiguë ou non sûre. Réserver la création du registre à une initialisation explicite sur des emplacements vérifiés et vides. Si un registre attendu manque, arrêter le cycle sans recréation. Ne jamais interpréter une panne de stockage comme une sélection vide.
- **FR-005** Réserver la distribution aux appareils associés et aux morceaux publiés. Avant ouverture du partage, vérifier la totalité de l’inventaire. Pendant la distribution, réserver l’écriture à l’application et ne rendre visibles que des publications validées ou des retraits déjà autorisés. Suspendre les échanges en cas d’écart avant toute réparation. Exclure originaux, travaux en cours, correspondances, état, sauvegardes et données d’accès. Exclure secrets, identifiants réels et chemins privés du dépôt, des exemples, des journaux applicatifs et des preuves publiques.
- **FR-006** Distribuer avec Syncthing du serveur vers Windows et Android via WireGuard uniquement. Sans tunnel, suspendre les échanges. Reprendre après reconnexion ou changement Wi-Fi et 4G/5G sans nouvel appairage. Décrire le fonctionnement en arrière-plan.
- **FR-007** Permettre l’écoute locale des M4A complets sur les deux plateformes sans réseau ni serveur. Distinguer une publication sur le serveur de la réception effective.
- **FR-008** Isoler les changements d’un client. Décrire comment examiner tous les écarts, préserver les fichiers personnels et rétablir les copies du serveur sur ce seul client.
- **FR-009** Subordonner la mise en service des retraits à un import autorisé démontré, une simulation, des protections testées et une restauration vérifiée depuis une sauvegarde indépendante. Exiger une activation locale explicite. Avant celle-ci, conserver les copies et ne pas accumuler d’ordres exécutables.
- **FR-010** En régime actif, retirer automatiquement la seule copie gérée inchangée après deux lectures complètes consécutives sans la dernière occurrence, espacées d’au moins un intervalle. Toute présence annule l’attente. Une lecture métier en erreur ou interrompue interrompt la série. La simulation reste sans effet. Refuser tout lien, fichier étranger ou identité incertaine.
- **FR-011** Conserver la référence et bloquer les retraits sur erreur, changement de playlist, vide ou perte massive selon [002](../002-synchronisation/spec.md). Compter les titres distincts de la référence acceptée. Bloquer dès cinq pertes représentant au moins 20 % ou strictement plus de 50 % quel que soit le nombre.
- **FR-012** Pour vide ou masse seulement, montrer localement les pertes exactes et exiger l’accord sur la playlist, la liste et le cycle suspendu. Exiger ensuite une nouvelle lecture complète concordante et les absences confirmées. Un accord périmé ou rejoué est sans effet.
- **FR-013** Propager le retrait confirmé aux clients connectés puis aux autres à leur retour. Reprendre sans double effet après interruption et permettre le réimport après réajout si la source est disponible.
- **FR-014** Documenter la sauvegarde indépendante, la restauration hors partage, la vérification d’intégrité et la reprise contrôlée. Tout doute maintient la distribution suspendue et les retraits désactivés.

### Entités principales

- **Cycle** — sélection observée, date, motif et bilan des décisions.
- **Copie publiée** — morceau associé à une identité vérifiable, distinct de sa source et des copies locales.
- **Appareil associé** — destinataire avec son état de réception et ses écarts locaux.
- **Décision de retrait** — absences, référence, éventuel accord exceptionnel et résultat d’application.
- **Sauvegarde** — ensemble cohérent daté, isolé de la réplication, dont on peut contrôler la restauration.

## Critères de réussite

- **SC-001** Sur trois échéances normales à 30 minutes puis à un intervalle personnalisé, chaque échéance libre lance un seul contrôle. Sur un cycle long et trois échecs successifs, aucun chevauchement ni délai de reprise supérieur à l’intervalle.
- **SC-002** Deux simulations identiques donnent le même bilan et zéro changement persistant. Sur une installation fictive, zéro valeur confidentielle témoin dans les sorties publiques et zéro fichier privé transféré.
- **SC-003** Un morceau publié est identique sur les deux appareils après réception et lisible sur chacun serveur éteint et réseau coupé. Les transitions Wi-Fi, mobile et retour, y compris écran éteint, aboutissent sans réassociation.
- **SC-004** Après suppression puis restauration sur le PC, le morceau est à nouveau identique et les deux autres exemplaires sont restés intacts pendant toute la manipulation.
- **SC-005** Aucun retrait prématuré, hors périmètre ou bloqué dans les cas de recette. Pour un retrait ordinaire puis un retrait exceptionnel autorisé, chaque copie visée disparaît une fois, y compris après reconnexion. Un réajout produit exactement une copie par appareil.
- **SC-006** Après interruption et restauration isolée, 100 % des fichiers sauvegardés concordent avec leur inventaire. Une divergence délibérée empêche la remise en distribution. Une mise à jour suivie d’un retour à la version sauvegardée restitue le même inventaire, retraits désactivés.

## Hypothèses et limites

Le propriétaire dispose des droits, du stockage nécessaire à une copie complète sur chaque appareil et d’un accès privé opérationnel. Les 30 minutes concernent le contrôle serveur. Aucun délai de livraison mobile n’est garanti. La recette sur appareils et l’autorisation des retraits relèvent du propriétaire. La préparation du lot ne vaut ni validation ni activation.

Sont exclus la publication de configurations réelles, la gestion d’une infrastructure personnelle, la création d’un lecteur ou d’un service de diffusion en continu et le téléchargement de musique depuis la playlist.
