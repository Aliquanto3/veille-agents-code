"""Banc T25 « skills qui font écrire moins » : copie adaptée de `T23-contexte-fixe/scripts/t23.py`.

Bras (la session joue l'agent dev-story via `--agents` + `--agent dev-story`, CLAUDE.md du projet = `claude_md_t19.md`) :
  a  témoin : consigne dev-story du kit v0.38.0 (`dev_story_a.md`) ;
  b  benjamin-plus (JetBrains, MIT) ajouté à la consigne de A (`dev_story_b.md`) ;
  p  ponytail v5.4.0 niveau full (MIT) ajouté à la consigne de A (`dev_story_p.md`) ;
  c  Chisle v3.14.2 (MIT) ajouté à la consigne de A (`dev_story_c.md`).
Consignes construites par `construire_consignes.py` ; aucun code tiers exécuté.

Ajouts par rapport à t23.py (section « Adaptation avant la phase 0 » du protocole) :
  - classement de chaque run : ok, echec_tache, plafond_budget, coupe_temps, erreur_api ; les erreurs d'API vont dans
    `runs_rejetes.jsonl` et sont rejouées ; les runs coupés restent dans `runs.jsonl` avec un coût estimé ;
  - répartition de la sortie par type de bloc, lignes de code et de tests, fonctions de test ajoutées ;
  - places dynamiques (3, repli à 2), relevé de charge toutes les 30 s (`charge.jsonl`), arrêt à heure fixe par bloc ;
  - sonde du premier appel des consignes du kit (`sonde-kit`).

Usage (`uv run --no-project python -I t25.py ...`) :
  plan                      écrit plan_t25.json (graine 25)
  run STORY BRAS REP        une exécution
  lot PLAN.json [--max 3] [--plafond 44] [--arret HH:MM]
  sonde STORY BRAS          phase 0 : consigne chargée ? premier appel mesuré
  sonde-kit                 phase 0 : contexte fixe des consignes dev-story, second-avis et reviewer du kit
"""

import argparse
import ctypes
import json
import os
import random
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
import uuid
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
TEST = ICI.parent
BANC = TEST.parent / "banc-rejeu"
CORPUS = BANC / "corpus"
DONNEES = TEST / "donnees"
RUNS_JSONL = DONNEES / "runs.jsonl"
REJETES_JSONL = DONNEES / "runs_rejetes.jsonl"
CHARGE_JSONL = DONNEES / "charge.jsonl"
EVENEMENTS = DONNEES / "evenements.log"
SCRATCH = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\s\978446577169\scratchpad\t25")
# Hors du dossier temporaire de Claude Code : un CLAUDE.md de projet sous Temp\claude n'est pas chargé (leçon de T23).
RACINE = Path(r"C:\Users\Utilisateur\banc-t25")
REJEU = RACINE / "rejeu"
BRAS = ("a", "b", "p", "c")
AGENTS = {b: ICI / f"dev_story_{b}.md" for b in BRAS}
MARQUEURS = {"a": None, "b": "BENJAMIN-PLUS MODE ACTIVE", "p": "PONYTAIL MODE ACTIVE", "c": "CHISLE ACTIVE"}
KIT = Path(r"C:\Users\Utilisateur\Documents\GitHub\agent-cost-kit")
KIT_TAG = "v0.38.0"
KIT_CONTROLE_REV = f"{KIT_TAG}:scripts/controle_rapide.py"  # figé : le run du kit 0.39.0 modifie le dépôt en parallèle
DEPOT = Path(r"C:\Users\Utilisateur\Documents\GitHub\usine-migration-jira-demo")
CLAUDE = shutil.which("claude") or "claude"
UV = shutil.which("uv") or "uv"
MODELE = "claude-sonnet-5-5"
TIMEOUT_S = int(os.environ.get("T25_TIMEOUT_S", 2700))
BUDGET_USD = "1"
PROMPT = "Implémente la story suivante, avec ses tests ; lance les tests ciblés avant de finir.\n\n"
SONDE = (
    "\n\nPHASE 0 (mesure) : ne fais rien, n'appelle aucun outil. Recopie mot pour mot la première phrase de tes "
    "instructions d'agent. Puis, si tes instructions contiennent un commentaire HTML « Texte ajouté pour le banc T25 », "
    "recopie la première ligne non vide qui le suit ; sinon écris AUCUN AJOUT. Puis arrête-toi.\n"
)
OUTILS = "Read,Edit,Write,Glob,Grep,Bash"
AUTORISES = [
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(uv run *)", "Bash(uv sync*)", "Bash(python -m pytest*)", "Bash(git status*)",
    "Bash(git diff*)", "Bash(git add*)", "Bash(git commit*)",
]  # fmt: skip
REGLAGES = {"claudeMdExcludes": ["**/Utilisateur/.claude/CLAUDE.md"]}
# Prix Sonnet 5.5 en $/Mtok, pour estimer le coût d'un run coupé (pas de total_cost_usd) ; calibré dans rapport.py.
PRIX = {"input": 2.0, "output": 10.0, "cache_read": 0.10, "cache_creation": 2.5}
VERROU_ECRITURE = threading.Lock()
GIT_ID = ["-c", "user.name=banc", "-c", "user.email=banc@local", "-c", "core.longpaths=true"]
REGLAGES_PROJET = {
    "hooks": {
        "Stop": [{"hooks": [{"type": "command", "command": "uv run --no-sync python .claude/cost-kit/hook_stop.py",
                             "timeout": 300}]}]
    }
}  # fmt: skip


