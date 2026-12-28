$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$iss = Join-Path $PSScriptRoot "windowtime.iss"
$exe = Join-Path $root "dist\WindowTime.exe"

if (-not (Test-Path -LiteralPath $exe)) {
    throw "WindowTime.exe not found at '$exe'. Build it with PyInstaller first."
}

$isccCandidates = @()
foreach ($base in @(${env:ProgramFiles(x86)}, $env:ProgramFiles)) {
    if ($base -and (Test-Path -LiteralPath $base)) {
        $isccCandidates += @(Get-ChildItem -LiteralPath $base -Directory -Filter "Inno Setup*" -ErrorAction SilentlyContinue |
            ForEach-Object { Join-Path $_.FullName "ISCC.exe" })
    }
}
$iscc = $isccCandidates | Where-Object { Test-Path -LiteralPath $_ } | Sort-Object -Descending | Select-Object -First 1
if (-not $iscc) {
    throw "Inno Setup 6+ not found (ISCC.exe). Install Inno Setup first."
}

$init = Join-Path $root "src\windowtime\__init__.py"
$content = Get-Content -LiteralPath $init -Raw
if ($content -match '__version__ = "([^"]+)"') {
    $version = $Matches[1]
} else {
    throw "Cannot determine the package version from '$init'."
}

Write-Host "Building WindowTime $version installer"
Push-Location -LiteralPath $PSScriptRoot
try {
    & $iscc "/DMyAppVersion=$version" $iss
    $isccExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($isccExitCode -ne 0) {
    exit $isccExitCode
}
