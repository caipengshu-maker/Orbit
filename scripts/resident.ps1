param(
    [Parameter(Mandatory=$true)][int]$Runner,
    [int]$MinimumSeconds=300,
    [ValidatePattern('^[a-z0-9_-]+$')][string]$Character='pip'
)
$ErrorActionPreference='Stop'
# The PID must be that of the isolated node scripts/check-desktop.mjs performance run.
$qa = Get-CimInstance Win32_Process -Filter "ProcessId=$Runner"
if ($qa.Name -ne 'node.exe' -or $qa.CommandLine -notmatch 'check-desktop\.mjs\s+performance') {
    throw 'Expected an active Orbit performance run.'
}
$all = @(Get-CimInstance Win32_Process -Filter "Name='electron.exe'")
$parent = @($all | Where-Object { $_.ParentProcessId -eq $Runner })
if ($parent.Count -ne 1) { throw 'Missing Electron root' }
$tracked = @($parent[0].ProcessId)
do {
    $children = @($all | Where-Object { $_.ParentProcessId -in $tracked -and $_.ProcessId -notin $tracked })
    $tracked += @($children | ForEach-Object { $_.ProcessId })
} while ($children.Count)
$elapsed = ((Get-Date) - $parent[0].CreationDate).TotalSeconds
if ($elapsed -lt $MinimumSeconds) { throw "Only $elapsed seconds elapsed" }
$samples = @(Get-CimInstance Win32_PerfFormattedData_PerfProc_Process -Filter "Name LIKE 'electron%'" |
    Where-Object { $_.IDProcess -in $tracked } | Select-Object WorkingSet,WorkingSetPrivate,PrivateBytes)
if ($samples.Count -ne $tracked.Count -or $samples.Count -lt 2) { throw 'Incomplete process tree' }
$report = [ordered]@{source='Win32_PerfFormattedData_PerfProc_Process';utc=(Get-Date).ToUniversalTime().ToString('o')
    electronAgeSeconds=[math]::Round($elapsed,2); processesBytes=$samples}
foreach ($field in 'WorkingSet','WorkingSetPrivate','PrivateBytes') {
    $report[$field+'MiB'] = [math]::Round(($samples | Measure-Object -Property $field -Sum).Sum / 1MB,2)
}
$report['character']=$Character
$suffix=if($Character -eq 'pip'){''}else{"-$Character"}
$report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$PSScriptRoot\..\evidence\resident-$MinimumSeconds$suffix.json" -Encoding ascii
$report
