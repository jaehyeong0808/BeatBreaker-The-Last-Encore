import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for d in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBTitleDirector):
    d.skip_to_play(); print('title skipped')
