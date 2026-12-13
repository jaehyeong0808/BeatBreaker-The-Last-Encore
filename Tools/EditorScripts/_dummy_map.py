# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def top(x, y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 480), unreal.Vector(x, y, 118), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    if not (t and t[0]) or not t[9] or t[9].get_actor_label() != "BB_02___Fittings_and_signage_001": return "."
    z = t[4].z
    return "0123456789"[min(9, int((z - 117) / 40))]
xs = list(range(11700, 12120, 15))
print("y\\x  " + "".join(str((x // 100) % 10) for x in xs))
for y in range(-2160, -2560, -15):
    print("%6d " % y + "".join(top(x, y) for x in xs))
# [AI] 끝
