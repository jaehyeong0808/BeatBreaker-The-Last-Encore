# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
param([string]$Move = "1,0", [double]$Secs = 3.0)
# Usage (PIE running): ad_probe.ps1 "1,0" 3  -> holds D (right) through Enhanced Input for 3 s and prints the log.
$s = Split-Path $MyInvocation.MyCommand.Path
function Send-Probe($cmd) {
    $code = (Get-Content (Join-Path $s "_ad_probe.py") -Raw -Encoding UTF8).Replace("__CMD__", $cmd).Replace("__MOVE__", "($Move)").Replace("__SECS__", "$Secs")
    $pf = Join-Path $s "_ad_probe_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
    & (Join-Path $s "ue.ps1") $pf
}
Send-Probe "start"
Start-Sleep -Seconds ([int][Math]::Ceiling($Secs + 1.5))
Send-Probe "stat"
# [AI] 끝
