import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith("StageLight_"):
        a.get_component_by_class(unreal.LocalLightComponent).set_editor_property("intensity", 260.0)
        r = a.get_actor_rotation()
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-82.0, yaw=r.yaw), False)
    if l == "StageScreen":
        mi = a.static_mesh_component.get_material(0)
        print("screen material:", mi.get_name() if mi else None, "rot", a.get_actor_rotation())
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False)
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
