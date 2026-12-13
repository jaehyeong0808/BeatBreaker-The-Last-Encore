import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print('pawn z', unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn().get_actor_location())