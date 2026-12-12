# deploy.ps1 - project setup, run on the XPS after the code is pulled

Write-Host "Starting deployment"

# Project folder = one level above this script's folder (Scripts\).
# Built from the script's own location, so it works wherever the script is run from.
$ProjectPath = Split-Path -Parent $PSScriptRoot

Write-Host "Project folder: $ProjectPath"

# Full path to conda: over SSH, plain `conda` may not be on PATH.
$Conda = "$HOME\miniconda3\Scripts\conda.exe"

Write-Host "Conda path: $Conda"

# Check conda exists first: a wrong path only prints an error and the script would carry on.
if (-not (Test-Path $Conda)){
    Write-Host "Could not find given conda path: $Conda"
    exit 1
}

# Update the conda environment from the project's environment.yml
& $Conda env update -n oil-data-pipeline -f "$ProjectPath\environment.yml"

# GitHub only sees the exit code: without exit 1, a failed update would still show as success.
if (-not $?) {
    Write-Host "Could not update conda env"
    exit 1
}

Write-Host "deployment completed!"