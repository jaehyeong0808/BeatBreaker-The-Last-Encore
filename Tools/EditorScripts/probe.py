# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
PTS = __PTS__
for name, (x, y) in PTS:
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 1200), unreal.Vector(x, y, -100), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hits:
        t = h.to_tuple()
        act = t[9]
        out.append("%s@%.0f" % (act.get_actor_label() if act else "?", t[4].z))
    ov = unreal.SystemLibrary.capsule_overlap_actors(w, unreal.Vector(x, y, 190), 40.0, 90.0, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, [])
    print("%-24s down-trace: %s | capsule overlaps: %s" % (name, out[:4], [a.get_actor_label() for a in ov][:6]))
# [AI] 끝
