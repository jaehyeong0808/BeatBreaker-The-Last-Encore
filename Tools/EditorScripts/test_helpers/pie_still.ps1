param([string]$Shots, [string]$EV="2.0")
$sc="C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\test_helpers"
$code=(Get-Content "$sc\pie_still.py" -Raw).Replace("__SHOTS__",$Shots).Replace("__EV__",$EV)
[IO.File]::WriteAllText("$sc\_pie_still_run.txt",$code,(New-Object Text.UTF8Encoding($false)))
& C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\ue.ps1 "$sc\_pie_still_run.txt"
