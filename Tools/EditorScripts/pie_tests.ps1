param([string]$Step)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "pie_tests.py") -Raw).Replace("__STEP__", $Step)
$pf = Join-Path $s "_pie_tests_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
