import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Cam_Inspect"):
        print(a.get_actor_label(), a.get_outer().get_outer().get_name())