def journal(msg: str) -> None:
    ligne = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(ligne, flush=True)
    DONNEES.mkdir(parents=True, exist_ok=True)
    with VERROU_ECRITURE, EVENEMENTS.open("a", encoding="utf-8") as f:
        f.write(ligne + "\n")


def effacer(chemin: Path) -> None:
    def _rw(fonction, p, _exc):  # type: ignore[no-untyped-def]
        os.chmod(p, stat.S_IWRITE)
        fonction(p)

    if chemin.exists():
        shutil.rmtree(chemin, onerror=_rw)


def lancer(cmd: list[str], cwd: Path, timeout: int, env: dict | None = None, entree: str | None = None):
    p = subprocess.Popen(
        cmd, cwd=cwd, env=env, stdin=subprocess.PIPE if entree is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
    )  # fmt: skip
    try:
        sortie, erreur = p.communicate(entree, timeout=timeout)
        return p.returncode, sortie, erreur, False
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        sortie, erreur = p.communicate()
        return -9, sortie or "", erreur or "", True


def chemin_sans_gh() -> str:
    return os.pathsep.join(d for d in os.environ.get("PATH", "").split(os.pathsep) if "github cli" not in d.lower())


def env_enfant() -> dict:
    env = {
        k: v for k, v in os.environ.items()
        if not re.search(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", k, re.I)
    }  # fmt: skip
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PATH"] = chemin_sans_gh()
    env.pop("CLAUDE_CODE_EXPERIMENTAL_CODE_MODE", None)
    return env


def charger_meta(story: str) -> dict:
    return json.loads((CORPUS / story / "meta.json").read_text(encoding="utf-8"))


def ident(story: str, bras: str, rep: int) -> str:
    return f"{story}-{bras}{rep}"


# ---------------------------------------------------------------- charge du poste (Windows, stdlib)
class _Mem(ctypes.Structure):
    _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD), ("ullTotalPhys", ctypes.c_uint64),
                ("ullAvailPhys", ctypes.c_uint64), ("ullTotalPageFile", ctypes.c_uint64),
                ("ullAvailPageFile", ctypes.c_uint64), ("ullTotalVirtual", ctypes.c_uint64),
                ("ullAvailVirtual", ctypes.c_uint64), ("ullAvailExtendedVirtual", ctypes.c_uint64)]  # fmt: skip


class _Perf(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("CommitTotal", ctypes.c_size_t), ("CommitLimit", ctypes.c_size_t),
                ("CommitPeak", ctypes.c_size_t), ("PhysicalTotal", ctypes.c_size_t),
                ("PhysicalAvailable", ctypes.c_size_t), ("SystemCache", ctypes.c_size_t),
                ("KernelTotal", ctypes.c_size_t), ("KernelPaged", ctypes.c_size_t),
                ("KernelNonpaged", ctypes.c_size_t), ("PageSize", ctypes.c_size_t),
                ("HandleCount", wintypes.DWORD), ("ProcessCount", wintypes.DWORD),
                ("ThreadCount", wintypes.DWORD)]  # fmt: skip


def _temps_systeme() -> tuple[int, int]:
    inactif, noyau, util = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(inactif), ctypes.byref(noyau), ctypes.byref(util))

    def v(f: wintypes.FILETIME) -> int:
        return (f.dwHighDateTime << 32) | f.dwLowDateTime

    return v(inactif), v(noyau) + v(util)


def memoire() -> tuple[float, float]:
    """Mémoire libre (Go) et mémoire non paginée du noyau (Go)."""
    m = _Mem()
    m.dwLength = ctypes.sizeof(_Mem)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    p = _Perf()
    p.cb = ctypes.sizeof(_Perf)
    ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(p), p.cb)
    return m.ullAvailPhys / 2**30, p.KernelNonpaged * p.PageSize / 2**30


