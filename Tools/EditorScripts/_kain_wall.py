# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def tr(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return ("%.0f,%.0f,%.0f" % (t[4].x, t[4].y, t[4].z), t[9].get_actor_label() if t[9] else None) if t and t[0] else None
print("fwd", tr((4030, 2438, 200), (4030, 3400, 200)))
print("back side", tr((4030, 3300, 200), (4030, 2300, 200)))
b = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label() == "SM_PlywoodBoards_F01_N3"][0]
smc = b.get_component_by_class(unreal.StaticMeshComponent)
print("board collision", smc.get_collision_enabled(), smc.get_collision_profile_name())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    o, e = a.get_actor_bounds(False)
    if 1 < e.length() < 3000 and abs(o.x - 4030) < 400 + e.x and abs(o.y - 2800) < 250 + e.y and o.z - e.z < 300 and o.z + e.z > 120:
        print("  ", a.get_actor_label(), "o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f)" % (o.x, o.y, o.z, e.x, e.y, e.z))
# [AI] 끝
