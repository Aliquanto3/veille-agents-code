"""Tableaux et verdict de T25 : `uv run --no-project python -I rapport.py [--controle]` (lit ../donnees/).

Ne garde que les blocs complets (story × répétition avec ses 4 bras) et les runs dont la consigne est contrôlée.
Critère (protocole) pour chaque bras X de {p, c, b} contre A, IC 98,3 % (Bonferroni, 3 comparaisons) :
coût X/A ≤ −5 % et borne haute < 0 ; sortie X/A ≤ −15 % et borne haute < 0 ; réussite ≥ A − 5 points en moyenne et
aucune story à plus de −10 points ; lint propre et rapport exploitable au moins aussi souvent que A.
Coût et sortie : rapport des sommes des médianes par story ; IC par bootstrap stratifié par story (10 000 tirages,
graine 25), rééchantillonnage des répétitions de chaque bras dans chaque story.
`--controle` : liste seulement les runs dont le premier appel ne correspond pas à la consigne attendue (à rejouer).
"""

import json
import math
import random
import statistics as st
import sys
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
DONNEES = ICI.parent / "donnees"
STORIES = ["s32", "s42", "s64", "s78"]
SKILLS = {"p": "ponytail", "c": "Chisle", "b": "benjamin-plus"}
TOLERANCE = 150
N_BOOT = 10000
ALPHA = 0.05 / 3


def lire(nom: str) -> list[dict]:
    p = DONNEES / nom
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def cout(r: dict) -> float:
    return r["cout_usd"] if r.get("cout_usd") is not None else (r.get("cout_estime_usd") or 0.0)


def sortie(r: dict) -> int:
    u = r.get("usage") or {}
    return u.get("output_tokens") or ((r.get("transcription") or {}).get("tokens") or {}).get("output", 0)


def pensee(r: dict) -> int:
    u = r.get("usage") or {}
    return (u.get("output_tokens_details") or {}).get("thinking_tokens", 0) or 0


def ctx1(r: dict) -> int:
    return (r.get("transcription") or {}).get("ctx_premier", 0)


def ecarts_sondes() -> dict[str, int]:
    """Écart du premier appel de chaque bras par rapport à A, mesuré par les sondes de phase 0 (s78)."""
    base = {}
    for b in ("a", "b", "p", "c"):
        f = DONNEES / "sondes" / f"s78-{b}0-sonde.json"
        if f.exists():
            base[b] = ctx1(json.loads(f.read_text(encoding="utf-8")))
    return {b: v - base["a"] for b, v in base.items()} if "a" in base else {}


def controle(runs: list[dict], ecarts: dict[str, int]) -> list[str]:
    invalides = []
    for s in STORIES:
        a = [ctx1(r) for r in runs if r["story"] == s and r["bras"] == "a" and ctx1(r)]
        if not a:
            continue
        med = st.median(a)
        for r in runs:
            if r["story"] == s and r["bras"] in ecarts and abs(ctx1(r) - med - ecarts[r["bras"]]) > TOLERANCE:
                invalides.append(f"{r['id']} (ctx1 {ctx1(r)}, attendu {med + ecarts[r['bras']]:.0f})")
    return invalides


def blocs_complets(runs: list[dict]) -> list[dict]:
    par_bloc: dict[tuple, set] = {}
    for r in runs:
        par_bloc.setdefault((r["story"], r["rep"]), set()).add(r["bras"])
    complets = {k for k, v in par_bloc.items() if v >= {"a", "b", "p", "c"}}
    return [r for r in runs if (r["story"], r["rep"]) in complets]


def part_concurrente(tous: list[dict]) -> dict[str, float]:
    """Part de la durée de chaque run pendant laquelle au moins un autre run tournait."""
    iv = {r["id"]: (datetime.fromisoformat(r["debut"]).timestamp(), datetime.fromisoformat(r["fin"]).timestamp())
          for r in tous if r.get("fin")}  # fmt: skip
    res = {}
    for rid, (d, f) in iv.items():
        morceaux = sorted((max(d, d2), min(f, f2)) for k, (d2, f2) in iv.items() if k != rid and d2 < f and f2 > d)
        couvert, fin_c = 0.0, d
        for a, b in morceaux:
            if b > fin_c:
                couvert += b - max(a, fin_c)
                fin_c = b
        res[rid] = couvert / (f - d) if f > d else 0.0
    return res


def cases(runs: list[dict], bras: str) -> dict[str, list[dict]]:
    return {s: [r for r in runs if r["bras"] == bras and r["story"] == s] for s in STORIES}