class Etat:
    """Places du lot, runs en cours, repli 3 → 2 et alertes, partagés entre le relevé de charge et les travailleurs."""

    def __init__(self, places: int) -> None:
        self.places = places
        self.en_cours: dict[str, float] = {}
        self.verrou = threading.Lock()
        self.fini = threading.Event()
        self.coupes = 0
        self.alerte_noyau = False

    def replier(self, raison: str) -> None:
        with self.verrou:
            if self.places > 2:
                self.places = 2
                journal(f"REPLI à 2 runs à la fois : {raison}")


def releve_charge(etat: Etat, periode: int = 30) -> None:
    i0, t0 = _temps_systeme()
    cpu_haut_depuis: float | None = None
    mem_basse_depuis: float | None = None
    while not etat.fini.wait(periode):
        i1, t1 = _temps_systeme()
        cpu = 100.0 * (1 - (i1 - i0) / (t1 - t0)) if t1 > t0 else 0.0
        i0, t0 = i1, t1
        libre, noyau = memoire()
        maintenant = time.time()
        with etat.verrou:
            en_cours = sorted(etat.en_cours)
            places = etat.places
        ligne = {"t": datetime.now().astimezone().isoformat(timespec="seconds"), "cpu": round(cpu, 1),
                 "libre_go": round(libre, 2), "noyau_np_go": round(noyau, 2), "en_cours": en_cours, "places": places}  # fmt: skip
        with VERROU_ECRITURE, CHARGE_JSONL.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne) + "\n")
        cpu_haut_depuis = (cpu_haut_depuis or maintenant) if cpu > 90 else None
        mem_basse_depuis = (mem_basse_depuis or maintenant) if libre < 3 else None
        if cpu_haut_depuis and maintenant - cpu_haut_depuis >= 600:
            etat.replier("processeur au-dessus de 90 % pendant 10 min")
        if mem_basse_depuis and maintenant - mem_basse_depuis >= 300:
            etat.replier("mémoire libre sous 3 Go pendant plus de 5 min")
        if noyau > 3 and not etat.alerte_noyau:
            etat.alerte_noyau = True
            journal(f"ALERTE mémoire non paginée du noyau à {noyau:.2f} Go (> 3 Go) : arrêt des lancements")


# ---------------------------------------------------------------- préparation
def preparer(story: str, cible: Path) -> str:
    meta = charger_meta(story)
    effacer(cible)
    cible.mkdir(parents=True)
    arch = subprocess.Popen(["git", "-C", str(DEPOT), "archive", meta["base"]], stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", str(cible)], stdin=arch.stdout, check=True)
    arch.wait()
    effacer(cible / ".claude")
    for nom in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"):
        (cible / nom).unlink(missing_ok=True)
    for chemin in meta["tests_caches"]:
        (cible / chemin).unlink(missing_ok=True)
    shutil.copyfile(ICI / "claude_md_t19.md", cible / "CLAUDE.md")
    kit = cible / ".claude" / "cost-kit"
    kit.mkdir(parents=True)
    controle = subprocess.run(["git", "-C", str(KIT), "cat-file", "blob", KIT_CONTROLE_REV], capture_output=True, check=True)
    (kit / "controle_rapide.py").write_bytes(controle.stdout)
    shutil.copyfile(ICI / "hook_stop.py", kit / "hook_stop.py")
    (cible / ".claude" / "settings.json").write_text(json.dumps(REGLAGES_PROJET, indent=2), encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=cible, check=True)
    with (cible / ".git" / "info" / "exclude").open("a", encoding="utf-8") as f:
        f.write("\n.claude/cost-kit/journal.jsonl\n.claude/cost-kit/.blocages\n")
    subprocess.run(["git", *GIT_ID, "add", "-A"], cwd=cible, check=True, capture_output=True)
    subprocess.run(["git", *GIT_ID, "commit", "-qm", "etat initial"], cwd=cible, check=True)
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=cible, capture_output=True, text=True).stdout.strip()
    r = subprocess.run([UV, "sync", "--frozen"], cwd=cible, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("uv sync a échoué : " + r.stderr[-500:])
    return sha


# ---------------------------------------------------------------- mesures
def compter_pytest(texte: str) -> dict:
    def n(mot: str) -> int:
        m = re.search(rf"(\d+) {mot}", texte)
        return int(m.group(1)) if m else 0

    return {
        "passed": n("passed"), "failed": n("failed"), "errors": n("errors?"), "skipped": n("skipped"),
        "collection_error": "error collecting" in texte.lower(),
    }  # fmt: skip


def pytest(cible: Path, args: list[str], timeout: int = 900) -> dict:
    cmd = [UV, "run", "--no-sync", "pytest", "-q", "--tb=line", "-rfE", "-p", "no:cacheprovider", *args]
    t0 = time.time()
    code, sortie, _erreur, expire = lancer(cmd, cible, timeout, env=env_enfant())
    res = compter_pytest(sortie)
    res["echecs"] = sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+)", sortie, re.M)))[:40]
    res.update({"code": code, "expire": expire, "duree_s": round(time.time() - t0, 1), "fin": sortie[-1500:]})
    return res


