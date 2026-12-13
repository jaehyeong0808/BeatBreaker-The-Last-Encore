import unreal
# Fix gray characters: the imported leon / kane / eve meshes kept WorldGridMaterial in their slots.
# Put MI_Leon / MI_Kane / MI_Eve into every slot of the mesh assets (so every use is textured)
# and into the player Blueprint's override materials.
eal = unreal.EditorAssetLibrary
CH = "/Game/BeatBreaker/Characters/"
for name, mi_name in (("Leon/leon", "Leon/MI_Leon"), ("Kane/kane", "Kane/MI_Kane"), ("Eve/eve", "Eve/MI_Eve")):
    mesh = unreal.load_asset(CH + name)
    mi = unreal.load_asset(CH + mi_name)
    if not mesh or not mi:
        print("MISSING", name, mesh, mi)
        continue
    mats = mesh.materials
    new = []
    for sm in mats:
        sm.material_interface = mi
        new.append(sm)
    mesh.set_editor_property("materials", new)
    print("mesh", name, "slots", len(new), "->", mi.get_name(), "saved", eal.save_asset(CH + name))
BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
bp = unreal.load_asset(BP)
cdo = unreal.get_default_object(bp.generated_class())
m = cdo.get_editor_property("mesh")
leon = unreal.load_asset(CH + "Leon/leon")
m.set_editor_property("override_materials", [unreal.load_asset(CH + "Leon/MI_Leon")] * max(1, len(leon.materials)))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("player override", [x.get_name() for x in m.get_editor_property("override_materials")], "saved", eal.save_asset(BP))
