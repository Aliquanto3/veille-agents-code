"""T15 floorplan : construction de la carte de wavestack, puis query.mjs contre lookup sur 10 questions.

Plugin floorplan v0.6.3 (commit 70be3f4) chargé pour la seule session par `--plugin-dir` (rien d'installé,
ni en scope utilisateur ni en scope projet), dans un clone jetable du main local de wavestack (e9baeeb0).
FLOORPLAN_NO_PROMPTS=1 dans l'environnement de toutes les sessions.

Usage (depuis la racine du dépôt veille-agents-code) :
    uv run python tests-pratiques/T15-floorplan/scripts/t15.py preparer
    uv run python tests-pratiques/T15-floorplan/scripts/t15.py construire
    uv run python tests-pratiques/T15-floorplan/scripts/t15.py lancer [--q ...] [--reps 1 2] [--bras LF|T]
    uv run python tests-pratiques/T15-floorplan/scripts/t15.py mesurer

Les runs L et F reprennent la mécanique de T14 (session Opus 5.5 medium, question puis 5 suivis identiques,
contexte fixe réduit) : L = délégation à l'agent lookup (Haiku), F = la session interroge la carte par
`node floorplan/query.mjs` et ne lit le code que si la carte ne suffit pas.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import importlib.util

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "T14-repli-lookup" / "scripts"))
import t14  # noqa: E402  (importe aussi le module `questions` de T14 : celui de T15 est chargé par son chemin)

_spec = importlib.util.spec_from_file_location("questions_t15", ICI / "questions.py")
_mod = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
_spec.loader.exec_module(_mod)  # type: ignore[union-attr]
COMMIT, Q = _mod.COMMIT, _mod.Q

os.environ["FLOORPLAN_NO_PROMPTS"] = "1"
BASE = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\t15")
CLONE = BASE / "wavestack"
PLUGIN = BASE / "floorplan-src"
PLUGIN_COMMIT = "70be3f40f9c2e061290b76027f180d9ff892edd6"
DONNEES = ICI.parent / "donnees"

t14.CLONE = CLONE
t14.DONNEES = DONNEES
t14.Q = Q
t14.AUTORISES = [*t14.AUTORISES, "Bash(node floorplan/query.mjs:*)"]
t14.CONSIGNES = {
    "L": t14.CONSIGNES["A"],
    "F": ("Une carte du dépôt existe : interroge-la d'abord avec `node floorplan/query.mjs find \"<mots>\"` "
          "(option `--kind module|file|endpoint|symbol`), `node floorplan/query.mjs show <id>` et "
          "`node floorplan/query.mjs path <id_depart> <id_arrivee>` (sortie JSON). Ne lis le code (Grep, Read) "
          "que si la carte ne suffit pas, sans lancer de sous-agent, puis donne la réponse finale en 5 lignes au "
          "plus, avec les références `chemin:ligne`."),
}

PROMPT_CONSTRUCTION = (
    "/floorplan:floorplan .\n\n"
    "Contexte : session non interactive de mesure. Fais la carte complète (scan, architecture.json, descriptions "
    "à 100 %, recent-work, build propre). N'exécute pas open.mjs (pas de serveur ni de navigateur) et n'ajoute pas "
    "la note CLAUDE.local.md. Termine par le rapport habituel, sans poser de question."
)


def preparer() -> None:
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=PLUGIN, capture_output=True, text=True).stdout.strip()
    assert sha == PLUGIN_COMMIT, f"plugin non épinglé : {sha}"
    head = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], cwd=CLONE, capture_output=True,
                          text=True).stdout.strip()
    assert head == COMMIT, f"clone wavestack inattendu : {head}"
    agents = CLONE / ".claude" / "agents"
    agents.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(t14.LOOKUP_PLUGIN, agents / "lookup.md")
    print(f"prêt : plugin {PLUGIN_COMMIT[:7]}, wavestack {COMMIT}, lookup = agent-cost-kit 0.16.0")


def construire() -> None:
    session = str(uuid.uuid4())
    cmd = [t14.CLAUDE, "-p", "--model", t14.MODELE, "--effort", "medium", "--output-format", "json",
           "--plugin-dir", str(PLUGIN), "--setting-sources", "project,local",
           "--settings", json.dumps(t14.REGLAGES), "--strict-mcp-config", "--session-id", session,
           "--max-budget-usd", "3", "--permission-mode", "acceptEdits",
           "--allowedTools", "Bash(node:*)", "Read", "Grep", "Glob", "Write", "Edit", "Agent",
           "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(wc:*)", "Bash(git log:*)", "Bash(git status:*)"]
    debut = datetime.now().astimezone().isoformat(timespec="seconds")
    t0 = time.time()
    p = subprocess.run(cmd, cwd=CLONE, input=PROMPT_CONSTRUCTION, capture_output=True, text=True,
                       encoding="utf-8", timeout=5400)
    try:
        brut = json.loads(p.stdout)
    except ValueError:
        brut = {"stdout_debut": p.stdout[:500]}
    enreg = {"session_id": session, "debut": debut, "duree_s": round(time.time() - t0, 1), "code": p.returncode,
             "cout_cli_usd": brut.get("total_cost_usd"), "tours": brut.get("num_turns"),
             "modelUsage": brut.get("modelUsage"), "is_error": brut.get("is_error"), "subtype": brut.get("subtype"),
             "refus": brut.get("permission_denials"), "rapport": brut.get("result"), "stderr_fin": p.stderr[-500:]}
    DONNEES.mkdir(parents=True, exist_ok=True)
    (DONNEES / "construction.json").write_text(json.dumps(enreg, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"construction : {enreg['cout_cli_usd']} $, {enreg['duree_s']} s, erreur={enreg['is_error']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["preparer", "construire", "lancer", "mesurer"])
    ap.add_argument("--q", type=int, nargs="*", default=[x["id"] for x in Q])
    ap.add_argument("--reps", type=int, nargs="*", default=[1])
    ap.add_argument("--bras", default="LF")
    a = ap.parse_args()
    if a.action == "preparer":
        preparer()
    elif a.action == "construire":
        construire()
    elif a.action == "lancer":
        t14.lancer(a.q, a.reps, a.bras)
    else:
        t14.mesurer()