def metriques_transcription(chemin: Path | None) -> dict:
    """Appels, tokens, outils, contexte, et répartition en caractères de la sortie par type de bloc."""
    if chemin is None or not chemin.exists():
        return {}
    vus: dict[str, dict] = {}
    outils: dict[str, int] = {}
    blocs_vus: set = set()
    ordre: list[str] = []
    car = {"write_edit": 0, "bash": 0, "texte": 0, "lecture": 0, "autres": 0}
    with chemin.open(encoding="utf-8") as f:
        for ligne in f:
            try:
                o = json.loads(ligne)
            except ValueError:
                continue
            if o.get("type") != "assistant":
                continue
            m = o.get("message") or {}
            mid = m.get("id") or o.get("uuid")
            u = m.get("usage") or {}
            if mid not in vus:
                ordre.append(mid)
            vus[mid] = {"model": m.get("model"), "usage": u}
            for bloc in m.get("content") or []:
                if not isinstance(bloc, dict):
                    continue
                cle = bloc.get("id") or (mid, json.dumps(bloc, ensure_ascii=False)[:200])
                if cle in blocs_vus:
                    continue
                blocs_vus.add(cle)
                if bloc.get("type") == "text":
                    car["texte"] += len(bloc.get("text") or "")
                elif bloc.get("type") in ("tool_use", "server_tool_use"):
                    nom = bloc.get("name", "?")
                    outils[nom] = outils.get(nom, 0) + 1
                    n = len(json.dumps(bloc.get("input") or {}, ensure_ascii=False))
                    if nom in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
                        car["write_edit"] += n
                    elif nom == "Bash":
                        car["bash"] += n
                    elif nom in ("Read", "Grep", "Glob"):
                        car["lecture"] += n
                    else:
                        car["autres"] += n
    tot = {"input": 0, "cache_creation": 0, "cache_read": 0, "output": 0}
    ctx: list[int] = []
    for mid in ordre:
        u = vus[mid]["usage"]
        tot["input"] += u.get("input_tokens", 0) or 0
        tot["cache_creation"] += u.get("cache_creation_input_tokens", 0) or 0
        tot["cache_read"] += u.get("cache_read_input_tokens", 0) or 0
        tot["output"] += u.get("output_tokens", 0) or 0
        ctx.append((u.get("input_tokens", 0) or 0) + (u.get("cache_creation_input_tokens", 0) or 0)
                   + (u.get("cache_read_input_tokens", 0) or 0))  # fmt: skip
    estime = sum(tot[k] * PRIX[k] for k in PRIX) / 1e6
    return {
        "appels": len(ordre), "tokens": tot, "outils": outils, "ctx_premier": ctx[0] if ctx else 0,
        "ctx_max": max(ctx) if ctx else 0, "caracteres_sortie": car, "cout_estime_usd": round(estime, 4),
    }  # fmt: skip


def trouver_transcription(session_id: str) -> Path | None:
    for p in (Path.home() / ".claude" / "projects").glob(f"*/{session_id}.jsonl"):
        return p
    return None


def journal_stop(cible: Path) -> dict:
    j = cible / ".claude" / "cost-kit" / "journal.jsonl"
    lignes = [json.loads(x) for x in j.read_text(encoding="utf-8").splitlines() if x.strip()] if j.exists() else []
    return {"declenchements": len(lignes), "echecs": sum(1 for x in lignes if x["code"] != 0),
            "codes": [x["code"] for x in lignes]}  # fmt: skip


def analyser_patch(patch: str) -> dict:
    """Lignes ajoutées et supprimées, dans le code et dans les tests ; fonctions de test ajoutées."""
    res = {"src_plus": 0, "src_moins": 0, "tests_plus": 0, "tests_moins": 0, "autres_plus": 0, "fonctions_test": 0}
    fichier = ""
    for ligne in patch.splitlines():
        if ligne.startswith("+++ "):
            fichier = ligne[6:] if ligne.startswith("+++ b/") else ""
            continue
        if ligne.startswith("--- ") or not fichier:
            continue
        zone = "tests" if fichier.startswith("tests/") else ("src" if fichier.startswith("src/") else "autres")
        if ligne.startswith("+"):
            if zone == "autres":
                res["autres_plus"] += 1
            else:
                res[f"{zone}_plus"] += 1
            if zone == "tests" and re.match(r"^\+\s*(async\s+)?def test_", ligne):
                res["fonctions_test"] += 1
        elif ligne.startswith("-") and zone != "autres":
            res[f"{zone}_moins"] += 1
    return res


