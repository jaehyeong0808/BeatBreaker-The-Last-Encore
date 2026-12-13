# Import BeatBreaker characters (Tripo + Mixamo rig), shared skeleton, anims, textures, materials.
import unreal, os
ROOT = r"C:\UE\BeatBreaker\Asset_Test\Tools\Characters"
DEST = "/Game/BeatBreaker/Characters"
SCALE = 1.0           # Tools\Characters\UE files are already 178 cm (made by Tools\Characters\bl_convert with Blender)
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

def fbx_task(src, dest, skeleton=None, anim=False):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", not anim)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION if anim else unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("import_animations", anim)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("create_physics_asset", not anim)
    if skeleton:
        ui.set_editor_property("skeleton", skeleton)
    sm = ui.get_editor_property("skeletal_mesh_import_data")
    sm.set_editor_property("import_uniform_scale", SCALE)
    sm.set_editor_property("convert_scene", True)
    ad = ui.get_editor_property("anim_sequence_import_data")
    ad.set_editor_property("import_uniform_scale", SCALE)
    ad.set_editor_property("convert_scene", True)
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", src)
    t.set_editor_property("destination_path", dest)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", ui)
    return t

def run(t):
    at.import_asset_tasks([t])
    paths = list(t.get_editor_property("imported_object_paths"))
    print("imported", os.path.basename(t.get_editor_property("filename")), "->", paths)
    return paths

chars = [("Leon", "leon.fbx"), ("Kane", "kane.fbx"), ("Eve", "eve.fbx")]
skeleton = None
meshes = {}
for name, fn in chars:
    paths = run(fbx_task(os.path.join(ROOT, "UE", fn), DEST + "/" + name, skeleton))
    for p in paths:
        a = unreal.load_asset(p)
        if isinstance(a, unreal.SkeletalMesh):
            meshes[name] = a
            if skeleton is None:
                skeleton = a.get_editor_property("skeleton")
                print("shared skeleton:", skeleton.get_path_name())
for n, m in meshes.items():
    bb = m.get_bounds()
    print(n, "mesh", m.get_path_name(), "skeleton", m.get_editor_property("skeleton").get_name(), "height(cm) ~ %.1f" % (bb.box_extent.z * 2))

# animations
for fn in ["Standard_Run.fbx", "Mma_Kick.fbx", "Hip_Hop_Dancing.fbx"]:
    run(fbx_task(os.path.join(ROOT, "UE", fn), DEST + "/Anims", skeleton, anim=True))

# textures
tex = {}
for name in ["Leon", "Kane", "Eve"]:
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(ROOT, "Textures", "T_%s_BaseColor.jpg" % name))
    t.set_editor_property("destination_path", DEST + "/" + name)
    t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", True)
    tex[name] = unreal.load_asset(run(t)[0])

# base material: BaseColor texture param, roughness param
mpath = DEST + "/M_BB_Character"
if eal.does_asset_exist(mpath):
    base = unreal.load_asset(mpath)
else:
    base = at.create_asset("M_BB_Character", DEST, unreal.Material, unreal.MaterialFactoryNew())
    mel = unreal.MaterialEditingLibrary
    ts = mel.create_material_expression(base, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0)
    ts.set_editor_property("parameter_name", "BaseColor")
    ts.set_editor_property("texture", tex["Leon"])
    mel.connect_material_property(ts, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(base, unreal.MaterialExpressionScalarParameter, -400, 300)
    r.set_editor_property("parameter_name", "Roughness"); r.set_editor_property("default_value", 0.75)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    base.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(base)
    eal.save_asset(mpath)
for name, m in meshes.items():
    mi_path = "%s/%s/MI_%s" % (DEST, name, name)
    mi = unreal.load_asset(mi_path) if eal.does_asset_exist(mi_path) else at.create_asset("MI_" + name, DEST + "/" + name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, base)
    unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mi, "BaseColor", tex[name])
    unreal.MaterialEditingLibrary.update_material_instance(mi)
    eal.save_asset(mi_path)
    mats = m.get_editor_property("materials")
    for sm in mats:
        sm.set_editor_property("material_interface", mi)
    m.set_editor_property("materials", mats)
    eal.save_asset(m.get_path_name())
    print(name, "material ->", mi.get_path_name())
