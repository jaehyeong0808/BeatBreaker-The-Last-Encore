# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "MaterialInstanceConstant"), unreal.TopLevelAssetPath("/Script/Engine", "Material")], package_paths=["/Game"], recursive_paths=True)
keys = ("dirt", "gravel", "ground", "soil", "mud", "concrete", "sand", "asphalt", "rubble", "earth", "stone")
for a in ar.get_assets(f):
    n = str(a.asset_name)
    if any(k in n.lower() for k in keys):
        print(str(a.package_name))
# [AI] 끝
