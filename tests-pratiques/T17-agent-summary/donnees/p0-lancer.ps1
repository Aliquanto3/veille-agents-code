param([string]$Mode = "pass", [string]$Tag = "p0")
# Wrapper T17 phase 0 : variables posées pour ce processus seulement, jamais en variable utilisateur.
$R = "C:\Users\Utilisateur\AppData\Local\Temp\claude\t17p0"
$hook = "C:\Users\Utilisateur\Documents\GitHub\veille-agents-code\tests-pratiques\T17-agent-summary\hook\no-agent-summary.js"
foreach ($v in "CLAUDE_CODE_CHILD_SESSION","CLAUDE_CODE_ENTRYPOINT","CLAUDE_CODE_MESSAGING_SOCKET","CLAUDE_CODE_MESSAGING_TOKEN","CLAUDE_CODE_SESSION_ATTENDED","CLAUDE_CODE_SESSION_ID","CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH") { Remove-Item "Env:$v" -ErrorAction SilentlyContinue }
$env:BUN_OPTIONS = "--preload=$hook"
$env:CC_AGENT_SUMMARY_MODE = $Mode
$env:CC_AGENT_SUMMARY_LOG = "$R\$Tag-hook.log"
$env:CC_AGENT_SUMMARY_MARKER = "$R\$Tag-marker.txt"
$env:CLAUDE_CODE_ENABLE_TELEMETRY = "1"
$env:OTEL_METRICS_EXPORTER = "console"
$env:OTEL_LOGS_EXPORTER = "console"
$env:OTEL_METRIC_EXPORT_INTERVAL = "10000"
$env:OTEL_LOGS_EXPORT_INTERVAL = "5000"
$prompt = @'
Test technique. Lance deux sous-agents avec l'outil Agent, subagent_type "agent-cost-kit:lookup" (Haiku) :
1. Le premier en appel bloquant (normal, sans arrière-plan) : « Lis un par un, avec Read, au moins 25 fichiers .md de lot/T10* et lot/T11* (pas de lecture groupée), puis donne en 5 lignes les thèmes communs. »
2. Puis le second explicitement en arrière-plan (run_in_background: true) : même consigne sur lot/T12* et lot/T13*. Attends sa notification de fin avant de répondre ; ne termine pas avant.
Réponds enfin en 3 lignes : durée approximative de chaque agent, et s'il a fini.
'@
Set-Location $R
$prompt | & claude -p --model claude-opus-5-5 --effort low --output-format json --plugin-dir "C:\Users\Utilisateur\.claude\plugins\cache\agent-cost-kit\agent-cost-kit\0.16.1" --setting-sources "project,local" --strict-mcp-config --tools "Read,Glob,Grep,Agent" --allowedTools Read Glob Grep Agent --max-budget-usd 0.50 > "$R\$Tag-stdout.txt" 2> "$R\$Tag-stderr.txt"
"exit=$LASTEXITCODE"
