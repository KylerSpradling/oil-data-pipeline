# deploy.ps1 - Idempotent deployment script
# Works for initial setup AND updates

$ProjectPath = "$HOME\Documents\XPS-Server\oil-data-pipeline"
$RepoUrl = "https://github.com/KylerSpradling/oil-data-pipeline.git"

# Step 1: Clone or pull
if (Test-Path $ProjectPath) {
    Write-Host "Repository exists. Pulling latest..."
    Set-Location $ProjectPath
    git pull --ff-only origin main
} else {
    Write-Host "Cloning repository..."
    New-Item -ItemType Directory -Path "$HOME\Documents\XPS-Server" -Force | Out-Null
    git clone $RepoUrl $ProjectPath
    Set-Location $ProjectPath
}

# Step 2: Make the conda environment match environment.yml
Write-Host "Updating conda environment..."
conda env update -n oil-data-pipeline -f "$ProjectPath\environment.yml" --prune

Write-Host "Deployment complete!"
