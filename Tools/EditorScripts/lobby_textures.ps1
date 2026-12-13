# Draws the lobby dressing textures (PNG) into Tools\LobbyTex: LAST ENCORE concert poster, cancellation notice,
# memorial sticky notes, box office sign. Imported by lobby_dress (Python) afterwards.
Add-Type -AssemblyName System.Drawing
$out = "C:\UE\BeatBreaker\Asset_Test\Tools\LobbyTex"
New-Item -ItemType Directory -Force $out | Out-Null
$F = "Malgun Gothic"

function New-Canvas($w, $h) { $b = New-Object Drawing.Bitmap $w, $h; $g = [Drawing.Graphics]::FromImage($b); $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'; return @($b, $g) }
function Text($g, $s, $size, $style, $color, $x, $y, $w, $h, $align = 'Center') {
    $font = New-Object Drawing.Font $F, $size, ([Drawing.FontStyle]$style), ([Drawing.GraphicsUnit]::Pixel)
    $sf = New-Object Drawing.StringFormat; $sf.Alignment = $align; $sf.LineAlignment = 'Near'
    $g.DrawString($s, $font, (New-Object Drawing.SolidBrush $color), (New-Object Drawing.RectangleF $x, $y, $w, $h), $sf)
}
function Grime($g, $w, $h, $n, $seed) {
    $r = New-Object Random $seed
    for ($i = 0; $i -lt $n; $i++) {
        $a = $r.Next(8, 40); $c = [Drawing.Color]::FromArgb($a, 30, 22, 14)
        $s = $r.Next(6, 90); $g.FillEllipse((New-Object Drawing.SolidBrush $c), $r.Next(-20, $w), $r.Next(-20, $h), $s, $s * (0.4 + $r.NextDouble()))
    }
}

# ---- 1. LAST ENCORE concert poster (1024 x 1448) ----
$b, $g = New-Canvas 1024 1448
$br = New-Object Drawing.Drawing2D.LinearGradientBrush((New-Object Drawing.Point 0, 0), (New-Object Drawing.Point 0, 1448), [Drawing.Color]::FromArgb(255, 18, 6, 40), [Drawing.Color]::FromArgb(255, 70, 8, 60))
$g.FillRectangle($br, 0, 0, 1024, 1448)
$r = New-Object Random 7
for ($i = 0; $i -lt 26; $i++) { $p = New-Object Drawing.Pen ([Drawing.Color]::FromArgb(60 + $r.Next(80), 255, 60 + $r.Next(120), 200)), (2 + $r.Next(6)); $x = $r.Next(1024); $g.DrawLine($p, $x, 0, $x + $r.Next(-300, 300), 1448) }
$g.FillEllipse((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(90, 255, 80, 200))), 212, 360, 600, 600)
$g.FillEllipse((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, 10, 4, 22))), 262, 410, 500, 500)
Text $g "ECHO" 250 1 ([Drawing.Color]::FromArgb(255, 255, 236, 250)) 0 70 1024 300
Text $g "LAST ENCORE" 96 1 ([Drawing.Color]::FromArgb(255, 255, 90, 200)) 0 960 1024 140
Text $g "LEON  ·  KANE  ·  EVE" 54 0 ([Drawing.Color]::FromArgb(255, 220, 220, 255)) 0 1090 1024 80
Text $g "11.18 SAT  19:00   ECHO HALL" 44 0 ([Drawing.Color]::FromArgb(255, 200, 200, 230)) 0 1180 1024 70
Text $g "마지막 공연, 마지막 앙코르" 42 0 ([Drawing.Color]::FromArgb(255, 255, 200, 240)) 0 1260 1024 70
# SOLD OUT stamp
$g.TranslateTransform(700, 560); $g.RotateTransform(-18)
$pen = New-Object Drawing.Pen ([Drawing.Color]::FromArgb(230, 230, 30, 40)), 12
$g.DrawRectangle($pen, -260, -70, 520, 140)
Text $g "SOLD OUT" 86 1 ([Drawing.Color]::FromArgb(230, 230, 30, 40)) -300 -58 600 140
$g.ResetTransform()
Grime $g 1024 1448 160 11
$g.FillPolygon((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, 60, 55, 50))), [Drawing.Point[]]@((New-Object Drawing.Point 1024, 1448), (New-Object Drawing.Point 760, 1448), (New-Object Drawing.Point 1024, 1210)))
$b.Save("$out\T_Poster_LastEncore.png"); $g.Dispose(); $b.Dispose()

