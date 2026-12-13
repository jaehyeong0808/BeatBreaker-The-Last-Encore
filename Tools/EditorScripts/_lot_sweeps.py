# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def sw(s, e, r=34, hh=88):
    h = unreal.SystemLibrary.capsule_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), r, hh, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return ("%.0f,%.0f" % (t[4].x, t[4].y), t[9].get_actor_label() if t[9] else None) if t and t[0] else "OPEN"
Z = 125
tests = [
    ("street->NE lot", (3000, 2000, Z), (4300, 2000, Z)), ("street->SE lot", (3000, -2000, Z), (4300, -2000, Z)),
    ("street->NW lot", (1500, 2000, Z), (0, 2000, Z)), ("street->SW lot", (1500, -1800, Z), (0, -1800, Z)),
    ("plaza->NE", (3800, 1200, Z), (3800, 2400, Z)), ("plaza->SE", (3800, -1200, Z), (3800, -2400, Z)),
    ("plaza->NW", (200, 1100, Z), (200, 2400, Z)), ("plaza->SW", (200, -1100, Z), (200, -2400, Z)),
    ("NW gap by container", (1000, 2340, Z), (300, 2340, Z)), ("NW y2600", (1000, 2600, Z), (300, 2600, Z)),
    ("poster strip walk (E)", (3600, -1500, Z), (4450, -1500, Z)),
]
for n, a, b in tests:
    print("%-24s %s" % (n, sw(a, b)))
# [AI] 끝
