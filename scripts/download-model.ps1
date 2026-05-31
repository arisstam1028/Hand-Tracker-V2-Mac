$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

New-Item -ItemType Directory -Force -Path ".\models" | Out-Null
Invoke-WebRequest `
    -Uri "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task" `
    -OutFile ".\models\hand_landmarker.task"
Get-Item ".\models\hand_landmarker.task" | Select-Object FullName, Length
