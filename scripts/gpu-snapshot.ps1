param(
    [Parameter(Mandatory=$true)][int]$ElectronRoot,
    [Parameter(Mandatory=$true)][ValidateSet('pip','helio')][string]$Character
)
$ErrorActionPreference='Stop'
$all = @(Get-CimInstance Win32_Process -Filter "Name='electron.exe'")
$qa = @($all | Where-Object { $_.ProcessId -eq $ElectronRoot -and $_.CommandLine -match 'desktop-check\.cjs\s+performance' })
if ($qa.Count -ne 1) { throw 'Expected an active performance test' }
$ids = @($ElectronRoot)
do {
    $children = @($all | Where-Object { $_.ParentProcessId -in $ids -and $_.ProcessId -notin $ids })
    $ids += @($children | ForEach-Object { $_.ProcessId })
} while ($children.Count)
$samples = @(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory |
    Where-Object { $_.Name -match '^pid_(\d+)_' -and [int]$Matches[1] -in $ids } |
    Select-Object DedicatedUsage,SharedUsage,TotalCommitted)
if (!$samples.Count) { throw 'No GPU samples' }
$snapshot = [ordered]@{
    character=$Character; utc=(Get-Date).ToUniversalTime().ToString('o')
    source='Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory; snapshot of active GPU contexts, not peak'
    electronAgeSeconds=[math]::Round(((Get-Date) - $qa[0].CreationDate).TotalSeconds,2); processesBytes=$samples
}
foreach ($key in 'DedicatedUsage','SharedUsage','TotalCommitted') {
    $snapshot[$key+'MiB'] = [math]::Round(($samples | Measure-Object -Property $key -Sum).Sum / 1MB,2)
}
$snapshot | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath "$PSScriptRoot\..\evidence\gpu-$Character.json" -Encoding ascii
$snapshot
