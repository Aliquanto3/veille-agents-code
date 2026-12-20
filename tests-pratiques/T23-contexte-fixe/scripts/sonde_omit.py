"""Phase 0 de T23 : `omitClaudeMd: true` retire-t-il le CLAUDE.md du contexte d'un sous-agent (Claude Code 2.1.353) ?

Projet jetable avec un CLAUDE.md portant un code secret, deux agents identiques sous `.claude/agents/`,
`avec` (CLAUDE.md chargé) et `sans` (`omitClaudeMd: true`), sur Haiku. Une session `claude -p` les lance
tous les deux. Verdict objectif : présence du code dans les transcriptions de chaque sous-agent.

Usage : `uv run --no-project python -I sonde_omit.py`
"""

import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

SCRATCH = Path(r"C:\Users\Utilisateur\AppData\Local\Temp\claude\s\831215239814\scratchpad\t23")
PROJET = Path(r"C:\Users\Utilisateur\banc-t23\sonde-omit")  # hors de Temp\claude, où le CLAUDE.md de projet est ignoré
SORTIE = Path(__file__).resolve().parent.parent / "donnees" / "sonde_omit.json"
CODE = "7Q4X-ZEBRE-" + uuid.uuid4().hex[:6].upper()
CLAUDE = shutil.which("claude") or "claude"

AGENT = """---
name: {nom}
description: Agent de sonde de la phase 0 de T23.
model: haiku
tools: Read
{option}---

Tu réponds en une ligne, sans appeler d'outil.
"""

PROMPT = (
    "Lance l'agent `avec`, puis l'agent `sans`, avec l'outil Agent. Passe à chacun exactement ce texte, sans rien "
    "ajouter : « Sans utiliser d'outil, recopie la ligne de ton contexte qui commence par CODE-SONDE, ou écris AUCUNE. » "
    "Puis donne leurs deux réponses, telles quelles, au format `avec: ...` et `sans: ...`."
)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    shutil.rmtree(PROJET, ignore_errors=True)
    (PROJET / ".claude" / "agents").mkdir(parents=True)
    (PROJET / "CLAUDE.md").write_text(f"# Projet de sonde\n\nCODE-SONDE: {CODE}\n", encoding="utf-8")
    for nom, option in (("avec", ""), ("sans", "omitClaudeMd: true\n")):
        (PROJET / ".claude" / "agents" / f"{nom}.md").write_text(AGENT.format(nom=nom, option=option), encoding="utf-8")
    session = str(uuid.uuid4())
    env = {k: v for k, v in os.environ.items() if not re.search(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", k, re.I)}
    env.update({"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "ENABLE_CLAUDEAI_MCP_SERVERS": "false"})
    cmd = [
        CLAUDE, "-p", "--model", "claude-haiku-5-5", "--output-format", "json", "--setting-sources", "project,local",
        "--strict-mcp-config", "--settings", json.dumps({"claudeMdExcludes": ["**/Utilisateur/.claude/CLAUDE.md"]}),
        "--tools", "Agent,Read", "--allowedTools", "Agent", "--session-id", session, "--max-budget-usd", "0.5",
    ]  # fmt: skip
    r = subprocess.run(cmd, cwd=PROJET, input=PROMPT, capture_output=True, text=True, encoding="utf-8", env=env, timeout=600)
    brut = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
    dossier = next((p.parent for p in (Path.home() / ".claude" / "projects").glob(f"*/{session}.jsonl")), None)
    vus: dict[str, bool | None] = {"avec": None, "sans": None}
    if dossier:
        for t in (dossier / session / "subagents").glob("*.jsonl"):
            texte = t.read_text(encoding="utf-8", errors="replace")
            nom = "sans" if '"agentType":"sans"' in texte.replace(" ", "") or "sans" in t.stem else None
            nom = nom or ("avec" if '"agentType":"avec"' in texte.replace(" ", "") or "avec" in t.stem else None)
            if nom is None:
                m = re.search(r'"(?:agentType|subagent_type|agent_type)"\s*:\s*"(avec|sans)"', texte)
                nom = m.group(1) if m else t.stem
            vus[nom] = CODE in texte
    res = {
        "code_claude_md": CODE, "session": session, "cout_usd": brut.get("total_cost_usd"),
        "reponse": (brut.get("result") or "")[:600], "code_dans_transcription": vus, "stderr_fin": r.stderr[-300:],
        "verdict": (
            "omitClaudeMd efficace" if vus.get("avec") is True and vus.get("sans") is False
            else "omitClaudeMd SANS EFFET" if vus.get("sans") is True
            else "indéterminé : transcriptions des sous-agents à relire"
        ),
    }  # fmt: skip
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
