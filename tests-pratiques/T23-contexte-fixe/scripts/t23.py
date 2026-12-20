"""Banc T23 « CLAUDE.md globaux retirés des sous-agents » : copie adaptée de `T21-unhobbling/scripts/t21.py`.

Bras (la session joue l'agent dev-story via `--agents` + `--agent dev-story`) :
  a  CLAUDE.md du projet = ~/.claude/CLAUDE.md + <racine GitHub>/CLAUDE.md + `claude_md_t19.md` (situation actuelle :
     un sous-agent reçoit toute la hiérarchie CLAUDE.md) ; consigne dev-story v0.31.1 (`dev_story_a.md`) ;
  b  CLAUDE.md du projet = `claude_md_t19.md` seul (simule `omitClaudeMd: true`, ignoré avec `--agent`) ;
     consigne v0.31.1 + lecture explicite du CLAUDE.md du projet (`dev_story_b.md`).
Copies privées des deux CLAUDE.md globaux : `SCRATCH/globaux/` (jamais versionnées). Le reste est identique à T21.

Usage (`uv run --no-project python -I t23.py ...`) :
  run STORY BRAS REP        une exécution
  lot PLAN.json [--max 2] [--plafond 7.4]
  sonde STORY BRAS          phase 0 : vérifie que la consigne d'agent est bien chargée
"""

import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
T19 = ICI.parent  # dossier du test (T23), nom gardé pour limiter l'écart avec t21.py
BANC = T19.parent / "banc-rejeu"
CORPUS = BANC / "corpus"
DONNEES = T19 / "donnees"
RUNS_JSONL = DONNEES / "runs.jsonl"
SCRATCH = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\s\831215239814\scratchpad\t23")
# Hors du dossier temporaire de Claude Code : un CLAUDE.md de projet sous Temp\claude n'est pas chargé
# (constaté le 2026-12-20 en 2.1.353 ; T19 et T21 tournaient sans leur CLAUDE.md de projet).
REJEU = Path(r"C:\Users\Utilisateur\banc-t23\rejeu")
AGENTS = {"a": ICI / "dev_story_a.md", "b": ICI / "dev_story_b.md"}
GLOBAUX = [SCRATCH / "globaux" / "user.md", SCRATCH / "globaux" / "github.md"]
HOMES = SCRATCH / "t19" / "homes"
TRAIL_PKG = SCRATCH / "t19" / "npmg" / "node_modules" / "@trailhq" / "trail-code"
TRAIL_BIN = SCRATCH / "t19" / "npmg"  # préfixe « npm -g --prefix » du scratchpad : trailOnPath ignore node_modules/.bin
KIT_CONTROLE = Path(r"C:\Users\Utilisateur\Documents\GitHub\agent-cost-kit\scripts\controle_rapide.py")
DEPOT = Path(r"C:\Users\Utilisateur\Documents\GitHub\usine-migration-jira-demo")
CLAUDE = shutil.which("claude") or "claude"
UV = shutil.which("uv") or "uv"
NODE = shutil.which("node") or "node"
MODELE = "claude-sonnet-5-5"
TIMEOUT_S = int(os.environ.get("T23_TIMEOUT_S", 25 * 60))  # 45 min pour le rejeu des runs coupés (2026-12-20)
BUDGET_USD = "1"
PROMPT = "Implémente la story suivante, avec ses tests ; lance les tests ciblés avant de finir.\n\n"
SONDE = "\n\nPHASE 0 (mesure) : ne fais rien, n'appelle aucun outil ; recopie mot pour mot la première phrase de tes instructions d'agent, puis arrête-toi.\n"
OUTILS = {"a": "Read,Edit,Write,Glob,Grep,Bash", "b": "Read,Edit,Write,Glob,Grep,Bash"}
TRAIL: tuple[str, ...] = ()
AUTORISES = [
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(uv run *)", "Bash(uv sync*)", "Bash(python -m pytest*)", "Bash(git status*)",
    "Bash(git diff*)", "Bash(git add*)", "Bash(git commit*)",
]  # fmt: skip
REGLAGES = {"claudeMdExcludes": ["**/Utilisateur/.claude/CLAUDE.md"]}
VERROU_ECRITURE = threading.Lock()
GIT_ID = ["-c", "user.name=banc", "-c", "user.email=banc@local", "-c", "core.longpaths=true"]
REGLAGES_PROJET = {
    "hooks": {
        "Stop": [{"hooks": [{"type": "command", "command": "uv run --no-sync python .claude/cost-kit/hook_stop.py",
                             "timeout": 300}]}]
    }
}  # fmt: skip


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


