"""Estime le gain de temps et d'argent apporté par l'automatisation.

Compare :
- le temps de traitement automatisé, MESURÉ dans les exécutions n8n
  (data/mesures_temps.json) : partie machine + décision humaine restante ;
- le temps de traitement manuel, MESURÉ par chronométrage
  (data/chronometrage_humain.csv) ou, à défaut, une HYPOTHÈSE signalée.

Écrit le rapport docs/gain.md.

Usage :
    python scripts/estimer_gain.py
    python scripts/estimer_gain.py --volume 300 --cout-horaire 32
"""

import argparse
import csv
import json
import statistics
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MESURES = RACINE / "data" / "mesures_temps.json"
CHRONO = RACINE / "data" / "chronometrage_humain.csv"
RAPPORT = RACINE / "docs" / "gain.md"

# Estimation du traitement manuel (minutes), utilisée tant qu'aucun chronométrage
# n'est saisi. Total de 15 min : milieu de la fourchette publiée pour les tickets
# e-mail (6 à 12 min pour une demande simple, 15 à 30 min pour un dossier qui
# demande recherche et rédaction soignée ; voir SOURCES). À remplacer par une
# mesure réelle (protocole dans docs/gain.md).
HYPOTHESE_MANUELLE = {
    "lecture_qualification_min": 3.0,
    "saisie_crm_min": 3.0,
    "redaction_reponse_min": 7.0,
    "relecture_envoi_min": 2.0,
}
SOURCES = [
    ("Zendesk, « Average handle time »", "https://www.zendesk.com/in/blog/average-handle-time/",
     "environ 6 min de traitement moyen, tous canaux confondus"),
    ("Intercom, « How to reduce handle time » (2026)", "https://www.intercom.com/learning-center/improve-agent-productivity",
     "environ 6 min par ticket dans la plupart des secteurs"),
    ("eDesk, « How to reduce average handle time »", "https://www.edesk.com/blog/how-to-reduce-average-handle-time-ecommerce/",
     "6 à 12 min pour l'e-mail et la messagerie en e-commerce"),
    ("Umbrex, « Average Handle Time »", "https://umbrex.com/resources/company-analysis/customer-service-support/average-handle-time/",
     "15 à 30 min de travail cumulé par dossier standard, davantage pour un dossier complexe"),
    ("Paylab, salaires du service client en France", "https://www.paylab.com/fr/salaires/service-client?lang=fr",
     "salaire brut moyen d'environ 2 900 € par mois"),
]
ETAPES = {
    "lecture_qualification_min": "Lire et qualifier (catégorie, urgence, risques)",
    "saisie_crm_min": "Créer le contact et le ticket dans le CRM",
    "redaction_reponse_min": "Rédiger la réponse",
    "relecture_envoi_min": "Relire et envoyer",
}