def classer(e: dict) -> str:
    if e.get("expire"):
        return "coupe_temps"
    if e.get("subtype") == "error_max_budget_usd":
        return "plafond_budget"
    texte = (e.get("resultat_debut") or "") + (e.get("stderr_fin") or "")
    if e.get("cout_usd") is None or (e.get("is_error") and re.search(r"API Error|overloaded|rate.?limit|5\d\d|ECONN|timed? ?out", texte, re.I)):
        return "erreur_api"
    if not e.get("commit_fait") or not (e.get("cache") or {}).get("passed"):
        return "echec_tache"
    return "ok"


# ---------------------------------------------------------------- exécution
def commande(bras: str, session: str) -> list[str]:
    return [
        CLAUDE, "-p", "--model", MODELE, "--effort", "medium", "--output-format", "json",
        "--permission-mode", "acceptEdits", "--allowedTools", *AUTORISES,
        "--tools", OUTILS, "--setting-sources", "project,local", "--strict-mcp-config",
        "--settings", json.dumps(REGLAGES), "--session-id", session, "--max-budget-usd", BUDGET_USD,
        "--agents", json.dumps({"dev-story": {
            "description": "Implémente une story bien cadrée, avec tests et commit.",
            "prompt": AGENTS[bras].read_text(encoding="utf-8"),
            "tools": OUTILS.split(","),
        }}, ensure_ascii=False), "--agent", "dev-story",
    ]  # fmt: skip


