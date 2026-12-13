# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
Q = {"Aux": (12093, -2461, 250, 320), "Term": (12264, 364, 300, 260), "Badge": (13012, -910, 318, 150), "Spine": (12300, -1368, 330, 200)}
acts = eas.get_all_level_actors()
for k, (x, y, z, r) in Q.items():
    print("==", k)
    for a in acts:
        o, e = a.get_actor_bounds(False)
        if e.length() < 1 or e.length() > 900: continue
        if abs(o.x - x) < r + e.x and abs(o.y - y) < r + e.y and abs(o.z - z) < 250 + e.z:
            smc = a.get_component_by_class(unreal.StaticMeshComponent)
            mn = smc.static_mesh.get_name() if smc and smc.static_mesh else ""
            print("  %-34s %-22s o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f) %s" % (a.get_actor_label(), a.get_class().get_name()[:22], o.x, o.y, o.z, e.x, e.y, e.z, mn))
# [AI] 끝
