# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$ListFile, [string]$Out, [int]$X = 503, [int]$Y = 143, [int]$W = 1624, [int]$H = 778, [double]$Scale = 0.5, [int]$DelayCs = 12)
# Crops a list of screenshots (one path per line) to the PIE viewport and writes a looping animated GIF (WPF encoder,
# per-frame delay in 1/100 s, NETSCAPE2.0 loop block patched in). Used for the title-motion preview.
Add-Type -AssemblyName PresentationCore, WindowsBase
$enc = New-Object System.Windows.Media.Imaging.GifBitmapEncoder
foreach ($p in Get-Content $ListFile) {
    $src = New-Object System.Windows.Media.Imaging.BitmapImage
    $src.BeginInit(); $src.UriSource = New-Object Uri($p); $src.CacheOption = 'OnLoad'; $src.EndInit()
    $crop = New-Object System.Windows.Media.Imaging.CroppedBitmap($src, (New-Object System.Windows.Int32Rect($X, $Y, $W, $H)))
    $sc = New-Object System.Windows.Media.Imaging.TransformedBitmap($crop, (New-Object System.Windows.Media.ScaleTransform($Scale, $Scale)))
    $md = New-Object System.Windows.Media.Imaging.BitmapMetadata("gif")
    $md.SetQuery("/grctlext/Delay", [uint16]$DelayCs)
    $enc.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($sc, $null, $md, $null))
}
$ms = New-Object IO.MemoryStream
$enc.Save($ms)
$b = $ms.ToArray()
$flags = $b[10]
$at = 13
if ($flags -band 0x80) { $at += 3 * [math]::Pow(2, ($flags -band 7) + 1) }
$loop = [byte[]](0x21, 0xFF, 0x0B) + [Text.Encoding]::ASCII.GetBytes("NETSCAPE2.0") + [byte[]](0x03, 0x01, 0x00, 0x00, 0x00)
$outBytes = $b[0..($at - 1)] + $loop + $b[$at..($b.Length - 1)]
[IO.File]::WriteAllBytes($Out, [byte[]]$outBytes)
"wrote $Out  frames $($enc.Frames.Count)  $([math]::Round($outBytes.Length / 1MB, 2)) MB"
# [AI] 끝
