param([string]$Start = "None", [double]$Secs = 3.0, [double]$Right = 0.0, [string]$Tune = "None")
# Tune = "accel,friction,turnrate,braking" applied to the PIE pawn before the run (or None).
# Usage (PIE running): move_probe.ps1 "13250,1118,340,180" 3 0   -> holds W (and Right) and prints the log.
$s = Split-Path $MyInvocation.MyCommand.Path
function Send-Probe($cmd) {
    $st = if ($Start -eq "None") { "None" } else { "($Start)" }
    $code = (Get-Content (Join-Path $s "_move_probe.py") -Raw -Encoding UTF8).Replace("__CMD__", $cmd).Replace("__START__", $st).Replace("__SECS__", "$Secs").Replace("__RIGHT__", "$Right").Replace("__TUNE__", $(if ($Tune -eq "None") { "None" } else { "($Tune)" }))
    $pf = Join-Path $s "_move_probe_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
    & (Join-Path $s "ue.ps1") $pf
}
Send-Probe "start"
Start-Sleep -Seconds ([int][Math]::Ceiling($Secs + 1.5))
Send-Probe "stat"
