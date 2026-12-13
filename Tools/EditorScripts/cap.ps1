param([string]$Shots)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "cap.py") -Raw).Replace("__SHOTS__", $Shots).Replace("__OUTDIR__", $s)
$pf = Join-Path $s "_cap_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
