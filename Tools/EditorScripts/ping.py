import unreal
w = unreal.EditorLevelLibrary.get_editor_world()
print("PING OK", unreal.SystemLibrary.get_engine_version(), w.get_name() if w else None)
print("BBStorySubsystem class:", hasattr(unreal, "BBStorySubsystem"), "BBFlagAction:", hasattr(unreal, "BBFlagAction"))
