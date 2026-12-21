"""Tableaux de T24 : `uv run --no-project python -I rapport.py` (lit ../donnees/runs.jsonl ; phase 0, rep 0, exclue).

Par story et par bras : coût médian, tours, pic de contexte, tokens, durée, tests cachés, lint.
Écart B/A : rapport des sommes des médianes par story. IC 95 % bootstrap apparié : on tire avec remise les paires
(même story, même répétition) dans chaque story, 10 000 tirages, graine fixe. Idem pour la réussite (points).
Côté caveman : compression du contenu (tokens avant / après, estimation o200k du proxy), replis d'époque,
rappels d'originaux, ruptures de cache, réseau et jetons sur le disque. Puis le critère fixé avant les runs.
"""

import json
import random
import statistics as st
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RUNS = ICI.parent / "donnees" / "runs.jsonl"
PROXY = ICI.parent / "donnees" / "proxy"  # copie des métadonnées de requêtes du proxy (sans contenu)
MAISONS = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\s\857034930335\scratchpad\t24\maisons")
STORIES = ["s32", "s42", "s64", "s78"]


def charger() -> list[dict]:
    runs = [json.loads(x) for x in RUNS.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [r for r in runs if r["rep"] > 0 and r["bras"] in ("a", "b")]


def paires(runs: list[dict]) -> dict[str, list[tuple[dict, dict]]]:
    out: dict[str, list[tuple[dict, dict]]] = {}
    for s in STORIES:
        a = {r["rep"]: r for r in runs if r["story"] == s and r["bras"] == "a"}
        b = {r["rep"]: r for r in runs if r["story"] == s and r["bras"] == "b"}
        out[s] = [(a[k], b[k]) for k in sorted(set(a) & set(b))]
    return out


def ratio_couts(p: dict[str, list[tuple[dict, dict]]]) -> float:
    sa = sum(st.median(x["cout_usd"] for x, _ in p[s]) for s in STORIES)
    sb = sum(st.median(y["cout_usd"] for _, y in p[s]) for s in STORIES)
    return sb / sa - 1


def reussite(p: dict[str, list[tuple[dict, dict]]], cote: int) -> float:
    return st.mean(st.mean((paire[cote]["taux_cache"] or 0) for paire in p[s]) for s in STORIES)


def propre(r: dict) -> bool:
    return r["ruff_erreurs"] == 0 and r["ruff_format_fichiers"] == 0


def proxy_detail(rid: str) -> dict:
    f = PROXY / f"{rid}.json"
    if not f.exists():
        f = MAISONS / rid / "requests.json"
    if not f.exists():
        return {}
    lignes = json.loads(f.read_text(encoding="utf-8"))
    return {
        "avant": sum(r.get("compression_tokens_before") or 0 for r in lignes),
        "apres": sum(r.get("compression_tokens_after") or 0 for r in lignes),
        "compresses": sum(1 for r in lignes if (r.get("compression_tokens_before") or 0) > 0),
        "epoques": sum(1 for r in lignes if "epoch-aged-compaction" in (r.get("optimization_ids") or "")),
        "delta": sum(1 for r in lignes if "cross-turn-shingle-delta" in (r.get("optimization_ids") or "")),
        "req_avant": sum(r.get("request_tokens_before") or 0 for r in lignes),
        "req_apres": sum(r.get("request_tokens_after") or 0 for r in lignes),
        "requetes": len(lignes),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    runs = charger()
    print("| Story | Bras | n | Coût médian ($) | Tours (méd.) | Pic de contexte (méd., k) | Lus en cache (méd., k) | "
          "Écrits en cache (méd., k) | Sortie (méd., k) | Durée (méd., s) | Tests cachés (moy.) | Lint propre | Plafond 1 $ |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in STORIES:
        for b in ("a", "b"):
            c = [r for r in runs if r["story"] == s and r["bras"] == b]
            if not c:
                continue
            tok = [r["transcription"]["tokens"] for r in c]
            print(
                f"| {s} | {b} | {len(c)} | {st.median(r['cout_usd'] for r in c):.3f} | {st.median(r['tours'] or 0 for r in c):.0f} "
                f"| {st.median(r['transcription']['ctx_max'] for r in c) / 1000:.1f} | {st.median(t['cache_read'] for t in tok) / 1000:.0f} "
                f"| {st.median(t['cache_creation'] for t in tok) / 1000:.1f} | {st.median(t['output'] for t in tok) / 1000:.1f} "
                f"| {st.median(r['duree_mur_s'] for r in c):.0f} | {100 * st.mean(r['taux_cache'] or 0 for r in c):.1f} % "
                f"| {sum(propre(r) for r in c)}/{len(c)} | {sum(1 for r in c if r.get('subtype') == 'error_max_budget_usd')} |"
            )
    p = paires(runs)
    complet = all(p[s] for s in STORIES)
    resultat: dict = {}
    if complet:
        rnd = random.Random(24)
        dc = ratio_couts(p)
        dr = reussite(p, 1) - reussite(p, 0)
        bc, br = [], []
        for _ in range(10000):
            t = {s: [rnd.choice(p[s]) for _ in p[s]] for s in STORIES}
            bc.append(ratio_couts(t))
            br.append(reussite(t, 1) - reussite(t, 0))
        bc.sort()
        br.sort()
        resultat = {"dc": dc, "dc_bas": bc[250], "dc_haut": bc[9749], "dr": dr, "dr_bas": br[250], "dr_haut": br[9749]}
        print()
        print(f"Paires par story : {', '.join(f'{s} {len(p[s])}' for s in STORIES)}")
        print(f"Coût (somme des médianes par story) B/A : {100 * dc:+.1f} % IC95 apparié [{100 * bc[250]:+.1f} ; {100 * bc[9749]:+.1f}]")
        print(f"Réussite tests cachés B - A : {100 * dr:+.1f} points IC95 [{100 * br[250]:+.1f} ; {100 * br[9749]:+.1f}]")
        print(f"Réussite A {100 * reussite(p, 0):.1f} %, B {100 * reussite(p, 1):.1f} %")
    ra = [r for r in runs if r["bras"] == "a"]
    rb = [r for r in runs if r["bras"] == "b"]
    for nom, c in (("A", ra), ("B", rb)):
        if c:
            tot = {k: sum(r["transcription"]["tokens"][k] for r in c) for k in ("cache_read", "cache_creation", "input", "output")}
            print(f"Total {nom} : {sum(r['cout_usd'] or 0 for r in c):.2f} $ sur {len(c)} runs ; tokens {tot} ; "
                  f"lint propre {sum(propre(r) for r in c)}/{len(c)} ; durée médiane {st.median(r['duree_mur_s'] for r in c):.0f} s")
    if rb:
        det = [proxy_detail(r["id"]) for r in rb]
        det = [d for d in det if d]
        avant, apres = sum(d["avant"] for d in det), sum(d["apres"] for d in det)
        print()
        print(f"caveman (B, {len(rb)} runs) : contenu compressé {avant} → {apres} tokens estimés "
              f"({100 * (apres / avant - 1) if avant else 0:+.1f} %), {sum(d['compresses'] for d in det)} requêtes touchées, "
              f"{sum(d['epoques'] for d in det)} requêtes avec repli d'époque, {sum(d['delta'] for d in det)} avec delta entre tours, "
              f"sur {sum(d['requetes'] for d in det)} ; requêtes entières {sum(d['req_avant'] for d in det)} → {sum(d['req_apres'] for d in det)} tokens estimés ; "
              f"rappels caveman_retrieve "
              f"{sum(r['transcription']['rappels_caveman'] for r in rb)} ; ruptures de cache "
              f"{sum(r['proxy']['ruptures_cache'] for r in rb)} ; écart proxy/transcription en entrée "
              f"{sum(r['proxy']['input_tokens'] for r in rb) - sum(sum(r['transcription']['tokens'][k] for k in ('input', 'cache_creation', 'cache_read')) for r in rb)} tokens")
    hors = [c for r in runs for c in r["reseau"]["hors_anthropic"]]
    jetons = [f for r in rb for f in r["maison"]["fichiers_avec_prefixe_jeton"]]
    err = [e for r in runs for e in r["reseau"].get("erreurs", [])]
    print(f"Conformité : connexions hors Anthropic {len(hors)}, fichiers avec préfixe de jeton {len(jetons)}, "
          f"erreurs de l'échantillonneur {len(err)}, relevés {sum(r['reseau']['echantillons'] for r in rb)}")
    if resultat:
        conditions = {
            "coût ≤ −15 %": resultat["dc"] <= -0.15,
            "IC du coût sous 0": resultat["dc_haut"] < 0,
            "réussite ≥ A − 5 points": resultat["dr"] >= -0.05,
            "lint propre ≥ A (paires)": sum(propre(y) for s in STORIES for _, y in p[s]) >= sum(propre(x) for s in STORIES for x, _ in p[s]),
            "aucune rupture de cache": sum(r["proxy"]["ruptures_cache"] for r in rb) == 0,
            "conformité (éliminatoire)": not hors and not jetons,
        }
        print()
        for k, v in conditions.items():
            print(f"- {k} : {'oui' if v else 'non'}")
        print("Critère « Tester » rempli" if all(conditions.values()) else "Critère « Tester » non rempli")
    return 0


if __name__ == "__main__":
    sys.exit(main())
