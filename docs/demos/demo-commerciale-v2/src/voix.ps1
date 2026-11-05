# Génère la narration (un fichier WAV par segment) avec les voix françaises OneCore de Windows.
# Deux voix : Amine (le personnage, Microsoft Paul) et la narratrice (Microsoft Hortense).
# Le champ `tts` de narration.json est du SSML partiel (pauses <break/>) ; il est enveloppé dans <speak><prosody>.
# Sortie : build\voix\nXX.wav en mono 48 kHz 16 bits (conversion par le ffmpeg de .venv).
# Usage : powershell -ExecutionPolicy Bypass -File src\voix.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path $root 'build\voix'
$raw = Join-Path $out 'brut'
New-Item -ItemType Directory -Force $raw | Out-Null
$ffmpeg = & (Join-Path $root '.venv\Scripts\python.exe') -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'

Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$type) { $task = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); $task.Wait(); $task.Result }

# Voix et débit par personnage
$SPEAKERS = @{ amine = @{ voice = 'Paul'; rate = '1.04'; pitch = '+0%' }; narr = @{ voice = 'Hortense'; rate = '1.06'; pitch = '+0%' } }
$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$all = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices

$segments = Get-Content (Join-Path $PSScriptRoot 'narration.json') -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($s in $segments) {
  $sp = $SPEAKERS[$s.speaker]
  $synth.Voice = $all | Where-Object { $_.DisplayName -like ('*' + $sp.voice + '*') -and $_.Language -eq 'fr-FR' } | Select-Object -First 1
  if (-not $synth.Voice) { throw ('Voix introuvable : ' + $sp.voice) }
  $ssml = '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="fr-FR"><prosody rate="' + $sp.rate + '" pitch="' + $sp.pitch + '">' + $s.tts + '</prosody></speak>'
  $stream = Await ($synth.SynthesizeSsmlToStreamAsync($ssml)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
  $reader = New-Object Windows.Storage.Streams.DataReader($stream.GetInputStreamAt(0))
  $n = [uint32]$stream.Size
  $null = Await ($reader.LoadAsync($n)) ([uint32])
  $bytes = New-Object byte[] $n; $reader.ReadBytes($bytes)
  $tmp = Join-Path $raw ($s.id + '.wav'); $file = Join-Path $out ($s.id + '.wav')
  [IO.File]::WriteAllBytes($tmp, $bytes)
  & $ffmpeg -y -loglevel error -i $tmp -ac 1 -ar 48000 -sample_fmt s16 $file
  if ($LASTEXITCODE) { throw ('Conversion impossible : ' + $s.id) }
  Write-Output ('{0} ({1}) -> {2}' -f $s.id, $sp.voice, $file)
}
