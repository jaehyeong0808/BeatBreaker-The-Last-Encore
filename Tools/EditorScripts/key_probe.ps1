# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
param([string]$Key = "D", [double]$Secs = 2.0)
# Usage (PIE running): key_probe.ps1 D 2  -> holds the real key D (Enhanced Input Input.+key) for 2 s, prints the path.
$s = Split-Path $MyInvocation.MyCommand.Path
function Send-Probe($cmd) {
    $code = (Get-Content (Join-Path $s "_key_probe.py") -Raw -Encoding UTF8).Replace("__CMD__", $cmd).Replace("__KEY__", $Key).Replace("__SECS__", "$Secs")
    $pf = Join-Path $s "_key_probe_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
    & (Join-Path $s "ue.ps1") $pf
}
Send-Probe "start"
Start-Sleep -Seconds ([int][Math]::Ceiling($Secs + 1.5))
Send-Probe "stat"
# [AI] 끝
