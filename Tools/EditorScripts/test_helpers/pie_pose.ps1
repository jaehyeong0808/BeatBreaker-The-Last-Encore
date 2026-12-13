# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Mode)
$sc="C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\test_helpers"
$code=(Get-Content "$sc\pie_pose.py" -Raw).Replace("__MODE__",$Mode)
[IO.File]::WriteAllText("$sc\_pie_pose_run.txt",$code,(New-Object Text.UTF8Encoding($false)))
& C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA\ue.ps1 "$sc\_pie_pose_run.txt"
# [AI] 끝