# ---- 2. Cancellation notice (A4 paper, 1024 x 1448) ----
$b, $g = New-Canvas 1024 1448
$g.Clear([Drawing.Color]::FromArgb(255, 226, 220, 204))
$g.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, 170, 20, 24))), 0, 0, 1024, 170)
Text $g "공연 중단 및 폐쇄 안내" 76 1 ([Drawing.Color]::White) 0 40 1024 120
$body = "11월 18일 ECHO 'LAST ENCORE' 공연은`n무대 장치 사고로`n중단되었습니다.`n`n관객 여러분의 안전을 위해`n본 공연장은 무기한 폐쇄합니다.`n`n· 환불 문의: 1층 매표소 (운영 중단)`n· 사고 원인은 현재 조사 중입니다.`n`n관계자 외 출입 금지"
Text $g $body 46 0 ([Drawing.Color]::FromArgb(255, 30, 26, 24)) 70 260 884 900 'Near'
Text $g "ECHO HALL 운영사무국" 44 1 ([Drawing.Color]::FromArgb(255, 60, 50, 46)) 70 1250 884 80 'Far'
Grime $g 1024 1448 90 23
$g.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(170, 230, 220, 150))), 420, -10, 190, 60)
$b.Save("$out\T_Notice_Closed.png"); $g.Dispose(); $b.Dispose()

# ---- 3. Memorial sticky notes collage (1024 x 768, transparent) ----
$b, $g = New-Canvas 1024 768
$g.Clear([Drawing.Color]::FromArgb(0, 0, 0, 0))
$notes = @(
    @("다시 무대에서`n보고 싶어요", 255, 236, 120), @("ECHO`n영원히 ♥", 255, 190, 220), @("이브 언니`n괜찮은 거죠?", 190, 235, 255),
    @("케인 오빠 드럼`n아직 생각나요", 210, 255, 190), @("리온`n왜 그랬어", 255, 236, 120), @("마지막 앙코르`n못 들었어", 255, 210, 170),
    @("11.18`n잊지 않을게", 230, 210, 255), @("돌아와 줘", 255, 236, 120), @("무대 위의`n셋이 좋았어", 190, 235, 255))
$r = New-Object Random 5
for ($i = 0; $i -lt $notes.Count; $i++) {
    $n = $notes[$i]; $cx = 40 + ($i % 3) * 330 + $r.Next(-20, 30); $cy = 30 + [math]::Floor($i / 3) * 245 + $r.Next(-15, 20)
    $g.TranslateTransform($cx + 140, $cy + 110); $g.RotateTransform($r.Next(-12, 12))
    $g.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(110, 0, 0, 0))), -132, -100, 280, 220)
    $g.FillRectangle((New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, $n[1], $n[2], $n[3]))), -140, -110, 280, 220)
    $ink = if ($n[0] -like "리온*") { [Drawing.Color]::FromArgb(255, 170, 10, 20) } else { [Drawing.Color]::FromArgb(255, 30, 30, 60) }
    Text $g $n[0] 36 0 $ink -138 -60 276 200
    $g.ResetTransform()
}
$b.Save("$out\T_Memorial_Notes.png"); $g.Dispose(); $b.Dispose()

# ---- 4. Box office sign (1024 x 256) ----
$b, $g = New-Canvas 1024 256
$g.Clear([Drawing.Color]::FromArgb(255, 14, 12, 18))
Text $g "매표소  BOX OFFICE" 92 1 ([Drawing.Color]::FromArgb(255, 235, 225, 210)) 0 20 1024 130
Text $g "영업 종료 · CLOSED" 56 1 ([Drawing.Color]::FromArgb(255, 220, 40, 40)) 0 150 1024 90
$b.Save("$out\T_Sign_BoxOffice.png"); $g.Dispose(); $b.Dispose()

# ---- 5. Merch price board (1024 x 768) ----
$b, $g = New-Canvas 1024 768
$g.Clear([Drawing.Color]::FromArgb(255, 20, 20, 24))
Text $g "ECHO OFFICIAL MERCH" 74 1 ([Drawing.Color]::FromArgb(255, 255, 120, 210)) 0 30 1024 110
Text $g "LAST ENCORE TOUR TEE ........ 35,000`nLIGHT STICK ........................ 28,000`n1st ALBUM 'RESONANCE' ......... 22,000`nTOWEL ................................... 15,000" 44 0 ([Drawing.Color]::FromArgb(255, 220, 220, 230)) 70 190 900 400 'Near'
Text $g "SOLD OUT" 90 1 ([Drawing.Color]::FromArgb(200, 220, 40, 40)) 0 600 1024 140
Grime $g 1024 768 140 31
$b.Save("$out\T_Merch_Board.png"); $g.Dispose(); $b.Dispose()
"lobby textures ok"
