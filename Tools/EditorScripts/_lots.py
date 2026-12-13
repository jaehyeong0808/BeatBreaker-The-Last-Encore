# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
rows = []
for a in eas.get_all_level_actors():
    o, e = a.get_actor_bounds(False)
    if e.length() < 1: continue
    # anything overlapping the corner lots (|y| > 1300, x < 800 or x > 3300), low height
    if abs(o.y) + e.y > 1350 and (o.x - e.x < 800 or o.x + e.x > 3300) and o.z - e.z < 150 and e.length() < 6000:
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        m = smc.static_mesh.get_name() if smc and smc.static_mesh else ""
        col = smc.get_collision_enabled() if smc else ""
        rows.append((a.get_actor_label(), a.get_class().get_name()[:16], o, e, m, str(col).replace("CollisionEnabled.", ""), a.get_folder_path()))
for l, c, o, e, m, col, f in sorted(rows, key=lambda r: (r[2].x, r[2].y)):
    if c in ("PointLight", "SpotLight", "TargetPoint", "CameraActor"): continue
    print("%-30s %-14s o(%5.0f,%5.0f,%4.0f) e(%4.0f,%4.0f,%4.0f) %-28s %s %s" % (l[:30], c, o.x, o.y, o.z, e.x, e.y, e.z, m[:28], col, f))
# [AI] 끝
