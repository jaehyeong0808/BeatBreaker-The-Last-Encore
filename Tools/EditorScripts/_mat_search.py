import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "MaterialInstanceConstant"), unreal.TopLevelAssetPath("/Script/Engine", "Material")], package_paths=["/Game"], recursive_paths=True)
keys = ("dirt", "gravel", "ground", "soil", "mud", "concrete", "sand", "asphalt", "rubble", "earth", "stone")
for a in ar.get_assets(f):
    n = str(a.asset_name)
    if any(k in n.lower() for k in keys):
        print(str(a.package_name))