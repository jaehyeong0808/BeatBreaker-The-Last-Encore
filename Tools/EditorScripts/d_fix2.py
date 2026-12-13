# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
P = "/Game/BeatBreaker/Materials"
mpath = P + "/M_StageScreen_Off"
if not unreal.EditorAssetLibrary.does_asset_exist(mpath):
    mat = at.create_asset("M_StageScreen_Off", P, unreal.Material, unreal.MaterialFactoryNew())
    bc = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    bc.set_editor_property("constant", unreal.LinearColor(0.01, 0.01, 0.015, 1.0))
    mel.connect_material_property(bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
    em = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 200)
    em.set_editor_property("constant", unreal.LinearColor(0.012, 0.006, 0.03, 1.0))
    mel.connect_material_property(em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 400)
    r.set_editor_property("r", 0.15)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(mpath)
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "StageScreen":
        a.static_mesh_component.set_material(0, unreal.EditorAssetLibrary.load_asset(mpath))
        a.static_mesh_component.set_collision_profile_name("NoCollision")
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
print("ok")
# [AI] 끝
