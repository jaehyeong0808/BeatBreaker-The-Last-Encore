# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
SRC = r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\Reference\Cutscene01_Export"
DST = "/Game/BeatBreaker/Cutscene/Opening/TeamRig"
at = unreal.AssetToolsHelpers.get_asset_tools()
t = unreal.AssetImportTask()
t.filename = SRC + "\\SK_RionTeam_PhoneRef.fbx"
t.destination_path = DST
t.destination_name = "SK_RionTeam"
t.automated = True; t.replace_existing = True; t.save = True
ui = unreal.FbxImportUI()
ui.import_mesh = True; ui.import_as_skeletal = True; ui.import_animations = True
ui.import_materials = False; ui.import_textures = False
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
ui.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
t.options = ui
at.import_asset_tasks([t])
print("imported", list(t.imported_object_paths))
for p in unreal.EditorAssetLibrary.list_assets(DST):
    print(" ", p)
# [AI] 끝
