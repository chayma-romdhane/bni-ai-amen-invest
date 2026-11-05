# Régénère entièrement la vidéo de démonstration BNI-AI.
# Usage (depuis demo-commerciale-v3\) : powershell -ExecutionPolicy Bypass -File construire.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not (Test-Path .venv)) {
  Write-Output '1/5 Environnement Python (ffmpeg, numpy, scipy)'
  python -m venv .venv
  .\.venv\Scripts\python -m pip install -q -r requirements.txt
}
Write-Output '2/5 Captures des écrans du prototype (maquettes/)'
node src\capture.mjs
if ($LASTEXITCODE) { throw 'Échec des captures' }
Write-Output '3/5 Narration (voix Windows fr-FR)'
powershell -ExecutionPolicy Bypass -File src\voix.ps1 -Rate 0
Write-Output '4/5 Chronologie, sous-titres et mixage audio'
.\.venv\Scripts\python src\timeline.py
if ($LASTEXITCODE) { throw 'Échec de la chronologie' }
Write-Output '5/5 Rendu image par image et encodage MP4'
node src\render.mjs
if ($LASTEXITCODE) { throw 'Échec du rendu' }
Write-Output 'Vidéo : bni-ai-demo-v3.mp4'
