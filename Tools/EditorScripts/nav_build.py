import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "RebuildNavigation")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print([a.get_name() for a in eas.get_all_level_actors() if "Nav" in a.get_class().get_name() or "Recast" in a.get_class().get_name()])
