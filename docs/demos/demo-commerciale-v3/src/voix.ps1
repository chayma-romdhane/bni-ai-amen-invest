# Génère la narration (un fichier WAV par segment) avec une voix française installée sur Windows.
# Voix utilisée : la première voix fr-FR disponible via System.Speech (Microsoft Hortense sur cette machine).
# Usage : powershell -ExecutionPolicy Bypass -File src\voix.ps1
param([int]$Rate = 0)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path $root 'build\voix'
New-Item -ItemType Directory -Force $out | Out-Null
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice = $synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq 'fr-FR' -and $_.Enabled } | Select-Object -First 1
if (-not $voice) { throw 'Aucune voix française (fr-FR) installée.' }
$synth.SelectVoice($voice.VoiceInfo.Name)
$synth.Rate = $Rate
$format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo 48000, ([System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen), ([System.Speech.AudioFormat.AudioChannel]::Mono)
$segments = Get-Content (Join-Path $PSScriptRoot 'narration.json') -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($s in $segments) {
  $file = Join-Path $out ($s.id + '.wav')
  $synth.SetOutputToWaveFile($file, $format)
  $synth.Speak($s.tts)
  $synth.SetOutputToNull()
  Write-Output ("{0} -> {1}" -f $s.id, $file)
}
Write-Output ("Voix : " + $voice.VoiceInfo.Name)
