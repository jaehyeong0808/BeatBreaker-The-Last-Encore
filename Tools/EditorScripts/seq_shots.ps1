# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Tp, [string]$Prefix, [string]$Times)
# PIE: teleport (optional) then timed player-view shots. Example: seq_shots.ps1 "4300,150,100,0" doorA "0.4,1.0,1.6,2.2"
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "_seq_shots.py") -Raw -Encoding UTF8).Replace("__TP__", $Tp).Replace("__PREFIX__", $Prefix).Replace("__TIMES__", $Times)
$pf = Join-Path $s "_seq_shots_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
# [AI] 끝
