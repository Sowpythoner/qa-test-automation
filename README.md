# QA Test Automation Suite

Suite de tests automatisés (17 cas de test) pour une API REST de gestion de
tâches, avec un plan de test documenté et un rapport HTML généré
automatiquement. Ce projet illustre une démarche de test structurée :
identification des scénarios → classification → automatisation → reporting.

## Ce que couvre la suite de tests

- **5 cas nominaux** (happy path) : création, lecture, mise à jour, suppression, filtrage
- **7 cas d'erreur** : champs manquants, ressources inexistantes, statuts invalides
- **5 cas limites** : body vide, titres très longs, chaînes composées uniquement d'espaces

Voir [`test_plan.md`](./test_plan.md) pour la matrice de test complète et le
modèle de rapport de bug utilisé.

## Stack

Python · Flask (API testée) · unittest (framework de test standard, aucune dépendance externe pour les tests eux-mêmes)

## Installation & exécution

```bash
pip install -r requirements.txt

# Lancer la suite de tests avec un résumé dans le terminal
python -m unittest tests.test_api -v

# Ou générer un rapport HTML (KPIs + détail par test)
python run_tests.py
```

Le rapport (`test_report.html`) affiche le nombre de tests exécutés, le taux
de réussite et le détail de chaque cas avec sa durée d'exécution — pratique
pour partager les résultats avec une équipe non technique.

## Architecture

```
app.py               -> API Flask testée (système sous test)
tests/test_api.py     -> 17 cas de test (nominaux, erreurs, limites)
run_tests.py          -> exécute la suite et génère le rapport HTML
test_plan.md          -> matrice de test + modèle de rapport de bug
```

## Pourquoi ce projet

Au-delà du développement, ce projet montre une compétence recherchée par
beaucoup d'équipes : la capacité à concevoir une stratégie de test
(pas seulement écrire des assertions au hasard), à couvrir les cas limites
qu'un développeur oublie souvent, et à produire un reporting exploitable.

## Pistes d'amélioration

- Ajouter des tests de charge (Locust) pour valider le comportement sous forte volumétrie
- Intégrer la suite dans une pipeline CI (GitHub Actions) avec exécution à chaque pull request
- Ajouter des tests end-to-end avec Playwright si une interface web est ajoutée
