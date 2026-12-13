import unreal
# Debug: on Eve_StandIn in the running PIE world, optionally swap MESH and play ANIM ("" = reference pose)
ANIM = "/Game/BeatBreaker/Characters/Anims/Hip_Hop_Dancing"
MESH = "/Game/BeatBreaker/Characters/Leon/leon"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor):
    if a.get_actor_label() == "Eve_StandIn":
        c = a.get_component_by_class(unreal.SkeletalMeshComponent)
        if MESH:
            c.set_skinned_asset_and_update(unreal.load_asset(MESH))
        if ANIM:
            c.play_animation(unreal.load_asset(ANIM), True)
        else:
            c.stop()
            c.set_animation(None)
        print("set", MESH, ANIM)
