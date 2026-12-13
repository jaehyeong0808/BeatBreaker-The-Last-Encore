# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def tr(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return ("%.0f,%.0f,%.0f" % (t[4].x, t[4].y, t[4].z), t[9].get_actor_label() if t[9] else None) if t and t[0] else None
for p in ((4030, 2438), (4030, 2300), (4030, 2000), (4485, -390), (4485, 1365)):
    print(p, "floor", tr((p[0], p[1], 600), (p[0], p[1], -500)))
pawn = unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()
print("pawn", pawn.get_actor_location(), pawn.get_velocity())
# [AI] 끝
