param(
    [int]$MaxRecordingSeconds = 60,
    [switch]$Install,
    [string]$DeviceSerial = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Cfg = Get-Content (Join-Path $Root "config\patch-config.json") -Raw | ConvertFrom-Json

$ToolsDir = Join-Path $Root "tools"
$ApkDir = Join-Path $Root "apk"
$DistDir = Join-Path $Root "dist"
$TmpDir = Join-Path $Root "tmp"
New-Item -ItemType Directory -Force -Path $ToolsDir, $ApkDir, $DistDir | Out-Null

$MorpheJar = Join-Path $ToolsDir $Cfg.toolchain.morpheCliJar
$PatchesMpp = Join-Path $ToolsDir $Cfg.toolchain.patchesFile
$InputXapk = Join-Path $ApkDir "Locket_$($Cfg.target.versionName).xapk"
$OutApk = Join-Path $Root $Cfg.outputApk
$ResultJson = Join-Path $DistDir "patch-result.json"

if (-not (Test-Path $MorpheJar)) {
    Write-Host "[1/4] Downloading Morphe CLI $($Cfg.toolchain.morpheCliTag)..."
    gh release download $Cfg.toolchain.morpheCliTag --repo $Cfg.toolchain.morpheCliRepo -p "*.jar" -D $ToolsDir --clobber
}

if (-not (Test-Path $PatchesMpp)) {
    Write-Host "[2/4] Downloading kazexor-patches $($Cfg.toolchain.patchesTag)..."
    gh release download $Cfg.toolchain.patchesTag --repo $Cfg.toolchain.patchesRepo -p $Cfg.toolchain.patchesFile -D $ToolsDir --clobber
}

if (-not (Test-Path $InputXapk)) {
    Write-Host "[3/4] Downloading clean Locket $($Cfg.target.versionName) XAPK..."
    python (Join-Path $PSScriptRoot "download_locket.py") $InputXapk
}

Write-Host "[4/4] Patching Locket with Morphe CLI (maxRecordingSeconds=$MaxRecordingSeconds)..."
& java -Xmx4g -jar $MorpheJar patch `
    "--patches=$PatchesMpp" `
    "--enable=High-quality media" `
    "-OmaxRecordingSeconds=$MaxRecordingSeconds" `
    "--out=$OutApk" `
    "--result-file=$ResultJson" `
    "--temporary-files-path=$TmpDir" `
    $InputXapk

if ($LASTEXITCODE -ne 0) {
    throw "Morphe CLI patching failed with exit code $LASTEXITCODE"
}

Write-Host "Built patched APK: $OutApk"

if ($Install) {
    $adb = (Get-Command adb -ErrorAction SilentlyContinue).Source
    if (-not $adb) {
        $fallback = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
        if (Test-Path $fallback) { $adb = $fallback }
    }
    if (-not $adb) { throw "adb not found in PATH or Android SDK platform-tools." }

    $adbArgs = @()
    if ($DeviceSerial) { $adbArgs += @("-s", $DeviceSerial) }

    Write-Host "Installing $OutApk via ADB..."
    & $adb @adbArgs install -g $OutApk
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Signature mismatch detected; uninstalling previous com.locket.Locket and reinstalling..."
        & $adb @adbArgs uninstall com.locket.Locket | Out-Null
        & $adb @adbArgs install -g $OutApk
        if ($LASTEXITCODE -ne 0) { throw "ADB install failed with exit code $LASTEXITCODE" }
    }
    Write-Host "Installed successfully."
}
