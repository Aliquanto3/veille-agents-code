param([ValidateSet("on","off","settings")][string]$Bras = "on")
# T17b : session INTERACTIVE dans une nouvelle fenêtre de console, sans hook.
# Bras "on" : sans variable. Bras "off" : CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES=1, posée pour ce processus seulement.
# Dossier jetable sous GitHub\ (dossier déjà approuvé, pas de dialogue de confiance), supprimé après le test.
$R = "C:\Users\Utilisateur\Documents\GitHub\_t17b-jetable"
if (-not (Test-Path "$R\lot")) { New-Item -ItemType Directory -Force $R | Out-Null; Copy-Item -Recurse "C:\Users\Utilisateur\AppData\Local\Temp\claude\t17p0\lot" "$R\lot" }
foreach ($v in "CLAUDE_CODE_CHILD_SESSION","CLAUDE_CODE_ENTRYPOINT","CLAUDE_CODE_MESSAGING_SOCKET","CLAUDE_CODE_MESSAGING_TOKEN","CLAUDE_CODE_SESSION_ATTENDED","CLAUDE_CODE_SESSION_ID","CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH","BUN_OPTIONS","CLAUDE_CODE_AGENT_PROGRESS_SUMMARIES","CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES") { Remove-Item "Env:$v" -ErrorAction SilentlyContinue }
if ($Bras -eq "off") { $env:CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES = "1" }
# Bras "settings" : la variable dans le bloc env du settings.json de projet du dossier jetable (chemin recommandé par le kit).
if ($Bras -eq "settings") { New-Item -ItemType Directory -Force "$R\.claude" | Out-Null; Set-Content "$R\.claude\settings.json" '{ "env": { "CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES": "1" } }' -Encoding utf8 } else { Remove-Item "$R\.claude\settings.json" -ErrorAction SilentlyContinue }
$prompt = "Test technique. Lance UN sous-agent avec l'outil Agent, subagent_type agent-cost-kit:lookup (Haiku), avec cette consigne : repete 8 fois, une etape a la fois et jamais en parallele : lance la commande Bash sleep 15, puis lis avec Read un fichier .md different de lot/T10-hypothesis ; a la fin, resume en 3 lignes. Attends sa notification de fin, puis reponds en 2 lignes (duree de l'agent, fini ou non) et ecris le mot FIN-T17B."
$args2 = @("--model","claude-opus-5-5","--effort","low","--plugin-dir","C:\Users\Utilisateur\.claude\plugins\cache\agent-cost-kit\agent-cost-kit\0.16.1","--setting-sources","project,local","--strict-mcp-config","--tools","Read,Glob,Grep,Agent,Bash","--allowedTools","Read","Glob","Grep","Agent","Bash(sleep *)","--debug-file","$R\$Bras-debug.log","`"$prompt`"")
$p = Start-Process -FilePath "C:\Users\Utilisateur\.local\bin\claude.exe" -ArgumentList $args2 -WorkingDirectory $R -PassThru
"pid=$($p.Id)"


