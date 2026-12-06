# Évaluation de l'analyse des réclamations

Généré le 06/12/2026 à 21:10 par `scripts/evaluate.py`, sur 18 réclamations fictives étiquetées à la main ([data/reclamations_fictives.json](../data/reclamations_fictives.json)).

## Précision par champ

| Champ | Précision |
|---|---|
| categorie | 100% (18/18) |
| urgence | 89% (16/18) |
| risque_juridique | 100% (18/18) |
| risque_reputation | 100% (18/18) |
| risque_commercial | 100% (18/18) |

Temps de traitement : médiane 5.2 s, maximum 6.1 s (aller-retour complet du webhook).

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
| moyenne | · | **6** | · |
| basse | · | 1 | **4** |

## Priorité et règles métier appliquées

La priorité combine l'urgence et les risques (voir le nœud « Règles métier »). La dernière colonne indique les corrections apportées par les règles à la réponse du modèle.

| Réclamation | Catégorie | Urgence | Risques | Priorité | Règles appliquées |
|---|---|---|---|---|---|
| R01 : Voyant moteur allumé, voiture immobilisée | garantie_panne | haute | aucun | P2 (24 h) | · |
| R02 : Mise en demeure - boîte de vitesses | garantie_panne | haute | juridique | P1 (4 h) | · |
| R03 : Kilométrage falsifié ??? | non_conformite_annonce | haute | juridique, réputation, commercial | P1 (4 h) | · |
| R04 : Rayures non signalées dans l'annonce | non_conformite_annonce | moyenne | commercial | P2 (24 h) | · |
| R05 : Livraison toujours pas effectuée | delai_livraison | moyenne | aucun | P3 (48 h) | · |
| R06 : TROISIÈME report de livraison | delai_livraison | haute | réputation | P1 (4 h) | · |
| R07 : Frais de préparation non annoncés | prix_financement | moyenne | aucun | P3 (48 h) | · |
| R08 : Taux du crédit différent de l'offre | prix_financement | moyenne | juridique | P2 (24 h) | · |
| R09 : Question sur l'estimation de reprise | prix_financement | basse | aucun | P4 (120 h) | · |
| R10 : Carte grise : mon certificat provisoire expire dans 3 jours | administratif | haute | aucun | P2 (24 h) | · |
| R11 : Duplicata de facture | administratif | basse | aucun | P4 (120 h) | · |
| R12 : Impossible de vous joindre | relation_client | moyenne | réputation | P2 (24 h) | · |
| R13 : Rappel non effectué | relation_client | moyenne | aucun | P3 (48 h) | · |
| R14 : Désinscription | autre | basse | aucun | P4 (120 h) | · |
| R15 : Climatisation en panne | garantie_panne | moyenne | aucun | P3 (48 h) | · |
| R16 : GPS annoncé mais absent | non_conformite_annonce | moyenne | commercial | P2 (24 h) | · |
| R17 : Date de livraison estimée ? | delai_livraison | basse | aucun | P4 (120 h) | · |
| R18 : Freins défaillants - DANGER | garantie_panne | haute | juridique, réputation | P1 (4 h) | risque juridique forcé par mot-clé : ufc, que choisir, pour responsable |

## Écarts détaillés

| Réclamation | Champ | Attendu | Prédit |
|---|---|---|---|
| R08 : Taux du crédit différent de l'offre | urgence | haute | moyenne |
| R13 : Rappel non effectué | urgence | basse | moyenne |

## Limites

- 18 exemples : un écart fait varier la précision d'environ 6 points.
- Le modèle n'est pas parfaitement déterministe, même à température 0 : d'un passage à l'autre, un ou deux classements d'urgence peuvent changer.
- Les définitions du prompt ont été rédigées en connaissant ces exemples : le score est probablement optimiste par rapport à des réclamations inédites.
