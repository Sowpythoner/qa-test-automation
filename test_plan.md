# Plan de test — Task API

Ce document illustre la démarche QA suivie avant l'automatisation : identifier
les scénarios à couvrir, les classer par type, puis les traduire en tests
automatisés (voir `tests/test_api.py`).

## Périmètre

API REST de gestion de tâches (`app.py`) : création, lecture, mise à jour,
suppression et filtrage des tâches.

## Matrice de cas de test

| ID     | Scénario                                             | Type      | Résultat attendu           |
|--------|-------------------------------------------------------|-----------|------------------------------|
| TC-01  | Vérifier que l'API répond (health check)              | Nominal   | 200, `status: ok`             |
| TC-02  | Créer une tâche avec un titre valide                   | Nominal   | 201, tâche créée avec statut `todo` |
| TC-03  | Lister les tâches après création                       | Nominal   | 200, tâche présente dans la liste |
| TC-04  | Modifier le statut d'une tâche                         | Nominal   | 200, statut mis à jour        |
| TC-05  | Supprimer une tâche existante                          | Nominal   | 204, puis 404 sur `GET`        |
| TC-06  | Créer une tâche sans titre                             | Erreur    | 400                            |
| TC-07  | Créer une tâche avec un titre vide (espaces uniquement)| Erreur    | 400                            |
| TC-08  | Créer une tâche avec un statut invalide                | Erreur    | 400                            |
| TC-09  | Lire une tâche inexistante                             | Erreur    | 404                            |
| TC-10  | Modifier une tâche inexistante                         | Erreur    | 404                            |
| TC-11  | Supprimer une tâche inexistante                        | Erreur    | 404                            |
| TC-12  | Modifier une tâche avec un statut invalide             | Erreur    | 400                            |
| TC-13  | Créer une tâche sans body JSON                         | Limite    | 400 (pas de crash serveur)     |
| TC-14  | Titre composé uniquement d'espaces/tabulations         | Limite    | 400                             |
| TC-15  | Titre très long (500 caractères)                       | Limite    | 201, titre conservé intégralement |
| TC-16  | Filtrer les tâches par statut                          | Limite    | 200, seules les tâches correspondantes |
| TC-17  | Remplacer un titre existant par une chaîne vide        | Limite    | 400 (la mise à jour est refusée) |

## Répartition

- **5 cas nominaux** — le comportement attendu en usage normal
- **7 cas d'erreur** — validations, ressources inexistantes
- **5 cas limites** — entrées vides, très longues, absence de body

## Modèle de rapport de bug

Format utilisé pour documenter une anomalie détectée pendant les tests :

```
Titre       : <résumé court et actionnable>
Sévérité    : Bloquant / Majeur / Mineur / Cosmétique
Étapes      : 1. ... 2. ... 3. ...
Résultat attendu : ...
Résultat obtenu  : ...
Environnement    : navigateur / OS / version de l'API
```
