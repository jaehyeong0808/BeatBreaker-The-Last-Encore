import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "slomo __STEP__")
oc = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBOpeningCutscene)[0]
print("T=%.2f" % oc.get_time())