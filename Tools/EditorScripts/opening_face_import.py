# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Opening cutscene: import Rion's face-expression copy (Tools/Characters/UE/leon_face.fbx, made by
# Tools/Characters/bl_face) as /Game/BeatBreaker/Cutscene/Opening/Face/leon_face on the shared leon_Skeleton,
# with the morph targets BB_BrowsUp / BB_EyesWide / BB_JawOpen. Material and physics come from the game mesh.
import unreal
SRC = r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\Characters\UE\leon_face.fbx"
DEST = "/Game/BeatBreaker/Cutscene/Opening/Face"
game = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
skel = game.get_editor_property("skeleton")
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("import_animations", False)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("create_physics_asset", False)
ui.set_editor_property("skeleton", skel)
sm = ui.get_editor_property("skeletal_mesh_import_data")
sm.set_editor_property("import_uniform_scale", 1.0)
sm.set_editor_property("convert_scene", True)
sm.set_editor_property("import_morph_targets", True)
sm.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)   # keep the rebuilt face normals
sm.set_editor_property("vertex_color_import_option", unreal.VertexColorImportOption.REPLACE)   # R = mouth mask
t = unreal.AssetImportTask()
t.set_editor_property("filename", SRC)
t.set_editor_property("destination_path", DEST)
t.set_editor_property("automated", True)
t.set_editor_property("replace_existing", True)
t.set_editor_property("save", True)
t.set_editor_property("options", ui)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
paths = list(t.get_editor_property("imported_object_paths"))
print("imported", paths)
m = [unreal.load_asset(p) for p in paths if isinstance(unreal.load_asset(p), unreal.SkeletalMesh)][0]

# ---- face texture: 2x, sharpened eyes / brows / lips, crisp irises (Tools/Characters/bl_face tex)
TEX = r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\Characters\Textures\T_LeonFace_BaseColor.png"
tt = unreal.AssetImportTask()
tt.set_editor_property("filename", TEX); tt.set_editor_property("destination_path", DEST)
tt.set_editor_property("automated", True); tt.set_editor_property("replace_existing", True); tt.set_editor_property("save", False)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([tt])
tex = unreal.load_asset(DEST + "/T_LeonFace_BaseColor")
tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7)   # BC1 blocks smear the small eyes
tex.set_editor_property("never_stream", True)
tex.set_editor_property("srgb", True)
unreal.EditorAssetLibrary.save_asset(tex.get_path_name())

# ---- face material: the character material + the inside of the mouth. Vertex colour R marks the lip strip the
# jaw stretches open; Custom Primitive Data 0 (MouthOpen, set by ABBOpeningCutscene) darkens it.
mel = unreal.MaterialEditingLibrary
MPATH = DEST + "/M_LeonFace"
# fresh copy each run. MI_LeonFace points at the old one, so it is first re-parented to the game material;
# then nothing uses the old copy and it can be deleted.
GAME_MAT = unreal.load_asset("/Game/BeatBreaker/Characters/M_BB_Character")
if unreal.EditorAssetLibrary.does_asset_exist(DEST + "/MI_LeonFace"):
    mel.set_material_instance_parent(unreal.load_asset(DEST + "/MI_LeonFace"), GAME_MAT)
# The editor sometimes refuses to delete a copy it has loaded (until restart): then the next free name is used.
mat = None
for p in [MPATH] + [MPATH + str(k) for k in range(2, 9)] + [MPATH + "_new"]:
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        unreal.EditorAssetLibrary.delete_asset(p)
    if not mat and not unreal.EditorAssetLibrary.does_asset_exist(p):
        mat = unreal.EditorAssetLibrary.duplicate_asset("/Game/BeatBreaker/Characters/M_BB_Character", p)
        MPATH = p
assert mat, "could not make a face material"
print("face material", MPATH)
texnode = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
vc = mel.create_material_expression(mat, unreal.MaterialExpressionVertexColor, -700, 400)
mo = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -700, 520)
mo.set_editor_property("parameter_name", "MouthOpen")
mo.set_editor_property("default_value", 0.0)
mo.set_editor_property("use_custom_primitive_data", True)
mo.set_editor_property("primitive_data_index", 0)
mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -500, 450)
inside = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 300)
inside.set_editor_property("constant", unreal.LinearColor(0.045, 0.012, 0.014, 1.0))
lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -300, 200)
print("conn",
      mel.connect_material_expressions(vc, "R", mul, "A"),
      mel.connect_material_expressions(mo, "", mul, "B"),
      mel.connect_material_expressions(texnode, "RGB", lerp, "A"),
      mel.connect_material_expressions(inside, "", lerp, "B"),
      mel.connect_material_expressions(mul, "", lerp, "Alpha"),
      mel.connect_material_property(lerp, "", unreal.MaterialProperty.MP_BASE_COLOR))
# the inside of the mouth takes no sky / bounce light and no sheen (it read as a grey-violet lit band)
ao = mel.create_material_expression(mat, unreal.MaterialExpressionOneMinus, -300, 420)
mel.connect_material_expressions(mul, "", ao, "")
mel.connect_material_property(ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
old_spec = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_SPECULAR)
spec = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -300, 520)
if old_spec:
    mel.connect_material_expressions(old_spec, "", spec, "A")
else:
    spec.set_editor_property("const_a", 0.5)
spec.set_editor_property("const_b", 0.0)
mel.connect_material_expressions(mul, "", spec, "Alpha")
mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
print("mouth AO / specular", "old spec node" if old_spec else "spec was default")
mat.set_editor_property("used_with_morph_targets", True)
mat.set_editor_property("used_with_skeletal_mesh", True)
mel.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(MPATH)
gm = game.get_editor_property("materials")[0].get_editor_property("material_interface")
mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_LeonFace_tmp", DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()) if not unreal.EditorAssetLibrary.does_asset_exist(DEST + "/MI_LeonFace") else unreal.load_asset(DEST + "/MI_LeonFace")
if mi.get_name() == "MI_LeonFace_tmp":
    unreal.EditorAssetLibrary.rename_asset(mi.get_path_name(), DEST + "/MI_LeonFace"); mi = unreal.load_asset(DEST + "/MI_LeonFace")
mel.set_material_instance_parent(mi, mat)
# same look as the game material: copy its parameter values, then the face texture
for p in gm.get_editor_property("scalar_parameter_values"):
    mel.set_material_instance_scalar_parameter_value(mi, p.parameter_info.name, p.parameter_value)
for p in gm.get_editor_property("vector_parameter_values"):
    mel.set_material_instance_vector_parameter_value(mi, p.parameter_info.name, p.parameter_value)
mel.set_material_instance_texture_parameter_value(mi, "BaseColor", tex)
mel.update_material_instance(mi)
unreal.EditorAssetLibrary.save_asset(mi.get_path_name())
# (setting material_interface on the returned structs does not stick: build new ones)
mats = [unreal.SkeletalMaterial(material_interface=mi, material_slot_name=s.get_editor_property("material_slot_name")) for s in m.get_editor_property("materials")]
m.modify()
m.set_editor_property("materials", mats)
m.set_editor_property("physics_asset", game.get_editor_property("physics_asset"))
unreal.EditorAssetLibrary.save_asset(m.get_path_name())
print("mesh", m.get_path_name(), "skeleton", m.get_editor_property("skeleton").get_name(),
      "morphs", [x.get_name() for x in m.get_editor_property("morph_targets")], "material", mi.get_path_name(),
      "height %.1f (game %.1f)" % (m.get_bounds().box_extent.z * 2, game.get_bounds().box_extent.z * 2))
# [AI] 끝
