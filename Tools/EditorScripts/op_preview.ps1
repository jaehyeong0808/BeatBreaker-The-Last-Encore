param([string]$Anim="abp",[double]$Time=0,[string]$Cam="",[string]$Phone="",[string]$Socket="LeftHand")
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "op_preview.py") -Raw -Encoding UTF8).Replace("__ANIM__",$Anim).Replace("__TIME__",[string]$Time).Replace("__CAM__",$Cam).Replace("__PHONE__",$Phone).Replace("__SOCKET__",$Socket)
$pf = Join-Path $s "_op_preview_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf