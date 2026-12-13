# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
src = r"C:\Users\USER\Downloads\theater_chair_red_plaid.glb"
dst = "/Game/TheaterChair"
task = unreal.AssetImportTask()
task.filename = src
task.destination_path = dst
task.automated = True
task.save = True
task.replace_existing = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
print("imported:", list(task.imported_object_paths))
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_path(dst, recursive=True):
    print(a.asset_class_path.asset_name, a.package_name)
for a in reg.get_assets_by_path(dst, recursive=True):
    if str(a.asset_class_path.asset_name) == "StaticMesh":
        m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        b = m.get_bounding_box()
        print("bounds cm:", b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)
# [AI] 끝