def somme_med(c: dict, f) -> float:  # type: ignore[no-untyped-def]
    return sum(st.median(f(r) for r in c[s]) for s in STORIES)


def reussite(c: dict) -> float:
    return st.mean(st.mean(r.get("taux_cache") or 0 for r in c[s]) for s in STORIES)


def geo(ca: dict, cx: dict) -> float:
    return math.exp(st.mean(math.log(st.median(cout(r) for r in cx[s]) / st.median(cout(r) for r in ca[s])) for s in STORIES)) - 1


def ic(valeurs: list[float]) -> tuple[float, float]:
    v = sorted(valeurs)
    return v[int(len(v) * ALPHA / 2)], v[int(len(v) * (1 - ALPHA / 2)) - 1]


def propre(r: dict) -> bool:
    return r.get("ruff_erreurs") == 0 and r.get("ruff_format_fichiers") == 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    tous = lire("runs.jsonl")
    runs = [r for r in tous if r["rep"] >= 1]
    ecarts = ecarts_sondes()
    invalides = controle(runs, ecarts)
    if "--controle" in sys.argv:
        print(f"écarts des sondes : {ecarts}")
        print("\n".join(invalides) or "aucun run invalide")
        return 0
    ids_invalides = {x.split(" ")[0] for x in invalides}
    runs = blocs_complets([r for r in runs if r["id"] not in ids_invalides])
    conc = part_concurrente(tous)
    print(f"Écarts du premier appel (sondes, tokens) : {ecarts} ; runs invalides écartés : {len(ids_invalides)}")
    print(f"Blocs complets : {len({(r['story'], r['rep']) for r in runs})} ; runs analysés : {len(runs)}\n")
    print("| Story | Bras | n | Coût méd. ($) | Sortie méd. (k) | Pensée méd. (k) | Tours méd. | Pic ctx méd. (k) | Tests cachés | Lint propre | Rapport | Contrôle rapide (décl./échecs) | Classes | Durée méd. (s) | Part à plusieurs |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in STORIES:
        for b in ("a", "b", "p", "c"):
            c = [r for r in runs if r["story"] == s and r["bras"] == b]
            if not c:
                continue
            classes: dict[str, int] = {}
            for r in c:
                classes[r.get("classe", "?")] = classes.get(r.get("classe", "?"), 0) + 1
            print(
                f"| {s} | {b} | {len(c)} | {st.median(cout(r) for r in c):.3f} | {st.median(sortie(r) for r in c) / 1000:.1f} "
                f"| {st.median(pensee(r) for r in c) / 1000:.1f} | {st.median(r.get('tours') or 0 for r in c):.0f} "
                f"| {st.median((r.get('transcription') or {}).get('ctx_max', 0) for r in c) / 1000:.1f} "
                f"| {100 * st.mean(r.get('taux_cache') or 0 for r in c):.1f} % | {sum(propre(r) for r in c)}/{len(c)} "
                f"| {sum(bool(r.get('rapport_exploitable')) for r in c)}/{len(c)} "
                f"| {sum(r['controle_rapide']['declenchements'] for r in c)} / {sum(r['controle_rapide']['echecs'] for r in c)} "
                f"| {', '.join(f'{k} {v}' for k, v in sorted(classes.items()))} | {st.median(r['duree_mur_s'] for r in c):.0f} "
                f"| {100 * st.mean(conc.get(r['id'], 0) for r in c):.0f} % |"
            )
    print("\n| Bras | Runs | Coût total ($) | Sortie : Write/Edit, Bash, texte, lecture (k car., méd.) | Lignes src +/− (méd.) | Lignes tests + (méd.) | Fonctions de test (méd.) | $ par test caché réussi | $ par run à 100 % | Part à plusieurs |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for b in ("a", "b", "p", "c"):
        c = [r for r in runs if r["bras"] == b]
        if not c:
            continue

        def m(cle: str, c: list[dict] = c) -> float:
            return st.median(((r.get("transcription") or {}).get("caracteres_sortie") or {}).get(cle, 0) for r in c) / 1000

        def d(cle: str, c: list[dict] = c) -> float:
            return st.median((r.get("diff") or {}).get(cle, 0) for r in c)

        total = sum(cout(r) for r in c)
        reussis = sum((r.get("cache") or {}).get("passed", 0) for r in c)
        pleins = sum(1 for r in c if (r.get("taux_cache") or 0) >= 1)
        print(f"| {b} | {len(c)} | {total:.2f} | {m('write_edit'):.1f}, {m('bash'):.1f}, {m('texte'):.1f}, {m('lecture'):.1f} "
              f"| {d('src_plus'):.0f} / {d('src_moins'):.0f} | {d('tests_plus'):.0f} | {d('fonctions_test'):.0f} "
              f"| {total / reussis if reussis else float('nan'):.4f} | {total / pleins if pleins else float('nan'):.3f} "
              f"| {100 * st.mean(conc.get(r['id'], 0) for r in c):.0f} % |")  # fmt: skip
    ca = cases(runs, "a")
    if not all(ca[s] for s in STORIES):
        print("\nPas assez de runs A pour comparer.")
        return 0
    rnd = random.Random(25)
    print(f"\nComparaisons contre A, IC {100 * (1 - ALPHA):.1f} % :")
    for b, nom in SKILLS.items():
        cx = cases(runs, b)
        if not all(cx[s] for s in STORIES):
            continue
        dc = somme_med(cx, cout) / somme_med(ca, cout) - 1
        ds = somme_med(cx, sortie) / somme_med(ca, sortie) - 1
        dr = reussite(cx) - reussite(ca)
        bc, bs, br = [], [], []
        for _ in range(N_BOOT):
            ra = {s: [rnd.choice(ca[s]) for _ in ca[s]] for s in STORIES}
            rx = {s: [rnd.choice(cx[s]) for _ in cx[s]] for s in STORIES}
            bc.append(somme_med(rx, cout) / somme_med(ra, cout) - 1)
            bs.append(somme_med(rx, sortie) / somme_med(ra, sortie) - 1)
            br.append(reussite(rx) - reussite(ra))
        icc, ics, icr = ic(bc), ic(bs), ic(br)
        par_story = {s: 100 * (st.mean(r.get("taux_cache") or 0 for r in cx[s]) - st.mean(r.get("taux_cache") or 0 for r in ca[s])) for s in STORIES}
        lint_x, lint_a = sum(propre(r) for s in STORIES for r in cx[s]), sum(propre(r) for s in STORIES for r in ca[s])
        rap_x = sum(bool(r.get("rapport_exploitable")) for s in STORIES for r in cx[s])
        rap_a = sum(bool(r.get("rapport_exploitable")) for s in STORIES for r in ca[s])
        conditions = {
            "coût ≤ −5 %, IC sous 0": dc <= -0.05 and icc[1] < 0,
            "sortie ≤ −15 %, IC sous 0": ds <= -0.15 and ics[1] < 0,
            "réussite ≥ A − 5 pts": dr >= -0.05,
            "aucune story à −10 pts": min(par_story.values()) >= -10,
            "lint ≥ A": lint_x >= lint_a,
            "rapport ≥ A": rap_x >= rap_a,
        }
        print(f"\n{nom} ({b}) contre A :")
        print(f"  coût {100 * dc:+.1f} % [{100 * icc[0]:+.1f} ; {100 * icc[1]:+.1f}] ; moyenne géométrique par story {100 * geo(ca, cx):+.1f} %")
        print(f"  sortie {100 * ds:+.1f} % [{100 * ics[0]:+.1f} ; {100 * ics[1]:+.1f}]")
        print(f"  réussite {100 * dr:+.1f} pts [{100 * icr[0]:+.1f} ; {100 * icr[1]:+.1f}] ; par story " + ", ".join(f"{s} {v:+.1f}" for s, v in par_story.items()))
        print(f"  lint propre {lint_x} contre {lint_a} ; rapport exploitable {rap_x} contre {rap_a}")
        print("  " + " ; ".join(f"{k} : {'oui' if v else 'non'}" for k, v in conditions.items()))
        if all(conditions.values()):
            verdict = "RETENIR (critère rempli)"
        elif conditions["sortie ≤ −15 %, IC sous 0"] and conditions["réussite ≥ A − 5 pts"] and conditions["aucune story à −10 pts"]:
            verdict = "S'INSPIRER (sortie en baisse, coût non démontré)"
        elif not (conditions["réussite ≥ A − 5 pts"] and conditions["aucune story à −10 pts"]):
            verdict = "ÉCARTER (réussite hors critère)"
        else:
            verdict = "ÉCARTER (pas d'écart démontré)"
        print(f"  verdict proposé : {verdict}")
    print(f"\nTotal dépensé (runs.jsonl, toutes phases) : {sum(cout(r) for r in tous):.2f} $")
    return 0


if __name__ == "__main__":
    sys.exit(main())
