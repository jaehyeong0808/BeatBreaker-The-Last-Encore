# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
$d = Split-Path $MyInvocation.MyCommand.Path
$tests = @(
  @("1 Pit -> stage (front stairs)",        "7700,0,130,300,0",       3, "x>8150, z~182"),
  @("2 Stage -> backstage entry (left wing)","8600,-500,200,190,-300", 3, "near 8949,-1052"),
  @("3 Wing -> backstage spine",            "8949,-1052,200,300,0",   3, "x>9300"),
  @("4 Spine -> training room",             "9300,-1050,200,0,-300",  3, "y<-1300"),
  @("5 Spine -> Kane arena",                "9400,-1050,200,300,0",   3, "x>9600"),
  @("6 Kane arena -> archive approach",     "9900,-1200,200,0,300",   3, "y>-800"),
  @("7 Archive approach -> control room",   "9900,-750,230,0,300",    3, "y>-400"),
  @("8 Control room -> archive threshold",  "9800,370,230,300,0",     3, "x>10000"),
  @("9 Cross corridor -> stair top",        "10050,500,230,0,300",    3, "y>800"),
  @("10 Stair top -> stair bottom",         "10070,860,230,-300,0",   4, "x<9750, z low"),
  @("11 Lower passage -> stage turn",       "9600,880,120,-300,0",    4, "x<9300")
)
& "$d\pie.ps1" loadB | Out-Null
& "$d\pie.ps1" play | Out-Null
Start-Sleep 14
foreach ($t in $tests) {
  & "$d\pie_tests.ps1" ("push:" + $t[1]) | Out-Null
  Start-Sleep $t[2]
  $r = (& "$d\pie_tests.ps1" where) -join " "
  "{0,-42} {1,-26} expect {2}" -f $t[0], $r.Trim(), $t[3]
}
& "$d\pie.ps1" stop | Out-Null
# [AI] 끝
