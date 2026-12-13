# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
SRC = r"C:\Users\USER\Downloads\acoustic_drum_set_modelvault3d.glb"
DST = "/Game/DrumKit"
task = unreal.AssetImportTask()
task.filename = SRC
task.destination_path = DST
task.automated = True
task.save = True
task.replace_existing = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
print("imported objects:", len(task.imported_object_paths))
reg = unreal.AssetRegistryHelpers.get_asset_registry()
counts = {}
for a in reg.get_assets_by_path(DST, recursive=True):
    c = str(a.asset_class_path.asset_name)
    counts[c] = counts.get(c, 0) + 1
print(counts)
for a in reg.get_assets_by_path(DST, recursive=True):
    if str(a.asset_class_path.asset_name) == "StaticMesh":
        m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        b = m.get_bounding_box()
        mats = [s.material_interface.get_name() if s.material_interface else "-" for s in m.static_materials]
        print("%s [%d %d %d] min(%d %d %d) mats %d %s" % (a.asset_name, b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z, b.min.x, b.min.y, b.min.z, len(mats), mats[:4]))
# [AI] 끝
