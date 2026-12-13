param([string]$Tests)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "pie_walls.py") -Raw).Replace("__TESTS__", $Tests)
$pf = Join-Path $s "_pie_walls_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
