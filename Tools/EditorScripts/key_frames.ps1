# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Key = "A", [string]$Pos = "5244,300,100,0", [int]$N = 16, [double]$Step = 0.08, [double]$T0 = 0.4, [string]$Out = "")
# PIE running: hold KEY at POS and capture N frames, then build a looping GIF (frames_to_gif.ps1).
# Usage: key_frames.ps1 A "5244,300,100,0" 16 0.08 0.4 Saved\Captures\walk_A.gif
$s = Split-Path $MyInvocation.MyCommand.Path
$shots = "C:\UE\BeatBreaker\Asset_Test\Saved\Screenshots\WindowsEditor"
$before = @(Get-ChildItem $shots -Filter *.png -ErrorAction SilentlyContinue | % FullName)
$code = (Get-Content (Join-Path $s "_key_frames.py") -Raw -Encoding UTF8).Replace("__KEY__", $Key).Replace("__POS__", $Pos).Replace("__N__", "$N").Replace("__STEP__", "$Step").Replace("__T0__", "$T0")
$pf = Join-Path $s "_key_frames_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
Start-Sleep -Seconds ([int][Math]::Ceiling($T0 + $N * $Step + 4))
$new = Get-ChildItem $shots -Filter *.png | ? { $before -notcontains $_.FullName } | Sort LastWriteTime | % FullName
$list = Join-Path $env:TEMP "claude_key_frames.txt"; $new | Set-Content $list
"frames: $($new.Count)"
if ($Out) { & (Join-Path $s "frames_to_gif.ps1") $list $Out -DelayCs ([int]($Step * 100)) }
# [AI] 끝
