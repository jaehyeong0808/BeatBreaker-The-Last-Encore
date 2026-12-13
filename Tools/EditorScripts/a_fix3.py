# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
P = "/Game/BeatBreaker/Materials"
mpath = P + "/M_InteriorDark"
if not unreal.EditorAssetLibrary.does_asset_exist(mpath):
    mat = at.create_asset("M_InteriorDark", P, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.004, 0.004, 0.006, 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(mpath)
dark = unreal.EditorAssetLibrary.load_asset(mpath)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
n = 0
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("A/Surround/Backing") or str(a.get_folder_path()).startswith("A/Building/Back"):
        comp = a.static_mesh_component
        for i in range(comp.get_num_materials()):
            comp.set_material(i, dark)
        comp.set_editor_property("cast_shadow", False)
        n += 1
les.save_current_level()
print("darkened", n)
# [AI] 끝
