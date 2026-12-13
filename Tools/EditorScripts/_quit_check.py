import unreal
# Stop PIE, list unsaved packages, quit only if nothing is unsaved.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.editor_request_end_play()
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()] + \
        [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
print("dirty:", dirty)
if not dirty:
    unreal.SystemLibrary.quit_editor()
    print("quitting")
