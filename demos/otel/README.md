# otel : mesurer le coût d'une session avec l'OpenTelemetry natif

## Objectif
Exporter la télémétrie de Claude Code vers un récepteur local et retrouver le coût et les tokens d'une session.

## Public et durée
Consultants collègues, 15 minutes.

## Prérequis et conformité
- Claude Code (test fait en 2.1.310), Python via `uv`, port 4318 libre sur `127.0.0.1`.
- Fonction native de Claude Code (OpenTelemetry, standard ouvert) ; rien à installer. Le récepteur est le script du test, `otlp_recepteur.py`.
- À couper ou filtrer : l'e-mail et les ids de compte sont attachés à chaque événement (`OTEL_METRICS_INCLUDE_ACCOUNT_UUID=false` retire seulement l'UUID). Ne pas partager le fichier brut ; ne pas poser `OTEL_LOG_TOOL_DETAILS` (commandes et chemins).

## Étapes
1. Dans un premier terminal, démarrer le récepteur depuis la racine du dépôt :
   ```powershell
   uv run --no-project python -I tests-pratiques/T2/otlp_recepteur.py 4318 $env:TEMP\otel.jsonl
   ```
2. Dans un second terminal, poser les variables (le test les a posées avec `export` sous Git Bash ; la forme `$env:` est non vérifiée) :
   ```powershell
   $env:CLAUDE_CODE_ENABLE_TELEMETRY = "1"
   $env:OTEL_METRICS_EXPORTER = "otlp"; $env:OTEL_LOGS_EXPORTER = "otlp"
   $env:OTEL_EXPORTER_OTLP_PROTOCOL = "http/json"
   $env:OTEL_EXPORTER_OTLP_ENDPOINT = "http://127.0.0.1:4318"
   $env:OTEL_METRIC_EXPORT_INTERVAL = "5000"; $env:OTEL_LOGS_EXPORT_INTERVAL = "2000"
   ```
3. Lancer une courte session (non vérifiée avec cette invite exacte) :
   ```powershell
   $null | claude -p "Liste les fichiers du dossier courant."
   ```
4. Normaliser l'export, sans identité ni chemins :
   ```powershell
   uv run --no-project python -I tests-pratiques/T2/normaliser_otlp.py $env:TEMP\otel.jsonl $env:TEMP\otel.json
   ```
5. Arrêter le récepteur (Ctrl+C) et lire `cost_usd` et les tokens par appel dans `otel.json`.

## Résultat attendu
Sur deux sessions avec un sous-agent ([T2](../../tests-pratiques/T2/)) : tokens identiques à l'unité entre l'OpenTelemetry et les transcriptions ; écart de coût de +0,02 % (0,12942 $ contre 0,1294 $) et de -0,17 % (0,05720 $ contre 0,0573 $), pour un critère de 5 %.

## Pièges connus
- Pas d'historique : seules les sessions lancées après activation sont mesurées.
- Le protocole n'a pas de valeur par défaut : fixer `OTEL_EXPORTER_OTLP_PROTOCOL`.
- `claude -p` peut afficher « no stdin data received in 3s » : rediriger l'entrée.

## Pour aller plus loin
Client contraint : déployer derrière un OTel Collector avec masquage des données personnelles, vers l'outil d'observabilité validé du client, et garder le récepteur local pour les essais seulement.
