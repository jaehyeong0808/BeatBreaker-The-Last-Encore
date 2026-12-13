import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
print("PAWN", pawn.get_class().get_path_name(), pawn.mesh.get_editor_property("relative_location"))
