# Run in Windows PowerShell with Python 3.12 installed. No system changes.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
foreach ($tool in @("ffmpeg","ffprobe")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { throw "Missing $tool in PATH" }
}
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { throw "Python 3.12 venv creation failed" }
}
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw "Dependency installation failed" }
& $python setup_voice.py
if ($LASTEXITCODE) { throw "Model verification failed" }
& $python -m unittest discover -s tests
if ($LASTEXITCODE) { throw "Check tests" }
