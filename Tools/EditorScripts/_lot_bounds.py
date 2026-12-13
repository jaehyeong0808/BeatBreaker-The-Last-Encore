# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith("Lot_") and not l.startswith("Lot_Fence"):
        o, e = a.get_actor_bounds(False)
        print("%-18s x %5.0f..%5.0f y %5.0f..%5.0f z %4.0f..%4.0f" % (l, o.x-e.x, o.x+e.x, o.y-e.y, o.y+e.y, o.z-e.z, o.z+e.z))
# [AI] 끝
