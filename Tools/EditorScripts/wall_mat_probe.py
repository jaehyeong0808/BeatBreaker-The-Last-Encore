# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# Trace walls around backstage corridor points and report hit mesh + material
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
POINTS = [(9000, -1052, 170), (9200, -1052, 170), (9400, -1052, 170), (9650, -1052, 170), (9800, -1052, 170), (9600, -700, 170), (9600, -300, 170)]
DIRS = {"+X": (1, 0), "-X": (-1, 0), "+Y": (0, 1), "-Y": (0, -1)}
for p in POINTS:
    print("== point", p)
    for dn, (dx, dy) in DIRS.items():
        s = unreal.Vector(*p); e = unreal.Vector(p[0] + dx * 1500, p[1] + dy * 1500, p[2])
        hit = unreal.SystemLibrary.line_trace_single(w, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if not hit:
            print("  %s: no hit" % dn); continue
        t = hit.to_tuple()
        # (blocking, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_component, hit_bone_name, bone_name, hit_item, element_index, face_index, trace_start, trace_end)
        comp = t[10]; actor = t[9]; face = t[15]; dist = t[3]
        mname = "?"
        try:
            m, sec = comp.get_material_from_collision_face_index(face)
            mname = m.get_name() if m else None
        except Exception as ex:
            mname = "err %s" % ex
        print("  %s: %5.0fcm %-34s face=%d mat=%s" % (dn, dist, actor.get_actor_label() if actor else None, face, mname))
# [AI] 끝
