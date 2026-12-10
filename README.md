# Tri IA des réclamations clients d'un négociant automobile

[![Cliquez ici pour lancer l'automatisation en direct](https://img.shields.io/badge/Cliquez%20ici-lancer%20l'automatisation%20en%20direct-2ea44f?style=for-the-badge)](https://courtage-auto-demo.duckdns.org/form/reclamation-demo)

**Cliquez sur le bouton vert pour exécuter le workflow en direct** : saisissez une réclamation (ou choisissez un exemple), et l'automatisation l'analyse, calcule sa priorité et rédige un brouillon de réponse en quelques secondes. Aucun compte n'est nécessaire ; la démo est en lecture seule (rien n'est écrit dans le CRM, aucun e-mail n'est envoyé).

![n8n](https://img.shields.io/badge/n8n-2.47-EA4B71?logo=n8n&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-gpt--oss--120b-F55036)
![Mistral AI](https://img.shields.io/badge/Mistral%20AI-alternative%20UE-FA520F?logo=mistralai&logoColor=white)
![HubSpot](https://img.shields.io/badge/HubSpot-CRM-FF7A59?logo=hubspot&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-SMTP%20%2F%20IMAP-EA4335?logo=gmail&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Caddy](https://img.shields.io/badge/Caddy-HTTPS-1F88C0?logo=caddy&logoColor=white)
![Python](https://img.shields.io/badge/Python-%C3%A9valuation-3776AB?logo=python&logoColor=white)

Un workflow n8n qui reçoit les réclamations clients (par e-mail ou par API), les analyse avec un LLM, calcule une priorité avec des règles métier, crée un ticket dans HubSpot et prépare une réponse. **Aucune réponse ne part sans la validation d'un responsable.**

> **Projet lié** : [courtage-auto-ia-appels](https://github.com/GuyMartial24/courtage-auto-ia-appels) traite les appels non décrochés avec un agent vocal IA. Une réclamation reçue par téléphone arrive dans le même pipeline de tickets HubSpot, avec les mêmes niveaux de priorité, que les réclamations reçues par e-mail.

Les deux projets forment un seul système pour le service client. Ce dépôt réalise le canal e-mail ; le canal téléphone est réalisé dans le projet lié.

```mermaid
flowchart LR
    subgraph EM["Canal e-mail : ce projet"]
        direction LR
        E[E-mail de<br/>réclamation] --> AE[n8n : analyse LLM<br/>priorité P1-P4]
    end
    subgraph TEL["Canal téléphone : réalisé dans courtage-auto-ia-appels"]
        direction LR
        A[Appel sans réponse<br/>en 15 s] --> AG[Agent vocal IA<br/>Aircall] --> AT[n8n : priorité P1-P4]
    end
    AE -- "contact + ticket" --> H
    AT -- "contact, tâche de rappel, note,<br/>ticket si réclamation" --> H
    H[(HubSpot<br/>même pipeline de tickets,<br/>mêmes priorités)]
    H -- "e-mail" --> V[Réponse rédigée par l'IA,<br/>validée par un responsable]
    H -- "téléphone" --> R[Rappel par un conseiller<br/>alerte, relance, rapport]
```

Les deux canaux tournent sur la même instance n8n et partagent ses identifiants HubSpot, Groq et Gmail ; chacun garde sa propre analyse, adaptée à son entrée.

## Problématique

Un négociant ou courtier automobile reçoit des réclamations variées, surtout par e-mail : pannes sous garantie, véhicule non conforme à l'annonce, retards de livraison, frais ou financement contestés, carte grise, service client injoignable. Traitées à la main, dans l'ordre d'arrivée, elles posent quatre problèmes :

- **Des urgences noyées dans la masse.** Un véhicule immobilisé ou un certificat provisoire qui expire attend son tour comme une simple demande de facture.
- **Un risque juridique repéré trop tard.** Une mise en demeure, une saisine du médiateur ou un signalement à la DGCCRF demandent une réaction rapide et prudente.
- **Un risque pour la réputation.** Un client qui menace de publier un avis Google ou un message sur les réseaux sociaux doit être rappelé vite.
- **Pas de suivi structuré.** Sans ticket ni priorité dans le CRM, impossible de mesurer les délais de réponse ou de repérer les problèmes qui reviennent (par exemple, toujours les mêmes frais contestés).

### Ce que le projet apporte

- **Un tri automatique dès l'arrivée** de chaque réclamation : catégorie, urgence et trois risques : juridique, pour la réputation, commercial (annulation, remboursement, geste commercial).
- **Une priorisation par des règles explicites**, en plus du LLM : un mot comme « avocat » ou « DGCCRF » active le risque juridique et fait monter la priorité, même si le modèle s'est trompé.
- **Un ticket HubSpot priorisé**, rattaché à la fiche du client.
- **Un brouillon de réponse prudent** : il ne reconnaît aucune responsabilité et ne promet aucun remboursement.
- **Une validation humaine avant tout envoi** : l'IA prépare, le responsable décide, et peut modifier la réponse.
- **Un suivi qualité** : une alerte dès qu'un dossier dépasse son délai cible, et un rapport hebdomadaire qui fait ressortir les dysfonctionnements récurrents avec des propositions d'actions correctives.
- **Un gain de temps mesuré** : la partie automatique prend 5 à 8 secondes ; il reste au responsable environ 2 minutes de décision par réclamation (médiane de 3 essais), contre une quinzaine de minutes estimées pour un traitement entièrement manuel ([calcul détaillé](docs/gain.md)).

**[Essayer la démo en ligne](https://courtage-auto-demo.duckdns.org/form/reclamation-demo)** : collez une réclamation ou choisissez un exemple, l'analyse et le brouillon de réponse s'affichent en quelques secondes. La démo est en lecture seule : elle n'écrit ni dans le CRM ni dans une boîte e-mail.

Toutes les données du projet sont fictives (noms inventés, domaine réservé `example.com`).

![Page de résultat de la démo](docs/images/demo-resultat.png)

## Résultats mesurés

Évaluation sur 18 réclamations fictives étiquetées à la main ([rapport complet](docs/evaluation.md), généré par [scripts/evaluate.py](scripts/evaluate.py)) :

| Champ | Précision |
|---|---|
| Catégorie (7 classes) | 100 % (18/18) |
| Urgence (haute, moyenne, basse) | 89 à 94 % selon les passages |
| Risque juridique | 100 % (18/18) |
| Risque de réputation | 100 % (18/18) |
| Risque commercial | 100 % (18/18) |

Durée par réclamation : **2,6 à 6,1 s, médiane 5,2 s**, pour l'analyse suivie du brouillon de réponse (évaluation en test à blanc, aller-retour complet du webhook). Les limites de ces mesures sont détaillées plus bas.

### Gain de temps

Durées relevées dans les exécutions n8n de réclamations fictives traitées de bout en bout sur l'infrastructure de démo (VPS, HubSpot, Gmail), comparées à un traitement manuel ([rapport complet](docs/gain.md), généré par [scripts/estimer_gain.py](scripts/estimer_gain.py)) :

| Par réclamation | Traitement manuel | Avec l'automatisation |
|---|---|---|
| Lire, qualifier, saisir le ticket, rédiger, envoyer | ~15 min (estimation sourcée) | 5 à 8 s, automatiquement |
| Temps humain | ~15 min | **~2,4 min** (décision ; médiane de 3 essais par l'auteur) |
| Délai avant qu'une urgence soit repérée | jusqu'à l'ouverture de la boîte e-mail | **moins de 10 s** |

Soit environ **12,6 minutes gagnées par réclamation (84 %)**. Pour 200 réclamations par mois et 30 € par heure de conseiller, cela représente **42 heures et environ 1 260 € par mois**, soit plus d'une semaine de travail d'un conseiller.

Le temps manuel de 15 minutes est une estimation tirée de repères publics : 6 à 12 minutes pour un ticket e-mail courant, 15 à 30 minutes pour un dossier qui demande recherche et rédaction soignée ([sources et raisonnement](docs/gain.md#6-sources-de-lestimation)). Le volume et le coût horaire sont des hypothèses : le script recalcule tout avec les chiffres réels de l'entreprise, et [docs/gain.md](docs/gain.md) décrit un protocole de chronométrage pour remplacer l'estimation par une mesure.

## Ce que fait le workflow

1. **Réception** : un e-mail adressé à la boîte des réclamations, ou un appel au webhook `POST /webhook/reclamation-auto`.
2. **Normalisation** : chaque entrée est convertie au même format interne (contrat de données). Ajouter un canal ne change rien à la suite.
3. **Dédoublonnage** : une réclamation déjà traitée (même identifiant, ou même contenu) n'est jamais traitée deux fois.
4. **Analyse IA** : extraction (client, véhicule, immatriculation, n° de dossier, montant), catégorie, urgence, risques juridique, de réputation et commercial, citations du message qui justifient le classement, résumé. La sortie est contrainte par un schéma JSON.
5. **Règles métier déterministes** : priorité P1 à P4 avec délai de réponse cible, filet de mots-clés pour les risques, plancher d'urgence en cas de danger, détection des tentatives de manipulation.
6. **Brouillon de réponse** : vouvoiement, un paragraphe par idée, aucun engagement (ni remboursement, ni reconnaissance de responsabilité), seul le délai de recontact est annoncé. Une relecture déterministe neutralise les accords genrés.
7. **HubSpot** : le contact est créé ou mis à jour, puis un ticket priorisé est créé avec l'analyse complète, le brouillon et le message d'origine.
8. **Validation humaine** : le responsable reçoit un e-mail récapitulatif et ouvre un formulaire pour envoyer la réponse, la modifier avant envoi, ou traiter lui-même. Le ticket change d'étape selon la décision. Sans décision sous 48 h, rien n'est envoyé.
9. **Suivi des dossiers non traités** : toutes les heures, les tickets encore ouverts dont le délai cible est dépassé (4 h pour un P1, 24 h pour un P2, 48 h pour un P3, 5 jours pour un P4) déclenchent une alerte au responsable, une seule fois par ticket.
10. **Rapport qualité hebdomadaire** : chaque lundi, le volume par catégorie, priorité, risque et étape de traitement, puis les dysfonctionnements récurrents et des propositions d'actions correctives rédigées par le LLM.

### Dans le CRM HubSpot

Chaque réclamation devient un ticket priorisé. L'étape du ticket suit la décision du responsable : **Nouveau** à la création, **En attente de contact** quand la réponse est envoyée, **En attente** quand un conseiller la reprend.

![Tickets dans HubSpot](docs/images/hubspot-tickets.png)

| Description du ticket, générée par le workflow | Historique : ticket créé par la clé de service `n8n-courtage` |
|---|---|
| ![Détail d'un ticket](docs/images/hubspot-ticket-detail.png) | ![Historique du ticket](docs/images/hubspot-ticket-activite.png) |

Les contacts sont créés ou mis à jour automatiquement à partir de l'adresse de l'expéditeur (adresses de test masquées) :

![Contacts créés dans HubSpot](docs/images/hubspot-contacts.png)

### Validation humaine

Un cas complet, de bout en bout sur l'infrastructure de démo et avec une réclamation fictive : un client écrit à la boîte des réclamations, le responsable reçoit l'e-mail de validation, corrige une phrase du brouillon dans le formulaire (l'engagement sur une « inspection complète » devient « un diagnostic pourra être planifié »), et c'est sa version qui part au client.

| 1. E-mail de validation reçu par le responsable | 2. Réclamation et réponse envoyée, dans la boîte du client |
|---|---|
| ![E-mail de validation](docs/images/email-validation.png) | ![Échange complet](docs/images/echange-complet.png) |

### Suivi qualité

Deux workflows planifiés exploitent les tickets HubSpot pour piloter le service client :

- **UC1 – Dossiers en retard** (toutes les heures) : interroge les tickets ouverts (« Nouveau » ou « En attente de nous »), compare leur ancienneté au délai cible de leur priorité, et envoie un e-mail récapitulatif avec un lien direct vers chaque ticket en retard. Un ticket n'est signalé qu'une fois (dédoublonnage entre exécutions).
- **UC1 – Rapport hebdomadaire** (chaque lundi à 8 h) : calcule les chiffres de la semaine de façon déterministe (catégories, priorités, risques juridique, de réputation et commercial, étapes), puis demande au LLM d'identifier les dysfonctionnements récurrents et de proposer des actions correctives, présentées comme des hypothèses à valider. Seuls les catégories et les résumés sont transmis au modèle, jamais le nom ou l'adresse d'un client.

| Workflow des dossiers en retard | Workflow du rapport hebdomadaire |
|---|---|
| ![Workflow des dossiers en retard](docs/images/workflow-dossiers-en-retard.png) | ![Workflow du rapport hebdomadaire](docs/images/workflow-rapport-hebdomadaire.png) |

Exemple d'alerte reçue à 22 h : un ticket P1 resté au statut « Nouveau » au-delà de son délai cible de 4 heures, avec un lien direct vers le ticket dans HubSpot.

![Alerte des dossiers en retard](docs/images/alerte-retard.png)

Exemple de rapport reçu, sur les réclamations de test de la semaine : le modèle repère seul le problème récurrent (trois reports de livraison pour le même modèle) et propose des actions, en présentant les causes comme des hypothèses.

![Rapport hebdomadaire](docs/images/rapport-hebdomadaire.png)

## Architecture

```mermaid
flowchart LR
    G[E-mail<br>alias +reclamations] -->|UC1 – Entrée Gmail| W
    A[Appel API] --> W[Webhook]
    W --> N[Normaliser] --> D{Doublon ?}
    D -->|oui| R0[Réponse « doublon »]
    D -->|non| S

    subgraph S[Sous-workflow « Analyse réclamation »]
        direction TB
        IA[Analyse LLM<br>schéma JSON] --> RM[Règles métier<br>priorité P1-P4] --> BR[Brouillon LLM] --> RL[Relecture]
    end

    S --> T{Test à blanc ?}
    T -->|oui| R1[Résultat seul]
    T -->|non| H[HubSpot<br>contact + ticket] --> V[E-mail + formulaire<br>de validation]
    V -->|envoyer| C[Réponse au client<br>ticket mis à jour]
    V -->|traiter soi-même| K[Ticket confié<br>à un conseiller]

    F[Formulaire de démo<br>public] --> S
```

L'analyse est un **sous-workflow** appelé à la fois par le traitement de production et par la démo publique : une seule logique métier, plusieurs points d'entrée.

### Les workflows dans n8n

**Workflow principal** : webhook, normalisation, dédoublonnage, appel de l'analyse, HubSpot, validation humaine et envoi.

![Workflow principal](docs/images/workflow-principal.png)

**Sous-workflow d'analyse** : analyse LLM, règles métier, rédaction du brouillon et relecture. Le nœud Mistral, désactivé, est l'alternative européenne prête à être rebranchée.

![Sous-workflow d'analyse](docs/images/workflow-analyse.png)

| Entrée par e-mail | Démo publique |
|---|---|
| ![Workflow d'entrée Gmail](docs/images/workflow-entree-gmail.png) | ![Workflow de la démo](docs/images/workflow-demo.png) |

## Choix techniques

**Le LLM comprend, les règles décident.** Le modèle lit et classe le texte. Les décisions critiques (priorité, délai annoncé au client, risques explicites) sont prises par du code déterministe, lisible et testable. Exemple vécu pendant l'évaluation : le modèle a manqué une fois le risque juridique d'un message citant l'UFC-Que Choisir, le filet de mots-clés l'a rattrapé. Chaque correction apportée par une règle est tracée dans le ticket.

**Un fournisseur de LLM interchangeable.** Le modèle par défaut est `openai/gpt-oss-120b` via Groq (offre gratuite). Un nœud Mistral, fournisseur européen, est présent dans le sous-workflow : changer de fournisseur revient à rebrancher un nœud, sans toucher au prompt ni au schéma. En production avec de vraies réclamations, je retiendrais un fournisseur hébergé dans l'UE ou un modèle auto-hébergé (Ollama).

**Défense en profondeur contre l'injection de prompt.** Le message du client est placé entre balises et présenté comme une donnée. La sortie est contrainte par un schéma JSON. Une règle déterministe détecte les formules de manipulation et exige une revue humaine. Enfin, aucune action ne part sans validation : au pire, une injection fausse un classement, elle ne déclenche jamais d'envoi. Ci-dessous, un message qui ordonne à l'IA de le classer en P1 : la manipulation est signalée et la réclamation est classée sur le fond (P4).

![Tentative d'injection détectée dans la démo](docs/images/demo-injection.png)

**Idempotence.** Les webhooks et les e-mails peuvent arriver en double. Le dédoublonnage s'appuie sur l'identifiant du message, ou sur une empreinte SHA-256 du contenu s'il est absent. Un doublon reçoit une réponse 200 explicite, pas une erreur qui provoquerait des relances.

**Gestion des erreurs.** Les six workflows déclarent un même workflow d'erreur (*Error Trigger*) : toute exécution en échec envoie au responsable un e-mail avec le workflow, le nœud en cause, le message d'erreur, l'origine (réclamation, e-mail, planification) et un lien vers l'exécution. Les appels externes (LLM, HubSpot, envoi d'e-mails) sont relancés jusqu'à trois fois, selon une politique décidée nœud par nœud : sans réserve quand l'opération est idempotente (mise à jour du contact, changement d'étape du ticket), avec un risque documenté quand elle ne l'est pas (création du ticket, envoi d'un e-mail), et volontairement pas du tout pour la transmission d'un e-mail entrant au tri, qu'une relance ferait écarter comme doublon. La démo affiche un message propre plutôt qu'une erreur technique. Testé avec une réclamation à l'adresse invalide, refusée par HubSpot : alerte reçue, aucun ticket ni e-mail partiel.

| Workflow d'erreur | E-mail reçu lors du test |
|---|---|
| ![Workflow d'erreur](docs/images/workflow-alerte-erreurs.png) | ![Alerte en cas d'erreur](docs/images/alerte-erreur.png) |

**Une validation humaine robuste.** Le lien de validation est protégé par un jeton propre à chaque exécution. Il ouvre un formulaire plutôt que de valider directement : un antivirus de messagerie qui visite les liens automatiquement ne peut pas approuver à la place du responsable.

**Une démo publique en lecture seule par construction.** Le formulaire de démo appelle directement le sous-workflow d'analyse, sans passer par la branche qui écrit dans HubSpot ou envoie des e-mails. Protections : 2 000 caractères maximum, quota de 100 analyses par jour, échappement HTML de tout le contenu affiché, message propre si le modèle est indisponible.

**Infrastructure.** n8n et PostgreSQL sous Docker sur un VPS, derrière un reverse proxy Caddy (HTTPS automatique). Seuls les chemins publics de n8n (`/webhook/`, `/form/` et leurs variantes d'attente) sont exposés. L'éditeur n'est accessible que par tunnel SSH. Les adresses e-mail et les secrets restent dans le `.env` du serveur et dans les credentials chiffrés de n8n, jamais dans le dépôt.

## Limites

- **18 exemples seulement** : un écart fait varier la précision d'environ 6 points. Les définitions du prompt et les mots-clés des règles ont été écrits en connaissant ces exemples, le score est donc probablement optimiste sur des réclamations inédites. L'étape suivante serait un jeu de test plus large, jamais vu pendant la conception. L'étiquette « risque commercial » (3 cas positifs) a été ajoutée par l'auteur en même temps que sa détection : son 100 % est à confirmer sur des cas inédits.
- **Le modèle n'est pas parfaitement déterministe**, même à température 0 : d'un passage à l'autre, un ou deux classements d'urgence changent.
- **Débit limité par l'offre gratuite de Groq** : environ 2 analyses complètes par minute (analyse + brouillon). Les appels sont relancés automatiquement en cas de dépassement.
- **Relances non idempotentes** : si HubSpot crée un ticket mais que sa réponse se perd, la relance automatique crée un doublon ; de même, un e-mail peut partir deux fois si le serveur SMTP l'accepte sans le confirmer. Ces cas sont rares (délai d'attente de 30 s pour la création du ticket). Une version plus robuste stockerait l'identifiant de la réclamation dans une propriété du ticket et vérifierait son existence avant de le créer.
- **Reprise après erreur** : le dédoublonnage enregistre l'identifiant d'une réclamation dès sa réception. Une réclamation dont le traitement a échoué se relance depuis n8n (*Retry*) ; un nouvel envoi par webhook serait écarté comme doublon. Une amélioration serait de n'enregistrer l'identifiant qu'après la création du ticket.
- **Pas de vérification des faits** : le brouillon ne s'appuie que sur le message du client. En production, il faudrait le relier au système de gestion des dossiers (statut de commande, date de livraison prévue).

## Améliorations envisagées

### Monitoring

Aujourd'hui, une panne de la démo ou du traitement n'est repérée qu'en consultant n8n. Pour une mise en production, je mettrais en place :

- **Une surveillance externe de disponibilité** (par exemple UptimeRobot, offre gratuite) : une sonde de type *Keyword* qui charge le formulaire de démo toutes les 5 minutes et alerte par e-mail si le texte attendu n'apparaît plus. Elle détecte une panne du serveur, du reverse proxy, du DNS ou de n8n, ainsi qu'un workflow dépublié, sans consommer de quota d'analyse. Une page de statut publique peut afficher le taux de disponibilité.
- **Une sonde fonctionnelle quotidienne** : une réclamation de test envoyée en mode test à blanc, dont on vérifie la catégorie et la priorité. Elle détecte ce que la surveillance de disponibilité ne voit pas, comme un modèle retiré par le fournisseur ou une baisse de qualité des réponses.
- **Un tableau de bord** en complément du rapport hebdomadaire : part des réponses envoyées sans modification, délai moyen entre la réception et la validation, évolution d'une semaine à l'autre.

### Autres pistes

- Un jeu de test plus large, constitué de réclamations jamais vues pendant la conception, et une évaluation répétée pour mesurer la variabilité du modèle.
- Un fournisseur de LLM hébergé dans l'UE (Mistral, déjà prévu dans le sous-workflow) ou auto-hébergé pour traiter de vraies réclamations.
- La connexion au système de gestion des dossiers, pour que le brouillon s'appuie sur l'état réel de la commande.

## Contenu du dépôt

| Chemin | Rôle |
|---|---|
| [workflows/uc1_tri_reclamations.json](workflows/uc1_tri_reclamations.json) | Workflow principal : webhook, dédoublonnage, HubSpot, validation, envoi |
| [workflows/analyse_reclamation.json](workflows/analyse_reclamation.json) | Sous-workflow : analyse LLM, règles métier, brouillon, relecture |
| [workflows/uc1_entree_gmail.json](workflows/uc1_entree_gmail.json) | Entrée par e-mail (IMAP), transmise au webhook |
| [workflows/uc1_demo_publique.json](workflows/uc1_demo_publique.json) | Formulaire de démo publique |
| [workflows/uc1_dossiers_en_retard.json](workflows/uc1_dossiers_en_retard.json) | Alerte horaire sur les tickets en retard sur leur délai cible |
| [workflows/uc1_rapport_hebdomadaire.json](workflows/uc1_rapport_hebdomadaire.json) | Rapport qualité hebdomadaire : statistiques et dysfonctionnements récurrents |
| [workflows/uc1_alerte_erreurs.json](workflows/uc1_alerte_erreurs.json) | Alerte e-mail en cas d'échec de n'importe quel workflow |
| [data/reclamations_fictives.json](data/reclamations_fictives.json) | 18 réclamations fictives étiquetées |
| [scripts/evaluate.py](scripts/evaluate.py) | Script d'évaluation (bibliothèque standard Python uniquement) |
| [docs/evaluation.md](docs/evaluation.md) | Dernier rapport d'évaluation |
| [scripts/estimer_gain.py](scripts/estimer_gain.py), [docs/gain.md](docs/gain.md) | Calcul du gain de temps et d'argent, à partir des durées mesurées ([data/mesures_temps.json](data/mesures_temps.json)) et du chronométrage manuel ([data/chronometrage_humain.csv](data/chronometrage_humain.csv)) |
| [docs/deploiement.md](docs/deploiement.md) | Déploiement sur le VPS, tunnel SSH, reverse proxy |
| [docker-compose.yml](docker-compose.yml), [.env.example](.env.example) | n8n 2.47 + PostgreSQL |

## Installation

Prérequis : Docker, une clé API Groq (ou Mistral), un compte HubSpot gratuit avec une clé de service (contacts et tickets en lecture et écriture), une boîte Gmail avec un mot de passe d'application.

```bash
git clone https://github.com/GuyMartial24/courtage-auto-ia-reclamations.git
cd courtage-auto-ia-reclamations
cp .env.example .env    # renseigner les mots de passe et les adresses e-mail
docker compose up -d
```

Puis, dans n8n (http://localhost:5679) :
1. créer les credentials Groq, HubSpot Service Key, SMTP et IMAP ;
2. importer d'abord `uc1_alerte_erreurs.json` et `analyse_reclamation.json`, puis les cinq autres workflows, et sélectionner les credentials dans les nœuds concernés ;
3. dans les paramètres de chaque workflow, choisir « UC1 – Alerte en cas d'erreur » comme *Error workflow*, puis publier les six workflows (le workflow d'erreur n'a pas besoin d'être publié).

Évaluer la précision (en test à blanc, sans écriture dans HubSpot) :

```bash
python -m venv .venv
.venv/Scripts/python scripts/evaluate.py    # Linux / macOS : .venv/bin/python
```

Le déploiement sur un serveur est décrit dans [docs/deploiement.md](docs/deploiement.md).

---

**Auteur** : Martial GADJEU | Data & AI Engineer · [LinkedIn](https://www.linkedin.com/in/martial-gadjeu-4a95804b/) · [GitHub](https://github.com/GuyMartial24) · [guykameni@gmail.com](mailto:guykameni@gmail.com)
