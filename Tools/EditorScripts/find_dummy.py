# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_path("/Game/Variant_Combat", recursive=True):
    c = str(a.asset_class_path.asset_name)
    if c in ("Blueprint", "World") and any(k in str(a.asset_name) for k in ("Dummy", "Enemy", "Combat")):
        print(c, a.package_name)
for a in reg.get_assets_by_path("/Game/STAGE/Blueprint", recursive=True):
    print("STAGE", a.asset_class_path.asset_name, a.package_name)
for n in ("SM_power_box_1", "SM_Controller_1", "SM_Screen_1"):
    for a in reg.get_assets_by_path("/Game/Factory_Pack_V1", recursive=True):
        if str(a.asset_name) == n:
            b = unreal.EditorAssetLibrary.load_asset(str(a.package_name)).get_bounding_box()
            print(n, int(b.max.x - b.min.x), int(b.max.y - b.min.y), int(b.max.z - b.min.z))
# [AI] 끝
