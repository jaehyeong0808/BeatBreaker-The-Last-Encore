# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
TESTS = __TESTS__
for name, start, end in TESTS:
    pawn.set_actor_location(unreal.Vector(*start), False, True)
    pawn.set_actor_location(unreal.Vector(*end), True, False)
    p = pawn.get_actor_location()
    blocked = (abs(p.x - end[0]) > 5 or abs(p.y - end[1]) > 5)
    print("%-28s stopped at (%.0f, %.0f, %.0f)  %s" % (name, p.x, p.y, p.z, "BLOCKED" if blocked else "PASSED THROUGH"))
# [AI] 끝
