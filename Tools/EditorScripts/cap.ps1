# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Shots)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "cap.py") -Raw).Replace("__SHOTS__", $Shots).Replace("__OUTDIR__", $s)
$pf = Join-Path $s "_cap_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
# [AI] 끝
