import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
print([m for m in dir(story) if not m.startswith("_") and any(k in m for k in ("flag", "interact", "spot", "prompt", "use"))])