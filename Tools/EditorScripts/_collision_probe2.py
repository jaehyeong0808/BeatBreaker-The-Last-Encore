# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: what is inside the merged Blender detail meshes (material slots), to decide which can ignore the player.
for p in ("BB_02___Fittings_and_signage_001", "BB_02___Fittings_and_signage", "BB_11_INSTRUMENT_DETAILS", "BB_02_STAGE_EQUIPMENT", "BB_07_EQUIPMENT_DETAIL"):
    r = unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name  # noqa
    found = unreal.EditorAssetLibrary.list_assets("/Game", recursive=True)
    break
names = ("BB_02___Fittings_and_signage_001", "BB_02___Fittings_and_signage", "BB_11_INSTRUMENT_DETAILS", "BB_02_STAGE_EQUIPMENT", "BB_07_EQUIPMENT_DETAIL")
for path in found:
    short = path.split("/")[-1].split(".")[0]
    if short in names and "/BB_Layout/" in path:
        m = unreal.load_asset(path)
        print("MESH", path, "tris", m.get_num_triangles(0) if hasattr(m, "get_num_triangles") else "?")
        for sm in m.static_materials:
            print("   ", sm.material_slot_name)
# [AI] 끝
