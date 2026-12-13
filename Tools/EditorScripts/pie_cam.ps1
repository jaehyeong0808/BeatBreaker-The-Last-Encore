param([string]$Arg)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "pie_cam.py") -Raw).Replace("__ARG__", $Arg)
$pf = Join-Path $s "_pie_cam_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
