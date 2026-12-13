# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Out, [int]$Cols, [string[]]$Files, [double]$Scale = 0.5)
# Contact sheet with labels (file base name). Usage: sheet.ps1 out.png 3 a.png,b.png,c.png
Add-Type -AssemblyName System.Drawing
$imgs = $Files | ForEach-Object { [System.Drawing.Image]::FromFile((Resolve-Path $_)) }
$w = [int]($imgs[0].Width * $Scale); $h = [int]($imgs[0].Height * $Scale)
$rows = [math]::Ceiling($imgs.Count / $Cols)
$bmp = New-Object System.Drawing.Bitmap ($w * $Cols), ($h * $rows)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object System.Drawing.Font 'Malgun Gothic', 14, ([System.Drawing.FontStyle]::Bold)
for ($i = 0; $i -lt $imgs.Count; $i++) {
  $x = ($i % $Cols) * $w; $y = [math]::Floor($i / $Cols) * $h
  $g.DrawImage($imgs[$i], $x, $y, $w, $h)
  $label = [IO.Path]::GetFileNameWithoutExtension($Files[$i])
  $g.FillRectangle([System.Drawing.Brushes]::Black, $x, $y, ($label.Length * 11 + 12), 26)
  $g.DrawString($label, $font, [System.Drawing.Brushes]::Yellow, ($x + 4), ($y + 2))
}
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose(); $imgs | ForEach-Object { $_.Dispose() }
"sheet -> $Out"
# [AI] 끝
