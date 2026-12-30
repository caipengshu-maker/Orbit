[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidatePattern('^[a-zA-Z0-9](?:[a-zA-Z0-9_.-]*[a-zA-Z0-9_-])?$')]
    [string]$Profile = 'web',
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$dsh = Get-Command 'dsh.exe','dsh.cmd','dsh' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $dsh) { throw 'Orbit needs the dsh CLI on PATH. Install or open your company dsh environment, then retry.' }
$dataRoot = if ([string]::IsNullOrWhiteSpace($env:DSH_HOME)) {
    Join-Path $env:USERPROFILE '.dsh'
} else {
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($env:DSH_HOME)
}
$profileDir = Join-Path $dataRoot "profiles\$Profile"
$configPath = Join-Path $profileDir 'package.json'
$existing = Test-Path -LiteralPath $configPath -PathType Leaf
if (-not $existing -and $Profile -eq 'desktop') {
    throw 'Start DeepSeek Harness Desktop once to initialize this profile, then fully quit it and retry.'
}
if ($Uninstall -and -not $existing) { throw "No dsh profile at $profileDir" }
if (-not $Uninstall) {
    $exe = Join-Path (Split-Path -Parent $PSScriptRoot) 'Orbit.exe'
    foreach ($required in @($exe, 'index.mjs', 'desktop.mjs', 'prompts.mjs', 'package.json', 'cordis.patch.yml')) {
        $file = if ([IO.Path]::IsPathRooted($required)) { $required } else { Join-Path $PSScriptRoot $required }
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Incomplete Orbit package: $file" }
    }
}
$action = if ($Uninstall) { 'Remove Orbit' } else { "Link Orbit from $PSScriptRoot" }
if (-not $PSCmdlet.ShouldProcess($profileDir, $action)) { return }
if ($existing) {
    $stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')
    $backup = Join-Path $dataRoot "orbit-backups\$Profile\$stamp"
    [void][IO.Directory]::CreateDirectory($backup)
    foreach ($file in @('package.json', 'cordis.yml', 'cordis.patch.yml', 'pnpm-lock.yaml', 'pnpm-workspace.yaml')) {
        $item = Join-Path $profileDir $file
        if (Test-Path -LiteralPath $item -PathType Leaf) { Copy-Item -LiteralPath $item -Destination $backup }
    }
    Write-Host "Profile backup: $backup"
}
if ($Uninstall) {
    & $dsh.Source plugin --profile $Profile remove dsh-orbit-companion --config.offline=true
} else {
    & $dsh.Source plugin --profile $Profile add "link:$PSScriptRoot" --offline
}
if ($LASTEXITCODE -ne 0) { throw "dsh plugin failed ($LASTEXITCODE). Check the profile, CLI, and local pnpm cache." }
$manifest = Get-Content -Raw -Encoding UTF8 -LiteralPath $configPath | ConvertFrom-Json
$registered = $manifest.dsh.profile.bundles -contains 'dsh-orbit-companion'
if ($registered -eq [bool]$Uninstall) {
    throw "Unexpected dsh bundle registration in $configPath. Check the profile before restarting."
}
Write-Host "Restart the dsh host for profile '$Profile'."
