import unreal
# Live: move the phone in the hand by a local offset (phone space cm: x right, y toward bottom, z screen normal)
STEP = "__STEP__"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
oc = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBOpeningCutscene)[0]
ph = [c for c in oc.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Phone"][0]
x, y, z = [float(a) for a in STEP.split(",")]
ph.set_relative_transform(oc.get_editor_property("phone_offset"), False, False)
ph.add_local_offset(unreal.Vector(x, y, z), False, False)
r = ph.get_editor_property("relative_location")
print("phone rel", r)