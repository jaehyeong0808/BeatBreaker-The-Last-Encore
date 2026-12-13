# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# What surfaces surround the green stair corridor (materials of hits in many directions)
import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
seen = {}
for p in [(9200, 860, 150), (9450, 860, 150), (9700, 860, 200)]:
    for pitch in (-60, -20, 0, 20, 60, 85):
        for yaw in range(0, 360, 30):
            d = unreal.Vector(math.cos(math.radians(pitch)) * math.cos(math.radians(yaw)), math.cos(math.radians(pitch)) * math.sin(math.radians(yaw)), math.sin(math.radians(pitch)))
            s = unreal.Vector(*p)
            hit = unreal.SystemLibrary.line_trace_single(w, s, s + d * 2000, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
            if not hit: continue
            t = hit.to_tuple(); comp = t[10]; face = t[15]
            try:
                m, sec = comp.get_material_from_collision_face_index(face); n = m.get_name() if m else None
            except Exception:
                n = "?"
            k = (t[9].get_actor_label() if t[9] else None, n)
            seen[k] = seen.get(k, 0) + 1
for k, v in sorted(seen.items(), key=lambda kv: -kv[1]):
    print("%4d  %-40s %s" % (v, k[0], k[1]))
# [AI] 끝
