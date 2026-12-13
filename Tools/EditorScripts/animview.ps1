param([string]$Anim = "", [double]$Rate = 1.0, [double]$Yaw = 90, [int]$Shots = 0, [int]$IntervalMs = 150, [string]$Out = "")
# Plays an anim on Leon in PIE (side view) and optionally grabs $Shots frames of the editor window into $Out_NN.jpg.
$src = Join-Path $PSScriptRoot "_animview.py"
$tmp = Join-Path $env:TEMP "_animview_run.py"
$code = [IO.File]::ReadAllText($src).Replace("__ANIM__", $Anim).Replace("__RATE__", "$Rate").Replace("__YAW__", "$Yaw")
[IO.File]::WriteAllText($tmp, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $PSScriptRoot "ue.ps1") $tmp
if ($Shots -gt 0) {
  Start-Sleep -Milliseconds 300
  & (Join-Path $PSScriptRoot "winshot.ps1") -Out $Out -Count $Shots -IntervalMs $IntervalMs -Scale 0.5
}
