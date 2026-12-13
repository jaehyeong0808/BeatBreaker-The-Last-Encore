# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-05: Eve's live link screen sits inside the archive CRT (not on the floating "LIVE LINK" sign in front of it).
#  - The sign panel + its lettering are slots 18 / 19 of BB_02___Fittings_and_signage_001 (merged Nanite mesh; the same
#    slots are used by the archive terminal panel and other signs), so they get copies of their materials with a
#    world-space box hole (M_BB_GltfHole: glTF M_Default + OpacityMask = outside HoleCenter +- HoleExtent).
#  - LiveMonitor_Eve moved onto the CRT face (measured by traces: face x ~12109.5, screen y -9..117, z 409..487).
#  - LiveLink_ScreenCover (black box in front of the sign) hidden for good: the dark standby screen does its job.
MAT_DIR = "/Game/BeatBreaker/Materials"
HOLE_C = unreal.LinearColor(12132.0, 46.0, 452.0, 0.0)
HOLE_E = unreal.LinearColor(16.0, 62.0, 46.0, 0.0)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

base_path = MAT_DIR + "/M_BB_GltfHole"
if not eal.does_asset_exist(base_path):
    eal.duplicate_asset("/InterchangeAssets/gltf/M_Default", base_path)
    m = unreal.load_asset(base_path)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 900)
    pc = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, 1000)
    pc.set_editor_property("parameter_name", "HoleCenter")
    pc.set_editor_property("default_value", unreal.LinearColor(0, 0, -100000, 0))
    pe = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, 1150)
    pe.set_editor_property("parameter_name", "HoleExtent")
    pe.set_editor_property("default_value", unreal.LinearColor(0, 0, 0, 0))
    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -500, 1000)
    cu.set_editor_property("code", "float3 d = abs(P - C.xyz) - E.xyz;\nreturn (d.x > 0 || d.y > 0 || d.z > 0) ? 1.0 : 0.0;")
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ins = []
    for n in ("P", "C", "E"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    mel.connect_material_expressions(wp, "", cu, "P")
    mel.connect_material_expressions(pc, "", cu, "C")
    mel.connect_material_expressions(pe, "", cu, "E")
    mel.connect_material_property(cu, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.recompile_material(m)
    eal.save_asset(base_path)
base = unreal.load_asset(base_path)
if base.get_editor_property("opacity_mask_clip_value") < 0.5:   # glTF M_Default ships with clip 0 = nothing is ever clipped
    base.set_editor_property("opacity_mask_clip_value", 0.5)
    mel.recompile_material(base)
    eal.save_asset(base_path)


def hole_mi(src_path, name):
    p = MAT_DIR + "/" + name
    if not eal.does_asset_exist(p):
        eal.duplicate_asset(src_path, p)
    mi = unreal.load_asset(p)
    mel.set_material_instance_parent(mi, base)
    mel.set_material_instance_vector_parameter_value(mi, "HoleCenter", HOLE_C)
    mel.set_material_instance_vector_parameter_value(mi, "HoleExtent", HOLE_E)
    mel.update_material_instance(mi)
    eal.save_asset(p)
    return mi


mi_bg = hole_mi("/Game/BB_Layout/BB_Backstage_Layout/Materials/Archive_CRT_background", "MI_BB_CRTBackground_Hole")
mi_vi = hole_mi("/Game/BB_Layout/BB_Backstage_Layout/Materials/BB___EVE_violet", "MI_BB_EveViolet_Hole")

les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
sign = acts["BB_02___Fittings_and_signage_001"].static_mesh_component
sign.set_material(18, mi_bg)
sign.set_material(19, mi_vi)

mon = acts["LiveMonitor_Eve"]
mon.set_actor_location(unreal.Vector(12114.0, 55.0, 447.5), False, False)
scr = [c for c in mon.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Screen"][0]
scr.set_editor_property("relative_scale3d", unreal.Vector(0.78, 1.30, 1.0))
acts["LiveLink_ScreenCover"].set_actor_hidden_in_game(True)
les.save_current_level()
print("LIVEMON fit", mon.get_actor_location(), scr.relative_scale3d)
# [AI] 끝
