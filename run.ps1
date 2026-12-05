$ErrorActionPreference = "Stop"

Write-Host "Building VoxGuard Docker image..."

docker build -t voxguard .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker build failed."
    exit 1
}

Write-Host "Running VoxGuard..."

docker run --rm voxguard

if ($LASTEXITCODE -ne 0) {
    Write-Host "VoxGuard execution failed."
    exit 1
}

Write-Host "VoxGuard completed successfully."