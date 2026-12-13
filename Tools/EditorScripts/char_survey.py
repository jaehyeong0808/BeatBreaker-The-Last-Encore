# Survey: player pawn / game mode, stand-in actors, existing IK rigs & retargeters, mannequin anim BPs
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
print("world:", w.get_path_name())
ws = w.get_world_settings()
gm = ws.get_editor_property("default_game_mode")
print("world gamemode override:", gm)
gms = unreal.get_default_object(unreal.load_class(None, "/Script/EngineSettings.GameMapsSettings")) if False else None
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if "StandIn" in lab or isinstance(a, unreal.SkeletalMeshActor) or isinstance(a, unreal.PlayerStart):
        info = type(a).__name__
        sk = a.get_component_by_class(unreal.SkeletalMeshComponent)
        if sk:
            info += " mesh=%s anim_mode=%s anim=%s abp=%s mats=%s" % (
                sk.get_editor_property("skeletal_mesh_asset").get_path_name() if sk.get_editor_property("skeletal_mesh_asset") else None,
                sk.get_editor_property("animation_mode"),
                sk.get_editor_property("animation_data").get_editor_property("anim_to_play"),
                sk.get_editor_property("anim_class"),
                [m.get_name() for m in sk.get_materials()])
        l = a.get_actor_location(); r = a.get_actor_rotation(); s = a.get_actor_scale3d()
        print(" %-22s %s loc=(%.0f,%.0f,%.0f) yaw=%.0f scale=%.2f level=%s" % (lab, info, l.x, l.y, l.z, r.yaw, s.z, a.get_level().get_outer().get_name()))
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for cls in ["IKRigDefinition", "IKRetargeter", "AnimBlueprint", "Skeleton"]:
    f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/IKRig" if cls.startswith("IK") else "/Script/Engine", cls)], recursive_paths=True)
    res = ar.get_assets(f)
    print("==", cls, len(res))
    for a in res[:40]:
        print("   ", a.package_name)
