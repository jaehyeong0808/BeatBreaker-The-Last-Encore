# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([double]$Period = 0.5085, [int]$Count = 8, [string]$Shots = "[4]")
# Presses attack Count times every Period seconds in PIE; UI shots after the presses in $Shots (python list).
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "_beat_bot.py") -Raw).Replace("__PERIOD__", "$Period").Replace("__COUNT__", "$Count").Replace("__SHOTS__", $Shots)
$pf = Join-Path $s "_beat_bot_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
# [AI] 끝
