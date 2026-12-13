param([string]$Sub, [string]$Name, [string]$Delay = "0.6")
# Arms a per-frame watcher in PIE: when the story line contains $Sub, waits $Delay s and takes Saved\Shots\$Name.png (+ a UI shot).
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "_shot_on_line.py") -Raw -Encoding UTF8).Replace("__SUB__", $Sub).Replace("__NAME__", $Name).Replace("__DELAY__", $Delay)
$pf = Join-Path $s "_shot_on_line_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
