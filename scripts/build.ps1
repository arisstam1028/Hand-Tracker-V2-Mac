$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    py -3.13 -m venv .venv
}

.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m compileall main.py hand_tracker
.\.venv\Scripts\pytest.exe

if (-not (Test-Path ".\models\hand_landmarker.task")) {
    New-Item -ItemType Directory -Force -Path ".\models" | Out-Null
    Invoke-WebRequest `
        -Uri "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task" `
        -OutFile ".\models\hand_landmarker.task"
}

.\.venv\Scripts\pyinstaller.exe --clean --noconfirm HandTrackerV2.spec

foreach ($Doc in @("README.md", "SECURITY.md", "PRIVACY.md", "THIRD_PARTY_NOTICES.md", "RELEASE_CHECKLIST.md")) {
    Copy-Item -LiteralPath ".\$Doc" -Destination ".\dist\HandTrackerV2\$Doc" -Force
}

$Version = (& .\.venv\Scripts\python.exe -c "import hand_tracker; print(hand_tracker.__version__)").Trim()
$ReleaseDir = ".\release"
New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null

$ZipPath = Join-Path $ReleaseDir "HandTrackerV2-$Version-windows.zip"
if (Test-Path $ZipPath) {
    Remove-Item -LiteralPath $ZipPath
}

Compress-Archive -Path ".\dist\HandTrackerV2\*" -DestinationPath $ZipPath
Get-FileHash -Algorithm SHA256 $ZipPath | Format-List | Out-File (Join-Path $ReleaseDir "HandTrackerV2-$Version-windows.sha256.txt")

Write-Host "Built $ZipPath"
