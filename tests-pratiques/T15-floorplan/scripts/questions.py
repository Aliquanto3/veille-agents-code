"""T15 : 10 questions de lookup sur wavestack (main local, commit e9baeeb0), fixées AVANT les runs.

Les questions de T14 portent sur usine-migration-jira-demo et ne se transposent pas : 10 nouvelles
questions du même genre (config, où est défini, qui appelle), dont 3 sur les liens front → back qui
sont le point fort annoncé de floorplan. Réponses vérifiées dans le code par l'orchestrateur le
2026-11-03 (grep et lecture des lignes citées). Grille : motifs requis (insensible à la casse) ;
tout échec est relu à la main.
"""

COMMIT = "e9baeeb0"

Q = [
    dict(id=1, type="config",
         q="D'après `wavestack.toml`, sur quel port écoute le serveur, et quel hôte la sonde de connectivité du "
           "diagnostic utilise-t-elle ?",
         ref="port = 8420 ; connectivity_probe_host = \"huggingface.co\"",
         req=[r"8420", r"huggingface\.co"], nok=[]),
    dict(id=2, type="config",
         q="Dans `pyproject.toml`, vers quelle fonction pointe la commande `wavestack`, et quelle version de Python "
           "est exigée ?",
         ref="wavestack.cli:main ; requires-python = \"==3.13.*\"",
         req=[r"wavestack\.cli:main|wavestack\.cli\.main|cli\.py.{0,40}main", r"3\.13"], nok=[]),
    dict(id=3, type="route + front",
         q="Quelle fonction Python traite `POST /api/intentions/llm_compare`, dans quel fichier, et quel fichier "
           "JavaScript du front appelle cette route ?",
         ref="llm_compare, src/wavestack/web/app.py:634-635 (délègue à AppSession.llm_compare) ; appelée par "
             "src/wavestack/web/static/llm.js:1806",
         req=[r"llm_compare", r"web[/\\]app\.py", r"llm\.js"], nok=[]),
    dict(id=4, type="front → back",
         q="Quel fichier JavaScript du front appelle `POST /api/llm_lab/distribution`, et quelle fonction Python "
           "traite cette route ?",
         ref="src/wavestack/web/static/llm.js:1259 ; llm_lab_distribution (src/wavestack/web/app.py:671-672)",
         req=[r"llm\.js", r"llm_lab_distribution"], nok=[]),
    dict(id=5, type="route + front",
         q="Quelle fonction traite `POST /api/agent_eval/runs`, dans quel fichier, quel code HTTP renvoie-t-elle en "
           "cas de succès, et quel fichier JavaScript l'appelle ?",
         ref="start_run, src/wavestack/web/agent_eval_api.py:81-82, 202 ; appelée par "
             "src/wavestack/web/static/agent-eval.js:251 (`${API}/runs`)",
         req=[r"start_run", r"agent_eval_api\.py", r"202", r"agent-eval\.js"], nok=[]),
    dict(id=6, type="qui importe",
         q="Quels modules de `src/` importent la fonction `install` de `src/wavestack/net/guard.py` ?",
         ref="src/wavestack/cli.py:26 (alias _install_guard), src/wavestack/mcp/local_server.py:19, "
             "src/wavestack/models/probe.py:409",
         req=[r"cli\.py", r"local_server\.py", r"probe\.py"], nok=[]),
    dict(id=7, type="qui appelle",
         q="Quelle fonction de `src/` appelle `create_loopback_client`, et dans quel fichier ?",
         ref="_client, src/wavestack/models/servers.py:129 (appel l. 133)",
         req=[r"_client\b", r"models[/\\]servers\.py"], nok=[]),
    dict(id=8, type="où + héritage",
         q="Où est définie la classe `NetworkBlocked`, de quelle classe hérite-t-elle, et où cette classe parente "
           "est-elle définie ?",
         ref="src/wavestack/net/guard.py:77 ; hérite de KeyedError, définie dans src/wavestack/messages.py:158",
         req=[r"net[/\\]guard\.py", r"KeyedError", r"messages\.py"], nok=[]),
    dict(id=9, type="où + qui appelle",
         q="Où est définie `is_host_allowed`, et quelle fonction de `src/wavestack/net/factory.py` l'appelle avant "
           "une requête sortante ?",
         ref="src/wavestack/net/guard.py:138 ; _check_and_trace (factory.py:91, appel l. 97)",
         req=[r"guard\.py", r"_check_and_trace"], nok=[]),
    dict(id=10, type="config",
         q="D'après `wavestack.toml`, sur quels ports locaux Ollama et llama_server sont-ils sondés ?",
         ref="ollama = 11434 ; llama_server = 8080 ([net.loopback_ports])",
         req=[r"11434", r"8080"], nok=[]),
]
