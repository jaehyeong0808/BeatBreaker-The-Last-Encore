# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string[]]$Anims, [double[]]$Times, [string]$Out, [double]$Yaw = 90)
# PIE: freezes Leon in each anim at each time (side view) and builds one contact sheet (rows = anims, cols = times).
Add-Type -AssemblyName System.Drawing
$z = $PSScriptRoot
$tmp = Join-Path $env:TEMP "_pose.py"
$cell = New-Object Drawing.Rectangle 1100, 360, 450, 380   # around Leon in the full-size editor window grab
$w = 270; $h = 228
$sheet = New-Object Drawing.Bitmap ($w * $Times.Count), ($h * $Anims.Count)
$g = [Drawing.Graphics]::FromImage($sheet)
$font = New-Object Drawing.Font 'Arial', 11
for ($r = 0; $r -lt $Anims.Count; $r++) {
  for ($c = 0; $c -lt $Times.Count; $c++) {
    $py = @"
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
a = unreal.load_asset("$($Anims[$r])")
pawn.set_actor_rotation(unreal.Rotator(0, pc.get_control_rotation().yaw + $Yaw, 0), False)
mesh.play_animation(a, False)
mesh.set_position(min($($Times[$c]), a.get_play_length()), False)
mesh.set_play_rate(0.0)
print("ok")
"@
    [IO.File]::WriteAllText($tmp, $py, (New-Object Text.UTF8Encoding($false)))
    & (Join-Path $z "ue.ps1") $tmp | Out-Null
    Start-Sleep -Milliseconds 250
    $f = Join-Path $env:TEMP "_pose_grab.jpg"
    & (Join-Path $z "winshot.ps1") -Out $f -Scale 1.0
    $im = [Drawing.Image]::FromFile($f)
    $g.DrawImage($im, (New-Object Drawing.Rectangle ($c * $w), ($r * $h), $w, $h), $cell, [Drawing.GraphicsUnit]::Pixel)
    $im.Dispose()
    $label = "{0}  {1:0.00}s" -f ($Anims[$r] -split '/')[-1], $Times[$c]
    $g.DrawString($label, $font, [Drawing.Brushes]::Yellow, ($c * $w) + 3, ($r * $h) + 3)
  }
}
$sheet.Save($Out, [Drawing.Imaging.ImageFormat]::Jpeg)
$g.Dispose(); $sheet.Dispose()
# [AI] 끝
