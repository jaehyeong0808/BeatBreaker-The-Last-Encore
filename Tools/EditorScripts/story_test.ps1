# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
param([string]$Step)
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "story_test.py") -Raw -Encoding UTF8).Replace("__STEP__", $Step)
$pf = Join-Path $s "_story_test_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
# [AI] 끝
