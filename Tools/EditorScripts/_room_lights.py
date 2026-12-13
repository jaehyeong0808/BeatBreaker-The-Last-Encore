# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Light):
    l = a.get_actor_location()
    if 11400 < l.x < 12600 and -2900 < l.y < -1600:
        c = a.get_component_by_class(unreal.LightComponent)
        props = {}
        for p in ("mobility", "cast_shadows", "use_ray_traced_distance_field_shadows", "cast_ray_traced_shadows", "intensity", "affects_world"):
            try: props[p] = c.get_editor_property(p)
            except Exception as e: props[p] = "?"
        print(a.get_actor_label(), "(%.0f,%.0f,%.0f)" % (l.x, l.y, l.z), props)
fit = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label() == "BB_02___Fittings_and_signage_001"][0]
smc = fit.get_component_by_class(unreal.StaticMeshComponent)
mesh = smc.static_mesh
print("nanite", mesh.get_editor_property("nanite_settings").get_editor_property("enabled"), "mobility", smc.get_editor_property("mobility"), "cast_shadow", smc.get_editor_property("cast_shadow"), "dfl", smc.get_editor_property("affect_distance_field_lighting"))
print("mat slot3", smc.get_material(3).get_name())
# [AI] 끝
