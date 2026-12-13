param([string]$Mode)
$sc="C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\test_helpers"
$code=(Get-Content "$sc\pie_pose.py" -Raw).Replace("__MODE__",$Mode)
[IO.File]::WriteAllText("$sc\_pie_pose_run.txt",$code,(New-Object Text.UTF8Encoding($false)))
& C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\ue.ps1 "$sc\_pie_pose_run.txt"
