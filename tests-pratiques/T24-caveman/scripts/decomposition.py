"""Décomposition du coût B - A par poste (tarifs Sonnet 5.5, écriture 1 h) et écritures autour des replis : `uv run --no-project python -I decomposition.py`."""

import json
import statistics as st
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
T24 = Path(__file__).resolve().parent.parent
M = T24 / "donnees" / "proxy"
P = {"in": 2, "cw5": 2.5, "cw1": 4, "cr": 0.1, "out": 10}
runs = [
    json.loads(x)
    for x in (T24 / "donnees/runs.jsonl").read_text(encoding="utf-8").splitlines()
    if x.strip()
]
runs = [r for r in runs if r["rep"] > 0 and r["bras"] in "ab"]


def comp(r):
    # tokens de la transcription (complets même quand le plafond de 1 $ coupe le run) ; claude -p écrit en cache 1 h
    u = r["transcription"]["tokens"]
    c = {
        "lecture cache": u["cache_read"] * P["cr"],
        "écriture cache": u["cache_creation"] * P["cw1"],
        "entrée": u["input"] * P["in"],
        "sortie": u["output"] * P["out"],
    }
    return {k: v / 1e6 for k, v in c.items()}


chk = [abs(sum(comp(r).values()) - r["cout_usd"]) for r in runs]
print("écart max recalcul/coût réel", round(max(chk), 4))
idx = {(r["story"], r["bras"], r["rep"]): r for r in runs}
pairs = [
    (idx[k], idx[(k[0], "b", k[2])])
    for k in idx
    if k[1] == "a" and (k[0], "b", k[2]) in idx
]
print("paires", len(pairs))
for k in ["lecture cache", "écriture cache", "entrée", "sortie"]:
    a = st.mean(comp(x)[k] for x, _ in pairs)
    b = st.mean(comp(y)[k] for _, y in pairs)
    print(f"{k:15} A {a:.3f}  B {b:.3f}  diff {b - a:+.3f} $/run")
a = st.mean(x["cout_usd"] for x, _ in pairs)
b = st.mean(y["cout_usd"] for _, y in pairs)
print(
    f"total           A {a:.3f}  B {b:.3f}  diff {b - a:+.3f} ({100 * (b / a - 1):+.1f} %)"
)
for lab, f in [
    ("tours", lambda r: r["tours"]),
    ("appels API", lambda r: r["transcription"]["appels"]),
    (
        "tok écrits/appel",
        lambda r: (
            r["usage"]["cache_creation_input_tokens"] / r["transcription"]["appels"]
        ),
    ),
    (
        "tok lus/appel",
        lambda r: r["usage"]["cache_read_input_tokens"] / r["transcription"]["appels"],
    ),
    (
        "sortie/appel",
        lambda r: r["usage"]["output_tokens"] / r["transcription"]["appels"],
    ),
]:
    print(
        f"{lab:18} A {st.mean(f(x) for x, _ in pairs):8.0f}  B {st.mean(f(y) for _, y in pairs):8.0f}"
    )
# écritures de cache autour des replis
tot_req = rep_req = 0
cw_after = []
cw_other = []
for y in [y for _, y in pairs]:
    f = M / f"{y['id']}.json"
    if not f.exists():
        continue
    L = json.loads(f.read_text(encoding="utf-8"))
    for i, q in enumerate(L):
        ids = q.get("optimization_ids") or ""
        cw = q.get("cache_creation_input_tokens") or 0
        (
            cw_after if ("epoch-aged" in ids or "shingle-delta" in ids) else cw_other
        ).append(cw)
print(
    f"écriture/requête : avec repli ou delta {st.mean(cw_after):.0f} (n={len(cw_after)}), autres {st.mean(cw_other):.0f} (n={len(cw_other)})"
)
print(
    "part des écritures B dues aux replis/deltas",
    round(sum(cw_after) / (sum(cw_after) + sum(cw_other)), 3),
)
