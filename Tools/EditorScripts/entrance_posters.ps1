# 2026-12-06 (30장): more posters for the entrance plaza (L_A): the boarded-up spaces around the door and the ad
# kiosk. 1024 x 1536 (same 2:3 as the ECHO posters). Character art is cut from T_Poster_ECHO_Scribble.png.
# Output: Tools\EntranceTex\*.png -> imported by entrance_posters.py.
Add-Type -AssemblyName System.Drawing
$out = "C:\UE\BeatBreaker\Asset_Test\Tools\EntranceTex"
$art = "C:\UE\BeatBreaker\Asset_Test\Tools\ZoneA\T_Poster_ECHO_Scribble.png"
New-Item -ItemType Directory -Force $out | Out-Null
$F = "Malgun Gothic"
$W = 1024; $H = 1536

function New-Canvas { $b = New-Object Drawing.Bitmap $W, $H; $g = [Drawing.Graphics]::FromImage($b); $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'; $g.InterpolationMode = 'HighQualityBicubic'; return @($b, $g) }
function C($a, $r, $gg, $bb) { [Drawing.Color]::FromArgb($a, $r, $gg, $bb) }
function Text($g, $s, $size, $style, $color, $x, $y, $w, $h, $align = 'Center') {
    $font = New-Object Drawing.Font $F, $size, ([Drawing.FontStyle]$style), ([Drawing.GraphicsUnit]::Pixel)
    $sf = New-Object Drawing.StringFormat; $sf.Alignment = $align; $sf.LineAlignment = 'Near'
    $g.DrawString($s, $font, (New-Object Drawing.SolidBrush $color), (New-Object Drawing.RectangleF $x, $y, $w, $h), $sf)
}
function Grime($g, $n, $seed, $strength = 40) {
    $r = New-Object Random $seed
    for ($i = 0; $i -lt $n; $i++) {
        $c = C ($r.Next(6, $strength)) 30 22 14
        $s = $r.Next(6, 70); $g.FillEllipse((New-Object Drawing.SolidBrush $c), $r.Next(-20, $W), $r.Next(-20, $H), $s, $s * (0.3 + $r.NextDouble()))
    }
    # creases
    for ($i = 0; $i -lt 6; $i++) {
        $p = New-Object Drawing.Pen (C 35 255 255 255), 2
        $y = $r.Next($H); $g.DrawLine($p, 0, $y, $W, $y + $r.Next(-60, 60))
    }
}
function Tape($g, $x, $y, $w, $h, $ang) {
    $st = $g.Save(); $g.TranslateTransform($x, $y); $g.RotateTransform($ang)
    $g.FillRectangle((New-Object Drawing.SolidBrush (C 185 232 222 170)), (-$w / 2), (-$h / 2), $w, $h)
    $g.Restore($st)
}
function TornCorner($g, $corner, $size, $seed) {
    $r = New-Object Random $seed
    $pts = New-Object 'System.Collections.Generic.List[Drawing.PointF]'
    if ($corner -eq 'br') { $pts.Add((New-Object Drawing.PointF $W, $H)); $pts.Add((New-Object Drawing.PointF ($W - $size), $H)) ; for ($i = 1; $i -lt 8; $i++) { $t = $i / 8; $pts.Add((New-Object Drawing.PointF ($W - $size * (1 - $t) + $r.Next(-14, 14)), ($H - $size * $t + $r.Next(-14, 14)))) }; $pts.Add((New-Object Drawing.PointF $W, ($H - $size))) }
    else { $pts.Add((New-Object Drawing.PointF 0, 0)); $pts.Add((New-Object Drawing.PointF $size, 0)); for ($i = 1; $i -lt 8; $i++) { $t = $i / 8; $pts.Add((New-Object Drawing.PointF ($size * (1 - $t) + $r.Next(-14, 14)), ($size * $t + $r.Next(-14, 14)))) }; $pts.Add((New-Object Drawing.PointF 0, $size)) }
    $g.FillPolygon((New-Object Drawing.SolidBrush (C 255 58 52 46)), $pts.ToArray())
}
$src = [Drawing.Image]::FromFile($art)
function Art($g, $sx, $sy, $sw, $sh, $dx, $dy, $dw, $dh) {
    $g.DrawImage($src, (New-Object Drawing.Rectangle $dx, $dy, $dw, $dh), (New-Object Drawing.Rectangle $sx, $sy, $sw, $sh), [Drawing.GraphicsUnit]::Pixel)
}

# ---- 1. Hall closed (official notice from the city) ----
$b, $g = New-Canvas
$g.Clear((C 255 222 214 194))
$g.FillRectangle((New-Object Drawing.SolidBrush (C 255 168 22 26)), 0, 0, $W, 230)
Text $g "출입 금지" 120 1 ([Drawing.Color]::White) 0 30 $W 150
Text $g "KEEP OUT  ·  무기한 폐쇄" 40 1 (C 255 255 220 220) 0 165 $W 60
$body = "ECHO HALL`n`n11월 18일 공연 중 발생한`n무대 장치 사고 이후,`n본 건물은 안전 진단이 끝날 때까지`n무기한 폐쇄합니다.`n`n건물 안으로 들어가지 마십시오.`n무단 출입 시 처벌될 수 있습니다."
Text $g $body 50 0 (C 255 34 28 26) 60 300 904 900
Text $g "루미나시 문화시설관리과" 46 1 (C 255 60 50 46) 60 1300 904 70 'Far'
# stamp
$st = $g.Save(); $g.TranslateTransform(250, 1250); $g.RotateTransform(-14)
$g.DrawEllipse((New-Object Drawing.Pen (C 200 200 30 36), 10), -120, -120, 240, 240)
Text $g "폐 쇄" 70 1 (C 200 200 30 36) -120 -48 240 100
$g.Restore($st)
Grime $g 70 31 16
Tape $g 512 18 240 70 -3
Tape $g 980 1500 200 60 40
$b.Save("$out\T_Poster_HallClosed.png"); $g.Dispose(); $b.Dispose()

# ---- 2. LAST ENCORE, cancelled ----
$b, $g = New-Canvas
$br = New-Object Drawing.Drawing2D.LinearGradientBrush((New-Object Drawing.Point 0, 0), (New-Object Drawing.Point 0, $H), (C 255 14 6 34), (C 255 64 10 58))
$g.FillRectangle($br, 0, 0, $W, $H)
$r = New-Object Random 3
for ($i = 0; $i -lt 22; $i++) { $p = New-Object Drawing.Pen (C (50 + $r.Next(70)) 255 (60 + $r.Next(120)) 210), (2 + $r.Next(5)); $x = $r.Next($W); $g.DrawLine($p, $x, 0, $x + $r.Next(-320, 320), $H) }
Art $g 0 380 1024 900 62 330 900 790
Text $g "ECHO" 210 1 (C 255 255 238 250) 0 40 $W 260
Text $g "LAST ENCORE" 92 1 (C 255 255 96 205) 0 1130 $W 130
Text $g "11.18 SAT  19:00   ECHO HALL" 46 0 (C 255 210 210 240) 0 1255 $W 70
Text $g "마지막 공연, 마지막 앙코르" 44 0 (C 255 255 205 240) 0 1330 $W 70
# cancelled band
$st = $g.Save(); $g.TranslateTransform(512, 760); $g.RotateTransform(-24)
$g.FillRectangle((New-Object Drawing.SolidBrush (C 235 214 28 34)), -900, -95, 1800, 190)
Text $g "공연 취소  CANCELLED" 104 1 ([Drawing.Color]::White) -900 -70 1800 160
$g.Restore($st)
Grime $g 170 41 50
TornCorner $g 'br' 230 7
$b.Save("$out\T_Poster_LastEncoreCancelled.png"); $g.Dispose(); $b.Dispose()

# ---- 3. Fans waiting for Eve (hand-made) ----
$b, $g = New-Canvas
$g.Clear((C 255 246 240 246))
$r = New-Object Random 9
for ($i = 0; $i -lt 60; $i++) { $s = $r.Next(20, 60); $g.FillEllipse((New-Object Drawing.SolidBrush (C 70 (180 + $r.Next(70)) (150 + $r.Next(60)) 255)), $r.Next($W), $r.Next($H), $s, $s) }
Text $g "이브를 기다려요" 108 1 (C 255 120 60 170) 0 70 $W 150
Text $g "WE'RE STILL WAITING, EVE" 44 1 (C 255 170 90 200) 0 200 $W 70
$g.FillRectangle((New-Object Drawing.SolidBrush (C 255 255 255 255)), 222, 300, 580, 760)
Art $g 680 360 344 452 242 320 540 710
$g.DrawRectangle((New-Object Drawing.Pen (C 255 40 30 60), 3), 242, 320, 540, 710)
Tape $g 300 300 160 50 -20
Tape $g 724 300 160 50 18
$msg = "그날 이후로 아무도 언니를 못 봤대요.`n어디에 있든, 괜찮기만 하면 돼요.`n다시 건반 치는 모습 보고 싶어요."
Text $g $msg 46 0 (C 255 70 50 90) 40 1100 944 240
Text $g "- ECHO 팬클럽 RESONANCE -" 40 1 (C 255 120 60 170) 0 1300 $W 60
Text $g "♥" 90 1 (C 255 230 90 150) 820 1380 160 110
Grime $g 50 51 14
$b.Save("$out\T_Poster_WaitingEve.png"); $g.Dispose(); $b.Dispose()

# ---- 4. Kain hiatus (music magazine ad) ----
$b, $g = New-Canvas
$g.Clear((C 255 16 14 18))
Art $g 0 330 400 980 0 160 640 1300
$br = New-Object Drawing.Drawing2D.LinearGradientBrush((New-Object Drawing.Point 380, 0), (New-Object Drawing.Point 700, 0), (C 0 16 14 18), (C 255 16 14 18))
$g.FillRectangle($br, 380, 0, 320, $H)
$g.FillRectangle((New-Object Drawing.SolidBrush (C 255 16 14 18)), 699, 0, 330, $H)
$g.FillRectangle((New-Object Drawing.SolidBrush (C 255 220 36 40)), 0, 0, $W, 150)
Text $g "BEAT MAGAZINE" 86 1 ([Drawing.Color]::White) 30 22 964 120 'Near'
Text $g "12월호" 40 1 (C 255 255 220 220) 30 50 964 80 'Far'
Text $g "KAIN" 150 1 (C 255 240 240 240) 420 250 574 200 'Far'
Text $g "ECHO 드러머 케인`n무기한 활동 중단" 54 1 (C 255 240 70 70) 470 500 530 200 'Far'
Text $g "`"그날 이후로`n스틱을 쥘 수가 없다`"" 46 0 (C 255 220 220 220) 470 720 530 200 'Far'
Text $g "단독 인터뷰 · 사고 3개월 후의`n남은 멤버들" 36 0 (C 255 170 170 180) 470 940 530 140 'Far'
Grime $g 120 61 60
TornCorner $g 'br' 200 13
$b.Save("$out\T_Poster_KainHiatus.png"); $g.Dispose(); $b.Dispose()

# ---- 5. Refund closed (box office notice) ----
$b, $g = New-Canvas
$g.Clear((C 255 232 230 222))
$g.FillRectangle((New-Object Drawing.SolidBrush (C 255 28 52 96)), 0, 0, $W, 210)
Text $g "관람권 환불 안내" 92 1 ([Drawing.Color]::White) 0 40 $W 130
Text $g "ECHO 'LAST ENCORE'  11.18" 40 0 (C 255 200 215 240) 0 150 $W 60
$body = "11월 18일 공연 관람권의`n환불 접수는`n2월 28일로 마감되었습니다.`n`n그동안 ECHO를 아껴 주신`n관객 여러분께`n진심으로 감사드립니다."
Text $g $body 56 0 (C 255 30 30 40) 60 330 904 820
$g.FillRectangle((New-Object Drawing.SolidBrush (C 255 28 52 96)), 60, 1180, 904, 4)
Text $g "ECHO HALL 운영사무국" 46 1 (C 255 40 50 70) 60 1210 904 70 'Far'
$st = $g.Save(); $g.TranslateTransform(300, 1080); $g.RotateTransform(10)
$g.DrawRectangle((New-Object Drawing.Pen (C 210 200 30 36), 9), -190, -60, 380, 120)
Text $g "접수 마감" 70 1 (C 210 200 30 36) -190 -48 380 110
$g.Restore($st)
Grime $g 60 71 16
$b.Save("$out\T_Poster_RefundClosed.png"); $g.Dispose(); $b.Dispose()

$src.Dispose()
Get-ChildItem $out | Select Name, Length
