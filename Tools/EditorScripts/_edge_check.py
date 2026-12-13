# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("world", w.get_name() if w else None)
def sw(s, e, r=40, hh=90):
    h = unreal.SystemLibrary.capsule_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), r, hh, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return ("%.0f,%.0f" % (t[4].x, t[4].y), t[9].get_actor_label() if t[9] else None) if t and t[0] else "OPEN"
for y in (2400, 2000, 1700, -1700, -2000, -2400):
    print("street->east y", y, sw((3000, y, 100), (4500, y, 100)))
for x in (3600, 4000, 4400):
    print("plaza->north x", x, sw((x, 1200, 100), (x, 2500, 100)), "south", sw((x, -1200, 100), (x, -2500, 100)))
for y in (2400, -2400, 0):
    print("street->west y", y, sw((3000, y, 100), (1500, y, 100)))
print("street end +Y", sw((3000, 2000, 100), (3000, 3200, 100)), "-Y", sw((3000, -2000, 100), (3000, -3200, 100)))
# [AI] 끝
