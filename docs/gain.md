# Gain de temps de l'automatisation

Généré le 06/12/2026 à 20:54 par `scripts/estimer_gain.py`.

## 1. Temps mesuré avec l'automatisation

Durées relevées dans les données d'exécution de n8n, sur des réclamations fictives traitées de bout en bout sur l'infrastructure de démo (VPS, HubSpot, Gmail) ([data/mesures_temps.json](../data/mesures_temps.json)).

| Réclamation | IA (analyse + brouillon) | HubSpot | Demande de validation envoyée après | Décision humaine | Clôture (envoi + ticket) | Décision |
|---|---|---|---|---|---|---|
| Carte grise : certificat provisoire expire vendredi | 4.0 s | 0.8 s | 5.0 s | 1.0 min | 1.0 s | envoyée telle quelle |
| Véhicule non réceptionné | 5.3 s | 0.8 s | 7.8 s | 2.4 min | 0.3 s | traitée par un conseiller |
| Panne grave | 3.8 s | 0.8 s | 5.6 s | 3.7 min | 1.5 s | envoyée après modification |

- **Partie automatique** : 6.0 à 8.2 s par réclamation, sans intervention.
- **Temps humain restant** : la décision du responsable, médiane **2.4 min** sur 3 essais réalisés par l'auteur (lecture de l'analyse et du brouillon, modification éventuelle, clic).

## 2. Temps de traitement manuel

Source : **estimation** tirée de références publiques (section 6), en l'absence de chronométrage.

| Étape manuelle | Minutes |
|---|---|
| Lire et qualifier (catégorie, urgence, risques) | 3.0 |
| Créer le contact et le ticket dans le CRM | 3.0 |
| Rédiger la réponse | 7.0 |
| Relire et envoyer | 2.0 |
| **Total** | **15.0** |

## 3. Gain estimé

| | Par réclamation | Par mois |
|---|---|---|
| Temps manuel | 15.0 min | 50 h |
| Temps humain avec l'automatisation | 2.4 min | 8 h |
| **Temps gagné** | **12.6 min (84%)** | **42 h** |
| **Valeur du temps gagné** | 6.30 € | **1 259 €** |

Hypothèses de volume et de coût : **200 réclamations par mois**, **30 € par heure** de conseiller (coût chargé). Elles sont à remplacer par les chiffres réels de l'entreprise : `python scripts/estimer_gain.py --volume 300 --cout-horaire 32`.

Coût de l'IA : nul avec l'offre gratuite de Groq ; avec une API payante (Mistral Small par exemple), de l'ordre d'un centime par réclamation (deux appels d'environ 1 500 jetons). Vérifier les tarifs en vigueur.

### Sensibilité

| Temps manuel par réclamation | Temps gagné par mois | Valeur par mois |
|---|---|---|
| 6 min | 12 h | 359 € |
| 9 min | 22 h | 659 € |
| 12 min | 32 h | 959 € |
| 15 min | 42 h | 1 259 € |
| 20 min | 59 h | 1 759 € |

## 4. Gains non chiffrés ci-dessus

- **Délai de prise en compte** : une réclamation urgente ou à risque juridique est classée et signalée en moins de 8 secondes après son arrivée, au lieu d'attendre qu'un conseiller ouvre la boîte e-mail.
- **Suivi** : chaque réclamation devient un ticket priorisé, ce qui permet de mesurer les délais de réponse et de repérer les problèmes récurrents.
- **Homogénéité** : mêmes critères de priorité pour toutes les réclamations, quelle que soit la personne qui les traite.

## 5. Protocole pour mesurer le temps manuel

1. Prendre 5 réclamations de [data/reclamations_fictives.json](../data/reclamations_fictives.json), de catégories et de difficultés variées.
2. Pour chacune, chronométrer les quatre étapes faites à la main : lire et qualifier, créer le contact et le ticket dans HubSpot, rédiger la réponse, la relire et l'envoyer.
3. Saisir une ligne par réclamation dans [data/chronometrage_humain.csv](../data/chronometrage_humain.csv), durées en minutes.
4. Relancer `python scripts/estimer_gain.py` : le rapport utilise alors la mesure au lieu de l'hypothèse.

Idéalement, le chronométrage est fait par plusieurs conseillers de l'entreprise sur leurs propres réclamations : c'est la mesure qui servira de référence.

## 6. Sources de l'estimation

Repères publics utilisés pour estimer le temps manuel et le coût horaire. Ce sont surtout des blogs d'éditeurs de logiciels de service client : des ordres de grandeur, pas des études indépendantes.

- [Zendesk, « Average handle time »](https://www.zendesk.com/in/blog/average-handle-time/) : environ 6 min de traitement moyen, tous canaux confondus.
- [Intercom, « How to reduce handle time » (2026)](https://www.intercom.com/learning-center/improve-agent-productivity) : environ 6 min par ticket dans la plupart des secteurs.
- [eDesk, « How to reduce average handle time »](https://www.edesk.com/blog/how-to-reduce-average-handle-time-ecommerce/) : 6 à 12 min pour l'e-mail et la messagerie en e-commerce.
- [Umbrex, « Average Handle Time »](https://umbrex.com/resources/company-analysis/customer-service-support/average-handle-time/) : 15 à 30 min de travail cumulé par dossier standard, davantage pour un dossier complexe.
- [Paylab, salaires du service client en France](https://www.paylab.com/fr/salaires/service-client?lang=fr) : salaire brut moyen d'environ 2 900 € par mois.

Raisonnement : une réclamation demande plus qu'une simple question (qualification du risque, saisie du ticket, réponse prudente). L'estimation retient donc 15 min, entre la fourchette e-mail courante (6 à 12 min) et celle d'un dossier standard (15 à 30 min). Pour le coût : environ 2 900 € bruts mensuels, plus les cotisations patronales (de l'ordre de 40 %), sur environ 150 h payées par mois, donnent un peu plus de 25 € de l'heure ; en tenant compte du temps non productif (pauses, réunions, formation), 30 € par heure travaillée est un ordre de grandeur raisonnable.

## Limites

- Le temps de décision humaine est mesuré sur 3 réclamations de test, traitées par la personne qui a conçu le workflow.
- Le gain suppose que la qualité du brouillon dispense de rédiger : quand le responsable réécrit beaucoup, le gain diminue.
