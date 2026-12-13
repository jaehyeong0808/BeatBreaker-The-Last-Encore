# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
res = {}
for x in range(11820, 11980, 10):
    for y in range(-2420, -2210, 10):
        hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 400), unreal.Vector(x, y, 100), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        for h in hs or []:
            t = h.to_tuple()
            if not t[9]: continue
            m = t[10].get_material_from_collision_face_index(t[15])
            k = (t[9].get_actor_label(), m[0].get_name() if m and m[0] else None, m[1] if m else None)
            z = t[4].z
            lo, hi, n = res.get(k, (9999, -9999, 0))
            res[k] = (min(lo, z), max(hi, z), n + 1)
for k, v in res.items():
    print(k, "z %.1f..%.1f n %d" % v)
# [AI] 끝
