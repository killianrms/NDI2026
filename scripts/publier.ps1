# Verifie, commite et pousse le travail en une commande.
#   .\scripts\publier.ps1 "feat: mon message"
#   -Simulation : verifie et liste, sans rien commiter
#   -Oui        : ne demande pas de confirmation
#   -Chemins a,b : ne commite que ces fichiers ou dossiers (le reste, en cours, n est pas touche)
param(
    [Parameter(Position = 0)][string]$Message,
    [switch]$Simulation,
    [switch]$Oui,
    [string[]]$Chemins
)
$ErrorActionPreference = 'Stop'
$racine = Split-Path $PSScriptRoot -Parent
Set-Location $racine

function Stop-Publication([string]$raison) {
    Write-Host "ARRET : $raison" -ForegroundColor Red
    exit 1
}
function Invoke-Etape([string]$nom, [scriptblock]$commande) {
    Write-Host "== $nom" -ForegroundColor Cyan
    & $commande
    if ($LASTEXITCODE -ne 0) { Stop-Publication "$nom a echoue" }
}

if (-not $Message -and -not $Simulation) { Stop-Publication 'donne un message de commit' }
if (-not $Chemins -and (Test-Path 'musee/.rendu.lock')) { Stop-Publication 'un rendu Blender est en cours (musee/.rendu.lock)' }
if ((Test-Path '.git/MERGE_HEAD') -or (Test-Path '.git/rebase-merge')) { Stop-Publication 'une fusion est en cours, termine-la d abord' }

$cible = if ($Chemins) { @('--') + $Chemins } else { @() }
# Un renommage s ecrit "ancien -> nouveau" : les deux chemins sont controles.
$fichiers = @(git status --porcelain --untracked-files=all @cible | ForEach-Object { $_.Substring(3) -split ' -> ' } | ForEach-Object { $_.Trim('"') })
if ($Chemins -and $fichiers.Count -eq 0) { Stop-Publication 'rien a publier dans ces chemins' }

if ($fichiers.Count -gt 0) {
    $suspects = @($fichiers | Where-Object { $_ -match '(^|/)(\.env[^/]*|id_rsa|[^/]*\.pem|[^/]*\.key|credentials[^/]*|settings\.local\.json)$' })
    if ($suspects) { Stop-Publication "fichiers sensibles possibles : $($suspects -join ', ')" }
    $lourds = @($fichiers | Where-Object { (Test-Path -LiteralPath $_ -PathType Leaf) -and (Get-Item -LiteralPath $_ -Force).Length -gt 95MB })
    if ($lourds) { Stop-Publication "fichiers de plus de 95 Mo (GitHub les refuse) : $($lourds -join ', ')" }

    # Une publication partielle sans fichier du site ni des salles web n a rien a tester.
    if (-not $Chemins -or ($fichiers -match '^(site|musee/web)/')) {
        Push-Location site
        Invoke-Etape 'Tests' { npm test }
        # npm run build recopie d abord les salles et les images : le site est construit avec les fichiers actuels.
        Invoke-Etape 'Construction' { npm run build }
        Pop-Location
    }

    Write-Host "== $($fichiers.Count) fichiers modifies" -ForegroundColor Cyan
    git status --short @cible | Select-Object -First 30
    if ($fichiers.Count -gt 30) { Write-Host '...' }
}

if ($Simulation) { Write-Host 'Simulation : rien n a ete commite ni pousse.' -ForegroundColor Yellow; exit 0 }

if ($fichiers.Count -gt 0) {
    if (-not $Oui -and (Read-Host "Commiter et pousser avec le message '$Message' ? (o/N)") -ne 'o') { Stop-Publication 'annule' }
    if ($Chemins) {
        Invoke-Etape 'Ajout' { git add -A -- $Chemins }
        Invoke-Etape 'Commit' { git commit -m $Message -- $Chemins }
    } else {
        Invoke-Etape 'Ajout' { git add -A }
        Invoke-Etape 'Commit' { git commit -m $Message }
    }
}

# En mode partiel, des fichiers peuvent etre en cours d ecriture : on ne les remise pas.
if ($Chemins) {
    git push
    if ($LASTEXITCODE -ne 0) { Stop-Publication 'envoi echoue (reseau, ou travail des autres a recuperer) : le commit est garde en local, relance "git push"' }
    Write-Host 'Publie.' -ForegroundColor Green
    exit 0
}

Write-Host '== Recuperation du travail des autres' -ForegroundColor Cyan
git pull --rebase --autostash
if ($LASTEXITCODE -ne 0) { Stop-Publication 'conflit : resous-le puis "git rebase --continue", ou annule avec "git rebase --abort"' }
Invoke-Etape 'Envoi' { git push }
Write-Host 'Publie.' -ForegroundColor Green
