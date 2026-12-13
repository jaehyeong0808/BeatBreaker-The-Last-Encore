# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    o, e = a.get_actor_bounds(False)
    if e.length() < 2 or e.length() > 2000:
        continue
    if o.x - e.x < 4660 and o.x + e.x > 4200 and o.y - e.y < 1440 and o.y + e.y > 1290 and o.z - e.z < 330 and o.z + e.z > 100:
        print(a.get_actor_label(), a.get_class().get_name(), "o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f)" % (o.x, o.y, o.z, e.x, e.y, e.z))
# [AI] 끝
