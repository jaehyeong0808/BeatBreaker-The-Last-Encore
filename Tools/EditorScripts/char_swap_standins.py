import unreal
# Swap Kane_StandIn and Eve_StandIn (mannequins) to the real Kane and Eve models.
# Run again after the story2_place and story3_place scripts (they re-create the stand-ins as mannequins).
# (Do not write the python file extension inside scripts sent by ue.ps1: Unreal then treats the text as a file path.)
SCALE = 1.0    # models are already 178 cm (import scale went into the Hips bone scale 178)
SWAP = {"Kane_StandIn": ("/Game/BeatBreaker/Characters/Kane/kane", "/Game/BeatBreaker/Characters/Kane/MI_Kane", 1.0),
        "Eve_StandIn": ("/Game/BeatBreaker/Characters/Eve/eve", "/Game/BeatBreaker/Characters/Eve/MI_Eve", 0.95)}
IDLE = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in SWAP:
        mesh_p, mi_p, k = SWAP[lab]
        a.modify()
        c = a.get_component_by_class(unreal.SkeletalMeshComponent)
        c.modify()
        c.set_skinned_asset_and_update(unreal.load_asset(mesh_p))
        c.set_editor_property("override_materials", [])
        mi = unreal.load_asset(mi_p)
        for i in range(c.get_num_materials()):
            c.set_material(i, mi)
        c.set_relative_scale3d(unreal.Vector(SCALE * k, SCALE * k, SCALE * k))
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        pd = unreal.SingleAnimationPlayData()
        pd.set_editor_property("anim_to_play", IDLE)
        pd.set_editor_property("saved_looping", True)
        pd.set_editor_property("saved_playing", True)
        c.set_editor_property("animation_data", pd)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        print("swapped", lab, "->", mesh_p, "scale", SCALE * k)
print("saved:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels())
