import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
fit = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label() == "BB_02___Fittings_and_signage_001"][0]
smc = fit.get_component_by_class(unreal.StaticMeshComponent)
ns = smc.static_mesh.get_editor_property("nanite_settings")
print("fallback", ns.get_editor_property("fallback_target"), ns.get_editor_property("fallback_percent_triangles"), ns.get_editor_property("fallback_relative_error"))
print("tris lod0", smc.static_mesh.get_num_triangles(0) if hasattr(smc.static_mesh, "get_num_triangles") else "?")
smc.set_editor_property("disallow_nanite", True)
smc.set_visibility(False); smc.set_visibility(True)
print("disallow_nanite", smc.get_editor_property("disallow_nanite"))