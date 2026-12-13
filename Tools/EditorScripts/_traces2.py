# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def ty(x, z):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, -2300, z), unreal.Vector(x, -3000, z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return round(t[4].y) if t and t[0] else None
print("x sweep z250", [(x, ty(x, 250)) for x in range(11960, 12260, 20)])
print("z sweep x12093", [(z, ty(12093, z)) for z in range(140, 560, 20)])
# [AI] 끝
