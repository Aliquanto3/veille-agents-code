"""Banc T24 caveman : copie adaptée de `T21-unhobbling/scripts/t21.py` (bras A de T21, consigne dev-story actuelle).

Bras (la session joue l'agent dev-story via `--agents` + `--agent dev-story`) :
  a  appel direct à l'API (référence) ;
  b  proxy `caveman-proxy serve` v5.1.0 en mode compress (profil max livré), serveur MCP `caveman-mcp`
     pour `caveman_retrieve` (sans lui, un abonnement passe sans compression), sans la CLI caveman ;
  r  même montage que b en mode record (phase 0 seulement : le proxy fait suivre sans transformer).

Le proxy et le MCP tournent avec un dossier maison vierge du scratchpad (`CAVEMAN_HOME`, `HOME`, `USERPROFILE`),
`DO_NOT_TRACK=1` et `CAVEMAN_OFFLINE=1`. Seul le processus `claude -p` du run reçoit `ANTHROPIC_BASE_URL`.
Un échantillonneur relève toutes les 2 s les connexions TCP du proxy et du MCP (`netstat -ano`).

Usage (`uv run --no-project python -I t24.py ...`) :
  run STORY BRAS REP        une exécution
  lot PLAN.json [--plafond 20]
  sonde STORY BRAS          phase 0 : montage (consigne, outil caveman_retrieve, passage par le proxy)
"""

import argparse
import ipaddress
import json
import os
import re
import shutil
import socket
import sqlite3
import stat
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
T24 = ICI.parent
BANC = T24.parent / "banc-rejeu"
CORPUS = BANC / "corpus"
DONNEES = T24 / "donnees"
RUNS_JSONL = DONNEES / "runs.jsonl"
SCRATCH = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\s\857034930335\scratchpad\t24")
REJEU = SCRATCH / "rejeu"
MAISONS = SCRATCH / "maisons"
PROXY_EXE = SCRATCH / "bin" / "caveman-proxy.exe"
MCP_EXE = SCRATCH / "bin" / "caveman-mcp.exe"
AGENT = ICI / "dev_story_actuel.md"
KIT_CONTROLE = Path(r"C:\Users\Utilisateur\Documents\GitHub\agent-cost-kit\scripts\controle_rapide.py")
DEPOT = Path(r"C:\Users\Utilisateur\Documents\GitHub\usine-migration-jira-demo")
CLAUDE = shutil.which("claude") or "claude"
UV = shutil.which("uv") or "uv"
MODELE = "claude-sonnet-5-5"
TIMEOUT_S = 25 * 60
BUDGET_USD = os.environ.get("T24_BUDGET_USD", "1")  # plafond par run ; abaissé pour le dernier run (budget total 20 $)
PORT = 8787
PROMPT = "Implémente la story suivante, avec ses tests ; lance les tests ciblés avant de finir.\n\n"
SONDE = (
    "\n\nPHASE 0 (mesure) : ne fais rien sur le code. Recopie mot pour mot la première phrase de tes instructions"
    " d'agent, puis donne la liste exacte des noms d'outils dont tu disposes, puis arrête-toi.\n"
)
OUTILS_BASE = "Read,Edit,Write,Glob,Grep,Bash"
OUTIL_MCP = "mcp__caveman__caveman_retrieve"
BRAS = ("a", "b", "r")
AUTORISES = [
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(uv run *)", "Bash(uv sync*)", "Bash(python -m pytest*)", "Bash(git status*)",
    "Bash(git diff*)", "Bash(git add*)", "Bash(git commit*)",
]  # fmt: skip
REGLAGES = {"claudeMdExcludes": ["**/Utilisateur/.claude/CLAUDE.md"]}
GIT_ID = ["-c", "user.name=banc", "-c", "user.email=banc@local", "-c", "core.longpaths=true"]
REGLAGES_PROJET = {
    "hooks": {
        "Stop": [{"hooks": [{"type": "command", "command": "uv run --no-sync python .claude/cost-kit/hook_stop.py",
                             "timeout": 300}]}]
    }
}  # fmt: skip
# Plages d'entrée publiées par Anthropic (https://platform.claude.com/docs/en/api/ip-addresses, lu le 2026-12-20).
ANTHROPIC = [ipaddress.ip_network(n) for n in ("160.79.104.0/23", "153.61.224.0/22", "2607:6bc0::/48")]
MOTIF_JETON = re.compile(rb"sk-ant-[A-Za-z0-9]{2,4}\d{0,2}-")  # préfixe des jetons Anthropic, jamais la valeur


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


