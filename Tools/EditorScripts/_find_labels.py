# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Actors whose label / mesh contains any of KEYS (L_B + streamed levels).
KEYS = ("aux", "power", "panel", "terminal", "badge", "reader", "console", "device", "generator", "breaker", "switch", "monitor", "screen", "keypad", "computer")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    mesh = smc.static_mesh.get_name() if smc and smc.static_mesh else ""
    low = (lab + " " + mesh).lower()
    if any(k in low for k in KEYS) and a.get_class().get_name() not in ("BBInteractSpot", "TargetPoint", "PointLight", "SpotLight", "RectLight"):
        o, e = a.get_actor_bounds(False)
        if o.x > 9000:
            print("%-36s %-18s %-30s o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f) yaw %.0f" % (lab, a.get_class().get_name(), mesh, o.x, o.y, o.z, e.x, e.y, e.z, a.get_actor_rotation().yaw))
# [AI] 끝
