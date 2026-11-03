"""Analyse T14 (et T15) : exactitude par grille, coût par mesurer-couts, coût marginal (run − témoin),
projection au contexte fixe réel, écart relatif avec IC bootstrap apparié par question.

Usage :
    uv run python tests-pratiques/T14-repli-lookup/scripts/analyser.py \
        --dossier tests-pratiques/T14-repli-lookup --ref A --test B
    uv run python tests-pratiques/T14-repli-lookup/scripts/analyser.py \
        --dossier tests-pratiques/T15-floorplan --ref L --test F
Écrit <dossier>/donnees/analyse.json et imprime un résumé ; les échecs de grille sont listés pour relecture.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import random
import re
import statistics as st
from collections import defaultdict
from pathlib import Path

PRIX_LECTURE_OPUS = 0.20e-6  # $/token, lecture du cache Opus 5.5 (tarifs.json d'agent-cost-kit 0.16.0)
PRIX_LECTURE_HAIKU = 0.01e-6
PRIX_ECRITURE_1H_HAIKU = 0.20e-6
CIBLES = {"projet_30k": 30_000, "reel_51_7k": 51_700}  # contexte fixe principal : pilote projet, T1
SOUS_AGENT_REEL = 38_200  # contexte fixe d'un sous-agent réel (T1)


def charger_questions(dossier: Path):
    spec = importlib.util.spec_from_file_location("q", dossier / "scripts" / "questions.py")
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return {q["id"]: q for q in mod.Q}


def exact(q: dict, reponse: str) -> bool:
    ok = all(re.search(m, reponse, re.I | re.S) for m in q["req"])
    return ok and not any(re.search(m, reponse, re.I | re.S) for m in q["nok"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dossier", type=Path, required=True)
    ap.add_argument("--ref", default="A")
    ap.add_argument("--test", default="B")
    ap.add_argument("--temoin-reps", type=int, nargs="*",
                    help="répétitions de témoins retenues (T15 : 2, les témoins r1 ont tourné cache froid)")
    ap.add_argument("--corrections", type=Path, help="JSON {run_id: true|false} issu de la relecture à la main")
    a = ap.parse_args()
    Q = charger_questions(a.dossier)
    donnees = a.dossier / "donnees"
    runs = [json.loads(l) for l in (donnees / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    runs = [r for r in runs if r["rep"] >= 1]  # répétition 0 = pilotes
    corr = json.loads(a.corrections.read_text(encoding="utf-8")) if a.corrections else {}
    agents = list(csv.DictReader((donnees / "mesures-couts" / "agents.csv").open(encoding="utf-8")))
    par_session = defaultdict(list)
    for l in agents:
        par_session[l["session"]].append(l)

    for r in runs:
        lignes = par_session.get(r["session_id"][:8], [])
        main_ = [l for l in lignes if l["type"] == "MAIN"]
        sous = [l for l in lignes if l["type"] != "MAIN"]
        r["cout"] = round(sum(float(l["cout_usd"]) for l in lignes), 5)
        r["appels_main"] = sum(int(l["appels"]) for l in main_)
        r["ctx_premier"] = int(main_[0]["premier_ctx"]) if main_ else None
        r["pic_ctx"] = max((int(l["pic_ctx"]) for l in main_), default=None)
        r["sous_agents"] = len(sous)
        r["appels_sous"] = sum(int(l["appels"]) for l in sous)
        r["cout_sous"] = round(sum(float(l["cout_usd"]) for l in sous), 5)
        if r["bras"] != "T":
            auto = exact(Q[r["q"]], r["reponse"])
            r["exact_grille"] = auto
            r["exact"] = corr.get(r["id"], auto)

    temoins = [r for r in runs if r["bras"] == "T" and (not a.temoin_reps or r["rep"] in a.temoin_reps)]
    t_cout = st.median(r["cout"] for r in temoins)
    t_appels = st.median(r["appels_main"] for r in temoins)
    t_ctx = st.median(r["ctx_premier"] for r in temoins)
    for r in runs:
        if r["bras"] == "T":
            continue
        r["marginal"] = r["cout"] - t_cout
        extra = r["appels_main"] - t_appels
        for nom, cible in CIBLES.items():
            proj = r["marginal"] + extra * (cible - t_ctx) * PRIX_LECTURE_OPUS
            # sous-agent : contexte fixe réel relu (borne basse) ou réécrit au TTL 1 h (borne haute)
            delta = max(SOUS_AGENT_REEL - 6_000, 0)
            r[f"marg_{nom}_bas"] = proj + r["appels_sous"] * delta * PRIX_LECTURE_HAIKU
            r[f"marg_{nom}_haut"] = proj + r["sous_agents"] * delta * PRIX_ECRITURE_1H_HAIKU + max(
                r["appels_sous"] - r["sous_agents"], 0) * delta * PRIX_LECTURE_HAIKU

    def par_bras(b, cle):
        return [r[cle] for r in runs if r["bras"] == b]

    def moy_q(b, cle):
        d = defaultdict(list)
        for r in runs:
            if r["bras"] == b:
                d[r["q"]].append(r[cle])
        return {q: st.mean(v) for q, v in d.items()}

    def ecart(cle):
        mr, mt = moy_q(a.ref, cle), moy_q(a.test, cle)
        qs = sorted(set(mr) & set(mt))
        ratio = st.mean(mt[q] for q in qs) / st.mean(mr[q] for q in qs) - 1
        rnd = random.Random(14)
        boot = []
        for _ in range(5000):
            s = [rnd.choice(qs) for _ in qs]
            boot.append(sum(mt[q] for q in s) / sum(mr[q] for q in s) - 1)
        boot.sort()
        return {"ref_moy": st.mean(mr[q] for q in qs), "test_moy": st.mean(mt[q] for q in qs),
                "ecart_rel": ratio, "ic95": [boot[124], boot[4874]]}

    res = {
        "n_runs": {b: len(par_bras(b, "cout")) for b in (a.ref, a.test, "T")},
        "temoin": {"cout_median": t_cout, "appels_median": t_appels, "ctx_premier_median": t_ctx,
                   "couts": par_bras("T", "cout")},
        "exactitude": {b: sum(par_bras(b, "exact")) for b in (a.ref, a.test)},
        "exactitude_grille": {b: sum(par_bras(b, "exact_grille")) for b in (a.ref, a.test)},
        "appels_main_moy": {b: st.mean(par_bras(b, "appels_main")) for b in (a.ref, a.test)},
        "pic_ctx_moy": {b: st.mean(par_bras(b, "pic_ctx")) for b in (a.ref, a.test)},
        "cout_sous_moy": {b: st.mean(par_bras(b, "cout_sous")) for b in (a.ref, a.test)},
        "cout_total": ecart("cout"),
        "cout_marginal": ecart("marginal"),
    }
    for nom in CIBLES:
        for borne in ("bas", "haut"):
            res[f"marginal_{nom}_{borne}"] = ecart(f"marg_{nom}_{borne}")
    res["echecs"] = [{"id": r["id"], "reponse": r["reponse"][:600]} for r in runs
                     if r["bras"] != "T" and not r["exact_grille"]]
    res["par_question"] = {
        q: {b: [round(r["marginal"], 4) for r in runs if r["q"] == q and r["bras"] == b] for b in (a.ref, a.test)}
        for q in sorted(Q)}
    res["par_question_exact"] = {
        q: {b: [r["exact"] for r in runs if r["q"] == q and r["bras"] == b] for b in (a.ref, a.test)}
        for q in sorted(Q)}
    res["total_depense_runs"] = round(sum(r["cout"] for r in runs), 3)
    (donnees / "analyse.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (donnees / "runs-mesures.json").write_text(json.dumps(runs, ensure_ascii=False, indent=1), encoding="utf-8")
    court = {k: v for k, v in res.items() if k not in ("echecs", "par_question", "par_question_exact")}
    print(json.dumps(court, ensure_ascii=False, indent=1))
    for e in res["echecs"]:
        print("\n### ÉCHEC GRILLE", e["id"], "\n", e["reponse"])


if __name__ == "__main__":
    main()
