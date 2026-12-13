# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
SRC = r"C:\Users\USER\AppData\Local\Temp\claude\bfdcaf334104ec5b\0a1f67e4-3f2b-454a-a217-70f08b349979\scratchpad\T_Poster_ECHO_Graffiti.png"
DST = "/Game/BeatBreaker/Posters"
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
task = unreal.AssetImportTask()
task.filename = SRC
task.destination_path = DST
task.automated = True
task.save = True
task.replace_existing = True
at.import_asset_tasks([task])
tex = unreal.EditorAssetLibrary.load_asset(DST + "/T_Poster_ECHO_Graffiti")
mpath = DST + "/M_Poster_ECHO_Graffiti"
if unreal.EditorAssetLibrary.does_asset_exist(mpath):
    unreal.EditorAssetLibrary.delete_asset(mpath)
mat = at.create_asset("M_Poster_ECHO_Graffiti", DST, unreal.Material, unreal.MaterialFactoryNew())
ts = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 0)
ts.set_editor_property("texture", tex)
mel.connect_material_property(ts, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 250)
rough.set_editor_property("r", 0.85)
mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(mpath)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
X0 = 3600.0
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("POSTER_PLACEHOLDER", "Poster_ECHO"):
        eas.destroy_actor(a)
plane = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Plane.Plane")
p = eas.spawn_actor_from_object(plane, unreal.Vector(X0 - 3, -520, 170), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
p.set_actor_scale3d(unreal.Vector(1.5, 1.0, 1.0))
p.set_actor_label("Poster_ECHO")
p.set_folder_path("A/Props/Entrance")
p.static_mesh_component.set_material(0, unreal.EditorAssetLibrary.load_asset(mpath))
p.static_mesh_component.set_collision_profile_name("NoCollision")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("poster placed", tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
# [AI] 끝
