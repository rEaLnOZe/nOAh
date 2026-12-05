# Tiny Print - Komplett-Installer fuer Windows 10/11
# Installiert Git, Node.js, Python, FFmpeg, Claude Code und Claude Desktop, klont das Repo nach C:\TinyPrint\noah,
# legt C:\TinyPrint\start-zentrale.bat an (startet Claude Desktop + Zentrale) und traegt sie in den Autostart ein.
# Start: INSTALLIEREN.bat doppelklicken. Mehrfach ausfuehrbar (ueberspringt, was schon da ist).
$ErrorActionPreference = 'Continue'
$Root = 'C:\TinyPrint'; $Repo = "$Root\noah"; $Branch = 'claude/kind-ramanujan-8ygjjz'
$RepoUrl = 'https://github.com/realnoze/noah.git'
$ClaudeCli = "$env:USERPROFILE\.local\bin\claude.exe"
function Step($t) { Write-Host "`n== $t" -ForegroundColor Yellow }
function Have($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function RefreshPath { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ";$env:USERPROFILE\.local\bin" }
function FindDesktop { foreach ($x in @("$env:LOCALAPPDATA\AnthropicClaude\claude.exe", "$env:LOCALAPPDATA\Microsoft\WindowsApps\Claude.exe")) { if (Test-Path $x) { return $x } }; return $null }

if (-not (Have winget)) { Write-Host 'winget fehlt: im Microsoft Store "App-Installer" installieren, dann erneut starten.' -ForegroundColor Red; Read-Host 'Enter zum Beenden'; exit 1 }

foreach ($p in @(@{id = 'Git.Git'; cmd = 'git' }, @{id = 'OpenJS.NodeJS.LTS'; cmd = 'node' }, @{id = 'Python.Python.3.12'; cmd = 'py' }, @{id = 'Gyan.FFmpeg'; cmd = 'ffmpeg' })) {
  Step $p.id
  if (Have $p.cmd) { 'schon installiert' } else { winget install --id $p.id -e --silent --accept-package-agreements --accept-source-agreements }
}
RefreshPath

Step 'Claude Code (Kommandozeile)'
if (Test-Path $ClaudeCli) { 'schon installiert' } else { Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression }
RefreshPath

Step 'Claude Desktop'
if (FindDesktop) { 'schon installiert' } else {
  winget install --id Anthropic.Claude -e --silent --accept-package-agreements --accept-source-agreements
  if (-not (FindDesktop)) { Start-Process 'https://claude.ai/download'; Read-Host 'Claude Desktop bitte ueber die geoeffnete Seite installieren, danach hier Enter' }
}

Step "Repo nach $Repo"
New-Item -ItemType Directory -Force $Root | Out-Null
if (Test-Path "$Repo\.git") { git -C $Repo fetch origin $Branch; git -C $Repo checkout $Branch; git -C $Repo pull --ff-only }
else { Write-Host 'Beim ersten Mal fragt Git nach deinem GitHub-Login (Browser).'; git clone -b $Branch $RepoUrl $Repo }
if (-not (Test-Path "$Repo\kanal\zentrale\bridge.mjs")) { Write-Host 'Repo konnte nicht geklont werden (GitHub-Login?). Installer spaeter erneut starten.' -ForegroundColor Red }

Step 'Startdatei und Autostart'
$start = @"
@echo off
rem Tiny Print: startet Claude Desktop und die Zentrale (http://localhost:4747)
set "CLAUDE_BIN=%USERPROFILE%\.local\bin\claude.exe"
if exist "%LOCALAPPDATA%\AnthropicClaude\claude.exe" (start "" "%LOCALAPPDATA%\AnthropicClaude\claude.exe") else if exist "%LOCALAPPDATA%\Microsoft\WindowsApps\Claude.exe" (start "" "%LOCALAPPDATA%\Microsoft\WindowsApps\Claude.exe")
cd /d "$Repo"
git pull --ff-only
start "Tiny Print Zentrale" /min node kanal\zentrale\bridge.mjs
timeout /t 3 /nobreak >nul
start "" http://localhost:4747
"@
Set-Content -Path "$Root\start-zentrale.bat" -Value $start -Encoding ASCII
$startup = [Environment]::GetFolderPath('Startup')
Set-Content -Path "$startup\TinyPrint-Zentrale.bat" -Value "@echo off`r`ncall `"$Root\start-zentrale.bat`"" -Encoding ASCII
Write-Host "Autostart: $startup\TinyPrint-Zentrale.bat (entfernen: Win+R, shell:startup, Datei loeschen)"

Step 'Fertig'
Write-Host 'Jetzt oeffnet sich ein Fenster mit Claude Code: dort einmal anmelden, danach /exit eingeben.'
Write-Host 'Anschliessend starten Claude Desktop und die Zentrale.'
Start-Process cmd -ArgumentList '/k', "`"$ClaudeCli`"" -Wait
Start-Process "$Root\start-zentrale.bat"
