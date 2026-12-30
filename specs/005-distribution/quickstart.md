# Recette de distribution · 005

Les commandes sont décrites dans le [guide de déploiement](../../docs/deployment.md). Employer exclusivement des données fictives et des sons de test autorisés. Garder les preuves détaillées privées. Publier uniquement des bilans anonymisés.

## 1. Contrôles hors ligne

1. Sur Windows et Debian, lancer `python -B tests/run.py` avec les prérequis de 004. Les doubles de transport et d’horloge ne nécessitent ni compte ni accès réseau. Simuler 51 entrées, un doublon, deux homonymes, une source absente puis disponible.
2. Sur Debian, préparer dans un espace jetable hors dépôt les chemins privés de [l’interface](contracts/distribution.md), un verrou de un octet, deux répertoires vides de même montage et des valeurs témoins. Avec des images locales, définir `PRIVATE_ROOT` sur une racine fictive et vérifier `docker compose -f compose.example.yaml --profile share config --quiet`. Ne jamais publier le rendu. Tester chemin absent, droits insuffisants, volumes séparés et fichier étranger. Attendre un refus sûr.
3. Avec le transport fictif des tests, comparer deux `preview --initial` à froid puis deux `preview` à chaud après `init`, inventaires et état avant et après. Simuler un journal en attente. Attendre un refus sans récupération. Exécuter `once` puis `run` avec horloge contrôlée. Tester 1 800 et 120 secondes, un cycle long, un départ concurrent et trois erreurs à délais 30, 60 et 120 secondes. Vérifier la reprise après arrêt et l’absence de témoins privés dans les sorties. **SC-001 et SC-002**.

## 2. Installation et réception sur matériel

1. Sur un environnement de recette privé, fournir les accès autorisés hors Git. Sur une installation neuve déclarée, exécuter `preview --initial` puis `init`. Sur état existant, utiliser `preview` seul. Exécuter ensuite `once` sans Syncthing. Vérifier un import autorisé, l’inventaire et les droits. Seulement à la première installation, créer ensuite le marqueur vide dans le dossier publié. Pour une installation déjà partagée, refuser de recréer un marqueur disparu. Exécuter `check-share` avant de démarrer la réplication, puis lancer `run`. Garder les retraits désactivés.
2. Préparer Syncthing hors ligne selon le contrat. Vérifier la liste de fichiers et les droits depuis chaque service. Associer uniquement les appareils de test. Vérifier qu’aucun transfert n’a lieu tunnel coupé, puis activer le tunnel. Contrôler que ni les témoins privés ni les fichiers temporaires ne sont transmis.
3. Éteindre le PC, publier un morceau, basculer le téléphone entre Wi-Fi et réseau mobile dans les deux sens. Répéter écran éteint. Relever séparément la réception avant réveil et après réveil. Si seul le réveil débloque la réception, le cas écran éteint reste non validé. Reconnecter le PC. Vérifier la fin de réception, comparer les empreintes et écouter sur chaque appareil sans réseau, serveur arrêté. Relever également les métadonnées attendues en 004. Documenter séparément tout blocage en arrière-plan. **SC-003**.
4. Supprimer la copie PC et ajouter un témoin local. Vérifier les deux autres exemplaires. Examiner tous les écarts, sauvegarder le témoin hors partage, puis utiliser le rétablissement des modifications locales sur le PC. Comparer les empreintes. **SC-004**.

## 3. Sauvegarde et retraits sur jeu sacrifiable

