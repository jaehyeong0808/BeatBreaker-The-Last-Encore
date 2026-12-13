# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for name, a, b in (("from corridor west toward hole", (10220, 600, 230), (9980, 600, 230)),
                   ("from threshold north toward hole", (10075, 330, 230), (10075, 760, 230)),
                   ("from stair landing south toward hole", (10075, 850, 230), (10075, 450, 230)),
                   ("archive side toward hole", (9975, 430, 230), (9975, 760, 230))):
    for z in (130, 230, 330):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a[0], a[1], a[2] - 230 + z), unreal.Vector(b[0], b[1], b[2] - 230 + z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        hit = t is not None and t[0]
        print("%-38s z=%d : %s" % (name, z, ("blocked at (%.0f, %.0f) by %s" % (t[4].x, t[4].y, t[9].get_actor_label() if t[9] else "?")) if hit else "OPEN"))
# [AI] 끝
