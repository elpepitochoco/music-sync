# Recette prévue après implémentation

Depuis la racine avec Python 3.11.16. Utiliser uniquement des données fictives, sans clé, réseau ni initialisation de l’état. Les modules de test de 003 restent à créer.

```text
python -B -m unittest discover -s tests -p test_playlist.py
python -B -m unittest discover -s tests -p test_mapping.py
python -B -m unittest discover -s tests -p test_sources.py
python -B tests/run.py
```

1. **Lecture** — le faux transport sert 50 puis 1 occurrences, dont une répétition de vidéo. Attendre 51 occurrences, 50 vidéos. Couper la seconde réponse puis rejouer une page. Attendre respectivement `partial` et `inconsistent`. Un zéro complet déclenche la protection du vide.
2. **Association** — le test crée dans un dossier temporaire les deux fichiers de [l’exemple](contracts/sources.md) et sélectionne aussi `clip_C`. Attendre deux sources et `unmapped` au rang 3. Une cible sortante doit rester fermée.
3. **Reprise** — déclarer les deux copies et ajouter une ligne pour le troisième fichier absent. Attendre `missing` puis un seul `add` après dépôt. Répéter à entrées égales et comparer bilans, état durable et originaux. Injecter une erreur contenant les valeurs témoins et vérifier leur absence des sorties.
4. **Régression** — sur Debian et Windows, attendre zéro échec et zéro test ignoré dans la suite complète.

Après vérification des droits par le propriétaire, recette facultative hors CI sur échantillon autorisé. Préparer les variables du contrat en privé, restreindre la clé et monter les sources en lecture seule. Lancer `python -B -m music_sync.sources`. Comparer les totaux et positions à la sélection du moment, mesurer les associations utilisables et noter uniquement les décomptes. Aucun secret ou fichier réel dans une contribution. La recette ne démontre ni conversion ni distribution.
