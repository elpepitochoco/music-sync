---
name: grill-me
description: "Sur demande explicite de l’utilisateur, challenger un besoin, une architecture ou un plan et faire trancher les décisions ouvertes par séries de questions."
license: MIT
---

# Grill Me pour Codex

Adaptation autonome de [grill-me](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) et [grilling](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling). Voir les [licences](../THIRD_PARTY.md).

1. Lis les documents et le code liés au sujet. Pour la V1 de music-sync, commence par `docs/specifications.md` et `docs/architecture.md`. Sépare les choix validés, les propositions et les inconnues.
2. Organise les décisions selon leurs dépendances. Vérifie toi-même les faits accessibles dans le dépôt, les tests et la documentation officielle. Indique les incertitudes restantes.
3. Pose ensemble les questions indépendantes que l’utilisateur peut trancher maintenant. Numérote-les et donne pour chacune ta recommandation, sa conséquence concrète et le principal compromis. Formule chaque proposition pour qu’un simple « oui » suffise à la valider.
4. Attends les réponses avant d’aborder les questions qui en dépendent. Ne rouvre un choix validé que si un fait nouveau le remet en cause.
5. Termine par une synthèse des décisions et des critères de recette concernés. Fais confirmer les choix avant de modifier le dépôt. Si la demande porte uniquement sur un audit, restitue les constats sans implémenter.
