# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
reg = unreal.AssetRegistryHelpers.get_asset_registry()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "G_KainDrumCase":
        fac = None
        for x in reg.get_assets_by_path("/Game/Factory_Pack_V1", recursive=True):
            if str(x.asset_name) == "SM_box":
                fac = unreal.EditorAssetLibrary.load_asset(str(x.package_name))
        a.static_mesh_component.set_static_mesh(fac)
        a.set_actor_scale3d(unreal.Vector(0.5, 0.35, 0.45))
        print("drum case swapped to Factory box")
les.save_current_level()
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
for folder in ("/Game/DerelictCorridor", "/Game/Scene_Warehouse", "/Game/StadiumOnly", "/Game/STAGE", "/Game/StageProps", "/Game/DrumKit", "/Game/Deko_MatrixDemo", "/Game/Factory_Pack_V1"):
    outside = set()
    for a in reg.get_assets_by_path(folder, recursive=True):
        for r in reg.get_referencers(a.package_name, opts) or []:
            rs = str(r)
            if not rs.startswith(folder) and not rs.startswith("/Game/__External") :
                outside.add(rs)
    print("%-26s referenced from outside by %d: %s" % (folder, len(outside), sorted(outside)[:6]))
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
