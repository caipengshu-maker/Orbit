# Windows PowerShell 5.1. Scope UI Automation to the single newly launched
# QA process, never to the foreground window, mouse position, or user's dsh.
param(
    [Parameter(Mandatory)][int]$OrbitProcessId,
    [Parameter(Mandatory)][string]$OrbitExecutable,
    [Parameter(Mandatory)][string]$ExpectedText,
    [string]$Button
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$element = [System.Windows.Automation.AutomationElement]
$children = [System.Windows.Automation.TreeScope]::Children
$descendants = [System.Windows.Automation.TreeScope]::Descendants
$owner = [System.Windows.Automation.PropertyCondition]::new($element::ProcessIdProperty, $OrbitProcessId)
$match = [System.Windows.Automation.PropertyCondition]::new($element::NameProperty, $ExpectedText)
$type = [System.Windows.Automation.PropertyCondition]::new($element::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
$label = [System.Windows.Automation.PropertyCondition]::new($element::NameProperty, $Button)
$control = [System.Windows.Automation.AndCondition]::new($type, $label)
$timer = [System.Diagnostics.Stopwatch]::StartNew()
while ($timer.Elapsed.TotalSeconds -lt 8) {
    $orbit = Get-Process -Id $OrbitProcessId
    if ($orbit.Path -ne $OrbitExecutable) { throw 'Unexpected program; refusing to invoke UI.' }
    $windows = $element::RootElement.FindAll($children, $owner)
    foreach ($window in $windows) {
        try {
            if (-not $window.FindFirst($descendants, $match)) { continue }
            if (-not $Button) { return }
            $buttons = $window.FindAll($descendants, $control)
            if ($buttons.Count -ne 1 -or -not $buttons[0].Current.IsEnabled) { continue }
            $action = $buttons[0].GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
            if (-not $window.FindFirst($descendants, $match)) { throw 'Test prompt changed.' }
            $action.Invoke()
            return
        } catch [System.Windows.Automation.ElementNotAvailableException] {
            # Chromium can replace accessible objects when the card resizes.
        }
    }
    Start-Sleep -Milliseconds 75
}
throw "No matching synthetic Orbit UI after 8 s (window count: $($windows.Count))."
