"""Analyse complémentaire du bras B de T19, depuis les transcriptions copiées dans le scratchpad.

Pour chaque run : commandes `trail` lancées, demandes d'apprentissage du hook Stop de Trail,
coût des appels faits après la première demande (prix Sonnet 5.5 : entrée 2 $/M, sortie 10 $/M,
lecture du cache 0,2 $/M, écriture du cache 1 h 4 $/M), contexte injecté par les hooks par évènement.
Usage : uv run --no-project python -I analyse_trail.py
"""

import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RUNS = ICI.parent / "donnees" / "runs.jsonl"
TRANS = Path(
    r"C:\Users\Utilisateur\AppData\Local\Temp\claude\fb7ca8a6bafe85aa"
    r"\dc95c60a-46f9-47a4-b6ab-fcfc2cf9ebbf\scratchpad\t19\_transcriptions"
)
PRIX = {"input": 2e-6, "output": 10e-6, "cache_read": 0.2e-6, "cache_1h": 4e-6, "cache_5m": 2.5e-6}


def cout_message(u: dict) -> float:
    cc = u.get("cache_creation") or {}
    c1h = cc.get("ephemeral_1h_input_tokens", u.get("cache_creation_input_tokens", 0) or 0) or 0
    c5m = cc.get("ephemeral_5m_input_tokens", 0) or 0
    return ((u.get("input_tokens") or 0) * PRIX["input"] + (u.get("output_tokens") or 0) * PRIX["output"]
            + (u.get("cache_read_input_tokens") or 0) * PRIX["cache_read"] + c1h * PRIX["cache_1h"] + c5m * PRIX["cache_5m"])  # fmt: skip


def analyser(rid: str) -> dict:
    msgs: dict[str, dict] = {}
    ordre: list[str] = []
    debut_demande = None
    demandes = 0
    cmds: list[str] = []
    inj: Counter = Counter()
    for ligne in (TRANS / f"{rid}.jsonl").open(encoding="utf-8"):
        o = json.loads(ligne)
        t = o.get("type")
        if t == "attachment":
            a = o.get("attachment") or {}
            if a.get("type") == "hook_additional_context":
                inj[a.get("hookEvent") or a.get("hookName") or "?"] += len("\n".join(a.get("content") or []))
            if a.get("type") == "hook_blocking_error" and "[trail]" in json.dumps(a, ensure_ascii=False):
                demandes += 1
                if debut_demande is None:
                    debut_demande = len(ordre)
        elif t == "assistant":
            m = o["message"]
            if m["id"] not in msgs:
                ordre.append(m["id"])
            msgs[m["id"]] = m.get("usage") or {}
            for b in m.get("content") or []:
                if b.get("type") == "tool_use" and b["name"] == "Bash":
                    c = b["input"].get("command", "")
                    mt = re.match(r"\s*(?:cd [^&]*&&\s*)?trail\s+(\w+)", c)
                    if mt:
                        cmds.append(mt.group(1))
    couts = [cout_message(msgs[i]) for i in ordre]
    apres = sum(couts[debut_demande:]) if debut_demande is not None else 0.0
    return {"total_estime": sum(couts), "apres_demande": apres, "demandes": demandes, "cmds": cmds, "inj": dict(inj)}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    runs = [json.loads(x) for x in RUNS.read_text(encoding="utf-8").splitlines() if x.strip()]
    tous_cmds: Counter = Counter()
    sans: dict[str, list[float]] = {}
    print("| Run | Coût ($) | Estimé ($) | Demandes d'apprentissage | Coût après la 1re demande ($) | Commandes trail | Injection SessionStart / Prompt / PreToolUse / PostToolUse (caractères) |")
    print("|---|---|---|---|---|---|---|")
    for r in runs:
        if r["bras"] != "t":
            continue
        a = analyser(r["id"])
        tous_cmds.update(a["cmds"])
        sans.setdefault(r["story"], []).append(r["cout_usd"] - a["apres_demande"])
        i = a["inj"]
        print(f"| {r['id']} | {r['cout_usd']:.3f} | {a['total_estime']:.3f} | {a['demandes']} | {a['apres_demande']:.3f} | {', '.join(a['cmds']) or '—'} "
              f"| {i.get('SessionStart', 0)} / {i.get('UserPromptSubmit', 0)} / {i.get('PreToolUse', 0)} / {i.get('PostToolUse', 0)} |")
    print()
    print("Commandes trail, toutes runs B :", dict(tous_cmds))
    a_med = {s: st.median(r["cout_usd"] for r in runs if r["bras"] == "a" and r["story"] == s) for s in sans}
    b_med = {s: st.median(v) for s, v in sans.items()}
    print(f"Sensibilité, B sans le coût qui suit la demande d'apprentissage : {100 * (sum(b_med.values()) / sum(a_med.values()) - 1):+.1f} % (somme des médianes par story)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
