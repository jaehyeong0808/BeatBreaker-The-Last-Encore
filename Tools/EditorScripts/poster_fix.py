import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rot = unreal.MathLibrary.make_rot_from_xy(unreal.Vector(0, 1, 0), unreal.Vector(0, 0, -1))
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Poster_ECHO":
        a.set_actor_rotation(rot, False)
        a.set_actor_scale3d(unreal.Vector(1.0, 1.5, 1.0))
        print("rot", rot)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
