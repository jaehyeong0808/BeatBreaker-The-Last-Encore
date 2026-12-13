import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("game time", unreal.GameplayStatics.get_time_seconds(w) if w else None, "real", unreal.GameplayStatics.get_real_time_seconds(w) if w else None, "paused", unreal.GameplayStatics.is_game_paused(w) if w else None)
