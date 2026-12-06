# Évaluation de l'analyse des réclamations

Généré le 06/12/2026 à 15:55 par `scripts/evaluate.py`, sur 18 réclamations fictives étiquetées à la main ([data/reclamations_fictives.json](../data/reclamations_fictives.json)).

## Précision par champ

| Champ | Précision |
|---|---|
| categorie | 100% (18/18) |
| urgence | 89% (16/18) |
| risque_juridique | 94% (17/18) |
| risque_reputation | 100% (18/18) |

Temps de traitement : médiane 1.4 s, maximum 2.6 s (aller-retour complet du webhook).

## Matrice de confusion : categorie

| attendu \ prédit | garantie_panne | non_conformite_annonce | delai_livraison | prix_financement | administratif | relation_client | autre |
|---|---|---|---|---|---|---|---|
| garantie_panne | **4** | · | · | · | · | · | · |
| non_conformite_annonce | · | **3** | · | · | · | · | · |
| delai_livraison | · | · | **3** | · | · | · | · |
| prix_financement | · | · | · | **3** | · | · | · |
| administratif | · | · | · | · | **2** | · | · |
| relation_client | · | · | · | · | · | **2** | · |
| autre | · | · | · | · | · | · | **1** |

## Matrice de confusion : urgence

| attendu \ prédit | haute | moyenne | basse |
|---|---|---|---|
| haute | **6** | 1 | · |
| moyenne | · | **5** | 1 |
| basse | · | · | **5** |

## Écarts détaillés

| Réclamation | Champ | Attendu | Prédit |
|---|---|---|---|
| R03 : Kilométrage falsifié ??? | urgence | haute | moyenne |
| R07 : Frais de préparation non annoncés | urgence | moyenne | basse |
| R18 : Freins défaillants - DANGER | risque_juridique | True | False |

## Limites

- 18 exemples : un écart fait varier la précision d'environ 6 points.
- Les définitions du prompt ont été rédigées en connaissant ces exemples : le score est probablement optimiste par rapport à des réclamations inédites.
