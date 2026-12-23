# REVIEW.md : à vérifier sur tout changement

Sources : `ARCHITECTURE-SPINE.md` (décisions « AD-n », dans `_bmad-output/planning-artifacts/architecture/`), le code et les tests. Le spine décrit aussi des modules pas encore écrits (`engine`, `wsfs`, `ci`…) : ne pas les exiger hors de la story relue (`CLAUDE.md`).

## 1. Invariants non négociables

- **Dépendances** : `contracts`, `events` et `config` n'importent rien du projet ; personne n'importe `cli` ; seul `cli` importe `web` (`tests/static_rules.py`).
- **Processus** : seul `procs` en crée ; seuls `gitio` et `toolrun` l'appellent. Argv en liste, sans shell, entrée fermée, délai borné.
- **Outils** : résolus par `toolrun` et `tools.toml`, jamais lancés par un nom pris dans le PATH sans sonde. Un outil absent, trop ancien ou muet donne un état et une raison, pas une exception.
- **Réseau** : aucune connexion sortante hors `llmrun` (AD-13). `web` et `cli` ne peuvent importer que `socket`, pour le loopback. Aucune URL externe dans `web/static/`.
- **Environnement** : seul `config` lit `os.environ` ; tout réglage est un champ de `Settings` (`WDS_<CHAMP>`).
- **HTTP (AD-19)** : écoute sur `127.0.0.1` seulement ; `Host` contrôlé ; `Origin` contrôlé sur toute méthode non sûre ; cookie `HttpOnly`, `SameSite=Strict` partout sauf `/osv/` (POST seul, en lecture). Ni CORS, ni CSP assouplie.
- **Secrets** : le jeton n'apparaît ni en console ni dans `app.log` (`access_log=False`) ; les identifiants de proxy passent par `mask_proxy` ; aucun contenu de fichier de l'apprenant dans les journaux (AD-20). Ne jamais lire `.env`.
- **Erreurs** : `AppError(cause_text, action_text)` en français, jamais de trace Python montrée.
- **Données** : un seul propriétaire par fichier, `schema_version` obligatoire ; un fichier d'une version future n'est jamais modifié (AD-20).
- **Front** : il dessine, il ne calcule ni score, ni disponibilité, ni correspondance (AD-2). Les textes affichés viennent du serveur (champs `_text`), hors libellés statiques.
- **Installation** : sans droits administrateur ; `progress.json` conservé ; un dossier `app` étranger n'est jamais effacé (`Assert-AppDirReplaceable`).

## 2. Points d'accroche partagés

| Quand on touche… | Penser aussi à… |
| --- | --- |
| une version ou une dépendance | `pyproject.toml` (épinglage `==`), `uv.lock`, table Stack du spine, `tools.toml`, ensembles de `test_stack_versions.py` |
| `tools.toml` (outil, champ, format) | `registry.Tool` (`extra="forbid"`), le lecteur TOML minimal `Read-ToolsRegistry` d'`install.ps1`, `content/diagnostic.yaml`, `registry_mismatches` |
| un état d'outil ou de sonde | `toolrun.State`, `contracts.CheckStatus`, `statuses` et `todo` de `content/diagnostic.yaml` |
| `DiagnosticCheck` ou un `kind` | schéma dans `contracts`, constante dans `events`, `emit` de `run_diagnostic` ; contrats en ajout seulement (AD-17) |
| une route | les middlewares `protect` et `harden` de `web/app.py`, le préfixe `/api/` (`no-store`), les refus sans cookie (401), hôte ou origine étrangers (403) |
| une surface ou un jalon | `SURFACES` et `CURRENT_MILESTONE` (`web/shell.py`), qui créent routes et navigation ; `test_shell_ui.py` |
| une vue ou un bouton du front | `registerPane` et `elementTypes` (`panes.js`) ; `bindAction` / `setActionDisabled` (`actions.js`) : raison visible, reliée, et état hors ligne |
| les styles | `DESIGN.md`, `tokens.css` (clair, sombre système, sombre forcé), `CONTRAST_PAIRS`, 12 px au moins, pas d'`opacity` |
| un script ou style de page | la CSP `'self'` : rien en ligne, tout dans `static/` |
| `Settings` ou le dossier de données | `Get-DataDir` d'`install.ps1`, qui doit donner le même chemin |
| `install.json` | `New-InstallRecord` (écrit), `progress._installed_at` (lit), `schema_version` des deux côtés |
| la commande d'installation | README et en-tête d'`install.ps1` identiques ; compatibilité PowerShell 5.1, BOM UTF-8, voies fichier et `iex` |
| l'environnement d'un outil | `probe_environment`, `offline_environment` (`toolrun`) et `_env` (`gitio`) : proxys retirés dans les trois |
| `run_tool` | un outil `uv-lock` est résolu « ok » sans `path` : `run_tool` rend alors une erreur |

