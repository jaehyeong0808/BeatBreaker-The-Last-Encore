# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Shots, [string]$EV="2.0", [string]$Sheet="", [double]$Gamma=1.0)
$sc="C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\test_helpers"
$code=(Get-Content "$sc\pie_cam.py" -Raw).Replace("__SHOTS__",$Shots).Replace("__EV__",$EV)
[IO.File]::WriteAllText("$sc\_pie_cam_run.txt",$code,(New-Object Text.UTF8Encoding($false)))
& C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\ue.ps1 "$sc\_pie_cam_run.txt"
if($Sheet){
  Add-Type -AssemblyName System.Drawing
  $names = [regex]::Matches($Shots, '\("([^"]+)"') | % { $_.Groups[1].Value }
  $w=640;$h=360; $cols=[Math]::Min(3,$names.Count); $rows=[Math]::Ceiling($names.Count/3)
  $bmp=New-Object Drawing.Bitmap ($cols*$w),($rows*$h); $g=[Drawing.Graphics]::FromImage($bmp)
  $ia=New-Object Drawing.Imaging.ImageAttributes; $ia.SetGamma($Gamma)
  $f=New-Object Drawing.Font("Arial",14); 
  for($k=0;$k -lt $names.Count;$k++){ $im=[Drawing.Image]::FromFile("C:\UE\BeatBreaker_1210_test\Asset_Test\Saved\TestShots\$($names[$k]).png"); $x=($k%3)*$w; $y=[Math]::Floor($k/3)*$h
    $g.DrawImage($im,(New-Object Drawing.Rectangle $x,$y,$w,$h),0,0,$im.Width,$im.Height,[Drawing.GraphicsUnit]::Pixel,$ia); $im.Dispose()
    $g.DrawString($names[$k],$f,[Drawing.Brushes]::Yellow,$x+6,$y+4) }
  $bmp.Save("C:\UE\BeatBreaker_1210_test\Asset_Test\Saved\TestShots\$Sheet.jpg",[Drawing.Imaging.ImageFormat]::Jpeg); $g.Dispose(); $bmp.Dispose()
}
# [AI] 끝
