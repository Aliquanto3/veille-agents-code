# Règles de pare-feu sortantes de T24 (arbitrage 3, accepté par Anaël le 2026-12-20).
# À lancer en administrateur : poser | retirer | etat
#   caveman-proxy.exe : bloqué vers toute adresse hors des plages d'entrée d'Anthropic et du bouclage local
#                       (https://platform.claude.com/docs/en/api/ip-addresses, lu le 2026-12-20 :
#                        160.79.104.0/23, 153.61.224.0/22, 2607:6bc0::/48).
#   caveman-mcp.exe   : bloqué vers toute adresse hors du bouclage local (il n'a rien à joindre).
param([Parameter(Mandatory = $true)][ValidateSet('poser', 'retirer', 'etat')][string]$Action)

$Bin = 'C:\Users\Utilisateur\AppData\Local\Temp\claude\s\857034930335\scratchpad\t24\bin'
$Groupe = 'T24-caveman'
$HorsAnthropic = @(
    '0.0.0.0-126.255.255.255', '128.0.0.0-153.61.223.255', '153.61.228.0-160.79.103.255',
    '160.79.106.0-255.255.255.255',
    '::2-2607:6bbf:ffff:ffff:ffff:ffff:ffff:ffff', '2607:6bc0:1::-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff'
)
$HorsBouclage = @(
    '0.0.0.0-126.255.255.255', '128.0.0.0-255.255.255.255',
    '::2-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff'
)

switch ($Action) {
    'poser' {
        Get-NetFirewallRule -Group $Groupe -ErrorAction SilentlyContinue | Remove-NetFirewallRule
        New-NetFirewallRule -DisplayName 'T24 caveman-proxy hors Anthropic' -Group $Groupe -Direction Outbound `
            -Action Block -Program (Join-Path $Bin 'caveman-proxy.exe') -RemoteAddress $HorsAnthropic | Out-Null
        New-NetFirewallRule -DisplayName 'T24 caveman-mcp hors bouclage' -Group $Groupe -Direction Outbound `
            -Action Block -Program (Join-Path $Bin 'caveman-mcp.exe') -RemoteAddress $HorsBouclage | Out-Null
    }
    'retirer' {
        Get-NetFirewallRule -Group $Groupe -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    }
}
Get-NetFirewallRule -Group $Groupe -ErrorAction SilentlyContinue |
    Select-Object DisplayName, Enabled, Direction, Action |
    Format-Table -AutoSize | Out-String -Width 200 |
    Set-Content -Encoding utf8 (Join-Path $Bin "..\pare-feu-$Action.txt")