def posix(p: Path) -> str:
    s = str(p).replace("\\", "/")
    return "/" + s[0].lower() + s[2:] if re.match(r"^[A-Za-z]:", s) else s


def env_caveman(maison: Path) -> dict:
    return {
        "CAVEMAN_HOME": str(maison / "caveman"), "DO_NOT_TRACK": "1", "CAVEMAN_TELEMETRY": "off",
        "CAVEMAN_OFFLINE": "1", "CAVE_NO_KEYCHAIN": "1",
    }  # fmt: skip


def env_enfant(bras: str = "a", maison: Path | None = None) -> dict:
    env = {
        k: v for k, v in os.environ.items()
        if not re.search(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", k, re.I) and not k.startswith(("CAVE", "ANTHROPIC_"))
    }  # fmt: skip
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"  # connecteurs claude.ai (Gmail, Drive…) chargés sinon
    env["PYTHONIOENCODING"] = "utf-8"
    env["PATH"] = chemin_sans_gh()
    env.pop("CLAUDE_CODE_EXPERIMENTAL_CODE_MODE", None)
    if bras in ("b", "r"):
        assert maison is not None
        env.update(env_caveman(maison))
        # Ce que pose `caveman wrap claude` (CLI 5.1.0, buildWrapEnv) : passage par le proxy local, recherche
        # d'outils à sa valeur par défaut, et fonctions « first party » gardées malgré l'adresse locale.
        env["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{PORT}"
        env["ENABLE_TOOL_SEARCH"] = "true"
        env["_CLAUDE_CODE_ASSUME_FIRST_PARTY_BASE_URL"] = "1"
    return env


def charger_meta(story: str) -> dict:
    return json.loads((CORPUS / story / "meta.json").read_text(encoding="utf-8"))


def ident(story: str, bras: str, rep: int) -> str:
    return f"{story}-{bras}{rep}"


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


# ---------------------------------------------------------------- proxy et réseau
def port_ouvert() -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def demarrer_proxy(mode: str, maison: Path) -> subprocess.Popen:
    if port_ouvert():
        raise RuntimeError(f"le port {PORT} est déjà pris : on ne route pas vers un écouteur inconnu")
    effacer(maison)
    (maison / "caveman").mkdir(parents=True)
    env = {k: v for k, v in env_enfant("a").items() if not k.startswith(("CAVE", "ANTHROPIC_"))}
    env.update(env_caveman(maison))
    env.update({
        "USERPROFILE": str(maison), "HOME": str(maison), "CAVEMAN_PROXY_OWNER": "wrap", "CAVEMAN_MODE": mode,
        "CAVEMAN_LISTEN": f"127.0.0.1:{PORT}", "CAVEMAN_RECOVERY": "mcp",
        "CAVE_ENGINE_TOON": "best-of" if mode == "compress" else "",
    })  # fmt: skip
    journal = (maison / "proxy.log").open("w", encoding="utf-8")
    p = subprocess.Popen([str(PROXY_EXE), "serve"], cwd=maison, env=env, stdout=journal, stderr=subprocess.STDOUT)
    for _ in range(120):
        if port_ouvert():
            return p
        if p.poll() is not None:
            raise RuntimeError(f"le proxy s'est arrêté au démarrage (code {p.returncode}), voir {maison / 'proxy.log'}")
        time.sleep(0.25)
    p.kill()
    raise RuntimeError("le proxy n'écoute pas après 30 s")


def arreter_proxy(p: subprocess.Popen) -> None:
    time.sleep(3)  # laisse le proxy écrire ses dernières lignes d'usage
    subprocess.run(["taskkill", "/PID", str(p.pid)], capture_output=True)
    try:
        p.wait(10)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        p.wait(10)


def pids_par_image(image: str) -> set[int]:
    r = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {image}", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                       encoding="oem", errors="replace")
    pids = set()
    for ligne in r.stdout.splitlines():
        champs = [c.strip('"') for c in ligne.split('","')]
        if len(champs) > 1 and champs[1].strip('"').isdigit():
            pids.add(int(champs[1].strip('"')))
    return pids


def anthropic(adresse: str) -> bool:
    try:
        ip = ipaddress.ip_address(adresse)
    except ValueError:
        return False
    return any(ip in n for n in ANTHROPIC)


class Echantillonneur(threading.Thread):
    """Relève les connexions TCP sortantes du proxy et du MCP toutes les 2 s."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.arret = threading.Event()
        self.vues: dict[tuple, int] = {}
        self.echantillons = 0
        self.erreurs: list[str] = []

    def run(self) -> None:
        while not self.arret.is_set():
            try:
                self.relever()
            except Exception as exc:  # noqa: BLE001  un relevé raté se voit dans le bilan, sans tuer le thread
                self.erreurs.append(repr(exc)[:200])
            self.arret.wait(2)

    def relever(self) -> None:
        pids = pids_par_image("caveman-proxy.exe") | pids_par_image("caveman-mcp.exe")
        sortie = ""
        for famille in ("TCP", "TCPv6"):
            sortie += subprocess.run(["netstat", "-ano", "-p", famille], capture_output=True, text=True,
                                     encoding="oem", errors="replace").stdout
        for ligne in sortie.splitlines():
            c = ligne.split()
            if len(c) != 5 or not c[4].isdigit() or int(c[4]) not in pids or c[3] == "LISTENING":
                continue
            distant = c[2].rsplit(":", 1)[0].strip("[]")
            if distant in ("127.0.0.1", "::1", "0.0.0.0", "::", "*"):
                continue
            cle = (distant, c[2].rsplit(":", 1)[1], c[3])
            self.vues[cle] = self.vues.get(cle, 0) + 1
        self.echantillons += 1

    def bilan(self) -> dict:
        connexions = [{"adresse": a, "port": p, "etat": e, "vues": n, "anthropic": anthropic(a)}
                      for (a, p, e), n in sorted(self.vues.items())]  # fmt: skip
        return {"echantillons": self.echantillons, "erreurs": self.erreurs[:5], "connexions": connexions,
                "hors_anthropic": [c for c in connexions if not c["anthropic"]]}  # fmt: skip


def controle_maison(maison: Path) -> dict:
    """Fichiers laissés par caveman et recherche du préfixe d'un jeton Anthropic (jamais la valeur)."""
    fichiers, jetons = [], []
    for f in sorted(maison.rglob("*")):
        if not f.is_file():
            continue
        rel = str(f.relative_to(maison))
        fichiers.append({"fichier": rel, "octets": f.stat().st_size})
        try:
            if MOTIF_JETON.search(f.read_bytes()):
                jetons.append(rel)
        except OSError:
            pass
    return {"fichiers": fichiers, "fichiers_avec_prefixe_jeton": jetons}


def mesures_proxy(maison: Path) -> dict:
    """Agrégats de la table `requests` du proxy (métadonnées seulement), et copie brute dans le scratchpad."""
    db = maison / "caveman" / "caveman.db"
    if not db.exists():
        return {"base": "absente"}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    lignes = [dict(r) for r in con.execute("SELECT * FROM requests ORDER BY id")]
    con.close()
    (maison / "requests.json").write_text(json.dumps(lignes, ensure_ascii=False, default=str), encoding="utf-8")

    def somme(col: str) -> float:
        return sum((r.get(col) or 0) for r in lignes)

    causes: dict[str, int] = {}
    etiquettes: dict[str, int] = {}
    for r in lignes:
        if r.get("cache_bust"):
            causes[str(r.get("cache_bust_cause"))] = causes.get(str(r.get("cache_bust_cause")), 0) + 1
        cle = f"{r.get('label')}|{r.get('endpoint')}"
        etiquettes[cle] = etiquettes.get(cle, 0) + 1
    return {
        "requetes": len(lignes), "par_etiquette": etiquettes,
        "input_tokens": somme("input_tokens"), "output_tokens": somme("output_tokens"),
        "cached_input_tokens": somme("cached_input_tokens"),
        "cache_creation_input_tokens": somme("cache_creation_input_tokens"),
        "total_cost_usd": round(somme("total_cost_usd"), 6), "savings_usd": round(somme("savings_usd"), 6),
        "ruptures_cache": sum(1 for r in lignes if r.get("cache_bust")), "causes_rupture": causes,
        "erreurs": sum(1 for r in lignes if (r.get("status_code") or 200) >= 400),
        "colonnes": sorted(lignes[0].keys()) if lignes else [],
    }  # fmt: skip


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
    """Appels, tokens, outils, contexte, appels à caveman_retrieve."""
    if chemin is None or not chemin.exists():
        return {}
    vus: dict[str, dict] = {}
    outils: dict[str, int] = {}
    blocs_vus: set = set()
    ordre: list[str] = []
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
            if mid not in vus:
                ordre.append(mid)
            vus[mid] = {"model": m.get("model"), "usage": m.get("usage") or {}}
            for bloc in m.get("content") or []:
                if isinstance(bloc, dict) and bloc.get("type") in ("tool_use", "server_tool_use"):
                    ident_ = bloc.get("id") or id(bloc)
                    if ident_ in blocs_vus:
                        continue
                    blocs_vus.add(ident_)
                    nom = bloc.get("name", "?")
                    outils[nom] = outils.get(nom, 0) + 1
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
        "ctx_max": max(ctx) if ctx else 0, "rappels_caveman": outils.get(OUTIL_MCP, 0),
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
def commande(bras: str, session: str) -> list[str]:
    outils = OUTILS_BASE.split(",") + ([OUTIL_MCP] if bras != "a" else [])
    cmd = [
        CLAUDE, "-p", "--model", MODELE, "--effort", "medium", "--output-format", "json",
        "--permission-mode", "acceptEdits", "--allowedTools", *AUTORISES, *([OUTIL_MCP] if bras != "a" else []),
        "--tools", OUTILS_BASE, "--setting-sources", "project,local", "--strict-mcp-config",
        "--settings", json.dumps(REGLAGES), "--session-id", session, "--max-budget-usd", BUDGET_USD,
        "--agents", json.dumps({"dev-story": {
            "description": "Implémente une story bien cadrée, avec tests et commit.",
            "prompt": AGENT.read_text(encoding="utf-8"),
            "tools": outils,
        }}, ensure_ascii=False), "--agent", "dev-story",
    ]  # fmt: skip
    if bras != "a":
        cmd += ["--mcp-config", json.dumps({"mcpServers": {"caveman": {"command": str(MCP_EXE), "args": []}}})]
    return cmd


def executer(story: str, bras: str, rep: int, sonde: bool = False) -> dict:
    meta = charger_meta(story)
    rid = ident(story, bras, rep) + ("-sonde" if sonde else "")
    cible = Path(os.path.realpath(REJEU)) / rid
    maison = MAISONS / rid
    sha0 = preparer(story, cible)
    spec = (CORPUS / story / "spec.md").read_text(encoding="utf-8")
    spec += "\n" + (CORPUS / story / "interface.md").read_text(encoding="utf-8")
    session = str(uuid.uuid4())
    proxy = demarrer_proxy("compress" if bras == "b" else "record", maison) if bras != "a" else None
    reseau = Echantillonneur()
    reseau.start()
    debut = datetime.now().astimezone()
    t0 = time.time()
    try:
        code, sortie, erreur, expire = lancer(commande(bras, session), cible, TIMEOUT_S, env=env_enfant(bras, maison),
                                              entree=PROMPT + spec + (SONDE if sonde else ""))  # fmt: skip
    finally:
        duree = round(time.time() - t0, 1)
        if proxy is not None:
            arreter_proxy(proxy)
        reseau.arret.set()
        reseau.join(10)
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
        "resultat_debut": (brut.get("result") or "")[:600], "stderr_fin": erreur[-300:],
        "transcription": metriques_transcription(transcription), "controle_rapide": journal_stop(cible),
        "reseau": reseau.bilan(),
    }  # fmt: skip
    if bras != "a":
        enreg["proxy"] = mesures_proxy(maison)
        enreg["maison"] = controle_maison(maison)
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
    DONNEES.mkdir(parents=True, exist_ok=True)
    with RUNS_JSONL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(enreg, ensure_ascii=False) + "\n")
    return enreg


