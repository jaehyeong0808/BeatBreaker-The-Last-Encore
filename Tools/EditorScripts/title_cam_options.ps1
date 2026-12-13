param([string]$Opts, [string]$Prefix = "titlecam", [int]$Count = 3)
# Usage (PIE on L_A with the title showing): title_cam_options.ps1 '[("A",(x,y,z),(lx,ly,lz),62,None,None), ...]' prefix count
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "_title_cam_options.py") -Raw -Encoding UTF8).Replace("__OPTS__", $Opts)
$pf = Join-Path $s "_title_cam_options_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
Start-Sleep -Seconds ([int](3.5 * $Count + 4))
& (Join-Path $s "ui_crop.ps1") $Prefix -Count $Count
