# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
SRC = r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\Reference\Cutscene01_Export"
DST = "/Game/BeatBreaker/Cutscene/Opening"
at = unreal.AssetToolsHelpers.get_asset_tools()
skel = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon_Skeleton")
def task(fn, ui, name):
    t = unreal.AssetImportTask()
    t.filename = SRC + "\\" + fn
    t.destination_path = DST
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = True
    t.options = ui
    return t
ui = unreal.FbxImportUI()
ui.import_mesh = False
ui.import_animations = True
ui.import_materials = False
ui.import_textures = False
ui.skeleton = skel
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION
ui.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
ui.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
t1 = task("A_Rion_PhoneRef.fbx", ui, "A_Rion_PhoneRef")
ui2 = unreal.FbxImportUI()
ui2.import_mesh = True
ui2.import_as_skeletal = False
ui2.import_animations = False
ui2.import_materials = True
ui2.import_textures = False
ui2.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
ui2.static_mesh_import_data.set_editor_property("combine_meshes", True)
ui2.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False)
ui2.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
t2 = task("SM_BB_Phone.fbx", ui2, "SM_BB_Phone")
at.import_asset_tasks([t1, t2])
for t in (t1, t2):
    print("imported", list(t.imported_object_paths))
# [AI] 끝
