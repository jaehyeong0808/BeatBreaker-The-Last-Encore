# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def fl(x, y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 600), unreal.Vector(x, y, -300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    if not (t and t[0]): return "."
    z = t[4].z
    return "#" if abs(z) < 20 else ("^" if z > 20 else "v")
xs = list(range(2600, 4800, 100))
print("      " + "".join(str((x // 100) % 10) for x in xs))
for y in range(2700, -2700, -150):
    print("%6d" % y + "".join(fl(x, y) for x in xs))
# [AI] 끝
