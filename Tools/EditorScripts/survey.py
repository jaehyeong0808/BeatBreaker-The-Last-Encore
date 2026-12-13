# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
reg = unreal.AssetRegistryHelpers.get_asset_registry()
packs = ["AbandonedPowerPlant", "StageProps", "StadiumOnly", "Scene_Warehouse", "Deko_MatrixDemo/Apartment", "Deko_MatrixDemo/City", "Factory_Pack_V1", "Sci_Fi_Light", "NeonStrips", "TheaterChair"]
for p in packs:
    assets = reg.get_assets_by_path("/Game/" + p, recursive=True)
    counts = {}
    maps = []
    meshes = []
    for a in assets:
        c = str(a.asset_class_path.asset_name)
        counts[c] = counts.get(c, 0) + 1
        if c == "World":
            maps.append(str(a.package_name))
        if c == "StaticMesh":
            meshes.append(str(a.asset_name))
    print("=== " + p)
    print("  meshes", counts.get("StaticMesh", 0), "| blueprints", counts.get("Blueprint", 0), "| materials", counts.get("Material", 0) + counts.get("MaterialInstanceConstant", 0))
    print("  maps", maps)
    print("  sample", sorted(meshes)[:40])
# [AI] 끝
