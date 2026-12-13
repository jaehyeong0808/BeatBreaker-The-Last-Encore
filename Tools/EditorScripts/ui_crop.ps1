# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Name, [int]$Count = 1, [int]$X0 = 506, [int]$Y0 = 144, [int]$X1 = 2130, [int]$Y1 = 923)
# Crops the newest editor screenshots ("shot showui" = whole editor window, 2576x1408 on the home PC) to the game
# viewport and saves them as Saved\Captures\light\<Name>.png (<Name>_1.png ... when Count > 1).
# Default rectangle = viewport of the home PC layout; pass -X0 -Y0 -X1 -Y1 if the layout differs.
Add-Type -AssemblyName System.Drawing
$root = Split-Path (Split-Path (Split-Path $MyInvocation.MyCommand.Path))
$files = Get-ChildItem (Join-Path $root "Saved\Screenshots\WindowsEditor") -File | Sort-Object LastWriteTime | Select-Object -Last $Count
$i = 0
foreach ($f in $files) {
    $i++
    $bmp = [System.Drawing.Bitmap]::FromFile($f.FullName)
    $rect = New-Object System.Drawing.Rectangle $X0, $Y0, ([Math]::Min($X1, $bmp.Width) - $X0), ([Math]::Min($Y1, $bmp.Height) - $Y0)
    $crop = $bmp.Clone($rect, $bmp.PixelFormat)
    $out = if ($Count -gt 1) { "$Name`_$i.png" } else { "$Name.png" }
    $crop.Save((Join-Path $root "Saved\Captures\light\$out"), [System.Drawing.Imaging.ImageFormat]::Png)
    $crop.Dispose(); $bmp.Dispose()
    Write-Output "$out  $($rect.Width)x$($rect.Height)"
}
# [AI] 끝
