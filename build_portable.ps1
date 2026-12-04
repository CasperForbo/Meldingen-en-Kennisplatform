$ErrorActionPreference = "Stop"

$projectRoot = $PSScriptRoot
$python = (Get-Command python -ErrorAction Stop).Source
$distPath = Join-Path $projectRoot "dist"
$workPath = Join-Path $projectRoot "build"
$packagePath = Join-Path $distPath "Meldingen-en-Kennisplatform"
$zipPath = Join-Path $distPath "Meldingen-en-Kennisplatform-portable.zip"
$configPath = Join-Path $projectRoot "config.json"
$templatesPath = Join-Path $projectRoot "app\templates"
$staticPath = Join-Path $projectRoot "app\static"

Push-Location $projectRoot
try {
    & $python -m PyInstaller `
        --noconfirm `
        --clean `
        --onedir `
        --name "Meldingen-en-Kennisplatform" `
        --distpath $distPath `
        --workpath $workPath `
        --specpath $workPath `
        --add-data "$configPath;." `
        --add-data "$templatesPath;app\templates" `
        --add-data "$staticPath;app\static" `
        "run_portable.py"
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller failed with exit code $LASTEXITCODE."
    }

    Copy-Item -LiteralPath (Join-Path $projectRoot "HANDLEIDING.txt") -Destination $packagePath -Force

    if (Test-Path -LiteralPath $zipPath) {
        Remove-Item -LiteralPath $zipPath -Force
    }
    Compress-Archive -Path (Join-Path $packagePath "*") -DestinationPath $zipPath

    Write-Output "Portable package created: $zipPath"
}
finally {
    Pop-Location
}
