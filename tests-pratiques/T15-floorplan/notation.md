# T15 : notation de la fidélité de la carte floorplan (à remplir par Anaël)

Carte de wavestack au commit `e9baeeb0` (main local du 2026-11-03), construite par floorplan v0.6.3. 10 liens tirés au hasard avec une graine fixe (`scripts/tirer_liens.py`) : 5 liens HTTP (appel → route), 4 imports entre fichiers de `src/`, et le seul lien de données déclaré par l'agent. L'orchestrateur n'a pas jugé ces liens.

**Comment noter.** Pour chaque lien, ouvre les lignes indiquées (`git show e9baeeb0:<chemin>` dans wavestack, ou ton main s'il n'a pas bougé sur ces fichiers). Ensuite, mets dans la colonne Note :
- **E** (exact) si la relation existe dans le code telle que la carte la décrit : l'appel atteint bien cette route, l'import existe avec ces noms, le module lit ou écrit bien cette donnée ;
- **P** (partiel) si la relation existe mais que la carte se trompe sur un détail (route, nom, sens) ;
- **F** (faux) si la relation n'existe pas.

Ajoute un mot de commentaire si besoin. Le critère de fidélité retenu est au moins 9 E sur 10.

| # | Type | Ce que dit la carte | Où vérifier | Note (E/P/F) | Commentaire |
|---|---|---|---|---|---|
| 1 | http | `src/wavestack/web/static/site-nav.js` appelle `GET /api/state`, `POST /api/intentions/language` servie par `src/wavestack/web/app.py` (lien déduit) | appel `src/wavestack/web/static/site-nav.js:91` → route GET /api/state `src/wavestack/web/app.py:1099`; appel `src/wavestack/web/static/site-nav.js:118` → route POST /api/intentions/language `src/wavestack/web/app.py:1707` |  |  |
| 2 | http | `src/wavestack/models/servers.py` appelle `GET /api/health`, `GET /models` servie par `src/wavestack/web/app.py` (lien déduit) | appel `src/wavestack/models/servers.py:59` → route GET /api/health `src/wavestack/web/app.py:546`; appel `src/wavestack/models/servers.py:383` → route GET /models `src/wavestack/web/app.py:566` |  |  |
| 3 | http | `tests/test_rag_lab_views.py` appelle `GET /api/rag_lab` servie par `src/wavestack/web/app.py` (lien déduit) | appel `tests/test_rag_lab_views.py:39` → route GET /api/rag_lab `src/wavestack/web/app.py:718` |  |  |
| 4 | http | `tests/test_cloud.py` appelle `console.groq.com` servie par `n:cloudllm` (lien déduit) | `tests/test_cloud.py` (cherche les labels ci-dessus) |  |  |
| 5 | http | `src/wavestack/web/agent_eval_api.py` appelle `POST /api/intentions/stop` servie par `src/wavestack/web/app.py` (lien déduit) | appel `src/wavestack/web/agent_eval_api.py:26` → route POST /api/intentions/stop `src/wavestack/web/app.py:1442` |  |  |
| 6 | import | `src/wavestack/hooks.py` importe `src/wavestack/trace/envelope.py` (`Envelope`) | `src/wavestack/hooks.py:27` |  |  |
| 7 | import | `src/wavestack/web/static/app.js` importe `src/wavestack/web/static/agent-case-form.js` (`canMakeCase`, `openCaseForm`) | `src/wavestack/web/static/app.js:7` |  |  |
| 8 | import | `src/wavestack/web/static/security.js` importe `src/wavestack/web/static/i18n.js` (`dateTimeFormat`, `has`, `ready`, `t`) | `src/wavestack/web/static/security.js:10` |  |  |
| 9 | import | `src/wavestack/models/catalog.py` importe `src/wavestack/config.py` (module) | `src/wavestack/models/catalog.py:44` |  |  |
| 10 | data | le module « Recherche documentaire (RAG) » (src/wavestack/rag) lit/écrit « Index vectoriel SQLite » : Les passages découpés et leurs vecteurs sont rangés dans un fichier SQLite local. | code de src/wavestack/rag |  |  |