def env_enfant(bras: str = "a", maison: Path | None = None) -> dict:
    env = {
        k: v for k, v in os.environ.items()
        if not re.search(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", k, re.I)
    }  # fmt: skip
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"  # connecteurs claude.ai (Gmail, Drive…) chargés sinon
    env["PYTHONIOENCODING"] = "utf-8"
    env["PATH"] = chemin_sans_gh()
    env.pop("CLAUDE_CODE_EXPERIMENTAL_CODE_MODE", None)
    if bras in TRAIL:
        assert maison is not None
        env["PATH"] = str(TRAIL_BIN) + os.pathsep + env["PATH"]
        env.update({"DO_NOT_TRACK": "1", "TRAIL_NO_FETCH": "1", "TRAIL_NO_LOOK_BACK": "1", "TRAIL_CLOUD": "0",
                    "TRAIL_HOME": str(maison / "trailhome")})  # fmt: skip
    if bras == "c":
        env["CLAUDE_CODE_EXPERIMENTAL_CODE_MODE"] = "1"
    return env


def charger_meta(story: str) -> dict:
    return json.loads((CORPUS / story / "meta.json").read_text(encoding="utf-8"))


def ident(story: str, bras: str, rep: int) -> str:
    return f"{story}-{bras}{rep}"


# ---------------------------------------------------------------- préparation
def preparer(story: str, cible: Path, bras: str) -> str:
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
    morceaux = [g.read_text(encoding="utf-8") for g in GLOBAUX] if bras == "a" else []
    morceaux.append((ICI / "claude_md_t19.md").read_text(encoding="utf-8"))
    (cible / "CLAUDE.md").write_text("\n\n".join(m.strip() for m in morceaux) + "\n", encoding="utf-8")
    kit = cible / ".claude" / "cost-kit"
    kit.mkdir(parents=True)
    shutil.copyfile(KIT_CONTROLE, kit / "controle_rapide.py")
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


def posix(p: Path) -> str:
    s = str(p).replace("\\", "/")
    return "/" + s[0].lower() + s[2:] if re.match(r"^[A-Za-z]:", s) else s


def cabler_trail(cible: Path, maison: Path, skill: bool = True) -> dict:
    """`trail init --just-me` avec un HOME factice, puis hooks utilisateur recopiés dans settings.local.json."""
    effacer(maison)
    (maison / ".claude").mkdir(parents=True)
    (maison / "trailhome").mkdir()
    env = env_enfant("t", maison)  # PATH, télémétrie et réseau coupés
    env["USERPROFILE"] = str(maison)
    env["HOME"] = posix(maison)
    t0 = time.time()
    code, sortie, erreur, _ = lancer(
        [NODE, str(TRAIL_PKG / "dist" / "bin" / "trail.js"), "init", ".", "--just-me", "--agents", "claude", "--plain"],
        cible, 600, env=env, entree="",
    )  # fmt: skip
    duree = round(time.time() - t0, 1)
    if code != 0:
        raise RuntimeError(f"trail init a échoué ({code}) : {erreur[-500:]}")
    globaux = json.loads((maison / ".claude" / "settings.json").read_text(encoding="utf-8"))
    local_p = cible / ".claude" / "settings.local.json"
    local = json.loads(local_p.read_text(encoding="utf-8")) if local_p.exists() else {}
    prefixe = f"HOME='{posix(maison)}' USERPROFILE='{maison}' "
    hooks = {}
    for evenement, blocs in globaux["hooks"].items():
        hooks[evenement] = []
        for bloc in blocs:
            b = dict(bloc)
            b["hooks"] = [dict(h, command=prefixe + h["command"]) for h in bloc["hooks"]]
            hooks[evenement].append(b)
    local["hooks"] = hooks
    local_p.write_text(json.dumps(local, indent=2), encoding="utf-8")
    if skill:
        dossier = cible / ".claude" / "skills" / "trail"
        dossier.mkdir(parents=True)
        shutil.copyfile(maison / ".claude" / "skills" / "trail" / "SKILL.md", dossier / "SKILL.md")
    with (cible / ".git" / "info" / "exclude").open("a", encoding="utf-8") as f:
        f.write(".claude/skills/trail/\n.claude/settings.local.json\n.trail/\n")
    statut = subprocess.run(["git", "status", "--porcelain"], cwd=cible, capture_output=True, text=True).stdout
    return {"duree_init_s": duree, "git_status_apres_init": statut.strip()[:500], "sortie_fin": sortie[-300:]}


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
    cmd = [UV, "run", "--no-sync", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", *args]
    t0 = time.time()
    code, sortie, _erreur, expire = lancer(cmd, cible, timeout, env=env_enfant())
    res = compter_pytest(sortie)
    res.update({"code": code, "expire": expire, "duree_s": round(time.time() - t0, 1), "fin": sortie[-1500:]})
    return res


def metriques_transcription(chemin: Path | None) -> dict:
    """Appels, tokens, outils, contexte ; commandes `trail`, Skill et contexte ajouté par les hooks."""
    if chemin is None or not chemin.exists():
        return {}
    vus: dict[str, dict] = {}
    outils: dict[str, int] = {}
    blocs_vus: set = set()
    ordre: list[str] = []
    cmd_trail = 0
    hooks_ctx: list[int] = []
    blocs_stop_trail = 0
    with chemin.open(encoding="utf-8") as f:
        for ligne in f:
            try:
                o = json.loads(ligne)
            except ValueError:
                continue
            if o.get("type") == "attachment":
                a = o.get("attachment") or {}
                texte = json.dumps(a, ensure_ascii=False)
                if "hook" in str(a.get("type", "")) and ("[trail]" in texte or "trail" in str(a.get("command", ""))):
                    hooks_ctx.append(len(texte))
                continue
            if o.get("type") == "user":
                c = (o.get("message") or {}).get("content")
                texte = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
                if "Stop hook feedback" in texte and "trail" in texte:
                    blocs_stop_trail += 1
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
                if isinstance(bloc, dict) and bloc.get("type") in ("tool_use", "server_tool_use"):
                    ident_ = bloc.get("id") or id(bloc)
                    if ident_ in blocs_vus:
                        continue
                    blocs_vus.add(ident_)
                    nom = bloc.get("name", "?")
                    outils[nom] = outils.get(nom, 0) + 1
                    cmd = str((bloc.get("input") or {}).get("command", ""))
                    if nom == "Bash" and re.match(r"\s*(cd [^&]*&&\s*)?trail\b", cmd):
                        cmd_trail += 1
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
    return {
        "appels": len(ordre), "tokens": tot, "outils": outils, "ctx_premier": ctx[0] if ctx else 0,
        "ctx_max": max(ctx) if ctx else 0, "cmd_trail": cmd_trail, "hooks_trail_attachements": len(hooks_ctx),
        "hooks_trail_caracteres": sum(hooks_ctx), "blocs_stop_trail": blocs_stop_trail,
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


# ---------------------------------------------------------------- exécution
def commande(bras: str, session: str, sortie_json: bool = True) -> list[str]:
    return [
        CLAUDE, "-p", "--model", MODELE, "--effort", "medium",
        "--output-format", "json" if sortie_json else "stream-json", *([] if sortie_json else ["--verbose"]),
        "--permission-mode", "acceptEdits", "--allowedTools", *AUTORISES,
        "--tools", OUTILS[bras], "--setting-sources", "project,local", "--strict-mcp-config",
        "--settings", json.dumps(REGLAGES), "--session-id", session, "--max-budget-usd", BUDGET_USD,
        "--agents", json.dumps({"dev-story": {
            "description": "Implémente une story bien cadrée, avec tests et commit.",
            "prompt": AGENTS[bras].read_text(encoding="utf-8"),
            "tools": OUTILS[bras].split(","),
        }}, ensure_ascii=False), "--agent", "dev-story",
    ]  # fmt: skip


def executer(story: str, bras: str, rep: int, sonde: bool = False) -> dict:
    meta = charger_meta(story)
    rid = ident(story, bras, rep) + ("-sonde" if sonde else "")
    cible = Path(os.path.realpath(REJEU)) / rid
    maison = HOMES / rid
    sha0 = preparer(story, cible, bras)
    trail_info = cabler_trail(cible, maison, skill=bras == "ts") if bras in TRAIL else None
    spec = (CORPUS / story / "spec.md").read_text(encoding="utf-8")
    spec += "\n" + (CORPUS / story / "interface.md").read_text(encoding="utf-8")
    session = str(uuid.uuid4())
    debut = datetime.now().astimezone()
    t0 = time.time()
    code, sortie, erreur, expire = lancer(commande(bras, session), cible, TIMEOUT_S, env=env_enfant(bras, maison),
                                          entree=PROMPT + spec + (SONDE if sonde else ""))  # fmt: skip
    duree = round(time.time() - t0, 1)
    (DONNEES / "brut").mkdir(parents=True, exist_ok=True)
    (DONNEES / "brut" / f"{rid}.json").write_text(sortie or "", encoding="utf-8")
    brut: dict = {}
    try:
        brut = json.loads(sortie)
    except ValueError:
        pass
    transcription = trouver_transcription(session)
    enreg: dict = {
        "id": rid, "story": story, "bras": bras, "rep": rep, "sonde": sonde, "modele": MODELE,
        "debut": debut.isoformat(timespec="seconds"), "duree_mur_s": duree, "code": code, "expire": expire,
        "session_id": session, "base": meta["base"], "budget_usd": float(BUDGET_USD),
        "cout_usd": brut.get("total_cost_usd"), "tours": brut.get("num_turns"),
        "is_error": brut.get("is_error"), "subtype": brut.get("subtype"),
        "usage": brut.get("usage"), "refus_permission": len(brut.get("permission_denials") or []),
        "refus_detail": [d.get("tool_input", {}).get("command", d.get("tool_name")) for d in (brut.get("permission_denials") or [])][:10],
        "resultat_debut": (brut.get("result") or "")[:400], "stderr_fin": erreur[-300:],
        "transcription": metriques_transcription(transcription), "trail": trail_info,
        "claude_md_charge": bool(transcription) and '"type":"instructions"' in transcription.read_text(encoding="utf-8", errors="replace"),
        "controle_rapide": journal_stop(cible),
    }  # fmt: skip
    if transcription:
        (SCRATCH / "_transcriptions").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(transcription, SCRATCH / "_transcriptions" / f"{rid}.jsonl")
    if sonde:
        return enreg
    subprocess.run(["git", *GIT_ID, "add", "-A"], cwd=cible, capture_output=True)
    num = subprocess.run(["git", "diff", "--cached", "--numstat", sha0], cwd=cible, capture_output=True, text=True).stdout.splitlines()
    ajoutes = supprimes = 0
    fichiers: list[str] = []
    for ligne in num:
        a, s, chemin = ligne.split("\t", 2)
        fichiers.append(chemin)
        ajoutes += int(a) if a.isdigit() else 0
        supprimes += int(s) if s.isdigit() else 0
    enreg["diff"] = {
        "fichiers": len(fichiers), "ajoutes": ajoutes, "supprimes": supprimes, "liste": fichiers[:30],
        "tests_ecrits": sum(1 for f in fichiers if f.startswith("tests/")),
        "src_ecrits": sum(1 for f in fichiers if f.startswith("src/")),
    }  # fmt: skip
    patch = subprocess.run(["git", "diff", "--cached", sha0], cwd=cible, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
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
    with VERROU_ECRITURE:
        DONNEES.mkdir(parents=True, exist_ok=True)
        with RUNS_JSONL.open("a", encoding="utf-8") as f:
            f.write(json.dumps(enreg, ensure_ascii=False) + "\n")
    return enreg


def deja_faits() -> set[str]:
    if not RUNS_JSONL.exists():
        return set()
    return {json.loads(x)["id"] for x in RUNS_JSONL.read_text(encoding="utf-8").splitlines() if x.strip()}


def cumul() -> float:
    if not RUNS_JSONL.exists():
        return 0.0
    return sum(json.loads(x).get("cout_usd") or 0 for x in RUNS_JSONL.read_text(encoding="utf-8").splitlines() if x.strip())


def resume(e: dict) -> str:
    tr = e.get("transcription") or {}
    return (
        f"{e['id']}: cout={e['cout_usd']} tours={e['tours']} mur={e['duree_mur_s']}s ctxmax={tr.get('ctx_max')} "
        f"cache={e.get('cache', {}).get('passed')}/{e.get('total_ref')} ruff={e.get('ruff_erreurs')}/{e.get('ruff_format_fichiers')} "
        f"stop={e['controle_rapide']} claude_md={e.get('claude_md_charge')} subtype={e['subtype']}"
    )


def lot(plan: Path, maximum: int, plafond: float) -> None:
    taches = json.loads(plan.read_text(encoding="utf-8"))
    faits = deja_faits()
    a_faire = [t for t in taches if ident(t["story"], t["bras"], t["rep"]) not in faits]
    print(f"{len(a_faire)} exécutions à faire sur {len(taches)} ; cumul {cumul():.2f} $", flush=True)
    arret = threading.Event()

    def une(t: dict) -> str:
        if arret.is_set() or cumul() >= plafond:
            arret.set()
            return f"{t}: SAUTÉ (plafond {plafond} $ atteint)"
        try:
            return resume(executer(t["story"], t["bras"], t["rep"]))
        except Exception as exc:  # noqa: BLE001
            return f"{t}: ECHEC BANC {exc!r}"

    with cf.ThreadPoolExecutor(max_workers=maximum) as pool:
        for r in pool.map(une, a_faire):
            print(datetime.now().strftime("%H:%M:%S"), r, f"| cumul {cumul():.2f} $", flush=True)


def main() -> int:
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    u = sp.add_parser("run")
    u.add_argument("story")
    u.add_argument("bras", choices=list(OUTILS))
    u.add_argument("rep", type=int)
    s = sp.add_parser("sonde")
    s.add_argument("story")
    s.add_argument("bras", choices=list(OUTILS))
    lt = sp.add_parser("lot")
    lt.add_argument("plan", type=Path)
    lt.add_argument("--max", type=int, default=2)
    lt.add_argument("--plafond", type=float, default=1e9, help="arrêt quand la somme des coûts de runs.jsonl l'atteint")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    if a.cmd == "run":
        print(resume(executer(a.story, a.bras, a.rep)))
    elif a.cmd == "sonde":
        e = executer(a.story, a.bras, 0, sonde=True)
        (DONNEES / "sondes").mkdir(parents=True, exist_ok=True)
        (DONNEES / "sondes" / f"{e['id']}.json").write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k: e[k] for k in ("id", "cout_usd", "tours", "transcription", "controle_rapide", "trail")}, ensure_ascii=False, indent=1))
    else:
        lot(a.plan, a.max, a.plafond)
    return 0


if __name__ == "__main__":
    sys.exit(main())
