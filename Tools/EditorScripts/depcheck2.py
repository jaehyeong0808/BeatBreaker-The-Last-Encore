# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.scan_paths_synchronous(["/Game/__ExternalActors__/DerelictCorridor", "/Game/__ExternalObjects__/DerelictCorridor", "/Game/DerelictCorridor"], True)
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
missing = {}
for a in reg.get_assets_by_path("/Game/DerelictCorridor", recursive=True):
    for d in reg.get_dependencies(a.package_name, opts) or []:
        ds = str(d)
        if ds.startswith("/Script/"):
            continue
        if not reg.get_assets_by_package_name(ds) and not unreal.EditorAssetLibrary.does_asset_exist(ds):
            missing[ds] = a.package_name
print("missing:", len(missing))
for k, v in list(missing.items())[:8]:
    print(" ", k, "<-", v)
stage_refs = {}
for a in reg.get_assets_by_path("/Game/STAGE", recursive=True):
    for d in reg.get_dependencies(a.package_name, opts) or []:
        if str(d) in ("/Game/STAGE/FBX/Scene_Props/chair", "/Game/STAGE/FBX/Scene_Props/stage"):
            stage_refs[str(a.package_name)] = str(a.asset_class_path.asset_name)
print("stage missing referenced by:", stage_refs)
# [AI] 끝
