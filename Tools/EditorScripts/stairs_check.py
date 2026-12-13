# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True):
    n = str(a.asset_name)
    if n.startswith("SM_Stairs"):
        m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        bs = m.get_editor_property("body_setup")
        print(n, "trace flag", bs.get_editor_property("collision_trace_flag"), "simple", unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_simple_collision_count(m))
print("--- StageProps dims")
for a in reg.get_assets_by_path("/Game/StageProps", recursive=True):
    if str(a.asset_class_path.asset_name) == "StaticMesh":
        m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        b = m.get_bounding_box()
        mats = [str(s.material_interface.get_name()) if s.material_interface else "-" for s in m.static_materials]
        print("%s [%d %d %d] min(%d %d %d) mats %s" % (a.asset_name, b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z, b.min.x, b.min.y, b.min.z, mats[:3]))
print("--- Stadium screen")
for a in reg.get_assets_by_path("/Game/StadiumOnly", recursive=True):
    if str(a.asset_name) in ("SM_StadiumScreen",):
        b = unreal.EditorAssetLibrary.load_asset(str(a.package_name)).get_bounding_box()
        print(a.asset_name, b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z, b.min)
print("--- STAGE pack")
for a in reg.get_assets_by_path("/Game/STAGE", recursive=True):
    c = str(a.asset_class_path.asset_name)
    if c in ("StaticMesh", "Blueprint", "SkeletalMesh"):
        line = "%s %s" % (c, a.asset_name)
        if c == "StaticMesh":
            b = unreal.EditorAssetLibrary.load_asset(str(a.package_name)).get_bounding_box()
            line += " [%d %d %d]" % (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)
        print(line)
# [AI] 끝
