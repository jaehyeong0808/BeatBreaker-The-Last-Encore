# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
SRC = r"C:\Users\USER\Documents\Unreal Projects\Asset_Test\Tools\ZoneA\BB_Backstage_Layout.glb"
DST = "/Game/BB_Layout"
task = unreal.AssetImportTask()
task.filename = SRC
task.destination_path = DST
task.automated = True
task.save = True
task.replace_existing = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
reg = unreal.AssetRegistryHelpers.get_asset_registry()
counts = {}
for a in reg.get_assets_by_path(DST, recursive=True):
    c = str(a.asset_class_path.asset_name)
    counts[c] = counts.get(c, 0) + 1
print(counts)
for a in sorted(reg.get_assets_by_path(DST, recursive=True), key=lambda x: str(x.asset_name)):
    if str(a.asset_class_path.asset_name) == "StaticMesh":
        m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        b = m.get_bounding_box()
        print("%s min(%d %d %d) max(%d %d %d) mats %d" % (a.asset_name, b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z, len(m.static_materials)))
# [AI] 끝