1. Arrêter les deux services et interdire les écritures concurrentes. Vérifier l’absence de reprise en attente. Créer le manifeste avec `snapshot` et conserver son empreinte séparément puis copier à froid la base et les M4A selon le contrat. Sauvegarder à part la configuration nécessaire sur support indépendant protégé. Conserver séparément originaux et secrets selon leur politique de sauvegarde. Restaurer dans un emplacement isolé sans partage. Une altération témoin doit bloquer `restore --confirm-isolated`. Recommencer depuis la sauvegarde intacte, comparer chaque entrée avant rattachement, vérifier les nouvelles identités puis simuler. Sur la copie restaurée validée, recréer le marqueur vide et répéter `check-share` avant toute réouverture. Ne réactiver la distribution qu’après revue locale. **SC-006**.
2. Sur un jeu fictif de 25 titres, vérifier en veille que deux absences ne retirent rien. Documenter import autorisé, simulation, tests de protection et restauration. Sans les quatre preuves, s’arrêter ici. Sur accord humain et jeu jetable uniquement, activer selon le contrat. Vérifier que la première absence après activation ne suffit pas.
3. Vérifier une occurrence restante, un identifiant indisponible, une erreur intermédiaire, une lecture rapprochée, un changement de playlist, le vide et les seuils de la spécification. Tester refus, confirmation périmée puis accord valable sur cinq pertes sur vingt-cinq. Tester aussi le retrait ordinaire, téléphone connecté et PC hors ligne. À la reconnexion, vérifier les retraits puis le réajout sans doublon. Injecter une coupure avant et après déplacement, puis une substitution. Contrôler sur deux reprises que la copie isolée ne réapparaît pas sans retour du titre et qu’aucun second retrait visible ne se produit. Contrôler que les originaux sont intacts et qu’aucun fichier étranger n’est effacé. **SC-005**.
4. Désactiver les retraits, arrêter et répéter la restauration sur le jeu interrompu depuis la sauvegarde cohérente. Sur un second jeu, arrêter les services, sauvegarder et vérifier l’état avant mise à jour. Charger les versions prévues, migrer en isolation, simuler et comparer l’inventaire. Restaurer ensuite ancienne image, état et fichiers correspondants en isolation selon la procédure de cette version. Refaire le contrôle d’intégrité et vérifier les retraits inactifs avant remise en service. Pour 004, conserver les emplacements et identités d’origine via un instantané du volume, sinon maintenir le retour bloqué. Garder la synchronisation coupée en cas d’écart.

Consigner pour chaque critère la date, les versions testées, le nombre de cas et le résultat obtenu ou le motif de blocage. Une simulation réussie ne valide pas les appareils.



## Bilan local du 2026-12-30

| Périmètre | Résultat et limites |
| --- | --- |
| Suite Windows | Python 3.11.16, SQLite 3.53.1, 136 tests réussis via `python -B tests/run.py`. |
| Suite Debian Bookworm isolée | Python 3.11.16, SQLite 3.40.1, paquet FFmpeg 7:5.1.9-0+deb12u1. 144 tests réussis avec la même commande, réseau coupé, dont un cycle avec signal synthétique et vérification des droits POSIX. |
| Distribution | Image du producteur construite. Configuration Compose 5.1.4 validée avec une racine fictive. Initialisation de Syncthing 2.2.0 vérifiée en mémoire sans réseau. Après construction de l’image, `python -B tests/compose_probe.py` vérifie hors réseau la contention et l’arrêt conjoint sur fichier étranger avec un conteneur témoin. Aucun appairage réel. |
| SC-001 et SC-002 | Échéances et délais simulés, exclusions mutuelles, refus de démarrage, inventaire et simulation sans mutation vérifiés. La confidentialité du transfert effectif reste à vérifier avec les appareils. |
| SC-003 et SC-004 | T019 et son suivi T037 restent ouverts. Aucune conclusion sur la lecture hors réseau, la réception mobile écran éteint ou le rétablissement des écarts sur appareils. |
| SC-005 et SC-006 | Retraits et reprise sur fichiers jetables, sauvegarde et rattachement après changement d’identité, refus des altérations et interruptions vérifiés localement. T029 et son suivi T038 restent ouverts pour la propagation et la récupération avec le propriétaire. Le retour de version sur une installation réelle et la restauration depuis un support indépendant restent à démontrer. |

Les exécutions locales ne constituent ni un résultat de CI distante ni une autorisation d’activer des retraits. Aucun fichier personnel, accès distant ou équipement réel n’est nécessaire aux essais automatisés.
