# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Prints the entrance door mesh, its materials / sections, and door-like meshes in the project.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l in ("Entrance_Door", "Door_ToLobby", "Entrance_Wall"):
        print("ACTOR", l, a.get_class().get_name(), a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d())
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc:
            sm = smc.static_mesh
            print("  mesh", sm.get_path_name() if sm else None)
            if sm:
                bb = sm.get_bounding_box()
                print("  bbox", bb.min, bb.max)
                print("  sections", sm.get_num_sections(0))
                for i, m in enumerate(smc.get_materials()):
                    print("   mat", i, m.get_path_name() if m else None)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")], recursive_paths=True, package_paths=["/Game"])
for d in ar.get_assets(f):
    n = str(d.asset_name)
    if "door" in n.lower() or "Door" in n:
        print("DOORMESH", str(d.package_name))
# [AI] 끝
