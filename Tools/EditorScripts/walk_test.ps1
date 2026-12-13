# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
param([string]$Start, [string]$Route, [int]$Timeout = 30, [int]$Wait = 0)
# Usage: walk_test.ps1 "8450,-400,200,0" "(8700,-400,True),(8300,-400,False)" 25
# Runs _walk_test.py in PIE, waits, then prints the WALK lines from the editor log.
$s = Split-Path $MyInvocation.MyCommand.Path
$code = (Get-Content (Join-Path $s "_walk_test.py") -Raw -Encoding UTF8).Replace("__START__", "($Start)").Replace("__ROUTE__", "[$Route]").Replace("__TIMEOUT__", "$Timeout")
$pf = Join-Path $s "_walk_test_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
$log = Join-Path (Split-Path (Split-Path $s)) ".mcp\UnrealEditor.log"
$before = (Get-Content $log -Encoding UTF8).Count
& (Join-Path $s "ue.ps1") $pf
if ($Wait -le 0) { $Wait = $Timeout + 5 }
Start-Sleep -Seconds $Wait
Get-Content $log -Encoding UTF8 | Select-Object -Skip $before | Where-Object { $_ -match "WALK" } | ForEach-Object { ($_ -split "LogPython: ")[-1] }
# [AI] 끝
