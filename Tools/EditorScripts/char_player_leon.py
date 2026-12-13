import unreal
# Player = Leon: BP_ThirdPersonCharacter mesh -> leon, anim -> ABP_Unarmed_Mixamo (retargeted mannequin locomotion ABP).
# Leon is 178 cm with feet at the mesh origin and faces +Y like the mannequin, so the mannequin offsets (z -89, yaw -90) stay.
eal = unreal.EditorAssetLibrary
BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
ABP = "/Game/BeatBreaker/Characters/Anims/Retargeted/ABP_Unarmed_Mixamo"
abp = unreal.load_asset(ABP)
unreal.BlueprintEditorLibrary.compile_blueprint(abp)
print("abp class", abp.generated_class())
bp = unreal.load_asset(BP)
cdo = unreal.get_default_object(bp.generated_class())
m = cdo.get_editor_property("mesh")
m.set_editor_property("skeletal_mesh_asset", unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon"))
m.set_editor_property("override_materials", [unreal.load_asset("/Game/BeatBreaker/Characters/Leon/MI_Leon")])  # the mesh itself had WorldGridMaterial (gray)
m.set_editor_property("anim_class", abp.generated_class())
m.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT)
print("mesh", m.get_editor_property("skeletal_mesh_asset").get_name(), "anim", m.get_editor_property("anim_class"),
      "loc", m.get_editor_property("relative_location"), "rot", m.get_editor_property("relative_rotation"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("saved", eal.save_asset(BP))