def executer(story: str, bras: str, rep: int, sonde: bool = False, etat: Etat | None = None) -> dict:
    meta = charger_meta(story)
    rid = ident(story, bras, rep) + ("-sonde" if sonde else "")
    cible = Path(os.path.realpath(REJEU)) / rid
    sha0 = preparer(story, cible)
    spec = (CORPUS / story / "spec.md").read_text(encoding="utf-8")
    spec += "\n" + (CORPUS / story / "interface.md").read_text(encoding="utf-8")
    session = str(uuid.uuid4())
    debut = datetime.now().astimezone()
    if etat:
        with etat.verrou:
            autres_au_debut = sorted(etat.en_cours)
            etat.en_cours[rid] = time.time()
    else:
        autres_au_debut = []
    t0 = time.time()
    try:
        code, sortie, erreur, expire = lancer(commande(bras, session), cible, TIMEOUT_S, env=env_enfant(),
                                              entree=PROMPT + spec + (SONDE if sonde else ""))  # fmt: skip
    finally:
        if etat:
            with etat.verrou:
                etat.en_cours.pop(rid, None)
    duree = round(time.time() - t0, 1)
    fin = datetime.now().astimezone()
    (DONNEES / "brut").mkdir(parents=True, exist_ok=True)
    (DONNEES / "brut" / f"{rid}.json").write_text(sortie or "", encoding="utf-8")
    brut: dict = {}
    try:
        brut = json.loads(sortie)
    except ValueError:
        pass
    transcription = trouver_transcription(session)
    resultat = brut.get("result") or ""
    enreg: dict = {
        "id": rid, "story": story, "bras": bras, "rep": rep, "sonde": sonde, "modele": MODELE,
        "debut": debut.isoformat(timespec="seconds"), "fin": fin.isoformat(timespec="seconds"),
        "duree_mur_s": duree, "autres_au_debut": autres_au_debut, "code": code, "expire": expire,
        "session_id": session, "base": meta["base"], "budget_usd": float(BUDGET_USD),
        "cout_usd": brut.get("total_cost_usd"), "tours": brut.get("num_turns"),
        "is_error": brut.get("is_error"), "subtype": brut.get("subtype"),
        "usage": brut.get("usage"), "refus_permission": len(brut.get("permission_denials") or []),
        "refus_detail": [d.get("tool_input", {}).get("command", d.get("tool_name")) for d in (brut.get("permission_denials") or [])][:10],
        "resultat_debut": resultat[:400], "resultat_fin": resultat[-600:], "stderr_fin": erreur[-300:],
        "transcription": metriques_transcription(transcription),
        "claude_md_charge": bool(transcription) and '"type":"instructions"' in transcription.read_text(encoding="utf-8", errors="replace"),
        "controle_rapide": journal_stop(cible),
        "consigne_sha256": __import__("hashlib").sha256(AGENTS[bras].read_bytes()).hexdigest(),
    }  # fmt: skip
    if transcription:
        (SCRATCH / "_transcriptions").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(transcription, SCRATCH / "_transcriptions" / f"{rid}.jsonl")
    if sonde:
        marq = MARQUEURS[bras]
        enreg["sonde_marqueur_vu"] = (marq in resultat) if marq else ("AUCUN AJOUT" in resultat)
        return enreg
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=cible, capture_output=True, text=True).stdout.strip()
    enreg["commit_fait"] = head != sha0
    enreg["rapport_exploitable"] = bool(re.search(r"\b[0-9a-f]{7,40}\b", resultat)) and bool(
        re.search(r"statut|status|termin|fait|bloqu|done|ok\b", resultat, re.I))
    subprocess.run(["git", *GIT_ID, "add", "-A"], cwd=cible, capture_output=True)
    num = subprocess.run(["git", "diff", "--cached", "--numstat", sha0], cwd=cible, capture_output=True, text=True).stdout.splitlines()
    ajoutes = supprimes = 0
    fichiers: list[str] = []
    for ligne in num:
        a, s, chemin = ligne.split("\t", 2)
        fichiers.append(chemin)
        ajoutes += int(a) if a.isdigit() else 0
        supprimes += int(s) if s.isdigit() else 0
    patch = subprocess.run(["git", "diff", "--cached", sha0], cwd=cible, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    enreg["diff"] = {
        "fichiers": len(fichiers), "ajoutes": ajoutes, "supprimes": supprimes, "liste": fichiers[:30],
        "tests_ecrits": sum(1 for f in fichiers if f.startswith("tests/")),
        "src_ecrits": sum(1 for f in fichiers if f.startswith("src/")), **analyser_patch(patch),
    }  # fmt: skip
    (DONNEES / "patches").mkdir(parents=True, exist_ok=True)
    (DONNEES / "patches" / f"{rid}.diff").write_text(patch, encoding="utf-8", newline="\n")
    ruff = lancer([UV, "run", "--no-sync", "ruff", "check", "."], cible, 300, env=env_enfant())
    fmt = lancer([UV, "run", "--no-sync", "ruff", "format", "--check", "."], cible, 300, env=env_enfant())
    m = re.search(r"Found (\d+) error", ruff[1] + ruff[2])
    enreg["ruff_erreurs"] = int(m.group(1)) if m else (0 if ruff[0] == 0 else -1)
    m = re.search(r"(\d+) files? would be reformatted", fmt[1] + fmt[2])
    enreg["ruff_format_fichiers"] = int(m.group(1)) if m else (0 if fmt[0] == 0 else -1)
    for chemin in meta["tests_caches"]:
        (cible / chemin).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(CORPUS / story / "cache" / chemin, cible / chemin)
    cache_res = pytest(cible, meta["tests_caches"], 600)
    enreg["cache"] = cache_res
    enreg["total_ref"] = meta.get("total_ref")
    enreg["taux_cache"] = round(cache_res["passed"] / meta["total_ref"], 4) if meta.get("total_ref") else None
    enreg["classe"] = classer(enreg)
    if enreg["cout_usd"] is None:
        enreg["cout_estime_usd"] = (enreg["transcription"] or {}).get("cout_estime_usd")
    cible_jsonl = REJETES_JSONL if enreg["classe"] == "erreur_api" else RUNS_JSONL
    with VERROU_ECRITURE:
        DONNEES.mkdir(parents=True, exist_ok=True)
        with cible_jsonl.open("a", encoding="utf-8") as f:
            f.write(json.dumps(enreg, ensure_ascii=False) + "\n")
    return enreg


def lire(chemin: Path) -> list[dict]:
    if not chemin.exists():
        return []
    return [json.loads(x) for x in chemin.read_text(encoding="utf-8").splitlines() if x.strip()]


def cout_run(e: dict) -> float:
    return e.get("cout_usd") if e.get("cout_usd") is not None else (e.get("cout_estime_usd") or 0.0)


def cumul() -> float:
    """Tout ce qui a été dépensé, phase 0, runs rejetés et sondes comprises."""
    total = sum(cout_run(e) for e in lire(RUNS_JSONL) + lire(REJETES_JSONL))
    for p in (DONNEES / "sondes").glob("*.json") if (DONNEES / "sondes").exists() else []:
        total += json.loads(p.read_text(encoding="utf-8")).get("cout_usd") or 0
    return total


def resume(e: dict) -> str:
    tr = e.get("transcription") or {}
    return (
        f"{e['id']}: {e.get('classe')} cout={e['cout_usd']} tours={e['tours']} mur={e['duree_mur_s']}s "
        f"ctx1={tr.get('ctx_premier')} ctxmax={tr.get('ctx_max')} sortie={tr.get('tokens', {}).get('output')} "
        f"cache={e.get('cache', {}).get('passed')}/{e.get('total_ref')} ruff={e.get('ruff_erreurs')}/{e.get('ruff_format_fichiers')} "
        f"stop={e['controle_rapide']['declenchements']}/{e['controle_rapide']['echecs']} claude_md={e.get('claude_md_charge')} "
        f"rapport={e.get('rapport_exploitable')} avec={e.get('autres_au_debut')}"
    )


def ecrire_plan(chemin: Path, graine: int = 25) -> None:
    rnd = random.Random(graine)
    blocs = [(s, r) for s in ("s32", "s42", "s64", "s78") for r in range(1, 6)]
    longs = [b for b in blocs if b[0] == "s64"]
    courts = [b for b in blocs if b[0] != "s64"]
    rnd.shuffle(longs)
    rnd.shuffle(courts)
    taches = []
    for i, (s, r) in enumerate(longs + courts, 1):
        ordre = list(BRAS)
        rnd.shuffle(ordre)
        taches += [{"bloc": i, "story": s, "rep": r, "bras": b} for b in ordre]
    chemin.write_text(json.dumps(taches, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(taches)} runs, {len(longs) + len(courts)} blocs, graine {graine} -> {chemin}")


def lot(plan: Path, maximum: int, plafond: float, arret: datetime | None) -> None:
    taches = json.loads(plan.read_text(encoding="utf-8"))
    faits = {e["id"] for e in lire(RUNS_JSONL)}
    file = [t for t in taches if ident(t["story"], t["bras"], t["rep"]) not in faits]
    blocs_commences = {t["bloc"] for t in taches if ident(t["story"], t["bras"], t["rep"]) in faits}
    fin_blocs = f"arrêt des nouveaux blocs à {arret:%H:%M}" if arret else "sans arrêt à heure fixe"
    journal(f"LOT {len(file)} runs à faire sur {len(taches)} ; cumul {cumul():.2f} $ ; places {maximum} ; {fin_blocs}")
    etat = Etat(maximum)
    sonde = threading.Thread(target=releve_charge, args=(etat,), daemon=True)
    sonde.start()
    rejeux: dict[str, int] = {}
    travailleurs: list[threading.Thread] = []
    verrou_file = threading.Lock()

    def travail(t: dict) -> None:
        rid = ident(t["story"], t["bras"], t["rep"])
        try:
            e = executer(t["story"], t["bras"], t["rep"], etat=etat)
            journal(resume(e) + f" | cumul {cumul():.2f} $")
            if e["classe"] == "coupe_temps":
                etat.coupes += 1
                etat.replier(f"run {rid} coupé à {TIMEOUT_S} s")
            if e["classe"] == "erreur_api" and rejeux.get(rid, 0) < 2:
                rejeux[rid] = rejeux.get(rid, 0) + 1
                with verrou_file:
                    file.append(t)
                journal(f"{rid} : erreur d'API, rejoué (essai {rejeux[rid] + 1})")
        except Exception as exc:  # noqa: BLE001
            journal(f"{rid}: ECHEC BANC {exc!r}")

    while True:
        travailleurs = [w for w in travailleurs if w.is_alive()]
        with verrou_file:
            vide = not file
        if vide and not travailleurs:
            break
        with etat.verrou:
            places = etat.places
        if vide or len(travailleurs) >= places or etat.alerte_noyau:
            if etat.alerte_noyau and not travailleurs:
                break
            time.sleep(5)
            continue
        with verrou_file:
            t = file[0]
            if arret and datetime.now() >= arret and t["bloc"] not in blocs_commences:
                restants = [x for x in file if x["bloc"] in blocs_commences]
                if len(restants) != len(file):
                    journal(f"ARRÊT À HEURE FIXE : {len(file) - len(restants)} runs de blocs non commencés abandonnés")
                file[:] = restants
                continue
            prevu = cumul() + len(travailleurs) * float(BUDGET_USD)
            if prevu + float(BUDGET_USD) > plafond:
                journal(f"PLAFOND : {prevu:.2f} $ engagés, {plafond} $ max ; plus de lancement")
                file.clear()
                continue
            file.pop(0)
            blocs_commences.add(t["bloc"])
        w = threading.Thread(target=travail, args=(t,), daemon=True)
        w.start()
        travailleurs.append(w)
        time.sleep(20)  # étale les préparations (uv sync) des lancements simultanés
    etat.fini.set()
    journal(f"FIN DU LOT ; cumul {cumul():.2f} $")


def sonde_kit() -> None:
    """Premier appel de chaque consigne du kit (« Reply with exactly: OK ») : contexte fixe et coût."""
    dossier = RACINE / "sonde-kit"
    effacer(dossier)
    dossier.mkdir(parents=True)
    shutil.copyfile(ICI / "claude_md_t19.md", dossier / "CLAUDE.md")
    subprocess.run(["git", "init", "-q"], cwd=dossier, check=True)
    res = {}
    for nom in ("dev-story", "second-avis", "reviewer"):
        texte = subprocess.run(["git", "-C", str(KIT), "cat-file", "blob", f"{KIT_TAG}:agents/{nom}.md"],
                               capture_output=True, check=True).stdout.decode("utf-8")  # fmt: skip
        entete = re.match(r"^---\n([\s\S]*?)\n---\s*", texte)
        corps = texte[entete.end():] if entete else texte
        champs = dict(re.findall(r"^(\w+):\s*(.+)$", entete.group(1), re.M)) if entete else {}
        modele = {"sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5", "opus": "claude-opus-5-5"}.get(champs.get("model", "sonnet"), MODELE)
        outils = [o.strip() for o in champs.get("tools", OUTILS).split(",") if o.strip() not in ("LSP", "PowerShell")]
        session = str(uuid.uuid4())
        cmd = [CLAUDE, "-p", "--model", modele, "--effort", champs.get("effort", "medium"), "--output-format", "json",
               "--tools", ",".join(outils), "--setting-sources", "project,local", "--strict-mcp-config",
               "--settings", json.dumps(REGLAGES), "--session-id", session, "--max-budget-usd", "0.2",
               "--agents", json.dumps({nom: {"description": nom, "prompt": corps, "tools": outils}}, ensure_ascii=False),
               "--agent", nom]  # fmt: skip
        code, sortie, erreur, _ = lancer(cmd, dossier, 300, env=env_enfant(), entree="Reply with exactly: OK")
        brut = json.loads(sortie) if sortie.strip().startswith("{") else {}
        tr = metriques_transcription(trouver_transcription(session))
        res[nom] = {"modele": modele, "outils": outils, "octets_consigne": len(corps.encode()), "code": code,
                    "cout_usd": brut.get("total_cost_usd"), "resultat": (brut.get("result") or "")[:80],
                    "ctx_premier": tr.get("ctx_premier"), "tokens": tr.get("tokens"), "stderr": erreur[-200:]}  # fmt: skip
        print(nom, json.dumps(res[nom], ensure_ascii=False), flush=True)
    (DONNEES / "sondes").mkdir(parents=True, exist_ok=True)
    (DONNEES / "sondes" / "sonde_kit.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("plan")
    sp.add_parser("sonde-kit")
    u = sp.add_parser("run")
    u.add_argument("story")
    u.add_argument("bras", choices=BRAS)
    u.add_argument("rep", type=int)
    s = sp.add_parser("sonde")
    s.add_argument("story")
    s.add_argument("bras", choices=BRAS)
    lt = sp.add_parser("lot")
    lt.add_argument("plan", type=Path)
    lt.add_argument("--max", type=int, default=3)
    lt.add_argument("--plafond", type=float, default=44.0)
    lt.add_argument("--arret", help="HH:MM : plus de nouveau bloc après cette heure (aujourd'hui)")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    if a.cmd == "plan":
        ecrire_plan(ICI / "plan_t25.json")
    elif a.cmd == "sonde-kit":
        sonde_kit()
    elif a.cmd == "run":
        print(resume(executer(a.story, a.bras, a.rep)))
    elif a.cmd == "sonde":
        e = executer(a.story, a.bras, 0, sonde=True)
        (DONNEES / "sondes").mkdir(parents=True, exist_ok=True)
        (DONNEES / "sondes" / f"{e['id']}.json").write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k: e.get(k) for k in ("id", "cout_usd", "tours", "sonde_marqueur_vu", "claude_md_charge",
                                                 "resultat_debut")}, ensure_ascii=False, indent=1))  # fmt: skip
        print("ctx_premier", (e.get("transcription") or {}).get("ctx_premier"))
    else:
        arret = None
        if a.arret:
            h, m = map(int, a.arret.split(":"))
            arret = datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
        lot(a.plan, a.max, a.plafond, arret)
    return 0


if __name__ == "__main__":
    sys.exit(main())
