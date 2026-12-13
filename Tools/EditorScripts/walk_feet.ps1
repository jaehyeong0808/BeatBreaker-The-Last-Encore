param([string]$Move = "0,1", [double]$Secs = 3.0)
# Usage (PIE running): walk_feet.ps1 "0,1" 3  -> idle 1 s, walk forward 3 s, prints foot heights / hips offset.
$s = Split-Path $MyInvocation.MyCommand.Path
function Send-Probe($cmd) {
    $code = (Get-Content (Join-Path $s "_walk_feet.py") -Raw -Encoding UTF8).Replace("__CMD__", $cmd).Replace("__MOVE__", "($Move)").Replace("__SECS__", "$Secs")
    $pf = Join-Path $s "_walk_feet_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
    & (Join-Path $s "ue.ps1") $pf
}
Send-Probe "start"
Start-Sleep -Seconds ([int][Math]::Ceiling($Secs + 2.5))
Send-Probe "stat"
