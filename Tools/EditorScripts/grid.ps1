# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Out, [string[]]$Names)
# Combines up to 4 Saved\Shots\cam_<name>.png into a 2x2 grid Saved\Shots\<Out>.png
Add-Type -AssemblyName System.Drawing
$dir = "C:\UE\BeatBreaker\Asset_Test\Saved\Shots"
$g = New-Object Drawing.Bitmap 1280, 720
$gr = [Drawing.Graphics]::FromImage($g)
$i = 0
foreach ($n in $Names) {
    $f = Join-Path $dir "cam_$n.png"
    if (Test-Path $f) {
        $im = [Drawing.Image]::FromFile($f)
        $gr.DrawImage($im, ($i % 2) * 640, [math]::Floor($i / 2) * 360, 640, 360)
        $im.Dispose()
    }
    $i++
}
$g.Save((Join-Path $dir "$Out.png"))
"grid $Out"
# [AI] 끝
