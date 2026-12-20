"""Tableaux de T23 : `uv run --no-project python -I rapport.py` (lit ../donnees/runs.jsonl).

Coût médian par story et par bras, tours, pic de contexte, tests cachés, lint, contrôle rapide,
puis écart B/A : rapport des sommes des médianes par story, avec IC 95 % bootstrap (rééchantillonnage
des runs dans chaque case story x bras, 10 000 tirages, graine fixe) ; idem pour la réussite (points).
"""

import json
import random
import statistics as st
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RUNS = ICI.parent / "donnees" / "runs.jsonl"
STORIES = ["s32", "s42", "s64", "s78"]


def charger() -> list[dict]:
    runs = [json.loads(x) for x in RUNS.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [r for r in runs if r["rep"] >= 1]  # rep 0 = phase 0, hors analyse


def cout(r: dict) -> float:
    return r["cout_usd"] if r["cout_usd"] is not None else r["cout_estime_usd"]


def cases(runs: list[dict], bras: str) -> dict[str, list[dict]]:
    return {s: [r for r in runs if r["bras"] == bras and r["story"] == s] for s in STORIES}


def ratio_couts(ca: dict, cb: dict) -> float:
    sa = sum(st.median(cout(r) for r in ca[s]) for s in STORIES)
    sb = sum(st.median(cout(r) for r in cb[s]) for s in STORIES)
    return sb / sa - 1


def reussite(c: dict) -> float:
    return st.mean(st.mean(r["taux_cache"] or 0 for r in c[s]) for s in STORIES)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    runs = charger()
    bras_vus = sorted({r["bras"] for r in runs})
    print("| Story | Bras | n | Coût médian ($) | Tours (méd.) | Pic de contexte (méd., k) | Tests cachés (moy.) | Lint propre | Contrôle rapide (décl. / échecs) | CLAUDE.md chargé | Lecture cache (méd., k) | Écriture cache (méd., k) | Durée (méd., s) | Plafond 1 $ atteint |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in STORIES:
        for b in bras_vus:
            c = [r for r in runs if r["story"] == s and r["bras"] == b]
            if not c:
                continue
            propre = sum(1 for r in c if r["ruff_erreurs"] == 0 and r["ruff_format_fichiers"] == 0)
            decl = sum(r["controle_rapide"]["declenchements"] for r in c)
            ech = sum(r["controle_rapide"]["echecs"] for r in c)
            plaf = sum(1 for r in c if r.get("subtype") == "error_max_budget_usd")
            print(
                f"| {s} | {b} | {len(c)} | {st.median(cout(r) for r in c):.3f} | {st.median(r['tours'] or 0 for r in c):.0f} "
                f"| {st.median(r['transcription']['ctx_max'] for r in c) / 1000:.1f} | {100 * st.mean(r['taux_cache'] or 0 for r in c):.1f} % "
                f"| {propre}/{len(c)} | {decl} / {ech} | {sum(1 for r in c if r.get('claude_md_charge'))}/{len(c)} "
                f"| {st.median((r.get('usage') or {}).get('cache_read_input_tokens', 0) for r in c) / 1000:.0f} "
                f"| {st.median((r.get('usage') or {}).get('cache_creation_input_tokens', 0) for r in c) / 1000:.1f} "
                f"| {st.median(r['duree_mur_s'] for r in c):.0f} | {plaf} |"
            )
    if {"a", "b"} <= set(bras_vus):
        ca, cb = cases(runs, "a"), cases(runs, "b")
        if all(ca[s] and cb[s] for s in STORIES):
            rnd = random.Random(19)
            dc = ratio_couts(ca, cb)
            dr = reussite(cb) - reussite(ca)
            bc, br = [], []
            for _ in range(10000):
                ra = {s: [rnd.choice(ca[s]) for _ in ca[s]] for s in STORIES}
                rb = {s: [rnd.choice(cb[s]) for _ in cb[s]] for s in STORIES}
                bc.append(ratio_couts(ra, rb))
                br.append(reussite(rb) - reussite(ra))
            bc.sort()
            br.sort()
            print()
            print(f"Coût (somme des médianes par story) B/A : {100 * dc:+.1f} % IC95 [{100 * bc[250]:+.1f} ; {100 * bc[9749]:+.1f}]")
            print(f"Réussite tests cachés B - A : {100 * dr:+.1f} points IC95 [{100 * br[250]:+.1f} ; {100 * br[9749]:+.1f}]")
            print(f"Réussite A {100 * reussite(ca):.1f} %, B {100 * reussite(cb):.1f} %")
            ma = st.median(cout(r) for r in runs if r["bras"] == "a")
            mb = st.median(cout(r) for r in runs if r["bras"] == "b")
            print(f"Médiane globale des runs : A {ma:.3f} $, B {mb:.3f} $ ({100 * (mb / ma - 1):+.1f} %)")
    for b in bras_vus:
        c = [r for r in runs if r["bras"] == b]
        print(f"Total {b} : {sum(cout(r) for r in c):.2f} $ sur {len(c)} runs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
