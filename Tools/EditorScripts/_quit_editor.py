import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels()
unreal.EditorAssetLibrary.save_directory("/Game/BeatBreaker/Characters")
unreal.SystemLibrary.quit_editor()