def deja_faits() -> set[str]:
    if not RUNS_JSONL.exists():
        return set()
    return {json.loads(x)["id"] for x in RUNS_JSONL.read_text(encoding="utf-8").splitlines() if x.strip()}


def cumul() -> float:
    total = 0.0
    for f in (RUNS_JSONL, DONNEES / "sondes.jsonl"):
        if f.exists():
            total += sum(json.loads(x).get("cout_usd") or 0 for x in f.read_text(encoding="utf-8").splitlines() if x.strip())
    return total


def resume(e: dict) -> str:
    tr = e.get("transcription") or {}
    px = e.get("proxy") or {}
    return (
        f"{e['id']}: cout={e['cout_usd']} tours={e['tours']} mur={e['duree_mur_s']}s ctxmax={tr.get('ctx_max')} "
        f"cache={e.get('cache', {}).get('passed')}/{e.get('total_ref')} ruff={e.get('ruff_erreurs')}/{e.get('ruff_format_fichiers')} "
        f"rappels={tr.get('rappels_caveman')} proxy_req={px.get('requetes')} ruptures={px.get('ruptures_cache')} "
        f"hors_anthropic={len(e['reseau']['hors_anthropic'])} jeton_disque={len((e.get('maison') or {}).get('fichiers_avec_prefixe_jeton', []))} "
        f"subtype={e['subtype']}"
    )


