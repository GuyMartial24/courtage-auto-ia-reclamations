"""Évalue le workflow sur le jeu de réclamations fictives étiquetées.

Chaque réclamation est envoyée au webhook en mode test à blanc (dry_run),
puis l'analyse renvoyée est comparée à l'étiquetage manuel (bloc « attendu »).
Le rapport est écrit dans docs/evaluation.md.

Usage (tunnel SSH ouvert, voir docs/deploiement.md) :
    python scripts/evaluate.py
    python scripts/evaluate.py --url http://localhost:5679/webhook/reclamation-auto

Une pause sépare les requêtes : l'offre gratuite de Groq limite le débit
(environ 2 analyses par minute avec openai/gpt-oss-120b : analyse + brouillon).
"""

import argparse
import json
import statistics
import time
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data" / "reclamations_fictives.json"
RAPPORT = RACINE / "docs" / "evaluation.md"
URL_PAR_DEFAUT = "http://localhost:5679/webhook/reclamation-auto"
CHAMPS = ["categorie", "urgence", "risque_juridique", "risque_reputation", "risque_commercial"]


def analyser(url: str, reclamation: dict) -> tuple[dict, float]:
    """Envoie une réclamation au webhook et renvoie (résultat complet, durée en secondes)."""
    charge = {
        "message_id": f"eval-{reclamation['id']}",
        "from_name": reclamation["from_name"],
        "from_email": reclamation["from_email"],
        "subject": reclamation["subject"],
        "body": reclamation["body"],
        "dry_run": True,
    }
    requete = urllib.request.Request(
        url,
        data=json.dumps(charge, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    debut = time.perf_counter()
    with urllib.request.urlopen(requete, timeout=120) as reponse:
        resultat = json.loads(reponse.read().decode("utf-8"))
    return resultat, time.perf_counter() - debut


def matrice_confusion(paires: list[tuple[str, str]], etiquettes: list[str]) -> str:
    """Matrice de confusion en Markdown : lignes = attendu, colonnes = prédit."""
    compte = Counter(paires)
    entete = "| attendu \\ prédit | " + " | ".join(etiquettes) + " |"
    separateur = "|---|" + "---|" * len(etiquettes)
    lignes = [entete, separateur]
    for attendu in etiquettes:
        cellules = []
        for predit in etiquettes:
            n = compte[(attendu, predit)]
            cellules.append(f"**{n}**" if attendu == predit and n else (str(n) if n else "·"))
        lignes.append(f"| {attendu} | " + " | ".join(cellules) + " |")
    return "\n".join(lignes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=URL_PAR_DEFAUT, help="URL du webhook")
    parser.add_argument("--pause", type=float, default=30, help="secondes entre deux requêtes")
    args = parser.parse_args()

    donnees = json.loads(DONNEES.read_text(encoding="utf-8"))
    reclamations = donnees["reclamations"]
    resultats = []

    for numero, r in enumerate(reclamations):
        if numero:
            time.sleep(args.pause)
        complet, duree = {}, None
        for essai in range(2):  # une seconde chance après une limite de débit
            try:
                complet, duree = analyser(args.url, r)
                break
            except Exception as erreur:  # une erreur ne doit pas arrêter l'évaluation
                print(f"{r['id']}  ERREUR (essai {essai + 1}) : {erreur}")
                time.sleep(60)
        analyse = complet.get("analyse", {})
        ecarts = [c for c in CHAMPS if analyse.get(c) != r["attendu"][c]]
        resultats.append({"id": r["id"], "sujet": r["subject"], "attendu": r["attendu"],
                          "analyse": analyse, "priorite": complet.get("priorite", {}),
                          "regles": complet.get("regles_appliquees", []),
                          "duree": duree, "ecarts": ecarts})
        statut = "OK" if not ecarts else "écarts : " + ", ".join(ecarts)
        print(f"{r['id']}  {duree or 0:5.1f} s  {statut}")

    total = len(resultats)
    precision = {c: sum(c not in x["ecarts"] for x in resultats) / total for c in CHAMPS}
    durees = [x["duree"] for x in resultats if x["duree"] is not None]

    rapport = [
        "# Évaluation de l'analyse des réclamations",
        "",
        f"Généré le {datetime.now():%d/%m/%Y à %H:%M} par `scripts/evaluate.py`, "
        f"sur {total} réclamations fictives étiquetées à la main "
        "([data/reclamations_fictives.json](../data/reclamations_fictives.json)).",
        "",
        "## Précision par champ",
        "",
        "| Champ | Précision |",
        "|---|---|",
    ]
    for c in CHAMPS:
        bons = round(precision[c] * total)
        rapport.append(f"| {c} | {precision[c]:.0%} ({bons}/{total}) |")
    if durees:
        rapport += ["", f"Temps de traitement : médiane {statistics.median(durees):.1f} s, "
                        f"maximum {max(durees):.1f} s (aller-retour complet du webhook)."]

    for champ, etiquettes in [("categorie", donnees["_meta"]["categories"]),
                              ("urgence", donnees["_meta"]["urgences"])]:
        paires = [(x["attendu"][champ], x["analyse"].get(champ, "(vide)")) for x in resultats]
        rapport += ["", f"## Matrice de confusion : {champ}", "", matrice_confusion(paires, etiquettes)]

    rapport += ["", "## Priorité et règles métier appliquées", "",
                "La priorité combine l'urgence et les risques (voir le nœud « Règles métier »). "
                "La dernière colonne indique les corrections apportées par les règles "
                "à la réponse du modèle.", "",
                "| Réclamation | Catégorie | Urgence | Risques | Priorité | Règles appliquées |",
                "|---|---|---|---|---|---|"]
    for x in resultats:
        a, p = x["analyse"], x["priorite"]
        risques = ", ".join(n for n, c in [("juridique", "risque_juridique"),
                                           ("réputation", "risque_reputation"),
                                           ("commercial", "risque_commercial")] if a.get(c)) or "aucun"
        rapport.append(f"| {x['id']} : {x['sujet']} | {a.get('categorie', '')} | {a.get('urgence', '')} "
                       f"| {risques} | {p.get('code', '')} ({p.get('delai_reponse_h', '?')} h) "
                       f"| {'<br>'.join(x['regles']) or '·'} |")

    erreurs = [x for x in resultats if x["ecarts"]]
    rapport += ["", "## Écarts détaillés", ""]
    if not erreurs:
        rapport.append("Aucun écart.")
    else:
        rapport += ["| Réclamation | Champ | Attendu | Prédit |", "|---|---|---|---|"]
        for x in erreurs:
            for c in x["ecarts"]:
                rapport.append(f"| {x['id']} : {x['sujet']} | {c} | {x['attendu'][c]} | "
                               f"{x['analyse'].get(c, '(vide)')} |")

    rapport += ["", "## Limites", "",
                "- 18 exemples : un écart fait varier la précision d'environ 6 points.",
                "- Le modèle n'est pas parfaitement déterministe, même à température 0 : "
                "d'un passage à l'autre, un ou deux classements d'urgence peuvent changer.",
                "- Les définitions du prompt ont été rédigées en connaissant ces exemples : "
                "le score est probablement optimiste par rapport à des réclamations inédites.", ""]

    RAPPORT.write_text("\n".join(rapport), encoding="utf-8")
    print("\n" + " | ".join(f"{c} {precision[c]:.0%}" for c in CHAMPS))
    print(f"Rapport : {RAPPORT.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
