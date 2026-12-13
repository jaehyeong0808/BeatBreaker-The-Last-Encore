# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Resave the ABP so it points at Retargeted/* directly, then remove the /Game root redirectors left by the move
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
print([m for m in dir(at) if "fix" in m.lower() or "redirect" in m.lower()])
DEST = "/Game/BeatBreaker/Characters/Anims/Retargeted"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
flt = unreal.ARFilter(package_paths=["/Game"], recursive_paths=False, class_paths=[unreal.TopLevelAssetPath("/Script/CoreUObject", "ObjectRedirector")])
reds = ar.get_assets(flt)
print("redirectors", [str(r.package_name) for r in reds])
if hasattr(at, "fixup_referencers"):
    at.fixup_referencers([r.get_asset() for r in reds])
else:
    abp = unreal.load_asset(DEST + "/ABP_Unarmed_Mixamo")
    abp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    print("save abp", eal.save_loaded_asset(abp, False))
    for r in reds:
        print("delete", r.package_name, eal.delete_asset(str(r.package_name)))
print("abp deps", [str(d) for d in ar.get_dependencies(DEST + "/ABP_Unarmed_Mixamo", unreal.AssetRegistryDependencyOptions()) if "Mixamo" in str(d)])
# [AI] 끝