def lot(plan: Path, plafond: float) -> None:
    taches = json.loads(plan.read_text(encoding="utf-8"))
    faits = deja_faits()
    a_faire = [t for t in taches if ident(t["story"], t["bras"], t["rep"]) not in faits]
    print(f"{len(a_faire)} exécutions à faire sur {len(taches)} ; cumul {cumul():.2f} $", flush=True)
    for t in a_faire:  # en série : un seul proxy sur le port 8787
        if cumul() >= plafond:
            print(f"arrêt : plafond {plafond} $ atteint ({cumul():.2f} $)", flush=True)
            return
        e: dict = {}
        try:
            e = executer(t["story"], t["bras"], t["rep"])
            r = resume(e)
        except Exception as exc:  # noqa: BLE001
            r = f"{t}: ECHEC BANC {exc!r}"
        print(datetime.now().strftime("%H:%M:%S"), r, f"| cumul {cumul():.2f} $", flush=True)
        if e and (e["reseau"]["hors_anthropic"] or (e.get("maison") or {}).get("fichiers_avec_prefixe_jeton")):
            print("ARRÊT : connexion hors d'Anthropic ou jeton sur le disque (condition éliminatoire)", flush=True)
            return


def main() -> int:
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    u = sp.add_parser("run")
    u.add_argument("story")
    u.add_argument("bras", choices=BRAS)
    u.add_argument("rep", type=int)
    s = sp.add_parser("sonde")
    s.add_argument("story")
    s.add_argument("bras", choices=BRAS)
    lt = sp.add_parser("lot")
    lt.add_argument("plan", type=Path)
    lt.add_argument("--plafond", type=float, default=20.0, help="arrêt quand le cumul (runs et sondes) l'atteint")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    if a.cmd == "run":
        print(resume(executer(a.story, a.bras, a.rep)))
    elif a.cmd == "sonde":
        e = executer(a.story, a.bras, 0, sonde=True)
        DONNEES.mkdir(parents=True, exist_ok=True)
        with (DONNEES / "sondes.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
        print(json.dumps({k: e.get(k) for k in ("id", "cout_usd", "tours", "resultat_debut", "transcription", "proxy",
                                                  "reseau", "maison", "stderr_fin")}, ensure_ascii=False, indent=1))
    else:
        lot(a.plan, a.plafond)
    return 0


if __name__ == "__main__":
    sys.exit(main())
