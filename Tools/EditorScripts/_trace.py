# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# Line traces from the viewport camera over a small grid of directions; prints what each hits.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
loc, rot = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_level_viewport_camera_info()
for dp in __PITCHES__:
    for dy in __YAWS__:
        r = unreal.Rotator(pitch=rot.pitch + dp, yaw=rot.yaw + dy, roll=0.0)
        end = loc + r.get_forward_vector() * 3000.0
        hit = unreal.SystemLibrary.line_trace_single(w, loc, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if hit:
            t = hit.to_tuple()
            # (blocking, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_component, hit_bone_name, bone_name, hit_item, element_index, face_index, trace_start, trace_end)
            a = t[9]
            c = t[10]
            print("dp %5.1f dy %5.1f -> %s / %s at %s fi %s" % (dp, dy, a.get_actor_label() if a else None, c.get_name() if c else None, t[5], t[15]))
        else:
            print("dp %5.1f dy %5.1f -> nothing" % (dp, dy))
# [AI] 끝
