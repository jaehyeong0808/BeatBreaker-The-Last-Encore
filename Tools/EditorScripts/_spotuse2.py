import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
print("prompt before", story.get_current_prompt())
story.set_flag("aux_on")
print("prompt after aux_on:", story.get_current_prompt())
story.press_interact()
print("line:", story.get_current_line_text())