"""Use an existing German desktop voice. Never install a language pack."""
import os
import subprocess

COMMAND = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $chosen = $synth.GetInstalledVoices() | Where-Object {
        $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'de-DE' -and
        ((-not $env:STUDIO_NAME) -or $_.VoiceInfo.Name -eq $env:STUDIO_NAME)
    } | Select-Object -First 1
    if (-not $chosen) { throw 'No matching de-DE desktop voice. Provide --de-wav-dir instead.' }
    $synth.SelectVoice($chosen.VoiceInfo.Name)
    $synth.Rate = [int]$env:STUDIO_SPEED
    $synth.SetOutputToWaveFile($env:STUDIO_OUT)
    $synth.Speak($env:STUDIO_LINE)
} finally {
    $synth.Dispose()
}
"""


def synthesize(text, voice, speed, raw):
    if os.name != "nt":
        raise RuntimeError("Use --de-wav-dir for German recordings outside Windows")
    env = dict(os.environ,STUDIO_NAME=voice or "",STUDIO_SPEED=str(round((speed-1)*10)),
               STUDIO_OUT=str(raw.resolve()),STUDIO_LINE=text)
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",COMMAND],
                   env=env,check=True,timeout=90)
