# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Out = "C:\UE\BeatBreaker\Asset_Test\Saved\Shots\win.jpg", [int]$Count = 1, [int]$IntervalMs = 0, [double]$Scale = 0.5)
# Captures the Unreal Editor main window even when other windows cover it (PrintWindow, PW_RENDERFULLCONTENT).
# With -Count > 1 writes <Out>_00.jpg, _01.jpg ... every IntervalMs.
Add-Type -AssemblyName System.Drawing
if (-not ([System.Management.Automation.PSTypeName]'WinShot').Type) {
Add-Type -ReferencedAssemblies System.Drawing @'
using System; using System.Drawing; using System.Runtime.InteropServices;
public class WinShot {
  [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
  public static Bitmap Grab(IntPtr h) {
    RECT r; GetWindowRect(h, out r);
    var b = new Bitmap(r.R - r.L, r.B - r.T);
    using (var g = Graphics.FromImage(b)) { var dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); }
    return b;
  }
}
'@
}
$h = (Get-Process UnrealEditor | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1).MainWindowHandle
for ($i = 0; $i -lt $Count; $i++) {
  $b = [WinShot]::Grab($h)
  $s = New-Object Drawing.Bitmap ([int]($b.Width * $Scale)), ([int]($b.Height * $Scale))
  $g = [Drawing.Graphics]::FromImage($s); $g.DrawImage($b, 0, 0, $s.Width, $s.Height); $g.Dispose(); $b.Dispose()
  $p = if ($Count -gt 1) { $Out -replace '\.jpg$', ('_{0:D2}.jpg' -f $i) } else { $Out }
  $s.Save($p, [Drawing.Imaging.ImageFormat]::Jpeg); $s.Dispose()
  if ($IntervalMs -gt 0) { Start-Sleep -Milliseconds $IntervalMs }
}
# [AI] 끝