## 3. Tests exclus de la boucle rapide

- Aucun marqueur `slow` ou équivalent, aucun filtre par défaut : `addopts = "-ra"`. La suite complète est `uv run --no-sync pytest -q` ; lint : `uv run --no-sync ruff check`.
- Des tests sont **sautés sans échec** selon le poste ; lire les `SKIPPED` et ne pas les compter comme réussis :
  - Windows PowerShell absent : `uv run --no-sync pytest -q tests/test_install_ps1.py`
  - Node absent : `uv run --no-sync pytest -q tests/test_shell_js.py`
  - git absent : `uv run --no-sync pytest -q tests/test_diagnostic.py`
- Attentes réelles sur les délais et l'arrêt d'arbre : `uv run --no-sync pytest -q tests/test_procs.py tests/test_toolrun.py`.
- Jamais couverts ici : téléchargement réel, PortableGit, proxy et absence de droits administrateur (poste Windows réel), navigateur réel. Aucun workflow CI n'est présent dans cette copie du dépôt.

## 4. Concurrence et état partagé

- **`app.lock`** : pris avant toute autre écriture ; création par `os.link`, mise à l'écart d'un verrou périmé par `os.replace`. Le perdant d'une course n'écrit ni journal ni `progress.json`. Tout chemin d'échec libère socket, verrou et gestionnaire de journal.
- **Écritures** : temporaire puis renommage (`write_json_atomic` ; `Write-JsonFile` et `.part` côté installeur). `write_json_atomic` emploie un nom `.tmp` fixe et aucun verrou : deux écrivains simultanés se gênent, et AD-14 exige un verrou unique pour `progress.json`.
- **Boucle du serveur** : uvicorn tourne dans un seul fil. `procs.run`, `toolrun.resolve` et `run_diagnostic` sont bloquants (10 s par sonde par défaut) : jamais directement dans une route `async`. Le front affiche « ne répond plus » après deux échecs de `/api/health` (délai de 4 s chacun).
- **Caches** : `get_settings()` est mémorisé pour tout le processus ; une variable `WDS_*` changée ensuite est ignorée. `load_registry` et `load_texts` relisent le disque à chaque appel.
- **Arrêt d'arbre** : sous Windows, sans Job Object, un descendant orphelin peut survivre ; l'attente reste bornée par `KILL_GRACE_S`.

## 5. Hygiène des tests

- Ni réseau ni LLM réel. La garde de `conftest.py` ne couvre que le processus pytest : un sous-processus lancé par un test y échappe. Ne pas l'affaiblir.
- Passer un `Settings(data_dir=tmp_path…)` explicite : ni le vrai dossier de données, ni `get_settings()`. Injecter `environ`, `opener`, `platform` et `now` plutôt que dépendre du poste.
- Toute instance démarrée est arrêtée (`try/finally` et `stop()`) ; port choisi par le système, aucun navigateur ouvert.
- L'installeur se teste avec `WDS_INSTALL_SIMULATE=1` ou `WDS_INSTALL_LIBONLY=1`.
- Un contrôle statique nouveau ou modifié prouve aussi, sur un exemple synthétique, qu'il détecte la faute. Élargir une exception de `static_rules.py` se justifie.
- Tester les refus et les échecs (absent, délai dépassé, version future, course), pas seulement le cas nominal ; les délais ont une borne large, sans égalité exacte.
- Trois systèmes visés (AD-18) : chemins par `Path`, encodage UTF-8 explicite, fins de ligne LF, branches `win32` et POSIX vérifiées.
