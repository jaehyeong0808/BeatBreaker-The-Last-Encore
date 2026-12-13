import unreal
# Debug: force Kane_StandIn visible in the PIE world (for a look test)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor):
    if a.get_actor_label() == "Kane_StandIn":
        a.set_actor_hidden_in_game(False)
        print("kane at", a.get_actor_location(), "yaw", a.get_actor_rotation().yaw)
