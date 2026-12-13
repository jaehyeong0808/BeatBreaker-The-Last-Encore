param([string]$Configs, [string]$Shots, [string]$OutDir = "")
# Example: light_ab.ps1 '{"base":{},"nowork":{"BBL_Backstage_worklight":0}}' '{"spine":[9050,-1052,250,-10,0]}'
$s = Split-Path $MyInvocation.MyCommand.Path
if (-not $OutDir) { $OutDir = Join-Path (Split-Path (Split-Path $s)) "Saved\Captures\light" }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$code = (Get-Content (Join-Path $s "light_ab.py") -Raw).Replace("__CONFIGS__", $Configs).Replace("__SHOTS__", $Shots).Replace("__OUTDIR__", $OutDir)
$pf = Join-Path $s "_light_ab_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
