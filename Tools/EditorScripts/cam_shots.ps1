# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Cams, [string]$Out)
# PIE running: screenshot every camera in $Cams ("Cam_A,Cam_B") and put them on one sheet $Out (3 per row, viewport crop).
$s = Split-Path $MyInvocation.MyCommand.Path
$shots = "C:\UE\BeatBreaker\Asset_Test\Saved\Screenshots\WindowsEditor"
$before = @(Get-ChildItem $shots -Filter *.png -ErrorAction SilentlyContinue | % FullName)
$code = (Get-Content (Join-Path $s "_cam_shots.py") -Raw -Encoding UTF8).Replace("__CAMS__", $Cams)
$pf = Join-Path $s "_cam_shots_run.py"; [IO.File]::WriteAllText($pf, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $s "ue.ps1") $pf
$n = ($Cams.Split(",") | ? { $_.Trim() }).Count
Start-Sleep -Seconds ([int](0.9 * $n + 4))
$new = @(Get-ChildItem $shots -Filter *.png | ? { $before -notcontains $_.FullName } | Sort LastWriteTime | % FullName)
Add-Type -AssemblyName System.Drawing
$rows = [math]::Ceiling($new.Count / 3)
$g = New-Object Drawing.Bitmap 1626, ([int]([math]::Max($rows, 1) * 390)); $gr = [Drawing.Graphics]::FromImage($g)
$src = New-Object Drawing.Rectangle 503, 143, 1624, 778
for ($i = 0; $i -lt $new.Count; $i++) {
    $im = [Drawing.Image]::FromFile($new[$i]); $x = [int](($i % 3) * 542); $y = [int]([math]::Floor($i / 3) * 390)
    $gr.DrawImage($im, (New-Object Drawing.Rectangle $x, $y, 541, 389), $src, [Drawing.GraphicsUnit]::Pixel); $im.Dispose()
}
$g.Save($Out); "sheet $Out ($($new.Count) shots)"
# [AI] 끝