def lire_chronometrage() -> list[dict]:
    """Lignes de chronométrage manuel saisies (vide si aucune)."""
    if not CHRONO.exists():
        return []
    lignes = [l for l in CHRONO.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    mesures = []
    for ligne in csv.DictReader(lignes, delimiter=";"):
        try:
            mesures.append({k: float(ligne[k].replace(",", ".")) for k in ETAPES})
        except (KeyError, ValueError, AttributeError):
            continue
    return mesures


def minutes(secondes: float) -> str:
    return f"{secondes / 60:.1f} min" if secondes >= 60 else f"{secondes:.1f} s"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--volume", type=int, default=200, help="réclamations par mois (hypothèse)")
    parser.add_argument("--cout-horaire", type=float, default=30.0, help="coût chargé d'une heure de conseiller, en euros (hypothèse)")
    args = parser.parse_args()

    executions = json.loads(MESURES.read_text(encoding="utf-8"))["executions"]
    machine = [e["avant_validation_s"] + e["cloture_s"] for e in executions]
    decision = [e["decision_humaine_s"] for e in executions]
    auto_humain_min = statistics.median(decision) / 60  # temps humain restant avec l'automatisation

    chrono = lire_chronometrage()
    source = (f"chronométrage de {len(chrono)} réclamation(s) traitée(s) à la main"
              if chrono else "**estimation** tirée de références publiques (section 6), en l'absence de chronométrage")
    par_etape = ({k: statistics.mean(m[k] for m in chrono) for k in ETAPES} if chrono else HYPOTHESE_MANUELLE)
    manuel_min = sum(par_etape.values())

    gain_min = manuel_min - auto_humain_min
    heures_mois = gain_min * args.volume / 60
    euros_mois = heures_mois * args.cout_horaire

    r = [
        "# Gain de temps de l'automatisation",
        "",
        f"Généré le {datetime.now():%d/%m/%Y à %H:%M} par `scripts/estimer_gain.py`.",
        "",
        "## 1. Temps mesuré avec l'automatisation",
        "",
        "Durées relevées dans les données d'exécution de n8n, sur des réclamations fictives traitées de bout en bout "
        "sur l'infrastructure de démo (VPS, HubSpot, Gmail) "
        "([data/mesures_temps.json](../data/mesures_temps.json)).",
        "",
        "| Réclamation | IA (analyse + brouillon) | HubSpot | Demande de validation envoyée après | Décision humaine | Clôture (envoi + ticket) | Décision |",
        "|---|---|---|---|---|---|---|",
    ]
    for e in executions:
        r.append(f"| {e['reclamation']} | {e['ia_s']:.1f} s | {e['hubspot_s']:.1f} s | {e['avant_validation_s']:.1f} s "
                 f"| {minutes(e['decision_humaine_s'])} | {e['cloture_s']:.1f} s | {e['decision']} |")
    r += [
        "",
        f"- **Partie automatique** : {min(machine):.1f} à {max(machine):.1f} s par réclamation, sans intervention.",
        f"- **Temps humain restant** : la décision du responsable, médiane **{auto_humain_min:.1f} min** sur {len(executions)} essais réalisés par l'auteur "
        "(lecture de l'analyse et du brouillon, modification éventuelle, clic).",
        "",
        "## 2. Temps de traitement manuel",
        "",
        f"Source : {source}.",
        "",
        "| Étape manuelle | Minutes |",
        "|---|---|",
    ]
    for k, libelle in ETAPES.items():
        r.append(f"| {libelle} | {par_etape[k]:.1f} |")
    r += [f"| **Total** | **{manuel_min:.1f}** |", ""]

    r += [
        "## 3. Gain estimé",
        "",
        "| | Par réclamation | Par mois |",
        "|---|---|---|",
        f"| Temps manuel | {manuel_min:.1f} min | {manuel_min * args.volume / 60:.0f} h |",
        f"| Temps humain avec l'automatisation | {auto_humain_min:.1f} min | {auto_humain_min * args.volume / 60:.0f} h |",
        f"| **Temps gagné** | **{gain_min:.1f} min ({gain_min / manuel_min:.0%})** | **{heures_mois:.0f} h** |",
        f"| **Valeur du temps gagné** | {gain_min / 60 * args.cout_horaire:.2f} € | **{euros_mois:,.0f} €** |".replace(",", " "),
        "",
        f"Hypothèses de volume et de coût : **{args.volume} réclamations par mois**, "
        f"**{args.cout_horaire:.0f} € par heure** de conseiller (coût chargé). "
        "Elles sont à remplacer par les chiffres réels de l'entreprise : "
        "`python scripts/estimer_gain.py --volume 300 --cout-horaire 32`.",
        "",
        "Coût de l'IA : nul avec l'offre gratuite de Groq ; avec une API payante (Mistral Small par exemple), "
        "de l'ordre d'un centime par réclamation (deux appels d'environ 1 500 jetons). Vérifier les tarifs en vigueur.",
        "",
        "### Sensibilité",
        "",
        "| Temps manuel par réclamation | Temps gagné par mois | Valeur par mois |",
        "|---|---|---|",
    ]
    for t in (6, 9, 12, 15, 20):
        g = max(t - auto_humain_min, 0)
        r.append(f"| {t} min | {g * args.volume / 60:.0f} h | {g * args.volume / 60 * args.cout_horaire:,.0f} € |".replace(",", " "))

    r += [
        "",
        "## 4. Gains non chiffrés ci-dessus",
        "",
        "- **Délai de prise en compte** : une réclamation urgente ou à risque juridique est classée et signalée "
        f"en moins de {max(machine):.0f} secondes après son arrivée, au lieu d'attendre qu'un conseiller ouvre la boîte e-mail.",
        "- **Suivi** : chaque réclamation devient un ticket priorisé, ce qui permet de mesurer les délais de réponse "
        "et de repérer les problèmes récurrents.",
        "- **Homogénéité** : mêmes critères de priorité pour toutes les réclamations, quelle que soit la personne qui les traite.",
        "",
        "## 5. Protocole pour mesurer le temps manuel",
        "",
        "1. Prendre 5 réclamations de [data/reclamations_fictives.json](../data/reclamations_fictives.json), "
        "de catégories et de difficultés variées.",
        "2. Pour chacune, chronométrer les quatre étapes faites à la main : lire et qualifier, créer le contact et le ticket "
        "dans HubSpot, rédiger la réponse, la relire et l'envoyer.",
        "3. Saisir une ligne par réclamation dans [data/chronometrage_humain.csv](../data/chronometrage_humain.csv), "
        "durées en minutes.",
        "4. Relancer `python scripts/estimer_gain.py` : le rapport utilise alors la mesure au lieu de l'hypothèse.",
        "",
        "Idéalement, le chronométrage est fait par plusieurs conseillers de l'entreprise sur leurs propres réclamations : "
        "c'est la mesure qui servira de référence.",
        "",
        "## 6. Sources de l'estimation",
        "",
        "Repères publics utilisés pour estimer le temps manuel et le coût horaire. Ce sont surtout des blogs d'éditeurs "
        "de logiciels de service client : des ordres de grandeur, pas des études indépendantes.",
        "",
    ]
    for titre, url, contenu in SOURCES:
        r.append(f"- [{titre}]({url}) : {contenu}.")
    r += [
        "",
        "Raisonnement : une réclamation demande plus qu'une simple question (qualification du risque, saisie du ticket, "
        "réponse prudente). L'estimation retient donc 15 min, entre la fourchette e-mail courante (6 à 12 min) et celle "
        "d'un dossier standard (15 à 30 min). Pour le coût : environ 2 900 € bruts mensuels, plus les cotisations "
        "patronales (de l'ordre de 40 %), sur environ 150 h payées par mois, donnent un peu plus de 25 € de l'heure ; "
        "en tenant compte du temps non productif (pauses, réunions, formation), 30 € par heure travaillée est un ordre de grandeur raisonnable.",
        "",
        "## Limites",
        "",
        f"- Le temps de décision humaine est mesuré sur {len(executions)} réclamations de test, "
        "traitées par la personne qui a conçu le workflow.",
        "- Le gain suppose que la qualité du brouillon dispense de rédiger : quand le responsable réécrit beaucoup, le gain diminue.",
        "",
    ]
    RAPPORT.write_text("\n".join(r), encoding="utf-8")
    print(f"Manuel {manuel_min:.1f} min ({'mesure' if chrono else 'hypothèse'}) | automatisé {auto_humain_min:.1f} min "
          f"| gain {gain_min:.1f} min/réclamation | {heures_mois:.0f} h et {euros_mois:.0f} € par mois")
    print(f"Rapport : {RAPPORT.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
