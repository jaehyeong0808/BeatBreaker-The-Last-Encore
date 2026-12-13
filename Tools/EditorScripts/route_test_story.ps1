# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# Route test with every story door open (all flags of stage 1+2 set). Start points avoid the walled hole at x 10000-10150, y 450-750.
$d = Split-Path $MyInvocation.MyCommand.Path
$tests = @(
  @("5 Spine -> Kane arena",               "9400,-1050,200,300,0",  3, "x>9600"),
  @("6 Kane arena -> archive approach",    "9900,-1200,200,0,300",  3, "y>-800"),
  @("7 Archive approach -> archive",       "9900,-750,230,0,300",   3, "y>-400"),
  @("8 Archive -> shortcut threshold",     "9800,370,230,300,0",    3, "x>10050"),
  @("9 Upper corridor -> north end",       "10250,420,230,0,300",   4, "y>800"),
  @("10 Upper corridor -> stair bottom",   "10250,860,230,-300,0",  5, "x<9750, z low"),
  @("11 Lower passage -> stage turn",      "9600,880,120,-300,0",   4, "x<9300")
)
& "$d\pie.ps1" loadB | Out-Null
& "$d\pie.ps1" play | Out-Null
Start-Sleep 18
& "$d\story_test.ps1" "flags:hall_entered,gate_inspected,aux_on,rehearsal_done,records_heard,badge_seen,kane_push,kane_fight_start,kane_defeated,archive_unlocked,records_reviewed,livelink_done" | Out-Null
Start-Sleep 8
foreach ($t in $tests) {
  & "$d\pie_tests.ps1" ("push:" + $t[1]) | Out-Null
  Start-Sleep $t[2]
  $r = (& "$d\pie_tests.ps1" where) -join " "
  "{0,-40} {1,-26} expect {2}" -f $t[0], $r.Trim(), $t[3]
}
& "$d\pie.ps1" stop | Out-Null
# [AI] 끝
