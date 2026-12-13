param([string]$Cams, [string]$Fb = "False", [string]$Stage = "False")
# PIE: shoot several cameras in one go (see _cam_seq.py). Cams = comma list of CameraActor labels.
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "_cam_seq.py") -Raw -Encoding UTF8).Replace("__CAMS__", $Cams).Replace("__FB__", $Fb).Replace("__STAGE__", $Stage)
$pf = Join-Path $s "_cam_seq_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
