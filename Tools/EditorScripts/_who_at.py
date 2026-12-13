# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
P = unreal.Vector(11895, -2318, 240)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        try:
            b = c.get_editor_property("bounds") if False else None
        except Exception: pass
        o, e = a.get_actor_bounds(False)
        if abs(P.x - o.x) <= e.x and abs(P.y - o.y) <= e.y and abs(P.z - o.z) <= e.z and e.length() < 20000:
            props = {}
            for p in ("visible", "hidden_in_game", "cast_shadow", "cast_hidden_shadow", "render_in_main_pass"):
                try: props[p] = c.get_editor_property(p)
                except Exception: pass
            m = ""
            if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh: m = c.static_mesh.get_name()
            print(a.get_actor_label(), c.get_name(), c.get_class().get_name(), m, "hiddenActor", a.get_editor_property("hidden"), props)
        break
# [AI] 끝
