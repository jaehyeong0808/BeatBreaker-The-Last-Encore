# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Anim="abp",[double]$Time=0,[string]$Cam="",[string]$Phone="",[string]$Socket="LeftHand")
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "op_preview.py") -Raw -Encoding UTF8).Replace("__ANIM__",$Anim).Replace("__TIME__",[string]$Time).Replace("__CAM__",$Cam).Replace("__PHONE__",$Phone).Replace("__SOCKET__",$Socket)
$pf = Join-Path $s "_op_preview_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
# [AI] 끝
