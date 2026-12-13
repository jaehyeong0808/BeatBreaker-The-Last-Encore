# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Tests)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "pie_walls.py") -Raw).Replace("__TESTS__", $Tests)
$pf = Join-Path $s "_pie_walls_run.py"; [IO.File]::WriteAllText($pf, $code)
& (Join-Path $s "ue.ps1") $pf
# [AI] 끝
