import unreal
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("saved dirty:", ok)
unreal.SystemLibrary.quit_editor()
